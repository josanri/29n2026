"""
Writes the list of the municipalities of Spain for the municipal elections: `src/data/<election>/municipios.json`,
one line for each municipality, with its INE code, its name, the slug of its page, its population and its councillors.

    python scripts/municipios_ine.py                 # 2027/municipales, the last year of the INE table
    python scripts/municipios_ine.py 2026            # the population of 1 January 2026
    ELECTION=2031/municipales python scripts/municipios_ine.py

Source: INE, «Cifras oficiales de población de los municipios españoles: Revisión del Padrón Municipal», table 29005
(https://www.ine.es/jaxiT3/Tabla.htm?t=29005), downloaded to .cache/ine/29005.csv. The election uses the official
figures of 1 January of the year before the election: for May 2027, those of 1 January 2026, which the INE publishes
in December 2026. Until then, the file has the last figures (the year is in `fuente.fecha`): run the script again.

Councillors: LOREG, art. 179.1. Up to 100 residents, 3; 101 to 250, 5; 251 to 1,000, 7; 1,001 to 2,000, 9;
2,001 to 5,000, 11; 5,001 to 10,000, 13; 10,001 to 20,000, 17; 20,001 to 50,000, 21; 50,001 to 100,000, 25.
From 100,001, one more for each 100,000 residents or fraction, and one more if the result is even.

Slug: the name without accents, in lowercase, with hyphens («L'Hospitalet de Llobregat» → «l-hospitalet-de-llobregat»).
When two municipalities have the same slug, each takes the slug of its province at the end («moya-cuenca»,
«moya-las-palmas»). The INE code is the identifier; the slug only makes the address of the page.
"""

import csv
import json
import os
import re
import sys
import unicodedata
import urllib.request
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ELECTION = os.environ.get("ELECTION", "2027/municipales")
SOURCE_URL = "https://www.ine.es/jaxiT3/files/t/es/csv_bdsc/29005.csv"
SOURCE_PAGE = "https://www.ine.es/jaxiT3/Tabla.htm?t=29005"
CACHE = os.path.join(ROOT, ".cache", "ine", "29005.csv")
PROVINCES = os.path.join(ROOT, "src", "data", "_por-defecto", "provincias.json")
OUT = os.path.join(ROOT, "src", "data", *ELECTION.split("/"), "municipios.json")

ARTICLES = {"El", "La", "Los", "Las", "L'", "Els", "Les", "Lo", "A", "O", "As", "Os", "Es", "Sa", "Ses", "S'", "Na"}


def councillors(population: int) -> int:
    """LOREG, art. 179.1."""
    for limit, seats in ((100, 3), (250, 5), (1000, 7), (2000, 9), (5000, 11), (10000, 13), (20000, 17), (50000, 21), (100000, 25)):
        if population <= limit:
            return seats
    seats = 25 + -(-(population - 100000) // 100000)
    return seats + 1 if seats % 2 == 0 else seats


def display_name(name: str) -> str:
    """«Coruña, A» → «A Coruña»; «Albagés, L'» → «L'Albagés»; each part of «Alacant/Alicante» on its own."""
    parts = []
    for part in name.split("/"):
        match = re.match(r"^(.*), ([^,]+)$", part.strip())
        if match and match.group(2) in ARTICLES:
            article = match.group(2)
            part = f"{article}{match.group(1)}" if article.endswith("'") else f"{article} {match.group(1)}"
        parts.append(part.strip())
    return "/".join(parts)


def slugify(text: str) -> str:
    plain = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"[^a-z0-9]+", "-", plain).strip("-")


def load_rows():
    if not os.path.exists(CACHE):
        os.makedirs(os.path.dirname(CACHE), exist_ok=True)
        print(f"Descargando {SOURCE_URL}")
        request = urllib.request.Request(SOURCE_URL, headers={"User-Agent": "electosfera-datos"})
        with urllib.request.urlopen(request, timeout=120) as response, open(CACHE, "wb") as out:
            out.write(response.read())
    with open(CACHE, encoding="utf-8-sig") as file:
        return list(csv.reader(file, delimiter=";"))


def archive_existing_snapshot():
    if not os.path.exists(OUT):
        return
    with open(OUT, encoding="utf-8") as file:
        existing = json.load(file)
    date = existing.get("fuente", {}).get("fecha", "")
    match = re.fullmatch(r"(\d{4})-01-01", date)
    if not match:
        return
    archive = os.path.join(os.path.dirname(OUT), f"municipios-{match.group(1)}.json")
    if not os.path.exists(archive):
        shutil.copy2(OUT, archive)
        print(f"Copia conservada: {os.path.relpath(archive, ROOT)}")


def main():
    rows = load_rows()
    totals = [row for row in rows[1:] if len(row) == 4 and row[1] == "Total"]
    year = sys.argv[1] if len(sys.argv) > 1 else max(row[2] for row in totals)
    provinces = {p["codigo"]: p["nombre"] for p in json.load(open(PROVINCES, encoding="utf-8"))["provincias"]}

    towns = []
    for label, _, period, total in totals:
        if period != year:
            continue
        code, name = label[:5], label[6:]
        if not re.fullmatch(r"\d{5}", code) or not total:
            continue
        population = int(total.replace(".", ""))
        towns.append({"code": code, "name": display_name(name), "population": population})
    if not towns:
        sys.exit(f"La tabla no tiene datos de {year}.")

    count = {}
    for town in towns:
        town["slug"] = slugify(town["name"])
        count[town["slug"]] = count.get(town["slug"], 0) + 1
    for town in towns:
        if count[town["slug"]] > 1:
            town["slug"] = f"{town['slug']}-{slugify(provinces[town['code'][:2]])}"
    slugs = [town["slug"] for town in towns]
    if len(set(slugs)) != len(slugs):
        sys.exit("Dos municipios tienen la misma dirección también con la provincia.")

    towns.sort(key=lambda town: town["code"])
    lines = [json.dumps([t["code"], t["name"], t["slug"], t["population"], councillors(t["population"])], ensure_ascii=False) for t in towns]
    header = {
        "fuente": {"nombre": "INE, Cifras oficiales de población de los municipios españoles (tabla 29005)", "url": SOURCE_PAGE, "fecha": f"{year}-01-01"},
        "campos": ["ine", "nombre", "slug", "poblacion", "concejales"],
    }
    body = json.dumps(header, ensure_ascii=False, indent=1)[:-2]
    archive_existing_snapshot()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as out:
        out.write(f'{body},\n "municipios": [\n  ' + ",\n  ".join(lines) + "\n ]\n}\n")
    seats = sum(councillors(t["population"]) for t in towns)
    renamed = sum(1 for value in count.values() if value > 1)
    print(f"{len(towns)} municipios ({year}), {seats} concejales, {renamed} nombres repetidos: {os.path.relpath(OUT, ROOT)}")


if __name__ == "__main__":
    main()
