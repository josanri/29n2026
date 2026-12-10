"""Aplica a `public/2004/generales/datos-electorales/candidaturas.json` la corrección de errores del BOE (BOE-A-2004-3438).

La corrección trae tres tipos de cambio:
  - «Donde dice: «N. Nombre.» Debe decir: «N. Nombre.»» dentro de una lista (o con el número y el nombre del partido).
  - El orden de las candidaturas al Senado de Madrid («deben entenderse publicadas en el orden siguiente»).
  - La proclamación, por sentencia, de Falange Auténtica en el Senado de Almería, con su orden nuevo.

Uso: python scripts/apply_correcciones_2004.py <ruta-al-pdf-de-la-correccion>
Se puede repetir: el script no cambia nada que ya esté corregido.
"""
import difflib
import json
import re
import sys
from pathlib import Path

import fitz

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_candidaturas_pdf import PROVINCES, UNREADABLE_PARTY, norm, resolve_province  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "public/2004/generales/datos-electorales/candidaturas.json"


def similar(a, b):
    return difflib.SequenceMatcher(None, norm(a), norm(b)).ratio()


def clean(text):
    text = re.sub(r"(?<=\w)-\n(?=\w)", "", text)
    return re.sub(r"\s+", " ", text).strip().rstrip(".").strip()


