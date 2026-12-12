"""Own base map of the mesa map: OpenStreetMap vector tiles of Spain (Protomaps build), as static files.

The tiles go into packs (`paquetes.py`): Cloudflare static assets ignore `Range`, and their requests are free and
unlimited, unlike the requests to a Worker. About 1,500 packs of at most 1 MiB for zoom 0-13.

Steps:
  1. `go-pmtiles extract` of the Protomaps daily build with `fondo-region.geojson` (Spain, Baleares, Canarias,
     Ceuta and Melilla) up to zoom 14: about 1.2 GB in `.cache/mapa-mesas/basemap/` (only if it is missing). Also
     the whole world up to zoom 6 (45 MB): land and sea outside Spain.
  2. Packs up to `--zoom` (default 13; MapLibre shows a larger zoom from the zoom-13 tiles) in `<site>/fondo/`.
  3. Style (`@protomaps/basemaps`, flavor «light», names in Spanish), glyphs (Noto Sans, the ranges of the
     characters in the tiles) and sprites.

Usage: python scripts/mapas/mesas/fondo.py [--zoom 13] [--fecha YYYYMMDD] [--pack 1048576]
Requirements: go-pmtiles (`go install github.com/protomaps/go-pmtiles@latest`), node and npm.
Data: © OpenStreetMap contributors (ODbL); tiles and style: Protomaps (BSD-3-Clause, data ODbL).
"""
import argparse
import gzip
import json
import os
import shutil
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paquetes import read_varint, write as write_packs  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
WORK = os.path.join(ROOT, ".cache", "mapa-mesas", "basemap")
OUT = os.path.join(ROOT, ".cache", "mapa-mesas", "site", "fondo")
REGION = os.path.join(HERE, "fondo-region.geojson")
BUILDS = "https://build-metadata.protomaps.dev/builds.json"
BUILD_URL = "https://build.protomaps.com/{}.pmtiles"
STYLE_PACKAGE = "@protomaps/basemaps@5.7.2"
ASSETS = "https://protomaps.github.io/basemaps-assets"
FONTS = ["Noto Sans Regular", "Noto Sans Medium", "Noto Sans Italic"]
# The glyph ranges come from the characters in the tiles (`glyph_ranges`): a label with a range that MapLibre cannot
# load stops its whole tile (the Arabic and Tifinagh names of Morocco hid the south of Spain at zoom 5).
SPRITES = ["light.json", "light.png", "light@2x.json", "light@2x.png"]
EXTRACT_ZOOM = 14
WORLD_ZOOM = 6  # the world extract: about 45 MB
WORLD_LAYERS = {"earth", "landcover", "water"}


