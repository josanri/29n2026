"""Saca las candidaturas de 1977 y 1979 de los anuncios de las Juntas Electorales Provinciales en el BOE.

Los dos formatos son distintos:
  - 1977 (BOE 20-05-1977): «1. PARTIDO (SIGLAS)» y debajo «Don Nombre.» / «Doña Nombre.» sin número de persona.
  - 1979 (BOE 03-02-1979, definitivas): «NUM. 1. PARTIDO» y debajo «1. D. Nombre.», con un título «Suplentes».

Uso: python scripts/extract_candidaturas_1977_79.py <año> <pdf...>
Escribe public/<año>/generales/datos-electorales/candidaturas.json.
"""
import json
import re
import sys
from pathlib import Path

import fitz

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_candidaturas_pdf import PROVINCES, norm, resolve_province as _resolve  # noqa: E402

# En 1977 y 1979 el BOE llama a algunas provincias por su nombre antiguo.
ALIASES = {"LOGRONO": "26", "SANTANDER": "39", "TUGO": "27", "SANTA CRUZ": "38", "SANTA CRUZ DE TENERIFE": "38", "ORENSE": "32", "GERONA": "17", "LERIDA": "25", "OVIEDO": "33", "PATENCIA": "34", "GUADALAJAR": "19"}


def resolve_province(text):
    return ALIASES.get(norm(text).strip()) or _resolve(text)

ROOT = Path(__file__).resolve().parents[1]
NAME_START = re.compile(r"^(?:\d{1,2}\s*[.,]?\s*[°º\"”'’]?\s*)?(?:Don|Doña|Dona|D\.\S{0,2}|Da\.?|D\S?\s)\s*(?=\S)", re.I)
PERSON = re.compile(r"^(?:[\dLl]{1,2}[.,\s°º\"”'’]*)?[-•\s]*(?:Don\b|Doña\b|D[.,]|D[a-zA-Z®>°º0-9]\.|D\s)")
PERSON_1977 = re.compile(r"^(?:\d{1,2}\s*[.,]?\s*[°º\"”'’]?\s*)?(?:Don|Doña)\b", re.I)
HEADER_1979 = re.compile(r"^N[UO]M\S?\s*(\S{1,3}?)\s*[.,]?\s+(.*)$")
HEADER_1977 = re.compile(r"^([\dBb]{1,2})\s*[.,]?\s+(\S.*)$")
NOISE = re.compile(r"^(?:B\.\s*O\.|BOLET|\d{4,5}\s|\d{1,2}\s+\w+\s+19\d\d|OTROS ANUNCIOS|JUNTAS ELECTORALES|PROVINCIALES|Candidaturas|Para que conste|oportu|nos,|Real Decreto|[\^•*]\s*$)", re.I)


