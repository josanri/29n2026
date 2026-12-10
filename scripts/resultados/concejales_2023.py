"""
Parses the official 28 May 2023 municipal election results from the Ministry of the Interior (Infoelectoral)
and writes councillor counts per party for every municipality to `src/data/2027/municipales/concejales-2023.json`.

Usage:
    1. Download `04202305_MUNI.zip` from https://infoelectoral.interior.gob.es/
       (Elecciones celebradas -> Municipales -> Mayo 2023 -> Descargar resultados por municipio)
       and save it to `.cache/interior/04202305_MUNI.zip` (or pass its path as an argument).
    2. Run:
       python scripts/concejales_2023.py
       python scripts/concejales_2023.py path/to/04202305_MUNI.zip

Record layouts (Infoelectoral fixed-width ISO-8859-1 `.DAT` files):
  - `03042305.DAT` (candidaturas):
      [8:14]  party code (6 digits)
      [14:64] acronym (50 chars)
      [64:214] full name (150 chars)
  - `06042305.DAT` (municipal candidacy results):
      [9:11]  province code (2 digits)
      [11:14] municipality code (3 digits) -> 5-digit INE code
      [14:16] district code ('99' = municipal total)
      [16:22] party code (6 digits)
      [22:30] votes (8 digits)
      [30:33] councillors won (3 digits)
"""

import json
import re
import unicodedata
import os
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEFAULT_ZIP = os.path.join(ROOT, ".cache", "interior", "04202305_MUNI.zip")
OUT = os.path.join(ROOT, "src", "data", "2027", "municipales", "concejales-2023.json")
SOURCE_URL = "https://infoelectoral.interior.gob.es/estaticos/docxl/apliextr/04202305_MUNI.zip"

# Known party colors by normalized acronym prefix. Unknown local lists get a neutral palette color.
PARTY_COLORS = {
    "PP": "#1d84ce",
    "PSOE": "#e30613",
    "PSC": "#e30613",
    "PSE": "#e30613",
    "PSPV": "#e30613",
    "PSIB": "#e30613",
    "PSN": "#e30613",
    "VOX": "#63be21",
    "ERC": "#ffb232",
    "JXCAT": "#00c3b2",
    "JUNTS": "#00c3b2",
    "CM": "#00c3b2",
    "EAJ-PNV": "#008000",
    "PNV": "#008000",
    "EH BILDU": "#b5cf18",
    "BNG": "#adcfff",
    "CC": "#ffd100",
    "CCA": "#ffd100",
    "COMPROMIS": "#e85d04",
    "MAS MADRID": "#00b39b",
    "PODEMOS": "#6b2e91",
    "IU": "#d82230",
    "COMUNS": "#7f1f5e",
    "CUP": "#ffef01",
    "UPN": "#0055a5",
    "PRC": "#c4d600",
    "CS": "#eb6109",
    "TERUEL EXISTE": "#008253",
    "PAR": "#ffdf00",
    "CHA": "#e6332a",
    "GEROA BAI": "#f26522",
    "NC": "#64a70b",
    "MES": "#78be20",
    # Local brands of the parties above (2023 acronyms as Infoelectoral writes them).
    "ACORD PER GUANYAR": "#e85d04",  # Compromís
    "MM": "#00b39b",  # Más Madrid (Móstoles)
    "MM-VQ": "#00b39b",  # Más Madrid-Verdes Equo
    "AMUNT": "#ffef01",  # CUP
    "ARA PL": "#0e3a83",  # Ara Pacte Local (Wikidata P465), not the Junts list `CM`
    "GBAI": "#f26522",  # Geroa Bai
    "UNION DEL PUEBLO NAVARRO": "#0055a5",
    "EXISTE": "#008253",  # Teruel Existe
    "EUPV": "#d82230",  # Esquerra Unida del País Valencià, IU
    "CIUDADANOS": "#eb6109",
    "PARTIT DELS SOCIALISTES DE CATALUNYA": "#e30613",
    "ESQUERRA REPUBLICANA DE CATALUNYA": "#ffb232",
    # Colors from Wikidata (P465, sRGB color).
    "UPL": "#b41062",  # Unión del Pueblo Leonés
    "XAV": "#f7d70e",  # Por Ávila
    "ARAGON EXISTE": "#0f7253",
    "ESPANA VACIADA": "#e20a17",
    "EL PI": "#62d2b1",
    "FORO ASTURIAS": "#0082ca",
    "FORO": "#0082ca",
    "ASG": "#d21111",  # Agrupación Socialista Gomera
    "PR+E": "#2a9489",  # Partido Riojano
    "DO": "#ffc926",  # Democracia Ourensana
    "ZEC": "#ba1227",  # Zaragoza en Común
    "FEC": "#57c6d1",  # Ferrol en Común
    "COMPOSTELA ABERTA": "#69c8ec",
    "CONTIGO-ZUREKIN": "#65bc7b",
    "ELKARREKIN PODEMOS": "#612d62",
    "FNC": "#55a0d9",  # Front Nacional de Catalunya
    # Colors from the infobox of Spanish Wikipedia.
    "CON ANDALUCIA": "#006f2c",
    "CEUTA YA!": "#fdcc06",
    "TLP": "#00a58e",  # Toma la Palabra (Valladolid)
    "NC-BC": "#85bd42",  # Nueva Canarias
    "GXF": "#e6057f",  # Gent per Formentera
}