def download(url, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    request = urllib.request.Request(url, headers={"User-Agent": "mapa-mesas-build"})
    with urllib.request.urlopen(request, timeout=60) as answer, open(path + ".part", "wb") as target:
        shutil.copyfileobj(answer, target)
    os.replace(path + ".part", path)


def go_pmtiles():
    for path in [os.environ.get("GO_PMTILES"), shutil.which("pmtiles"), shutil.which("go-pmtiles"),
                 os.path.join(os.path.expanduser("~"), "go", "bin", "go-pmtiles.exe"),
                 os.path.join(os.path.expanduser("~"), "go", "bin", "go-pmtiles")]:
        if path and os.path.exists(path):
            return path
    sys.exit("No encuentro go-pmtiles: go install github.com/protomaps/go-pmtiles@latest (o GO_PMTILES=<ruta>)")


# --- Style, glyphs, sprites -------------------------------------------------------------------------------------

def style(max_zoom, world_zoom, attribution):
    package = os.path.join(WORK, "pkg", "package", "dist", "cjs", "index.cjs")
    if not os.path.exists(package):
        tarball = subprocess.run(["npm", "pack", STYLE_PACKAGE, "--silent"], cwd=WORK, check=True, shell=os.name == "nt",
                                 capture_output=True, text=True).stdout.strip().splitlines()[-1]
        os.makedirs(os.path.join(WORK, "pkg"), exist_ok=True)
        shutil.unpack_archive(os.path.join(WORK, tarball), os.path.join(WORK, "pkg"))
    script = (
        "const b = require(process.argv[1]);"
        "process.stdout.write(JSON.stringify(b.layers('protomaps', b.namedFlavor('light'), { lang: 'es' })));"
    )
    layers = json.loads(subprocess.run(["node", "-e", script, package], check=True, capture_output=True, text=True,
                                       encoding="utf-8").stdout)
    # Outside the extract of Spain, the land, land cover and sea come from the world tiles (zoom 0-`world_zoom`,
    # enlarged by MapLibre past that zoom), under the layers of Spain: southern France at zoom 8 is land, not sea
    # or the grey background. Only these fills: no roads or labels outside Spain.
    world = [{**l, "id": f"mundo-{l['id']}", "source": "mundo"} for l in layers
             if l.get("source-layer") in WORLD_LAYERS and l["type"] == "fill"]
    first = next(i for i, l in enumerate(layers) if l["type"] != "background")
    layers = layers[:first] + world + layers[first:]
    # The page sets the absolute URLs of `glyphs`, `sprite` and the tiles (they depend on where it is served).
    return {
        "version": 8,
        "glyphs": "fondo/fonts/{fontstack}/{range}.pbf",
        "sprite": "fondo/sprites/light",
        "sources": {
            "mundo": {"type": "vector", "tiles": ["epk://fondo/mundo/{z}/{x}/{y}"], "minzoom": 0, "maxzoom": world_zoom,
                      "attribution": attribution},
            "protomaps": {"type": "vector", "tiles": ["epk://fondo/{z}/{x}/{y}"], "minzoom": 0, "maxzoom": max_zoom,
                          "attribution": attribution},
        },
        "layers": layers,
    }


def strings_of_tile(data):
    """The string values of a vector tile (MVT protobuf: tile.layers[3] -> layer.values[4] -> value.string_value[1])."""

    def fields(buf):
        pos = 0
        while pos < len(buf):
            key, pos = read_varint(buf, pos)
            number, wire = key >> 3, key & 7
            if wire == 0:
                value, pos = read_varint(buf, pos)
            elif wire == 2:
                size, pos = read_varint(buf, pos)
                value, pos = buf[pos:pos + size], pos + size
            elif wire == 1:
                value, pos = buf[pos:pos + 8], pos + 8
            elif wire == 5:
                value, pos = buf[pos:pos + 4], pos + 4
            else:
                return
            yield number, wire, value

    for number, wire, layer in fields(data):
        if number == 3 and wire == 2:
            for n, w, value in fields(layer):
                if n == 4 and w == 2:
                    for vn, vw, text in fields(value):
                        if vn == 1 and vw == 2:
                            yield text.decode("utf-8", "replace")


def glyph_ranges(archive, tiles):
    """The 256-character glyph ranges of every string in the tiles (names and other properties)."""
    starts = set()
    with open(archive, "rb") as source:
        for z in tiles:
            for offset, length in set(tiles[z].values()):
                source.seek(offset)
                for text in strings_of_tile(gzip.decompress(source.read(length))):
                    starts.update(ord(ch) // 256 * 256 for ch in text if ord(ch) < 65536)
    return [f"{a}-{a + 255}" for a in sorted(starts)]


def assets(ranges):
    shutil.rmtree(os.path.join(OUT, "fonts"), ignore_errors=True)
    missing = 0
    for font in FONTS:
        for r in ranges:
            path = os.path.join(OUT, "fonts", font, f"{r}.pbf")
            cached = os.path.join(WORK, "fonts", font, f"{r}.pbf")
            if not os.path.exists(cached):
                try:
                    download(f"{ASSETS}/fonts/{urllib.parse.quote(font)}/{r}.pbf", cached)
                except urllib.error.HTTPError as error:
                    if error.code != 404:
                        raise
                    # No glyphs for this range: an empty glyph set (a valid, empty protobuf), not a 404 that stops the tile.
                    open(cached, "wb").close()
                    missing += 1
            os.makedirs(os.path.dirname(path), exist_ok=True)
            shutil.copy(cached, path)
    if missing:
        print(f"{missing} rangos de glifos sin fuente en Protomaps: van vacíos")
    for name in SPRITES:
        path = os.path.join(OUT, "sprites", name)
        if not os.path.exists(path):
            download(f"{ASSETS}/sprites/v4/{name}", path)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--zoom", type=int, default=13, help="zoom máximo de las teselas propias (hasta 14)")
    parser.add_argument("--fecha", help="build de Protomaps (YYYYMMDD); por defecto, el último extracto descargado o el último build")
    parser.add_argument("--pack", type=int, default=1 << 20, help="tamaño máximo de un paquete en bytes")
    args = parser.parse_args()
    if not 0 < args.zoom <= EXTRACT_ZOOM:
        sys.exit(f"--zoom tiene que estar entre 1 y {EXTRACT_ZOOM}")
    sys.stdout.reconfigure(encoding="utf-8")
    os.makedirs(WORK, exist_ok=True)

    # 1. Extract.
    have = sorted(f for f in os.listdir(WORK) if f.startswith("espana-") and f.endswith(f"-z{EXTRACT_ZOOM}.pmtiles"))
    date = args.fecha or (have[-1].split("-")[1] if have else None)
    if not date:
        with urllib.request.urlopen(urllib.request.Request(BUILDS, headers={"User-Agent": "mapa-mesas-build"}), timeout=60) as answer:
            date = json.load(answer)[-1]["key"].split(".")[0]
    archive = os.path.join(WORK, f"espana-{date}-z{EXTRACT_ZOOM}.pmtiles")
    if not os.path.exists(archive):
        print(f"extracto de Protomaps {date} (unos 1,2 GB)...")
        subprocess.run([go_pmtiles(), "extract", BUILD_URL.format(date), archive, f"--region={REGION}",
                        f"--maxzoom={EXTRACT_ZOOM}"], check=True)
    world = os.path.join(WORK, f"mundo-{date}-z{WORLD_ZOOM}.pmtiles")
    if not os.path.exists(world):
        print(f"extracto del mundo hasta el zoom {WORLD_ZOOM} (unos 45 MB)...")
        subprocess.run([go_pmtiles(), "extract", BUILD_URL.format(date), world, f"--maxzoom={WORLD_ZOOM}"], check=True)

    # 2. Packs.
    tiles, sizes = write_packs(archive, OUT, args.pack, args.zoom, {"build": date})
    _, world_sizes = write_packs(world, os.path.join(OUT, "mundo"), args.pack, WORLD_ZOOM, {"build": date})
    sizes += world_sizes
    attribution = ('<a href="https://protomaps.com">Protomaps</a> © '
                   '<a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>')

    # 3. Style and assets.
    with open(os.path.join(OUT, "style.json"), "w", encoding="utf-8") as target:
        json.dump(style(args.zoom, WORLD_ZOOM, attribution), target, ensure_ascii=False, separators=(",", ":"))
    assets(glyph_ranges(archive, tiles))  # the world layers have no labels

    files = [os.path.join(d, f) for d, _, fs in os.walk(OUT) for f in fs]
    total = sum(os.path.getsize(f) for f in files)
    print(f"build {date}, zoom 0-{args.zoom}: {sum(len(t) for t in tiles.values())} teselas en {len(sizes)} paquetes "
          f"(mayor {max(sizes) / 2**20:.2f} MiB, media {sum(sizes) / len(sizes) / 2**10:.0f} KiB); "
          f"{len(files)} ficheros, {total / 2**20:.0f} MiB en {os.path.relpath(OUT, ROOT)}")
    if max(sizes) >= 25 * 2**20:
        sys.exit("un paquete pasa de 25 MiB (límite de Cloudflare)")


if __name__ == "__main__":
    main()