def read_lines(paths):
    lines = []
    for path in paths:
        for page in fitz.open(path):
            # Tres columnas por página: se lee cada columna de arriba abajo, una tras otra.
            width = page.rect.width
            blocks = [b for b in page.get_text("blocks") if b[6] == 0 and b[1] > 45]
            blocks.sort(key=lambda b: (min(2, max(0, int((b[0] - 40) // ((width - 80) / 3)))), b[1]))
            for block in blocks:
                lines += [l.strip() for l in block[4].splitlines() if l.strip()]
    # Un número que quedó solo en su línea se une a la siguiente («3.» + «D. Nombre.»).
    merged, i = [], 0
    while i < len(lines):
        line = lines[i]
        if re.fullmatch(r"(?:N[UO]M\S?\s*)?[\dLlBb]{1,2}\s*[.,]?\s*[°º\"”'’]?\s*[•^-]?", line) and i + 1 < len(lines):
            line = line + " " + lines[i + 1]
            i += 1
        merged.append(line)
        i += 1
    return merged


SPLIT = re.compile(r"(?<=\S)\s+(?=[\dBLl]{1,2}(?:\s*[.,]\s*[.,\s]*|\s+)(?:D\s?[.,>a-zA-Z®°º¿]{0,2}\.?|Don|Doña)\s)")


def clean_name(text):
    for _ in range(3):
        text = re.sub(r"^[\W_]*(?:[\dBLl]{1,2}(?:\s*[.,]+|\s+(?=D))[\W_]*)?", "", text)
        text = re.sub(r"^(?:Don|Doña|Dona|D\s?[.,]?[a-zA-Z®>°º¿]?[^\w\s]{0,2}|D)\s+(?=[^\w\s]*[A-ZÁÉÍÓÚÑ])", "", text)
    text = re.sub(r"[\^*•‘’\"“”]", "", text)
    return re.sub(r"\s+", " ", text).strip(" .,;:-_'`")


def is_upper(text):
    letters = [c for c in text if c.isalpha()]
    return bool(letters) and sum(c.isupper() for c in letters) / len(letters) >= 0.6


def join(parts):
    out = ""
    for part in parts:
        out = out[:-1] + part if out.endswith(("-", "\xad")) else (out + " " + part if out else part)
    return out.replace("\xad", "")


def parse(lines, year):
    header = HEADER_1979 if year == "1979" else HEADER_1977
    person_re = PERSON if year == "1979" else PERSON_1977
    by_province, province, chamber = {}, None, "Congreso"
    candidacy = None
    party_parts, person_parts, mode = [], [], "idle"
    last_order = 0

    def flush_person():
        nonlocal person_parts
        if candidacy is not None and person_parts:
            for piece in SPLIT.split(join(person_parts)):
                name = clean_name(piece)
                if name:
                    target = candidacy["suplentes"] if mode == "suplentes" else candidacy["titulares"]
                    person = {"numero": len(target) + 1, "nombre": name}
                    if candidacy["camara"] == "Senado" and target is candidacy["titulares"]:
                        person["suplentes"] = []
                    target.append(person)
        person_parts = []

    def flush_party():
        nonlocal party_parts, candidacy
        if candidacy is not None and party_parts:
            candidacy["partido"] = re.sub(r"\s+", " ", join(party_parts)).strip(" .,;:")
        party_parts = []

    for line in lines:
        m = re.search(r"Junta Electoral de\W{0,3}(\S.*)$", line) if len(line) < 50 else None
        if m and resolve_province(m.group(1).strip(" ’'.-")):
            flush_person(); flush_party()
            province = resolve_province(m.group(1).strip(" ’'.-"))
            by_province.setdefault(province, [])
            chamber, candidacy, mode, last_order = "Congreso", None, "idle", 0
            continue
        if re.match(r"^Junta general|^Juntas generales", line):
            flush_person(); flush_party()
            province = None
        if province is None:
            continue
        if re.match(r"^CONGRESO\b", line):
            flush_person(); flush_party()
            chamber, candidacy, mode, last_order = "Congreso", None, "chamber", 0
            continue
        if re.match(r"^SENADO\b", line):
            flush_person(); flush_party()
            chamber, candidacy, mode, last_order = "Senado", None, "chamber", 0
            continue
        if NOISE.match(line):
            if line.startswith("Para que conste"):
                flush_person(); flush_party()
                mode = "idle"
            continue
        if re.match(r"^Suplentes?\b", line, re.I):
            flush_person()
            mode = "suplentes"
            continue
        is_person = bool(person_re.match(line)) and not (year == "1979" and HEADER_1979.match(line))
        if year == "1977" and mode != "idle":
            if not is_person and not is_upper(line) and mode in ("chamber", "titulares", "header") and re.search(r"[.)]\s*$", line) and not line.startswith("("):
                is_person = True
            if mode != "header" and not is_person and not is_upper(line) and mode == "chamber":
                is_person = True
            if is_person:
                flush_party(); flush_person()
                mode = "titulares"
                person_parts = [line]
                continue
            if person_parts and not re.search(r"[.)]\s*$", person_parts[-1]):
                person_parts.append(line)
                continue
            # Una línea que no es persona abre una lista (o sigue el nombre del partido).
            if mode in ("chamber", "titulares"):
                flush_person(); flush_party()
                m = re.match(r"^\W{0,3}(\d{1,2})\s*[.,]\s*(.*)$", line)
                order = int(m.group(1)) if m else last_order + 1
                last_order = order
                candidacy = {"circunscripcion": PROVINCES[province][0], "camara": chamber, "orden": order, "partido": "", "titulares": [], "suplentes": []}
                by_province[province].append(candidacy)
                party_parts = [m.group(2) if m else line]
                mode = "header"
            else:
                party_parts.append(line)
            continue
        if mode == "idle" and not is_person and not header.match(line):
            continue
        if is_person:
            flush_party()
            flush_person()
            if mode in ("idle", "header"):
                mode = "titulares"
            person_parts = [line]
            continue
        h = header.match(line)
        if h and (year == "1979" or is_upper(h.group(2)) or not h.group(2)[:1].islower()) and mode != "persona_cont":
            # En 1977 una línea «12. INDEPENDIENTE» abre una lista; el texto en minúsculas no.
            flush_person(); flush_party()
            number = h.group(1).upper().replace("B", "9") if year == "1977" else h.group(1)
            order = int(number) if number.isdigit() else last_order + 1
            if year == "1979" and (not number.isdigit() or int(number) == 0 or int(number) > last_order + 3):
                order = last_order + 1
            last_order = order
            candidacy = {
                "circunscripcion": PROVINCES[province][0],
                "camara": chamber,
                "orden": order,
                "partido": "",
                "titulares": [],
                "suplentes": [],
            }
            by_province[province].append(candidacy)
            party_parts = [h.group(2)]
            mode = "header"
            continue
        if mode == "header" and candidacy is not None:
            party_parts.append(line)
            continue
        if person_parts:
            person_parts.append(line)
    flush_person(); flush_party()
    return by_province


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    year = sys.argv[1]
    # Cada PDF se lee aparte. El primero manda; los siguientes solo rellenan las provincias que el primero no trae.
    by_province = {}
    for path in sys.argv[2:]:
        for code, candidacies in parse(read_lines([path]), year).items():
            if candidacies and not by_province.get(code):
                by_province[code] = candidacies
                print(f"  {PROVINCES[code][0]}: {len(candidacies)} listas de {Path(path).name}") if path != sys.argv[2] else None
    if year == "1977":
        for candidacies in by_province.values():
            counts = {}
            for candidacy in candidacies:
                counts[candidacy["camara"]] = counts.get(candidacy["camara"], 0) + 1
                candidacy["orden"] = counts[candidacy["camara"]]
        # Quita las «listas» que no tienen personas ni nombre de partido.
        for code in by_province:
            by_province[code] = [c for c in by_province[code] if c["titulares"]]
    for candidacies in by_province.values():
        for candidacy in candidacies:
            if not candidacy["partido"]:
                candidacy["partido"] = "Denominación ilegible en el BOE"
    output = {
        "provincias": [
            {"codigo": code, "nombre": PROVINCES[code][0], "candidaturas": by_province.get(code, [])}
            for code in sorted(PROVINCES)
        ]
    }
    out_path = ROOT / "public" / year / "generales" / "datos-electorales" / "candidaturas.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(output, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    total = sum(len(v) for v in by_province.values())
    empty = [PROVINCES[c][0] for c in PROVINCES if not by_province.get(c)]
    print(f"{year}: {total} candidaturas; provincias vacías: {empty or 'ninguna'}")


if __name__ == "__main__":
    main()