# Local lists with no published color. They get a distinct muted tone, not the same gray, so that two
# local lists of one council do not look the same. None of these tones is near the color of a large party.
LOCAL_PALETTE = ["#8d6e63", "#9e7bb5", "#b08968", "#5f7f8c", "#c97b84", "#7a8450", "#d4a373", "#6c5b7b"]
UNKNOWN = "#757575"

COMUNS = "#7f1f5e"

# Colors of local lists whose acronym is generic, by (INE code, normalized acronym).
LOCAL_COLORS: dict[tuple[str, str], str] = {
    ("52001", "CPM"): "#298642",  # Coalición por Melilla (Wikidata P465)
    ("52001", "SML"): "#75aadb",  # Somos Melilla (Wikipedia)
    ("51001", "MDYC"): "#429654",  # Movimiento por la Dignidad y la Ciudadanía (Wikipedia)
}


def normalize(acronym: str) -> str:
    """Upper case, without accents and without dots, so that `B.N.G.` is `BNG` and `MÉS` is `MES`."""
    text = unicodedata.normalize("NFD", acronym.upper())
    text = "".join(ch for ch in text if unicodedata.category(ch) != "Mn")
    return re.sub(r"\s+", " ", text.replace(".", "")).strip()


def color_for(acronym: str, ine: str = "") -> str:
    key = normalize(acronym)
    if (ine, key) in LOCAL_COLORS:
        return LOCAL_COLORS[(ine, key)]
    if key in PARTY_COLORS:
        return PARTY_COLORS[key]
    # En Comú Podem lists end in `- C` (Comuns): `LHECP - C`, `BARCELONA EN COMÚ - C`.
    if re.search(r"-\s*C$", key) and ("ECP" in key or "COMU" in key):
        return COMUNS
    if key.endswith("-CM") or key.endswith("- CM"):  # Junts lists: `TRIASXBCN-CM`
        return PARTY_COLORS["JUNTS"]
    if key.endswith("- ARA PL"):
        return PARTY_COLORS["ARA PL"]
    # The acronym of a known party as one token of the list: `PSDEG-PSOE`, `UA-PSC-CP`, `GGI-AMUNT`.
    tokens = [t for t in re.split(r"[-/:,()+ ]+", key) if t]
    for prefix, color in PARTY_COLORS.items():
        if key.startswith(prefix + "-") or key.startswith(prefix + " ") or key.startswith(prefix + "/"):
            return color
    for token in tokens:
        if token in PARTY_COLORS and len(token) >= 3:
            return PARTY_COLORS[token]
    return UNKNOWN


