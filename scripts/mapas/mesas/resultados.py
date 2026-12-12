"""
Reads the Infoelectoral polling-station files (`.cache/interior/mesas/<tipo><YYYYMM>_MESA.zip`) of every election type
and writes, for each election, the compact results of the mesa map:

  <out>/elecciones/<id>.json.gz     every mesa in columns, gzip-compressed (about 0.9 MB for a general election);
                                    the page adds the mesas up by section and by town
  <codigos>/<id>.txt                the section codes with their census, to choose the INE seccionado year
                                    (`build.py`; `--codigos`, by default <out>/codigos)

Formats (Ministerio del Interior, «FICHEROS.doc»): `03` lists, `04` candidates, `09` common data of each mesa, `10`
votes of each list in each mesa, `11`/`12` municipal elections in towns under 250 inhabitants (no mesa data, only the
town). Election types: 01 referéndum (yes/no in `09`, one line for each question), 02 Congreso, 03 Senado (`10` has
the votes of each candidate: a list gets the votes of its best candidate), 04 municipales, 06 cabildos, 07 Parlamento
Europeo.

    python scripts/mapas/mesas/resultados.py <catalogo.json> <out dir> [--codigos <dir>] [--solo 02202307]
"""
import argparse
import glob
import gzip
import json
import os
import re
import sys
import unicodedata
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from party_colors import color_of  # noqa: E402  (colors of the small parties, shared with the imports)
MESAS = os.path.join(ROOT, ".cache", "interior", "mesas")
TYPES = {"01": "Referéndum", "02": "Congreso", "03": "Senado", "04": "Municipales", "06": "Cabildos", "07": "Parlamento Europeo"}
MONTHS = ["", "enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
YES_NO = [
    {"id": "si", "a": "Sí", "n": "Sí", "c": "#2a9d8f"},
    {"id": "no", "a": "No", "n": "No", "c": "#e76f51"},
]


def normalize(text):
    text = unicodedata.normalize("NFD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = re.sub(r"['’`´]", "", text)
    return re.sub(r"\s+", " ", text.upper()).strip()


def slug(acronym):
    key = re.sub(r"[^a-z0-9]+", "-", normalize(acronym).lower()).strip("-")
    return f"x-{key or 'sin-siglas'}"


# Founding month (YYYYMM) of the parties of the catalog whose short acronym other, older lists also use. A list
# before that month does not get the party: «CC» in 1982 (Conservadors de Catalunya, Convergencia Canaria, «CC-UCD»)
# is not Coalición Canaria, «AA» (Andecha Astur) is not Adelante Andalucía, «UP» town lists are not Unidas Podemos.
FOUNDED = {
    "cc": "199304",              # Coalición Canaria
    "adelante": "201806",        # Adelante Andalucía
    "unidas-podemos": "201401",  # Podemos
    "cs": "200607",              # Ciutadans
    "vox": "201312",
    "ea": "198609",              # Eusko Alkartasuna
    "junts": "201711",           # Junts per Catalunya
    "bildu": "201104",
    "compromis": "201002",
    "upyd": "200709",
    "mas-pais": "201909",
    "sumar": "202203",
}


class Catalog:
    """Party ids and colors: the general election's own list first, then the merged list of all general elections."""

    def __init__(self, path):
        data = json.load(open(path, encoding="utf-8"))
        self.common = self._index(data["comun"])
        self.by_period = {period: self._index(parties) for period, parties in data["generales"].items()}
        self.colors = {p["id"]: p.get("color") for p in data["comun"]}
        self.names = {p["id"]: (p["acronym"], p["name"]) for p in data["comun"]}

    @staticmethod
    def existed(pid, period):
        """False for a party of `FOUNDED` and an election before its founding."""
        return period >= FOUNDED.get(pid, "")

    @staticmethod
    def _index(parties):
        index = {}
        for party in parties:
            for alias in [party["acronym"], *party["aliases"]]:
                index.setdefault(normalize(alias), party)
                index.setdefault(normalize(alias).replace(".", "").strip(), party)
        return index

    def resolve(self, acronym, period, generales, full_name=""):
        """A party of the catalog by its acronym: exact, then without dots («P.S.O.E.»), then by the parts between
        «-» or «/» («PSOE-PROGR.», «IU-CM.», «PSA-PSOE»), then by `NAME_RULES` over the acronym and the full name.
        Other lists get an id from their acronym; `local` is True when they have no color of their own."""
        indexes = ([self.by_period.get(period, {})] if generales else []) + [self.common]
        key = normalize(acronym)
        bare = key.replace(".", "").strip()
        parts = [x.strip() for x in re.split(r"[-/]", bare) if x.strip()]
        # Shorter prefixes first («AP-PDP-UV» is «AP-PDP»), then suffixes («PSA-PSOE» is «PSOE»).
        prefixes = ["-".join(parts[:n]) for n in range(len(parts) - 1, 0, -1)]
        suffixes = ["-".join(parts[n:]) for n in range(1, len(parts))]
        candidates = [key, bare, *prefixes, *suffixes]
        for candidate in candidates:
            if len(candidate) < 2:
                continue
            for index in indexes:
                party = index.get(candidate)
                if party and (index is not self.common or self.existed(party["id"], period)):
                    return party["id"], party["acronym"], party.get("color"), False
        text = f"{key} | {normalize(full_name)}"
        for pattern, pid, short, color in NAME_RULES:
            if re.search(pattern, text):
                return pid, short, color or self.colors.get(pid), False
        pid = slug(acronym)
        color = color_of(pid, None)
        return pid, acronym, color or LOCAL_COLOR, color is None


# Lists that the catalog does not know by their acronym, found by their acronym and full name together
# («<ACRONYM> | <NAME>», normalized). Mostly municipal lists: «PSE-EE (PSO», «TRIASXBCN-CM», «MM-VQ», «NA+».
# The first rule that matches wins, so a coalition rule comes before the rules of its parties. The color is the
# catalog color of the id; the ids without one in the catalog have their color here (from the party programs
# in `src/data/**/programas/*.json`, or, for Más Madrid, the color of Más País, its national brand).
NAME_RULES = [
    # Not every «Junts per <town>» before 2018: only the party name or its acronyms.
    # «<town list> - COMPROMÍS MUNICIPAL» (acronym «CM») is the municipal brand of Junts in Catalonia; the Valencian
    # «<town list>: COMPROMÍS MUNICIPAL» is a local ally of Compromís (the rule after the Compromís one below).
    (r"JUNTS PER CATALUNYA|\bJXCAT\b|^JUNTS\b|TRIAS PER BARCELONA|TRIASXBCN|-\s*COMPROMIS MUNICIPAL", "junts", "Junts", None),
    (r"CONVERGENCIA I UNIO", "ciu", "CiU", None),
    (r"CONVERGENCIA DEMOCRATICA DE CATALUNYA", "cdc", "CDC", None),
    (r"ESQUERRA REPUBLICANA|^ERC\b", "erc", "ERC", None),
    (r"CANDIDATURA D.? ?UNITAT POPULAR|^CUP\b", "cup", "CUP", None),
    (r"\bEN COMU\b|\bBCOMU\b|\bCOMUNS\b", "comuns", "Comuns", "#7b2d8e"),
    # Not «IULV-CONVOCATORIA POR ANDALUCÍA» (IU): only a name that starts with the coalition.
    (r"\| CON ANDALUCIA\b|\| POR ANDALUCIA\b|^POR A(NDALUCIA)?\b", "por-andalucia", "Por Andalucía", "#7b2d8e"),
    (r"\bADELANTE ANDALUCIA\b", "adelante", "Adelante Andalucía", None),
    (r"\bMAS MADRID\b", "mas-madrid", "Más Madrid", "#00b7a8"),
    (r"\bCOMPROMIS\b(?! MUNICIPAL)|:\s*COMPROMIS MUNICIPAL", "compromis", "Compromís", None),
    (r"\bMES PER (MALLORCA|MENORCA)\b", "mes", "Més", "#C026D3"),
    (r"\bEL PI\b|PROPOSTA PER LES ILLES", "el-pi", "El Pi", "#62D2B1"),
    (r"\bBILDU\b", "bildu", "EH Bildu", None),
    (r"\bEAJ\b|\bPNV\b|NACIONALISTA VASCO", "pnv", "EAJ-PNV", None),
    (r"\bNAVARRA SUMA\b|^NA\+", "navarra-suma", "Navarra Suma", "#1b4a8a"),
    (r"UNION DEL PUEBLO NAVARRO|^UPN\b", "upn", "UPN", None),
    (r"\bGEROA BAI\b", "gbai", "Geroa Bai", None),
    (r"\bPSOE\b|^PSC\b|^PSE\b|^PSDEG\b|^PSPV\b|^PSIB\b|SOCIALISTA OBRERO|SOCIALISTES DE CATALUNYA"
     r"|SOCIALISTAS DE GALICIA|SOCIALISTA DE EUSKADI", "psoe", "PSOE", None),
    (r"PARTIDO POPULAR|PARTIT POPULAR|^P\.? ?P\.? \|", "pp", "PP", None),
    (r"\bPODEMOS\b|\bPODEM\b", "unidas-podemos", "Podemos", None),
    (r"IZQUIERDA UNIDA|ESQUERRA UNIDA|EZKER BATUA|^IU\b|\bICV\b|\bEUIA\b|^IULV\b|^EUPV\b", "iu", "IU", None),
    (r"BLOQUE NACIONALISTA GALEGO|^BNG\b", "bng", "BNG", None),
    (r"NUEVA CANARIAS", "nc", "NC", "#78be20"),
    (r"COALICION CANARIA", "cc", "CC", None),
    (r"\bFORO\b", "fac", "Foro", None),
    (r"UNION DEL PUEBLO LEONES|^U\.?P\.?L\.? \|", "upl", "UPL", "#8b1d41"),
    (r"PARTIDO ANDALUCISTA", "pa", "PA", None),
    (r"CHUNTA ARAGONESISTA", "cha", "CHA", None),
    (r"PARTIDO ARAGONES", "par", "PAR", None),
    (r"PARTIDO REGIONALISTA DE CANTABRIA", "prc", "PRC", None),
    (r"TERUEL EXISTE", "teruel-existe", "Teruel Existe", None),
    (r"PARTIDO DE LA CIUDADANIA|PARTIT DE LA CIUTADANIA", "cs", "Cs", None),
]

# The color of the lists that are not of a party of the catalog: mostly local candidacies (agrupaciones de
# electores, town platforms). It is not the grey of the areas with no data.
LOCAL_COLOR = "#9c7a5b"


def num(line, start, end):
    text = line[start:end].strip()
    return int(text) if text.isdigit() else 0


def mesa_key(line):
    """(section code, mesa label) of a `09` or `10` line, or None for C.E.R.A. and invalid sections.

    The 4-character section field has three forms in different years: «001 », « 001» and «0001». A last letter
    («011A») is a split section: it goes into the mesa label, as in `src/lib/results_mesas.ts`.
    """
    prov, town, dist, field = line[11:13], line[13:16], line[16:18], line[18:22].replace(" ", "")
    if town == "999" or not field:
        return None
    suffix = field[-1] if field[-1].isalpha() else ""
    digits = field[:-1] if suffix else field
    if not digits.isdigit() or not 0 < int(digits) <= 999:
        return None
    return prov + town + dist + f"{int(digits):03d}", (suffix + line[22:23].strip()) or "U"


def read_zip(path):
    archive = zipfile.ZipFile(path)
    files = {}
    for name in archive.namelist():
        prefix = os.path.basename(name)[:2]
        if prefix.isdigit():
            files[prefix] = archive.read(name).decode("latin-1").splitlines()
    return files


def parse(path, catalog):
    name = os.path.basename(path)
    kind, period = name[:2], name[2:8]
    files = read_zip(path)
    if not files.get("09"):
        return None
    generales = kind in ("02", "03")

    # Lists: code -> party index. Several lists can share one party (for example the Catalan list of a national party).
    parties, party_index = [], {}

    def party_of(acronym, full_name):
        pid, short, color, local = catalog.resolve(acronym, period, generales, full_name)
        # Two lists with one acronym and different names are two parties («CC»: Conservadors de Catalunya and
        # Convergencia Canaria in 1982). Not in local elections: there one acronym has many town lists, and they all
        # have the local color.
        if pid.startswith("x-") and kind not in ("04", "06"):
            n = 1
            while pid in party_index and parties[party_index[pid]]["n"] != (full_name or short):
                n += 1
                pid = f"{pid.rsplit('~', 1)[0]}~{n}"
        if pid not in party_index:
            party_index[pid] = len(parties)
            parties.append({"id": pid, "a": short, "n": full_name or short, "c": color, **({"local": 1} if local else {})})
        return party_index[pid]

    lists = {}
    if kind == "01":
        for p in YES_NO:
            party_index[p["id"]] = len(parties)
            parties.append(dict(p))
    else:
        for line in files.get("03", []):
            code = line[8:14]
            acronym = line[14:64].strip()
            full_name = line[64:214].strip()
            lists[code] = party_of(acronym or full_name or code, full_name)

    # Senate: candidate code (province + district + order) -> list.
    senators = {}
    if kind == "03":
        for line in files.get("04", []):
            # Columns 10-11 province, 12 district, 13-15 order on the ballot, 16-21 list, 25 «T» (not a substitute).
            # Some years (2011) have only the substitutes («S»); they share the ballot order of their candidate.
            key = line[9:11] + line[11:12] + line[12:15]
            if line[24:25] == "T" or key not in senators:
                senators[key] = lists.get(line[15:21])

    # Senate: the «votes to lists» field counts every mark (up to three for each voter), so the voters of a mesa come
    # from the Congress file of the same day.
    congress_voters = {}
    if kind == "03":
        companion = os.path.join(os.path.dirname(path), f"02{period}_MESA.zip")
        if os.path.exists(companion):
            for line in read_zip(companion).get("09", []):
                key = mesa_key(line)
                if key:
                    congress_voters[key] = num(line, 65, 72) + num(line, 72, 79) + num(line, 79, 86)

    sections, mesas = {}, {}
    for line in files["09"]:
        if kind == "01" and line[8:9] != "1":
            continue  # only the first question of a referendum
        key = mesa_key(line)
        if not key:
            continue
        cusec, mesa = key
        census = num(line, 30, 37) or num(line, 23, 30)
        blank, null = num(line, 65, 72), num(line, 72, 79)
        votes = {}
        if kind == "01":
            votes = {0: num(line, 86, 93), 1: num(line, 93, 100)}
        if kind == "01":
            voters = blank + null + sum(votes.values())
        elif kind == "03":
            voters = congress_voters.get((cusec, mesa), 0)
        else:
            voters = blank + null + num(line, 79, 86)
        mesas[(cusec, mesa)] = [mesa, census, voters, blank, null, votes]

    for line in files.get("10", []):
        key = mesa_key(line)
        row = mesas.get(key) if key else None
        if row is None:
            continue
        code, count = line[23:29], num(line, 29, 36)
        index = senators.get(code) if kind == "03" else lists.get(code)
        if index is None or not count:
            continue
        # Senate: several candidates of one list; the list gets its best candidate.
        row[5][index] = max(row[5].get(index, 0), count) if kind == "03" else row[5].get(index, 0) + count

    for (cusec, _), row in mesas.items():
        sections.setdefault(cusec, []).append(row)

    # Municipal elections: towns under 250 inhabitants have only town totals (`11`, `12`). They almost always have
    # one census section («<town>01001»): the town totals go there as one row with the label «T», so that the town
    # also has a color at the section zoom.
    small = []
    if kind == "04" and files.get("11"):
        towns = {}
        for line in files["11"]:
            code = line[11:13] + line[13:16]
            blank, null = num(line, 148, 151), num(line, 151, 154)
            census = num(line, 133, 136) or num(line, 130, 133)
            towns[code] = ["T", census, blank + null + num(line, 154, 157), blank, null, {}]
        seen = set()
        for line in files.get("12", []):
            code, lst = line[9:11] + line[11:14], line[14:20]
            if code not in towns or (code, lst) in seen or lst not in lists:
                continue
            seen.add((code, lst))
            votes = towns[code][5]
            votes[lists[lst]] = votes.get(lists[lst], 0) + num(line, 20, 23)
        with_mesas = {cusec[:5] for cusec in sections}
        for code, row in sorted(towns.items()):
            if code not in with_mesas and row[2]:
                sections[code + "01001"] = [row]
                small.append(code)

    # Columns, one value for each mesa, sorted by section: the page adds them up by section and by town. This
    # compresses about 2.5 times better than one object for each section.
    codes = sorted(sections)
    columns = {"s": codes, "ms": [], "l": [], "c": [], "v": [], "b": [], "n": [], "o": [], "pv": []}
    for code in codes:
        rows = sorted(sections[code], key=lambda r: r[0])
        columns["ms"].append(len(rows))
        for label, census, voters, blank, null, votes in rows:
            columns["l"].append(label)
            columns["c"].append(census)
            columns["v"].append(voters)
            columns["b"].append(blank)
            columns["n"].append(null)
            items = sorted((k, v) for k, v in votes.items() if v > 0)
            columns["o"].append(len(items))
            for k, v in items:
                columns["pv"] += [k, v]

    year, month = int(period[:4]), int(period[4:])
    census_by_section = {code: sum(r[1] for r in sections[code]) for code in codes}
    return {
        "formato": "electosfera-mesas/2",
        "id": f"{kind}{period}",
        "tipo": kind,
        "tipoNombre": TYPES.get(kind, kind),
        "periodo": period,
        "titulo": f"{TYPES.get(kind, kind)} · {MONTHS[month]} de {year}",
        "partidos": parties,
        "municipiosPequenos": small,
        **columns,
    }, census_by_section


def main():
    parser = argparse.ArgumentParser(description="Resultados por sección y mesa de todas las elecciones de Infoelectoral.")
    parser.add_argument("catalog")
    parser.add_argument("out")
    parser.add_argument("--solo", action="append", default=[], help="Solo estas elecciones (por ejemplo 02202307).")
    parser.add_argument("--codigos", help="Carpeta de los códigos de sección (por defecto <out>/codigos).")
    args = parser.parse_args()
    codes_dir = args.codigos or os.path.join(args.out, "codigos")
    catalog = Catalog(args.catalog)
    os.makedirs(os.path.join(args.out, "elecciones"), exist_ok=True)
    os.makedirs(codes_dir, exist_ok=True)
    for path in sorted(glob.glob(os.path.join(MESAS, "*_MESA.zip"))):
        eid = os.path.basename(path)[:8]
        if args.solo and eid not in args.solo:
            continue
        result = parse(path, catalog)
        if result is None:
            print(f"{eid}: sin datos por mesa")
            continue
        data, census = result
        text = json.dumps(data, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        target = os.path.join(args.out, "elecciones", f"{eid}.json.gz")
        # mtime=0: the same data gives the same bytes, so a deploy uploads only the elections that changed.
        with open(target, "wb") as out:
            out.write(gzip.compress(text, compresslevel=9, mtime=0))
        for old in (f"{eid}.json", f"{eid}-mesas.json"):
            if os.path.exists(os.path.join(args.out, "elecciones", old)):
                os.remove(os.path.join(args.out, "elecciones", old))
        with open(os.path.join(codes_dir, f"{eid}.txt"), "w", encoding="utf-8") as out:
            out.write("\n".join(f"{code} {value}" for code, value in sorted(census.items())))
        print(f"{eid}: {len(data['s'])} secciones, {len(data['l'])} mesas, {len(data['partidos'])} partidos, "
              f"{len(text) / 1e6:.1f} MB, gzip {os.path.getsize(target) / 1e6:.2f} MB")


if __name__ == "__main__":
    main()
