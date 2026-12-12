"""Tile packs: a PMTiles archive cut into small static files that need no HTTP `Range`.

Cloudflare static assets ignore the `Range` header (the answer is always the whole file, 200; checked on 2026-12-10
on electosfera.es, also from the cache), so a PMTiles archive does not work there: the PMTiles library needs `206`
answers. A Worker can read ranges, but its requests count against the free plan (100,000 a day, then 429).
Requests for static assets are free and unlimited, so the map uses packs:

  <dir>/paquetes.json          {"formato", "minzoom", "maxzoom", "bounds", "paquetes": {z: [[k, ax, ay], ...]}}
  <dir>/t/<z>-<k>-<ax>-<ay>.bin the tiles of zoom z inside the ancestor tile (ax, ay) of zoom z - k

A pack has at most `limit` bytes (a single tile can be larger) and covers at most 2^7 x 2^7 tiles. The page reads
the manifest, downloads a pack once, keeps it in memory and gives each tile from it (`epk://` in `index.html`).

Pack format (little endian): b"EPK1", u32 n, n x (u32 x, u32 y, u32 offset, u32 length), then the tile data as it
is in the archive (gzip-compressed MVT). Equal tiles (sea, land) are stored once in a pack.
"""
import gzip
import json
import os
import shutil
import struct
import sys

MAX_LEVELS = 7


def read_varint(data, pos):
    value = shift = 0
    while True:
        byte = data[pos]
        pos += 1
        value |= (byte & 0x7F) << shift
        if byte < 0x80:
            return value, pos
        shift += 7


def read_directory(data):
    pos = 0
    n, pos = read_varint(data, pos)
    ids, runs, lengths, offsets = [], [], [], []
    last = 0
    for _ in range(n):
        delta, pos = read_varint(data, pos)
        last += delta
        ids.append(last)
    for _ in range(n):
        value, pos = read_varint(data, pos)
        runs.append(value)
    for _ in range(n):
        value, pos = read_varint(data, pos)
        lengths.append(value)
    for i in range(n):
        value, pos = read_varint(data, pos)
        offsets.append(offsets[i - 1] + lengths[i - 1] if value == 0 and i > 0 else value - 1)
    return list(zip(ids, runs, lengths, offsets))


def zxy_of(tile_id):
    """Zoom, x and y of a PMTiles tile id (Hilbert order inside each zoom)."""
    acc, z = 0, 0
    while tile_id >= acc + (1 << (2 * z)):
        acc += 1 << (2 * z)
        z += 1
    t, n = tile_id - acc, 1 << z
    x = y = 0
    s = 1
    while s < n:
        rx = 1 & (t // 2)
        ry = 1 & (t ^ rx)
        if ry == 0:
            if rx == 1:
                x, y = s - 1 - x, s - 1 - y
            x, y = y, x
        x += s * rx
        y += s * ry
        t //= 4
        s *= 2
    return z, x, y


def read_archive(path, max_zoom=99):
    """{zoom: {(x, y): (offset, length)}} of the tiles up to `max_zoom`, and the header of a PMTiles v3 archive."""
    with open(path, "rb") as source:
        head = source.read(127)
        if head[:7] != b"PMTiles" or head[7] != 3:
            sys.exit(f"{path}: no es un PMTiles v3")
        root_off, root_len, _, _, leaf_off, _, data_off, _, _, _, _ = struct.unpack_from("<11Q", head, 8)
        internal, tile_compression, tile_type, min_zoom, archive_max = head[97], head[98], head[99], head[100], head[101]
        inflate = gzip.decompress if internal == 2 else (lambda b: b)
        tiles = {}

        def walk(offset, length):
            source.seek(offset)
            for tile_id, run, size, off in read_directory(inflate(source.read(length))):
                if run == 0:
                    walk(leaf_off + off, size)
                    continue
                for i in range(run):
                    z, x, y = zxy_of(tile_id + i)
                    if z <= max_zoom:
                        tiles.setdefault(z, {})[(x, y)] = (data_off + off, size)

        walk(root_off, root_len)
    if tile_compression != 2 or tile_type != 1:
        sys.exit(f"{path}: se esperaban teselas MVT comprimidas con gzip")
    header = {"minZoom": min_zoom, "maxZoom": min(archive_max, max_zoom),
              "bounds": [v / 1e7 for v in struct.unpack_from("<4i", head, 102)]}
    return tiles, header


def plan(tiles_of_zoom, z, limit):
    """Packs of one zoom: (levels, ax, ay, [(x, y)...]). A block of 2^k x 2^k tiles is split until it fits."""
    packs = []

    def split(k, ax, ay, members):
        # Equal tiles are stored once: count each (offset, length) once.
        size = sum(length for _, length in {tiles_of_zoom[t] for t in members})
        if size <= limit or k == 0:
            packs.append((k, ax, ay, members))
            return
        groups = {}
        for x, y in members:
            groups.setdefault(((x >> (k - 1)) & 1, (y >> (k - 1)) & 1), []).append((x, y))
        for (dx, dy), group in sorted(groups.items()):
            split(k - 1, ax * 2 + dx, ay * 2 + dy, group)

    k = min(z, MAX_LEVELS)
    roots = {}
    for x, y in tiles_of_zoom:
        roots.setdefault((x >> k, y >> k), []).append((x, y))
    for (ax, ay), members in sorted(roots.items()):
        split(k, ax, ay, members)
    return packs


def write(archive, out_dir, limit=1 << 20, max_zoom=99, extra=None):
    """Writes the packs and `paquetes.json` of an archive into `out_dir` (its old packs are removed).
    Returns (tiles, sizes of the packs)."""
    tiles, header = read_archive(archive, max_zoom)
    packs_dir = os.path.join(out_dir, "t")
    shutil.rmtree(packs_dir, ignore_errors=True)
    os.makedirs(packs_dir)
    index, sizes = {}, []
    with open(archive, "rb") as source:
        for z in sorted(tiles):
            index[z] = []
            for k, ax, ay, members in plan(tiles[z], z, limit):
                blobs, entries, seen = [], [], {}
                position = 0
                for x, y in sorted(members):
                    offset, length = tiles[z][(x, y)]
                    if (offset, length) not in seen:
                        source.seek(offset)
                        blobs.append(source.read(length))
                        seen[(offset, length)] = position
                        position += length
                    entries.append((x, y, seen[(offset, length)], length))
                head = b"EPK1" + struct.pack("<I", len(entries)) + b"".join(struct.pack("<4I", *e) for e in entries)
                name = os.path.join(packs_dir, f"{z}-{k}-{ax}-{ay}.bin")
                with open(name, "wb") as target:
                    target.write(head + b"".join(blobs))
                sizes.append(os.path.getsize(name))
                index[z].append([k, ax, ay])
    manifest = {"formato": "electosfera-paquetes/1", "minzoom": min(tiles), "maxzoom": max(tiles),
                "bounds": header["bounds"], "paquetes": index, **(extra or {})}
    with open(os.path.join(out_dir, "paquetes.json"), "w", encoding="utf-8") as target:
        json.dump(manifest, target, separators=(",", ":"))
    return tiles, sizes
