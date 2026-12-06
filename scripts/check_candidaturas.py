"""Comprueba un candidaturas.json: listas del Congreso con más personas que escaños, numeración rota y provincias sin una cámara.

Uso: python scripts/check_candidaturas.py <año> [--todo]
Una lista más larga que los escaños puede ser real (1982) y una más corta también (listas incompletas):
lo que delata una lista mezclada o cortada es la numeración de las personas, que debe ser 1, 2, 3...
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
year = sys.argv[1]
res = (ROOT / "src/data" / year / "generales/resultados.ts").read_text(encoding="utf8")
seats = json.loads(re.search(r"export const constituencySeats[^=]*= (\{.*?\});", res).group(1))
data = json.load(open(ROOT / "public" / year / "generales/datos-electorales/candidaturas.json", encoding="utf8"))


def broken(people):
    nums = [p["numero"] for p in people]
    return nums != list(range(1, len(nums) + 1))


bad_lists = 0
total = 0
for p in data["provincias"]:
    notes = []
    cong = [c for c in p["candidaturas"] if c["camara"] == "Congreso"]
    sen = [c for c in p["candidaturas"] if c["camara"] == "Senado"]
    if not cong or not sen:
        notes.append(f"sin {'Congreso' if not cong else 'Senado'}")
    want = seats.get(p["codigo"])
    for c in p["candidaturas"]:
        total += 1
        issues = []
        if not c["titulares"]:
            issues.append("sin titulares")
        if broken(c["titulares"]):
            issues.append("numeración de titulares " + str([x["numero"] for x in c["titulares"]][:14]))
        if c["camara"] == "Congreso" and broken(c["suplentes"]):
            issues.append("numeración de suplentes " + str([x["numero"] for x in c["suplentes"]][:10]))
        if c["camara"] == "Congreso" and want and len(c["titulares"]) > want + (2 if year == "1982" else 0):
            issues.append(f"{len(c['titulares'])} titulares para {want} escaños")
        if not c["partido"] or len(c["partido"]) > 170:
            issues.append("nombre de partido raro")
        if issues:
            bad_lists += 1
            notes.append(f"  {c['camara']} #{c['orden']} {c['partido'][:40]!r}: " + "; ".join(issues))
    if notes:
        print(p["nombre"])
        for n in notes: print(" ", n)
print(f"{year}: {bad_lists} listas con avisos de {total}")
