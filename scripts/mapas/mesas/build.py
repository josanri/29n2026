"""
Builds the mesa map: the results of every Infoelectoral election by census section and mesa, on OpenStreetMap, for
all of Spain, with MapLibre and vector tiles in static packs. Output in `.cache/mapa-mesas/site/` (a static site: `serve.mjs` serves it).

Steps (each one is skipped when its output is newer than its input; `--forzar` builds everything again):
  1. `catalogo.ts`     party ids and colors of the site (`resultsParties` of each general election)
  2. `resultados.py`   one gzip file for each election with every mesa (`.cache/interior/mesas/*_MESA.zip`)
  3. choose the INE seccionado year of each election: the year whose section codes cover the most census, and
     among years within `--tolerancia` points of the best, the fewest years in total, so elections share geometry
  4. `geometria.py`    one geometry file for each chosen year (shared by all its elections), cut into packs of at
                       most 1 MiB (`paquetes.py`: Cloudflare static assets ignore `Range`)
  5. `elecciones/index.json` and the page

Files: 1 for each election (about 1 MB) plus the packs of each seccionado year; every file under 25 MiB (Cloudflare
static assets). With the default tolerance, 4 seccionado years cover all elections. The base map is separate:
`fondo.py`.

Requirements:
  - the mesa files: `scripts/mapas/mesas/descargar_mesas.js` with the Playwright MCP tool (Infoelectoral refuses
    plain HTTP clients)
  - Python: `pip install pyshp shapely pyproj`
  - tippecanoe 2.x in WSL (Ubuntu). Without sudo: `apt-get download tippecanoe && dpkg -x tippecanoe_*.deb root` in
    `~/tools/tippe` (or set `TIPPECANOE_DIR`)

    python scripts/mapas/mesas/build.py [--tolerancia 1.2] [--forzar]
    node scripts/mapas/mesas/serve.mjs          (http://127.0.0.1:8767/)
"""
import argparse
import glob
import gzip
import io
import json
import os
import shutil
import subprocess
import sys
import zipfile

import shapefile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paquetes  # noqa: E402
from geometria import repair_utf8  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
OUT = os.path.join(ROOT, ".cache", "mapa-mesas")
SITE = os.path.join(OUT, "site")
MESAS = os.path.join(ROOT, ".cache", "interior", "mesas")
INE_YEARS = [2001, 2004, 2008, 2011, 2015, 2016, 2019, 2020, 2021, 2022, 2023, 2024, 2025]


def newer(target, *sources):
    return os.path.exists(target) and all(os.path.getmtime(target) >= os.path.getmtime(s) for s in sources if os.path.exists(s))


def town_box(geometry):
    """The [west, south, east, north] of a GeoJSON polygon or multipolygon, rounded to about 100 m."""
    polygons = geometry["coordinates"] if geometry["type"] == "MultiPolygon" else [geometry["coordinates"]]
    xs = [x for polygon in polygons for ring in polygon for x, _ in ring]
    ys = [y for polygon in polygons for ring in polygon for _, y in ring]
    return [round(min(xs), 3), round(min(ys), 3), round(max(xs), 3), round(max(ys), 3)]


def write_town_boxes(years):
    """`municipios-zonas.json`: the box of each town, for the town search of the map. The newest geometry wins."""
    target = os.path.join(SITE, "municipios-zonas.json")
    sources = [os.path.join(OUT, "trabajo", f"mun-{year}.geojsonl") for year in years]
    if newer(target, *sources, os.path.abspath(__file__)):
        return
    boxes = {}
    for path in sorted(sources):
        with open(path, encoding="utf-8") as source:
            for line in source:
                feature = json.loads(line)
                if feature["geometry"]["type"] in ("Polygon", "MultiPolygon"):
                    boxes[feature["properties"]["id"]] = town_box(feature["geometry"])
    with open(target, "w", encoding="utf-8") as out:
        json.dump(boxes, out, separators=(",", ":"))
    print(f"municipios-zonas.json: {len(boxes)} municipios")