def local_tones(rows: list[list[object]]) -> None:
    """Gives each local list without a known color a tone of LOCAL_PALETTE, different inside the council."""
    used = {row[2] for row in rows}
    for row in rows:
        if row[2] != UNKNOWN:
            continue
        start = sum(map(ord, normalize(str(row[0])))) % len(LOCAL_PALETTE)
        for step in range(len(LOCAL_PALETTE)):
            tone = LOCAL_PALETTE[(start + step) % len(LOCAL_PALETTE)]
            if tone not in used:
                break
        row[2] = tone
        used.add(tone)


def find_member(zf: zipfile.ZipFile, prefix: str) -> str:
    for name in zf.namelist():
        base = os.path.basename(name).upper()
        if base.startswith(prefix) and base.endswith(".DAT"):
            return name
    raise FileNotFoundError(f"No se encontró un fichero {prefix}*.DAT dentro del ZIP.")


def main():
    zip_path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_ZIP
    if not os.path.exists(zip_path):
        sys.exit(
            f"No existe {zip_path}.\n"
            f"Descarga {SOURCE_URL} desde el navegador y guárdalo en {DEFAULT_ZIP}, o pasa la ruta como argumento."
        )

    with zipfile.ZipFile(zip_path) as zf:
        cand_name = find_member(zf, "03")
        muni_name = find_member(zf, "06")

        parties: dict[str, tuple[str, str]] = {}
        with zf.open(cand_name) as f:
            for raw in f:
                line = raw.decode("latin-1")
                if len(line) < 64:
                    continue
                code = line[8:14].strip()
                acronym = line[14:64].strip()
                name = line[64:214].strip()
                parties[code] = (acronym or name, name or acronym)

        by_ine: dict[str, dict[str, tuple[int, int, str, str]]] = {}
        with zf.open(muni_name) as f:
            for raw in f:
                line = raw.decode("latin-1")
                if len(line) < 33:
                    continue
                district = line[14:16]
                if district != "99":
                    continue
                seats = int(line[30:33])
                if seats <= 0:
                    continue
                ine = line[9:14]
                party_code = line[16:22].strip()
                votes = int(line[22:30])
                acronym, _ = parties.get(party_code, (party_code, party_code))
                by_ine.setdefault(ine, {})[party_code] = (seats, votes, acronym, color_for(acronym, ine))

        # Small municipalities (<= 250 inhabitants, open lists) live in 12*.DAT:
        # [9:14] INE code, [14:20] party code, [20:23] votes, [23:25] councillors won.
        try:
            small_name = find_member(zf, "12")
        except FileNotFoundError:
            small_name = None
        if small_name:
            with zf.open(small_name) as f:
                for raw in f:
                    line = raw.decode("latin-1")
                    if len(line) < 25:
                        continue
                    seats = int(line[23:25])
                    if seats <= 0:
                        continue
                    ine = line[9:14]
                    party_code = line[14:20].strip()
                    votes = int(line[20:23])
                    acronym, _ = parties.get(party_code, (party_code, party_code))
                    muni_map = by_ine.setdefault(ine, {})
                    if party_code not in muni_map:
                        muni_map[party_code] = (seats, votes, acronym, color_for(acronym, ine))

    compact: dict[str, list[list[object]]] = {}
    total_seats = 0
    for ine, party_map in sorted(by_ine.items()):
        rows = sorted(party_map.values(), key=lambda item: (-item[0], -item[1], item[2]))
        compact[ine] = [[acronym, seats, color] for seats, _, acronym, color in rows]
        local_tones(compact[ine])
        total_seats += sum(seats for seats, _, _, _ in rows)

    payload = {
        "fuente": {
            "nombre": "Ministerio del Interior, Infoelectoral (Elecciones municipales 28M 2023)",
            "url": "https://infoelectoral.interior.gob.es/",
            "fecha": "2023-05-28",
        },
        "municipios": compact,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as out:
        json.dump(payload, out, ensure_ascii=False, separators=(",", ":"))
        out.write("\n")

    print(f"{len(compact)} municipios, {total_seats} concejales escritos en {os.path.relpath(OUT, ROOT)}")


if __name__ == "__main__":
    main()
