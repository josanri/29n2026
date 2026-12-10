"""
Draws the map of the districts of the cities that have districts in the data of the Ministerio del Interior (Madrid,
Barcelona, València, Sevilla, Zaragoza, Málaga and Bilbao): one JSON file for each city,
`public/<election>/mapas/distritos/<municipio>.json`, with the SVG path and the code of each district (seven digits:
the INE code of the municipality and the two digits of the district, the same code as `distritos-<municipio>.json`).

Source: «Cartografía digitalizada de secciones censales» of the INE, 2025 (ETRS89, UTM zone 30, metres). The script
downloads the ZIP file to .cache/ine/ the first time, joins the census sections of each district and simplifies the
outline (Douglas-Peucker, 6 m).

    python -m pip install pyshp shapely
    python scripts/district_maps.py
"""
import io
import json
import os
import sys
import urllib.request
import zipfile

import shapefile
from shapely.geometry import shape
from shapely.ops import unary_union

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ELECTION = os.environ.get("ELECTION", "2026/generales")
CACHE = os.path.join(ROOT, ".cache", "ine")
ZIP = os.path.join(CACHE, "seccionado_2025.zip")
URL = "https://www.ine.es/prodyser/cartografia/seccionado_2025.zip"
OUT_DIR = os.path.join(ROOT, "public", *ELECTION.split("/"), "mapas", "distritos")
# The cities of `districtTowns` in src/data/<election>/resultados.ts.
CITIES = ["08019", "28079", "29067", "41091", "46250", "48020", "50297"]
WIDTH = 600
MAX_HEIGHT = 600
TOLERANCE_M = 6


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


def main():
    reader = load_sections()
    by_district = {}
    for record, geometry in zip(reader.iterRecords(fields=["CUMUN", "CUDIS"]), reader.iterShapes()):
        if record["CUMUN"] in CITIES:
            by_district.setdefault(record["CUMUN"], {}).setdefault(record["CUDIS"], []).append(shape(geometry.__geo_interface__))
    os.makedirs(OUT_DIR, exist_ok=True)
    for city in CITIES:
        districts = {code: unary_union(parts).buffer(0).simplify(TOLERANCE_M) for code, parts in by_district.get(city, {}).items()}
        if not districts:
            print(f"{city}: sin secciones")
            continue
        minx, miny, maxx, maxy = unary_union(list(districts.values())).bounds
        scale = min(WIDTH / (maxx - minx), MAX_HEIGHT / (maxy - miny))
        items = []
        for code in sorted(districts):
            geometry = districts[code]
            polygons = list(geometry.geoms) if geometry.geom_type == "MultiPolygon" else [geometry]
            parts = []
            for polygon in polygons:
                parts.append(ring_path(polygon.exterior.coords, minx, maxy, scale))
                parts.extend(ring_path(ring.coords, minx, maxy, scale) for ring in polygon.interiors)
            items.append({"codigo": code, "d": "".join(part for part in parts if part)})
        width, height = round((maxx - minx) * scale), round((maxy - miny) * scale)
        text = json.dumps({"ancho": width, "alto": height, "distritos": items}, separators=(",", ":"))
        with open(os.path.join(OUT_DIR, f"{city}.json"), "w", encoding="utf-8") as target:
            target.write(text)
        print(f"{city}: {len(items)} distritos, {len(text) / 1000:.0f} kB")


if __name__ == "__main__":
    sys.exit(main())