def run(*args):
    print("»", " ".join(os.path.relpath(a, ROOT) if os.path.isabs(a) else a for a in args), flush=True)
    subprocess.run(args, check=True, cwd=ROOT)


def ine_codes(year):
    """Section codes of an INE year, cached as text."""
    cache = os.path.join(OUT, "trabajo", f"codigos-ine-{year}.txt")
    if os.path.exists(cache):
        return set(open(cache, encoding="utf-8").read().split())
    sys.path.insert(0, HERE)
    import geometria  # noqa: E402  (downloads the zip if needed)

    codes = set()
    archive = zipfile.ZipFile(geometria.zip_path(year))
    for name in archive.namelist():
        if not name.lower().endswith(".dbf"):
            continue
        reader = shapefile.Reader(dbf=io.BytesIO(archive.read(name)), encoding="latin-1", encodingErrors="replace")
        for record in reader.iterRecords():
            codes.add(geometria.section_code(record.as_dict())[0])
    os.makedirs(os.path.dirname(cache), exist_ok=True)
    with open(cache, "w", encoding="utf-8") as target:
        target.write("\n".join(sorted(codes)))
    return codes


def coverage():
    """Share of the census of each election whose section has a shape in each INE year."""
    elections = {}
    for path in sorted(glob.glob(os.path.join(OUT, "codigos", "*.txt"))):
        weights = {}
        for line in open(path, encoding="utf-8"):
            if line.strip():
                code, census = line.split()
                weights[code] = int(census)
        elections[os.path.basename(path)[:8]] = weights
    table = {}
    for year in INE_YEARS:
        codes = ine_codes(year)
        for eid, weights in elections.items():
            total = sum(weights.values()) or 1
            table.setdefault(eid, {})[year] = 100 * sum(v for c, v in weights.items() if c in codes) / total
    return table


def choose(table, tolerance):
    """Greedy set cover: the fewest INE years such that each election gets a year within `tolerance` of its best."""
    good = {eid: {y for y, v in row.items() if v >= max(row.values()) - tolerance} for eid, row in table.items()}
    chosen, left = {}, set(good)
    while left:
        year = max(INE_YEARS, key=lambda y: (sum(1 for e in left if y in good[e]), y))
        for eid in [e for e in left if year in good[e]]:
            chosen[eid] = year
            left.discard(eid)
    return chosen


