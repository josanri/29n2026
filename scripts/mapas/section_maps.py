"""
Draws the map of the census sections («secciones censales») of each municipality for /resultados/: one JSON file for
each municipality, `public/<election>/mapas/secciones/<municipio>.json`, with the SVG path, the 10-digit INE section
code (`CUSEC`) and the 7-digit district code (`CUDIS`).

Source: «Cartografía digitalizada de secciones censales» of the INE, 2025 (ETRS89, UTM zone 30, metres). The script
downloads the ZIP file to .cache/ine/ the first time, simplifies each census section (Douglas-Peucker, 6 m by default),
and writes only municipalities with at least `--min-secciones` sections (default 2, since single-section municipalities
already match their municipal shape).

    python -m pip install pyshp shapely
    python scripts/section_maps.py
    python scripts/section_maps.py --municipio 28079 --municipio 08019
"""
import argparse
import io
import json
import os
import sys
import urllib.request
import zipfile

import shapefile
from shapely.geometry import shape

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ELECTION = os.environ.get("ELECTION", "2026/generales")
CACHE = os.path.join(ROOT, ".cache", "ine")
ZIP = os.path.join(CACHE, "seccionado_2025.zip")
URL = "https://www.ine.es/prodyser/cartografia/seccionado_2025.zip"
OUT_DIR = os.path.join(ROOT, "public", *ELECTION.split("/"), "mapas", "secciones")
WIDTH = 600
MAX_HEIGHT = 600


def load_sections():
    if not os.path.exists(ZIP):
        os.makedirs(CACHE, exist_ok=True)
        print(f"Descargando {URL}")
        request = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
        with open(ZIP, "wb") as target:
            target.write(urllib.request.urlopen(request, timeout=600).read())
    archive = zipfile.ZipFile(ZIP)
    files = {}
    for name in archive.namelist():
        for ext in (".shp", ".shx", ".dbf"):
            if name.lower().endswith(ext):
                files[ext] = io.BytesIO(archive.read(name))
    return shapefile.Reader(shp=files[".shp"], shx=files[".shx"], dbf=files[".dbf"], encoding="cp1252")


def ring_path(coords, x0, y1, scale):
    points = []
    for x, y in coords:
        point = (round((x - x0) * scale, 1), round((y1 - y) * scale, 1))
        if not points or point != points[-1]:
            points.append(point)
    if len(points) < 4:
        return ""
    return "M" + "L".join(f"{x:g},{y:g}" for x, y in points[:-1]) + "Z"


def geometry_path(geometry, minx, maxy, scale):
    polygons = list(geometry.geoms) if geometry.geom_type == "MultiPolygon" else [geometry]
    parts = []
    for polygon in polygons:
        if polygon.geom_type != "Polygon":
            continue
        exterior = ring_path(polygon.exterior.coords, minx, maxy, scale)
        if exterior:
            parts.append(exterior)
        for ring in polygon.interiors:
            interior = ring_path(ring.coords, minx, maxy, scale)
            if interior:
                parts.append(interior)
    return "".join(parts)


def main():
    parser = argparse.ArgumentParser(description="Genera mapas SVG de secciones censales del INE por municipio.")
    parser.add_argument("--municipio", action="append", default=[], help="Código INE de municipio de 5 cifras (repetible).")
    parser.add_argument("--min-secciones", type=int, default=2, help="Mínimo de secciones censales por municipio (por defecto: 2).")
    parser.add_argument("--tolerance", type=float, default=6.0, help="Tolerancia Douglas-Peucker en metros (por defecto: 6).")
    args = parser.parse_args()

    wanted = set(args.municipio)
    reader = load_sections()
    by_town = {}
    for record, geometry in zip(reader.iterRecords(fields=["CUMUN", "CUDIS", "CUSEC"]), reader.iterShapes()):
        town = record["CUMUN"]
        if wanted and town not in wanted:
            continue
        by_town.setdefault(town, []).append((record["CUSEC"], record["CUDIS"], shape(geometry.__geo_interface__)))

    os.makedirs(OUT_DIR, exist_ok=True)
    written = 0
    total_sections = 0
    total_bytes = 0

    for town in sorted(by_town):
        entries = by_town[town]
        if not wanted and len(entries) < args.min_secciones:
            continue
        simplified = []
        minx = miny = float("inf")
        maxx = maxy = float("-inf")
        for cusec, cudis, geom in sorted(entries, key=lambda item: item[0]):
            clean = geom.buffer(0).simplify(args.tolerance, preserve_topology=True)
            if clean.is_empty:
                continue
            bx0, by0, bx1, by1 = clean.bounds
            minx, miny = min(minx, bx0), min(miny, by0)
            maxx, maxy = max(maxx, bx1), max(maxy, by1)
            simplified.append((cusec, cudis, clean))
        if not simplified or maxx <= minx or maxy <= miny:
            continue
        scale = min(WIDTH / (maxx - minx), MAX_HEIGHT / (maxy - miny))
        items = []
        for cusec, cudis, geom in simplified:
            d = geometry_path(geom, minx, maxy, scale)
            if d:
                items.append({"codigo": cusec, "distrito": cudis, "d": d})
        if not items:
            continue
        width = round((maxx - minx) * scale, 1)
        height = round((maxy - miny) * scale, 1)
        text = json.dumps({"ancho": width, "alto": height, "secciones": items}, separators=(",", ":"))
        with open(os.path.join(OUT_DIR, f"{town}.json"), "w", encoding="utf-8") as target:
            target.write(text)
        written += 1
        total_sections += len(items)
        total_bytes += len(text.encode("utf-8"))

    print(f"{written} municipios, {total_sections} secciones censales, {total_bytes / 1e6:.2f} MB en {OUT_DIR}")


if __name__ == "__main__":
    sys.exit(main())
