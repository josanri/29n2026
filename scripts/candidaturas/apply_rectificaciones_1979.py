"""Aplica a `public/1979/generales/datos-electorales/candidaturas.json` las rectificaciones del BOE de febrero de 1979.

  - BOE del 16 de febrero de 1979: la Audiencia Territorial de Madrid proclama a Falange Española de las JONS (Auténtica)
    en el Congreso y en el Senado por Segovia.
  - BOE del 31 de enero de 1979: las listas de Orense con las omisiones corregidas. Si el BOE del 3 de febrero ya trae
    la misma lista, no cambia nada.
Se puede repetir: no añade una lista que ya está.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_candidaturas_1977_79 import parse, read_lines  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "public/1979/generales/datos-electorales/candidaturas.json"
PARTIDO = "FALANGE ESPAÑOLA DE LAS JONS (AUTENTICA)"


def person(number, name, chamber):
    entry = {"numero": number, "nombre": name}
    if chamber == "Senado":
        entry["suplentes"] = []
    return entry


def main():
    data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    segovia = next(p for p in data["provincias"] if p["codigo"] == "40")
    added = 0
    lists = {
        "Congreso": ["José Antonio Gordón Dorado", "Manuel Arias Marco", "Antonio José Valero Muñoz"],
        "Senado": ["Nieves Herranz Fernández", "Fernando Pérez Alcarazo"],
    }
    for chamber, names in lists.items():
        if any("FALANGE" in c["partido"] and "AUTENTICA" in c["partido"] and c["camara"] == chamber for c in segovia["candidaturas"]):
            continue
        order = max([c["orden"] for c in segovia["candidaturas"] if c["camara"] == chamber] + [0]) + 1
        segovia["candidaturas"].append(
            {
                "circunscripcion": segovia["nombre"],
                "camara": chamber,
                "orden": order,
                "partido": PARTIDO,
                "titulares": [person(i, n, chamber) for i, n in enumerate(names, 1)],
                "suplentes": [],
            }
        )
        added += 1
    segovia["candidaturas"].sort(key=lambda c: (c["camara"] != "Congreso", c["orden"]))

    if len(sys.argv) > 1:
        orense = next(p for p in data["provincias"] if p["codigo"] == "32")
        rectified = parse(read_lines([sys.argv[1]]), "1979").get("32", [])
        before = sum(len(c["titulares"]) for c in orense["candidaturas"])
        after = sum(len(c["titulares"]) for c in rectified)
        print(f"  Orense: {before} personas en el BOE del 3 de febrero; {after} en el del 31 de enero")
        if rectified and after > before:
            orense["candidaturas"] = rectified
            added += 1
    JSON_PATH.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"1979: {added} rectificaciones aplicadas")


if __name__ == "__main__":
    main()