def main():
    pdf = sys.argv[1]
    text = "\n".join(page.get_text() for page in fitz.open(pdf))
    # Solo las dos primeras páginas de la corrección; el acuerdo de Almería está en la segunda.
    data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    provinces = {p["codigo"]: p for p in data["provincias"]}

    pairs = []

    def keep(match):
        pairs.append((clean(match.group(1)), clean(match.group(2))))
        return f"\n@@DD{len(pairs) - 1}@@\n"

    body = re.sub(r"Donde dice:\s*«(.*?)»\s*Debe decir:\s*«(.*?)»", keep, text, flags=re.S)
    lines = [line.strip() for line in body.splitlines() if line.strip()]

    province = chamber = None
    party_order = None
    suplentes = False
    done = skipped = 0

    def find(code, cam, order):
        for candidacy in provinces[code]["candidaturas"]:
            if candidacy["camara"] == cam and candidacy["orden"] == order:
                return candidacy
        return None

    i = 0
    while i < len(lines):
        line = lines[i]
        m = re.match(r"^Junta Electoral de (.+)$", line)
        if m and resolve_province(m.group(1)):
            province, chamber, party_order, suplentes = resolve_province(m.group(1)), None, None, False
            i += 1
            continue
        if line == "CONGRESO DE LOS DIPUTADOS":
            chamber, party_order, suplentes = "Congreso", None, False
            i += 1
            continue
        if line == "SENADO":
            chamber, party_order, suplentes = "Senado", None, False
            i += 1
            continue
        if re.match(r"^Suplentes?:?$", line):
            suplentes = True
            i += 1
            continue
        header = re.match(r"^(\d+)\.$", line)
        if header and province and chamber and i + 1 < len(lines) and not lines[i + 1].startswith("@@DD"):
            nxt = lines[i + 1]
            letters = [c for c in nxt if c.isalpha()]
            if letters and sum(c.isupper() for c in letters) / len(letters) >= 0.6 and len(nxt) > 4 and not nxt.startswith("Las "):
                party_order, suplentes = int(header.group(1)), False
                i += 1
                continue
        dd = re.match(r"^@@DD(\d+)@@$", line)
        if dd and province and chamber:
            old, new = pairs[int(dd.group(1))]
            om = re.match(r"^(\d+)\.\s*(.*)$", old)
            nm = re.match(r"^(\d+)\.\s*(.*)$", new)
            number = int(om.group(1)) if om else None
            old_text, new_text = (om.group(2), nm.group(2)) if om and nm else (old, new)
            if old_text == old_text.upper():
                # Cambio de denominación del partido: el número es el de la lista.
                candidacy = find(province, chamber, number)
                if candidacy:
                    candidacy["partido"] = new_text
                    done += 1
                else:
                    print(f"  SIN LISTA {PROVINCES[province][0]} {chamber} #{number}")
                    skipped += 1
            else:
                candidacy = find(province, chamber, party_order)
                people = (candidacy["suplentes"] if suplentes else candidacy["titulares"]) if candidacy else []
                person = next((p for p in people if p["numero"] == number), None)
                if not (person and (similar(person["nombre"], old_text) >= 0.8 or person["nombre"] == new_text)):
                    # Sin número de lista (o la lista no cuadra): se busca el nombre en toda la circunscripción.
                    found = [
                        q
                        for c in provinces[province]["candidaturas"]
                        if c["camara"] == chamber
                        for q in c["titulares"] + c["suplentes"] + [x for t in c["titulares"] for x in t.get("suplentes", [])]
                        if similar(q["nombre"], old_text) >= 0.9
                    ]
                    person = found[0] if len(found) == 1 else None
                if person:
                    person["nombre"] = new_text
                    done += 1
                else:
                    shown = person["nombre"] if person else None
                    print(f"  NO ENCAJA {PROVINCES[province][0]} {chamber} lista {party_order} n.º {number}: «{old_text}» / BOE de la lista: {shown}")
                    skipped += 1
            i += 1
            continue
        i += 1

    # Madrid, Senado: orden nuevo.
    m = re.search(r"deben entenderse publicadas en el orden\s+siguiente:(.*?)En la candidatura 29\.", text, re.S)
    if m:
        names = [clean(x[1]) for x in re.findall(r"(?m)^(\d+)\.\n(.+?)(?=\n\d+\.\n|\Z)", m.group(1).strip() + "\n", re.S)]
        madrid = [c for c in provinces["28"]["candidaturas"] if c["camara"] == "Senado"]
        used = set()
        for order, name in enumerate(names, 1):
            best = max((c for c in madrid if id(c) not in used), key=lambda c: similar(c["partido"], name), default=None)
            if best and similar(best["partido"], name) >= 0.75:
                used.add(id(best))
                best["orden"] = order
                best["partido"] = name
            else:
                print(f"  MADRID SENADO sin lista para «{name}»")
        madrid.sort(key=lambda c: c["orden"])
        others = [c for c in provinces["28"]["candidaturas"] if c["camara"] != "Senado"]
        provinces["28"]["candidaturas"] = others + madrid
        done += len(used)
        # «En la candidatura 29. PROYECTO MANOS LIMPIAS (PML), debe añadirse: «Suplente: Juan Roary Fernández Castro.»»
        pml = next((c for c in madrid if c["orden"] == 29), None)
        if pml and pml["titulares"] and not pml["titulares"][0].get("suplentes"):
            pml["titulares"][0]["suplentes"] = [{"numero": 1, "nombre": "Juan Roary Fernández Castro"}]
            done += 1

    # Almería, Senado: proclamación por sentencia de Falange Auténtica y orden nuevo.
    m = re.search(r"orden establecido\s+conforme al sorteo.*?:(.*?)Almería, 20 de febrero", text, re.S)
    if m and "Falange Auténtica" in text:
        names = [clean(x[1]) for x in re.findall(r"(?m)^(\d+)\.\n(.+?)(?=\n\d+\.\n|\Z)", m.group(1).strip() + "\n", re.S)]
        almeria = [c for c in provinces["04"]["candidaturas"] if c["camara"] == "Senado"]
        if not any("FALANGE AUT" in norm(c["partido"]) for c in almeria):
            fa = {
                "circunscripcion": "Almería",
                "camara": "Senado",
                "orden": 0,
                "partido": "FALANGE AUTÉNTICA (FA)",
                "titulares": [{"numero": 1, "nombre": "José Eduardo Morote Villena", "suplentes": [{"numero": 1, "nombre": "Susana Antigüedad Sánchez"}]}],
                "suplentes": [],
            }
            provinces["04"]["candidaturas"].append(fa)
            almeria.append(fa)
            done += 1
        used = set()
        for order, name in enumerate(names, 1):
            best = max((c for c in almeria if id(c) not in used), key=lambda c: similar(c["partido"], name), default=None)
            if best and similar(best["partido"], name) >= 0.7:
                used.add(id(best))
                best["orden"] = order
            else:
                print(f"  ALMERÍA SENADO sin lista para «{name}»")
        provinces["04"]["candidaturas"].sort(key=lambda c: (c["camara"] != "Congreso", c["orden"]))

    JSON_PATH.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"2004: {done} cambios aplicados, {skipped} sin aplicar")


if __name__ == "__main__":
    main()
