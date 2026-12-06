"""Aplica, con cautela, la corrección de errores del BOE de 1986 (BOE-A-1986-13136) a `candidaturas.json`.

El texto de esa corrección es un OCR con muchos errores. Por eso el script solo cambia un nombre cuando:
  - el nombre «donde dice» se parece (>= 0,82) a un nombre de la lista de esa provincia y cámara, y
  - el nombre «debe decir» parece limpio (solo letras, sin cifras ni signos raros) y se parece al anterior (>= 0,75).
Lo demás (denominaciones de partidos, cambios de número de lista) se cuenta y se deja sin aplicar.

Uso: python scripts/apply_correcciones_1986.py <ruta-al-pdf-de-la-correccion>
"""
import difflib
import json
import re
import sys
from pathlib import Path

import fitz

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_candidaturas_pdf import PROVINCES, norm, resolve_province  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
JSON_PATH = ROOT / "public/1986/generales/datos-electorales/candidaturas.json"
QUOTES = "_.\"'“”«»<>~-·•¡"


def similar(a, b):
    return difflib.SequenceMatcher(None, norm(a), norm(b)).ratio()


def as_name(text):
    """Quita comillas, el número delante y las siglas detrás: queda solo el nombre de la persona."""
    text = re.sub("­\\s*", "", text)
    text = re.sub(r"(?<=\w)-\s+(?=\w)", "", text.replace("\n", " "))
    # Un corte donde acaba la cita: «»», «>>», el punto de la frase o el comienzo de otro texto.
    text = re.split(r"[»>]|\)\.|\.\s+(?:Suplente|BOE|S[aá]b|Asi|Y\b)|\s+\(\w{1,5}\)", text)[0]
    text = re.sub(r"\s+", " ", text).strip(QUOTES + " ,;:")
    text = re.sub(r"^(?:[a-z]{1,2}\d?[.\s]+)?(?=\d)", "", text)
    text = re.sub(r"^(?:Suplentes?\s+)?\d{1,2}[.,]?\s+", "", text)
    text = re.sub(r"\s*[\(\[][^()\[\]]{1,14}[\)\]}]$", "", text)
    return text.strip(QUOTES + " ,;:")


def looks_clean(name):
    return bool(re.fullmatch(r"[A-Za-zÁÉÍÓÚÑÜáéíóúñüçÇ·'’. -]{6,70}", name)) and ".." not in name and not re.search(r"\b\w\b.*\b\w\b.*\b\w\b", name.replace(" M.a ", " "))


def main():
    pdf = sys.argv[1]
    pages = [page.get_text() for page in fitz.open(pdf)]
    text = "\n".join(pages)
    start = text.find("Junta Electoral de Albacete")
    text = text[start:]
    data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    provinces = {p["codigo"]: p for p in data["provincias"]}

    applied, rejected, other = 0, [], 0
    sections = re.split(r"(?m)^Junta\s+Electoral\s+de\s+", text)[1:]
    for section in sections:
        head, _, body = section.partition("\n")
        code = resolve_province(head.strip())
        if not code:
            print("  Provincia no reconocida:", head)
            continue
        # Trozos por cámara.
        parts = re.split(r"(?m)^(CONGRESO(?: DE LOS DIPUTADOS)?|SEN\S{2,3}O)\s*$", body)
        chambers = [("Congreso", parts[0] if len(parts) == 1 else "")]
        for k in range(1, len(parts), 2):
            chambers.append(("Congreso" if parts[k].startswith("CONGRESO") else "Senado", parts[k + 1]))
        for chamber, chunk in chambers:
            flat = re.sub(r"\s+", " ", chunk)
            for m in re.finditer(r"[Dd]onde\s+dice\.?:?\s*(.+?),?\s*(?:y\s+)?debe\s+dec[ií]r\.?:?\s*(.+?)(?=(?:\s+[Dd]onde\s+dice|\s+Candidatura|\s+En\s+la\s+|\s+\d{1,2}\.\s+[A-ZÁÉÍÓÚ]|\s+SEN|\s+CONG|$))", flat):
                old, new = as_name(m.group(1)), as_name(m.group(2))
                if not old or not new:
                    other += 1
                    continue
                people = [
                    q
                    for c in provinces[code]["candidaturas"]
                    if c["camara"] == chamber or chunk is None or looks_clean(old)
                    for q in c["titulares"] + c["suplentes"] + [x for t in c["titulares"] for x in t.get("suplentes", [])]
                ]
                if " " not in old and " " not in new and len(old) >= 4:
                    # Un apellido suelto («Mussu» por «Musso»): se cambia la palabra si solo la lleva una persona.
                    holders = [q for q in people if re.search(r"(?<!\w)" + re.escape(old) + r"(?!\w)", q["nombre"])]
                    if len(holders) == 1:
                        holders[0]["nombre"] = re.sub(r"(?<!\w)" + re.escape(old) + r"(?!\w)", new, holders[0]["nombre"], count=1)
                        applied += 1
                        continue
                ranked = sorted(people, key=lambda q: -similar(q["nombre"], old))
                best = ranked[0] if ranked else None
                if (
                    best
                    and similar(best["nombre"], old) >= 0.82
                    and (len(ranked) < 2 or similar(ranked[1]["nombre"], old) < similar(best["nombre"], old) - 0.05)
                    and looks_clean(new)
                    and similar(old, new) >= 0.75
                    and best["nombre"] != new
                ):
                    best["nombre"] = new
                    applied += 1
                else:
                    rejected.append((PROVINCES[code][0], chamber, old[:40], new[:40]))
    JSON_PATH.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"1986: {applied} nombres corregidos; {len(rejected)} correcciones sin aplicar (denominaciones, números de lista o texto ilegible)")
    for item in rejected:
        print("  sin aplicar:", item)


if __name__ == "__main__":
    main()