def main():
    parser = argparse.ArgumentParser(description="Construye el mapa por mesas de todas las elecciones.")
    parser.add_argument("--tolerancia", type=float, default=1.2, help="Puntos de cobertura que se aceptan perder para compartir geometría.")
    parser.add_argument("--forzar", action="store_true")
    args = parser.parse_args()
    os.makedirs(SITE, exist_ok=True)

    catalog = os.path.join(OUT, "catalogo.json")
    party_files = glob.glob(os.path.join(ROOT, "src", "data", "**", "generales", "resultados.ts"), recursive=True)
    if args.forzar or not newer(catalog, os.path.join(HERE, "catalogo.ts"), *party_files):
        run("node", os.path.join(HERE, "catalogo.ts"), catalog)

    stale = [
        os.path.basename(z)[:8]
        for z in sorted(glob.glob(os.path.join(MESAS, "*_MESA.zip")))
        if args.forzar or not newer(os.path.join(SITE, "elecciones", os.path.basename(z)[:8] + ".json.gz"), z, catalog, os.path.join(HERE, "resultados.py"))
    ]
    if stale:
        run(sys.executable, os.path.join(HERE, "resultados.py"), catalog, SITE, "--codigos", os.path.join(OUT, "codigos"), *[x for e in stale for x in ("--solo", e)])

    table = coverage()
    chosen = choose(table, args.tolerancia)
    years = sorted(set(chosen.values()))
    print(f"Años del seccionado: {years}")

    # Geometry: the PMTiles of each year stays in `.cache/mapa-mesas/geometria/`; the site gets its packs
    # (`paquetes.py`: Cloudflare static assets ignore `Range`), in `geometria/geo-<year>/`.
    work_geo, site_geo = os.path.join(OUT, "geometria"), os.path.join(SITE, "geometria")
    os.makedirs(work_geo, exist_ok=True)
    for path in glob.glob(os.path.join(site_geo, "*.pmtiles")):  # the site of an older build
        shutil.move(path, os.path.join(work_geo, os.path.basename(path)))
    for year in years:
        archive = os.path.join(work_geo, f"geo-{year}.pmtiles")
        if args.forzar or not os.path.exists(archive):
            run(sys.executable, os.path.join(HERE, "geometria.py"), str(year), OUT)
        manifest = os.path.join(site_geo, f"geo-{year}", "paquetes.json")
        if args.forzar or not newer(manifest, archive, os.path.join(HERE, "paquetes.py")):
            _, sizes = paquetes.write(archive, os.path.dirname(manifest))
            print(f"geo-{year}: {len(sizes)} paquetes, mayor {max(sizes) / 1048576:.2f} MiB")
    # Geometry of years no election uses any more.
    for path in glob.glob(os.path.join(site_geo, "geo-*")):
        if int(os.path.basename(path)[4:8]) not in years:
            shutil.rmtree(path)

    # Town names: the most recent INE year that has them, then older ones.
    names = {}
    for path in sorted(glob.glob(os.path.join(OUT, "trabajo", "nombres-*.json"))):
        # The name files of an older build can hold text read with the wrong encoding: repair it here too.
        names.update({code: repair_utf8(name) for code, name in json.load(open(path, encoding="utf-8")).items()})

    index = []
    for eid in sorted(chosen, key=lambda e: (e[2:8], e[:2]), reverse=True):
        with gzip.open(os.path.join(SITE, "elecciones", f"{eid}.json.gz"), "rt", encoding="utf-8") as source:
            data = json.load(source)
        year = chosen[eid]
        # Sections of the INE map that Infoelectoral has no row for (it numbers some sections differently): the page
        # paints them with the result of their town, so no shape stays empty.
        rows = set(data["s"])
        rows_towns = {code[:5] for code in rows}
        without_rows = sorted(c for c in ine_codes(year) if c not in rows and c[:5] in rows_towns)
        index.append({
            "id": eid,
            "titulo": data["titulo"],
            "tipo": data["tipoNombre"],
            "seccionado": year,
            "geometria": f"geo-{year}",
            "cobertura": round(table[eid][year], 1),
            "sinFila": without_rows,
        })
    with open(os.path.join(SITE, "elecciones", "index.json"), "w", encoding="utf-8") as target:
        json.dump(index, target, ensure_ascii=False, separators=(",", ":"))
    with open(os.path.join(SITE, "municipios.json"), "w", encoding="utf-8") as target:
        json.dump(names, target, ensure_ascii=False, separators=(",", ":"))
    write_town_boxes(years)
    shutil.copy(os.path.join(HERE, "index.html"), os.path.join(SITE, "index.html"))

    files = [p for p in glob.glob(os.path.join(SITE, "**", "*"), recursive=True) if os.path.isfile(p) and "codigos" not in p]
    big = [p for p in files if os.path.getsize(p) >= 25 * 1024 * 1024]
    total = sum(os.path.getsize(p) for p in files)
    print(f"{len(index)} elecciones, {len(years)} años de geometría, {len(files)} ficheros, {total / 1048576:.0f} MiB")
    for eid in sorted(chosen):
        print(f"  {eid} -> {chosen[eid]} ({table[eid][chosen[eid]]:.1f} %)")
    if big:
        print("Ficheros de más de 25 MiB:", *big, sep="\n  ")


main()
