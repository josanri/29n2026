"""
Builds the geometry of the mesa map for one INE census-section year («seccionado»): PMTiles with shapes
and codes only, shared by every election that uses that year (the results come in a separate file).

  <out>/geometria/geo-<year>.pmtiles   both layers in one file:
      «secciones»   census sections, zoom 10-11 (MapLibre overzooms past 11: about 5 m of precision), feature id = CUSEC
      «municipios»  municipalities (sections dissolved), zoom 3-9, feature id = INE code
  `build.py` cuts it into packs of at most 1 MiB for the site (`paquetes.py`).

Source: «Cartografía digitalizada de secciones censales» of the INE (`.cache/ine/seccionado_<year>.zip`, downloaded
the first time). From 2011 one shapefile in ETRS89 UTM 30 with `CUSEC`; 2001-2008 two shapefiles (peninsula in ED50
UTM 30, Canary Islands in WGS84 UTM 28) with `PROVMUN`, `DISTRITO`, `SECCION`. Each `.prj` gives its projection.

Tiles: tippecanoe 2.x in WSL (see `build.py`).

    python scripts/mapas/mesas/geometria.py <year> <out dir>
"""
import io
import json
import os
import subprocess
import sys
import urllib.request
import zipfile

import shapefile
from pyproj import CRS, Transformer
from shapely.geometry import mapping, shape
from shapely.ops import transform, unary_union

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
CACHE = os.path.join(ROOT, ".cache", "ine")
URL = "https://www.ine.es/prodyser/cartografia/seccionado_{year}.zip"


def zip_path(year):
    path = os.path.join(CACHE, f"seccionado_{year}.zip")
    if not os.path.exists(path):
        os.makedirs(CACHE, exist_ok=True)
        print(f"Descargando {URL.format(year=year)}")
        request = urllib.request.Request(URL.format(year=year), headers={"User-Agent": "Mozilla/5.0"})
        with open(path, "wb") as target:
            target.write(urllib.request.urlopen(request, timeout=900).read())
    return path


def repair_utf8(text):
    """Fixes text that is UTF-8 but was read as Latin-1 («MÃ¡laga» becomes «Málaga»).

    The `.cpg` of the INE seccionado of 2016 and later does not say UTF-8, but the `.dbf` text is UTF-8. Text that is
    really Latin-1 does not decode as UTF-8 after the round trip, so it stays as it is.
    """
    try:
        return text.encode("latin-1").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        return text


def layers(year):
    """Yields (reader, transformer to WGS84) for each shapefile of the year."""
    archive = zipfile.ZipFile(zip_path(year))
    names = archive.namelist()
    for shp in [n for n in names if n.lower().endswith(".shp")]:
        base = shp[:-4]
        part = {ext: io.BytesIO(archive.read(base + ext)) for ext in (".shp", ".shx", ".dbf") if base + ext in names}
        prj = archive.read(base + ".prj").decode("latin-1")
        cpg = archive.read(base + ".cpg").decode("latin-1").strip() if base + ".cpg" in names else "latin-1"
        encoding = "utf-8" if "utf" in cpg.lower() else "latin-1"
        reader = shapefile.Reader(shp=part[".shp"], shx=part[".shx"], dbf=part[".dbf"], encoding=encoding, encodingErrors="replace")
        yield reader, Transformer.from_crs(CRS.from_wkt(prj), 4326, always_xy=True).transform


def section_code(record):
    if "CUSEC" in record:
        return record["CUSEC"], record.get("NMUN")
    code = f"{str(record['PROVMUN']).zfill(5)}{str(record['DISTRITO']).zfill(2)}{str(record['SECCION']).zfill(3)}"
    return code, None


def wsl_path(path):
    path = os.path.abspath(path).replace("\\", "/")
    return f"/mnt/{path[0].lower()}{path[2:]}" if path[1] == ":" else path


def tippecanoe(args):
    tools = os.environ.get("TIPPECANOE_DIR", "$HOME/tools/tippe/root/usr/bin")
    command = f"set -e; {tools}/{args}"
    env = dict(os.environ, MSYS_NO_PATHCONV="1")
    subprocess.run(["wsl", "-d", os.environ.get("WSL_DISTRO", "Ubuntu"), "--", "bash", "-c", command], check=True, env=env)


def main():
    year, out = int(sys.argv[1]), sys.argv[2]
    work = os.path.join(out, "trabajo")
    geo = os.path.join(out, "geometria")
    os.makedirs(work, exist_ok=True)
    os.makedirs(geo, exist_ok=True)

    towns, names, count = {}, {}, 0
    sec_path = os.path.join(work, f"sec-{year}.geojsonl")
    with open(sec_path, "w", encoding="utf-8") as target:
        for reader, to_wgs in layers(year):
            fields = [f[0] for f in reader.fields[1:]]
            for record, geom in zip(reader.iterRecords(), reader.iterShapes()):
                code, town_name = section_code(dict(zip(fields, record)))
                g = shape(geom.__geo_interface__).buffer(0).simplify(1.0, preserve_topology=True)
                if g.is_empty:
                    continue
                g = transform(to_wgs, g)
                towns.setdefault(code[:5], []).append(g)
                if town_name:
                    names[code[:5]] = repair_utf8(town_name)
                target.write(json.dumps({"type": "Feature", "properties": {"id": code}, "geometry": mapping(g)}, separators=(",", ":")) + "\n")
                count += 1

    mun_path = os.path.join(work, f"mun-{year}.geojsonl")
    with open(mun_path, "w", encoding="utf-8") as target:
        for code, geoms in towns.items():
            # Simplify after the union, in degrees: about 5 m.
            g = unary_union(geoms).simplify(0.00005, preserve_topology=True)
            target.write(json.dumps({"type": "Feature", "properties": {"id": code}, "geometry": mapping(g)}, separators=(",", ":")) + "\n")

    if names:
        with open(os.path.join(work, f"nombres-{year}.json"), "w", encoding="utf-8") as target:
            json.dump(names, target, ensure_ascii=False, separators=(",", ":"))

    common = "--detect-shared-borders --no-feature-limit --no-tile-size-limit -S 4 -P -t /tmp --force"
    sec_out, mun_out = os.path.join(geo, f"sec-{year}.pmtiles"), os.path.join(geo, f"mun-{year}.pmtiles")
    tippecanoe(f"tippecanoe -q -o '{wsl_path(sec_out)}' -l secciones -Z10 -z11 --no-tiny-polygon-reduction {common} '{wsl_path(sec_path)}'")
    tippecanoe(f"tippecanoe -q -o '{wsl_path(mun_out)}' -l municipios -Z3 -z9 {common} '{wsl_path(mun_path)}'")
    joined = os.path.join(geo, f"geo-{year}.pmtiles")
    tippecanoe(f"tile-join -q -o '{wsl_path(joined)}' --no-tile-size-limit --force '{wsl_path(sec_out)}' '{wsl_path(mun_out)}'")
    os.remove(sec_out)
    os.remove(mun_out)
    print(f"{os.path.basename(joined)}: {os.path.getsize(joined) / 1048576:.1f} MiB")
    print(f"{year}: {count} secciones, {len(towns)} municipios")


if __name__ == "__main__":
    main()
