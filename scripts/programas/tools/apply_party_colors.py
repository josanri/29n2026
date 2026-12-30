"""Puts the colours of `party_colors.py` in the data that is still grey: programs, results and archive.

It changes only the grey colour of a party with a known id; the rest of each file stays as it is.

    python scripts/programas/apply_party_colors.py [--dry-run]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import collections
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sys as _sys; from pathlib import Path as _Path; _sys.path.insert(0, str(_Path(__file__).resolve().parents[2]))
from party_colors import COLORS, OTHER_COLOR  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
GREY = re.compile(re.escape(OTHER_COLOR), re.IGNORECASE)
# A party in JSON or in TypeScript: an object with no object inside.
OBJECT = re.compile(r'\{[^{}]*#8c8c8c[^{}]*\}', re.IGNORECASE)
ID = re.compile(r"""["']?\b(?:programId|id)\b["']?\s*:\s*["']([^"']+)["']""")


def light(color):
    """The color mixed with 75 % of white (as `light_color` of the import)."""
    values = (int(color[i:i + 2], 16) for i in (1, 3, 5))
    return '#' + ''.join(f'{round(v + (255 - v) * 0.75):02x}' for v in values)


def color_for(party_id):
    return COLORS.get(party_id.removeprefix('x-'))


def program(text):
    """A program file: its own colour and light colour."""
    color = color_for(json.loads(text)['id'])
    if not color or not re.search(r'"color": "#8c8c8c"', text, re.I):
        return text, None
    key = json.loads(text)['id']
    text = re.sub(r'("color": ")#8c8c8c(")', rf'\g<1>{color}\2', text, count=1, flags=re.I)
    text = re.sub(r'("colorClaro": ")#e2e2e2(")', rf'\g<1>{light(color)}\2', text, count=1, flags=re.I)
    return text, [key]


def objects(text):
    """Any other file: each object of a party that is grey."""
    changed = []

    def replace(match):
        block = match.group()
        for party_id in ID.findall(block):
            color = color_for(party_id)
            if color:
                changed.append(party_id.removeprefix('x-'))
                return GREY.sub(color, block).replace('#e2e2e2', light(color))
        return block

    return OBJECT.sub(replace, text), changed


def files():
    for path in ROOT.glob('src/data/**/*.json'):
        yield path, program if path.parent.name == 'programas' else objects
    for path in ROOT.glob('src/data/**/*.ts'):
        yield path, objects
    for pattern in ('public/**/resultados/datos/*.json', 'public/archivo/**/*.json'):
        for path in ROOT.glob(pattern):
            yield path, objects


def main():
    dry = '--dry-run' in sys.argv
    count = collections.Counter()
    written = collections.Counter()
    for path, change in files():
        raw = path.read_bytes()
        if b'#8c8c8c' not in raw.lower():
            continue
        text, changed = change(raw.decode('utf-8'))
        if not changed:
            continue
        count.update(changed)
        written[path.relative_to(ROOT).parts[0]] += 1
        if not dry:
            path.write_bytes(text.encode('utf-8'))
    print('ficheros', dict(written))
    print(len(count), 'partidos:', ', '.join(f'{k} {v}' for k, v in count.most_common()))


if __name__ == '__main__':
    main()
