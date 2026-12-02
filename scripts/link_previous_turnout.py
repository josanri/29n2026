"""Add the turnout of the previous general election to the turnout feeds of the past elections.

Each update of a feed (`participacion.json` and `participacion-NN.json`) gets `previous`: the turnout at the same
hour (14:00, 18:00 or the count) of the election before it, in the same area. The previous turnout comes from the
polling stations of the Ministry of the Interior (`02YYYYMM_MESA.zip` in `.cache/interior/<YYYYMM>/`), with the
same method as `import_historical_full.py`: residents in Spain only, without CERA.

    python scripts/link_previous_turnout.py

Download a missing file with a browser User-Agent:
https://infoelectoral.interior.gob.es/estaticos/docxl/apliextr/02YYYYMM_MESA.zip
"""
from __future__ import annotations

import json
import zipfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / '.cache' / 'interior'

# Each election, the polling stations of the election before it, and the short name of that election.
PAIRS = [
    ('repeticiones/2016', '201512', '20D'),
    ('2019', '201606', '26J'),
    ('repeticiones/2019', '201904', '28A'),
    ('2023', '201911', '10N'),
]


def mesa_totals(ym: str) -> dict[str, dict[str, int]]:
    """Census and voters at 14:00, at 18:00 and at the count, by area: `ES`, community (`c01`), province and town."""
    tag = f'02{ym[2:]}'
    totals: dict[str, dict[str, int]] = defaultdict(lambda: {'census': 0, 'v14': 0, 'v18': 0, 'vf': 0})
    with zipfile.ZipFile(CACHE / ym / f'02{ym}_MESA.zip') as zf:
        for line in zf.read(f'09{tag}.DAT').decode('latin-1').splitlines():
            if len(line) < 86:
                continue
            ccaa, prov, town = line[9:11], line[11:13], line[13:16]
            if prov == '99' or town == '999':
                continue
            census = int(line[30:37]) or int(line[23:30])
            v14, v18 = int(line[51:58]), int(line[58:65])
            voters = int(line[65:72]) + int(line[72:79]) + int(line[79:86])
            for key in ('ES', f'c{ccaa}', prov, f'{prov}{town}'):
                bucket = totals[key]
                bucket['census'] += census
                bucket['v14'] += v14
                bucket['v18'] += v18
                bucket['vf'] += voters
    return totals


def link(area: dict, totals: dict | None) -> int:
    """Set `previous` in each update of an area. Returns 1 if the area has a previous election, else 0."""
    if not totals or not totals['census']:
        for update in area['updates']:
            update['previous'] = None
        return 0
    for update, key in zip(area['updates'], ('v14', 'v18', 'vf')):
        voters = totals[key]
        update['previous'] = {'turnout': round(voters / totals['census'] * 100, 2), 'voters': voters}
    return 1


def main() -> None:
    for election, ym, label in PAIRS:
        totals = mesa_totals(ym)
        folder = ROOT / 'public' / election / 'generales' / 'resultados' / 'datos'
        feed_path = folder / 'participacion.json'
        feed = json.loads(feed_path.read_text(encoding='utf-8'))
        feed['previousLabel'] = label
        link(feed['national'], totals['ES'])
        found = sum(link(area, totals.get(f'c{area["code"]}')) for area in feed['communities'])
        found += sum(link(area, totals.get(area['code'])) for area in feed['provinces'])
        feed_path.write_text(json.dumps(feed, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
        towns = with_previous = 0
        for path in sorted(folder.glob('participacion-*.json')):
            doc = json.loads(path.read_text(encoding='utf-8'))
            doc['previousLabel'] = label
            for area in doc['towns']:
                towns += 1
                with_previous += link(area, totals.get(area['code']))
            path.write_text(json.dumps(doc, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
        nat = feed['national']['updates']
        print(f'{election}: {label} {[u["previous"]["turnout"] for u in nat]}, {found} communities and provinces, '
              f'{with_previous} of {towns} towns')


if __name__ == '__main__':
    main()
