#!/usr/bin/env python3
"""Import the full official archives of the historical general elections (stdlib only).

The same feeds as the 23J (`scripts/import_2023_full.py`), for 26J 2016, 28A 2019 and 10N 2019. It reads, from
`.cache/interior/<yyyymm>/` (Ministerio del Interior, infoelectoral.interior.gob.es):
  1. `02_<yyyymm>_1.zip`  -> `municipios-01.json`..`municipios-52.json` (Congress, by municipality)
  2. `../prov_<yyyy>/PROV_03_<yyyymm>_1.zip` -> `senado.json` (the candidates of the 59 Senate constituencies)
  3. `02<yyyymm>_MESA.zip` -> `distritos-<municipio>.json`, `participacion.json` and `participacion-<provincia>.json`
all in `public/<election>/resultados/datos/`.

`scripts/import_historical_generales.py` calls `import_full` for each election: party ids are its families, so a joint
list (Unidos Podemos and its confluences, PSOE and PSC) is one party, the same as in `espana.json`.
"""

from __future__ import annotations

import json
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))

from import_2023_results import read_xlsx_rows  # noqa: E402
from import_2023_full import (  # noqa: E402
    COMMUNITY_NAMES,
    DISTRICT_TOWNS,
    ISLAND_ANCHORS,
    iter_xlsx_rows,
    write_json,
)

CACHE = ROOT / '.cache' / 'interior'

# (id, acronym, name, color) of a candidacy label of the Ministry.
Resolver = Callable[[str], tuple[str, str, str, str]]


def _int(value: object) -> int:
    return int(float(value or 0))


def import_municipalities(ym: str, out_dir: Path, updated_at: str, resolve: Resolver) -> tuple[dict[str, int], dict[str, str]]:
    """The Congress by municipality. Returns the towns per province and the name of each town."""
    party_meta: dict[int, tuple[str, str, str, str]] = {}
    by_province: dict[str, list[dict]] = defaultdict(list)
    names: dict[str, str] = {}

    for r_idx, cells in iter_xlsx_rows(CACHE / ym / f'02_{ym}_1.zip', f'02_{ym}_1.xlsx'):
        if r_idx == 6:
            party_meta = {col: resolve(val) for col, val in cells.items() if col >= 14}
            continue
        if r_idx < 7:
            continue
        prov_raw, mun_raw = cells.get(2, '').strip(), cells.get(4, '').strip()
        if not prov_raw.isdigit() or not mun_raw.isdigit():
            continue
        prov = prov_raw.zfill(2)
        code = f'{prov}{mun_raw.zfill(3)}'
        name = cells[5].strip()
        names[code] = name
        voters, valid, cand_votes = _int(cells.get(9)), _int(cells.get(10)), _int(cells.get(11))
        blank, null_votes = _int(cells.get(12)), _int(cells.get(13))

        votes_by_id: Counter[str] = Counter()
        meta_by_id: dict[str, tuple[str, str, str]] = {}
        for col, (pid, acronym, full, color) in party_meta.items():
            votes = _int(cells.get(col))
            if votes > 0:
                votes_by_id[pid] += votes
                meta_by_id.setdefault(pid, (acronym, full, color))
        assert valid == cand_votes + blank, f'{code}: valid != candidacies + blank'
        assert voters == valid + null_votes, f'{code}: voters != valid + null'
        assert sum(votes_by_id.values()) == cand_votes, f'{code}: party votes != {cand_votes}'

        parties = [
            {'id': pid, 'acronym': meta_by_id[pid][0], 'name': meta_by_id[pid][1], 'votes': votes, 'color': meta_by_id[pid][2]}
            for pid, votes in votes_by_id.items()
        ]
        parties.sort(key=lambda p: (-p['votes'], p['id']))
        by_province[prov].append({
            'code': code, 'name': name, 'seats': 0, 'counted': 100, 'census': _int(cells.get(8)),
            'voters': voters, 'null': null_votes, 'blank': blank, 'parties': parties,
        })

    assert len(by_province) == 52, f'{ym}: expected 52 provinces, got {len(by_province)}'
    counts: dict[str, int] = {}
    for prov, areas in sorted(by_province.items()):
        areas.sort(key=lambda a: a['code'])
        counts[prov] = len(areas)
        write_json(out_dir / f'municipios-{prov}.json', {
            'format': 'electosfera-resultados/1', 'kind': 'definitivo', 'updatedAt': updated_at,
            'province': prov, 'areas': areas,
        })
    return counts, names


def import_senate(ym: str, out_dir: Path, updated_at: str, resolve: Resolver, province_names: dict[str, str]) -> Counter[str]:
    """The Senate: 47 provinces with 4 senators, Ceuta and Melilla with 2 and 10 islands. Returns the elected per party.

    It reads `PROV_03_<yyyymm>_1` (one row per constituency), not the sum of the municipalities: only the provincial
    file has the votes from abroad (CERA), and they decide close seats (in 28A, Segovia and Zamora by a few votes).
    """
    zip_path = CACHE / f'prov_{ym[:4]}' / f'PROV_03_{ym}_1.zip'
    xlsx_path = zip_path.with_suffix('.xlsx')
    if not xlsx_path.exists():
        with zipfile.ZipFile(zip_path) as zf:
            xlsx_path.write_bytes(zf.read(zf.namelist()[0]))
    rows = read_xlsx_rows(xlsx_path)
    cand_names = {col: val.strip() for col, val in rows[5].items() if col >= 19}
    cand_party = {col: resolve(val) for col, val in rows[7].items() if col >= 19}
    islands = {name.upper(): (code, name, prov, seats) for code, name, prov, seats in ISLAND_ANCHORS.values()}

    areas = []
    for r in sorted(rows):
        cells = rows[r]
        if r < 8 or not cells.get(2, '').strip().isdigit():
            continue
        prov = cells[2].strip().zfill(2)
        if prov in ('07', '35', '38'):
            code, name, _prov, seats = islands[cells[5].strip().upper()]
        else:
            code, name, seats = prov, province_names[prov], 2 if prov in ('51', '52') else 4
        cands = []
        for col, (pid, acronym, _full, color) in cand_party.items():
            n = _int(cells.get(col))
            if n > 0:
                cands.append({'name': cand_names[col], 'partyId': pid, 'acronym': acronym, 'votes': n, 'elected': False, 'color': color})
        cands.sort(key=lambda c: (-c['votes'], c['name']))
        for i in range(min(seats, len(cands))):
            cands[i]['elected'] = True
        areas.append({
            'code': code, 'name': name, 'province': prov, 'seats': seats, 'counted': 100,
            'census': _int(cells.get(10)), 'voters': _int(cells.get(14)), 'null': _int(cells.get(18)), 'blank': _int(cells.get(17)),
            'candidates': cands,
        })

    areas.sort(key=lambda a: a['code'])
    assert len(areas) == 59, f'{ym}: expected 59 Senate constituencies, got {len(areas)}'
    elected: Counter[str] = Counter(c['partyId'] for a in areas for c in a['candidates'] if c['elected'])
    assert sum(elected.values()) == 208, f'{ym}: {sum(elected.values())} elected senators'
    write_json(out_dir / 'senado.json', {'format': 'electosfera-senado/1', 'kind': 'definitivo', 'updatedAt': updated_at, 'areas': areas})
    return elected


def import_mesas(ym: str, out_dir: Path, updated_at: str, resolve: Resolver, province_names: dict[str, str], town_names: dict[str, str]) -> dict:
    """Districts of the big cities and the turnout of the day (14:00, 18:00 and the count), from the polling stations."""
    tag = f'02{ym[2:]}'
    town_set = set(DISTRICT_TOWNS)
    empty = lambda: {'census': 0, 'v14': 0, 'v18': 0, 'vf': 0}  # noqa: E731
    nat, ccaa_t, prov_t, town_t = empty(), defaultdict(empty), defaultdict(empty), defaultdict(empty)
    dist_stats: dict[str, dict[str, dict[str, int]]] = defaultdict(lambda: defaultdict(lambda: {'census': 0, 'voters': 0, 'null': 0, 'blank': 0}))
    dist_votes: dict[str, dict[str, Counter[str]]] = defaultdict(lambda: defaultdict(Counter))

    with zipfile.ZipFile(CACHE / ym / f'02{ym}_MESA.zip') as zf:
        cand_map = {}
        for line in zf.read(f'03{tag}.DAT').decode('latin-1').splitlines():
            if len(line) >= 64 and line[8:14].strip():
                cand_map[line[8:14].strip()] = resolve(line[14:64].strip())
        district_names = {}
        for line in zf.read(f'05{tag}.DAT').decode('latin-1').splitlines():
            if len(line) >= 118 and line[11:16] in town_set and line[16:18] != '99':
                district_names[(line[11:16], line[16:18])] = line[18:118].strip().upper()

        for line in zf.read(f'09{tag}.DAT').decode('latin-1').splitlines():
            if len(line) < 86:
                continue
            ccaa, prov, town, dist = line[9:11], line[11:13], line[13:16], line[16:18]
            if prov == '99' or town == '999':
                continue
            census = int(line[30:37]) or int(line[23:30])
            v14, v18 = int(line[51:58]), int(line[58:65])
            blank, null_votes, party_votes = int(line[65:72]), int(line[72:79]), int(line[79:86])
            voters = blank + null_votes + party_votes
            mun = f'{prov}{town}'
            for bucket in (nat, ccaa_t[ccaa], prov_t[prov], town_t[mun]):
                bucket['census'] += census
                bucket['v14'] += v14
                bucket['v18'] += v18
                bucket['vf'] += voters
            if mun in town_set:
                ds = dist_stats[mun][dist]
                ds['census'] += census
                ds['voters'] += voters
                ds['null'] += null_votes
                ds['blank'] += blank

        for line in zf.read(f'10{tag}.DAT').decode('latin-1').splitlines():
            if len(line) < 36 or line[11:16] not in town_set:
                continue
            votes = int(line[29:36])
            if votes > 0:
                dist_votes[line[11:16]][line[16:18]][cand_map[line[23:29].strip()][0]] += votes

    meta = {}
    for pid, acronym, full, color in cand_map.values():
        meta.setdefault(pid, (acronym, full, color))
    for mun in DISTRICT_TOWNS:
        # Some archives do not name the districts (Bilbao in 2016): the name of the same code in 23J, or its number.
        fallback_path = ROOT / 'public' / '2023' / 'generales' / 'resultados' / 'datos' / f'distritos-{mun}.json'
        fallback = {}
        if fallback_path.exists():
            fallback = {a['code'][-2:]: a['name'] for a in json.loads(fallback_path.read_text(encoding='utf-8'))['areas']}
        for dist in dist_stats[mun]:
            if (mun, dist) not in district_names:
                district_names[(mun, dist)] = fallback.get(dist, f'DISTRITO {dist}')
        areas = []
        for dist in sorted(dist_stats[mun]):
            parties = [
                {'id': pid, 'acronym': meta[pid][0], 'name': meta[pid][1], 'votes': n, 'color': meta[pid][2]}
                for pid, n in dist_votes[mun][dist].items()
            ]
            parties.sort(key=lambda p: (-p['votes'], p['id']))
            areas.append({'code': f'{mun}{dist}', 'name': district_names[(mun, dist)], 'seats': 0, 'counted': 100, **dist_stats[mun][dist], 'parties': parties})
        write_json(out_dir / f'distritos-{mun}.json', {
            'format': 'electosfera-resultados/1', 'kind': 'definitivo', 'updatedAt': updated_at,
            'province': mun[:2], 'municipality': mun, 'areas': areas,
        })

    def updates(b: dict[str, int]) -> list[dict]:
        c = b['census']
        pct = lambda v: round(v / c * 100, 2) if c else 0.0  # noqa: E731
        return [
            {'order': 1, 'time': '14:00', 'turnout': pct(b['v14']), 'voters': b['v14'], 'stations': 100, 'previous': None},
            {'order': 2, 'time': '18:00', 'turnout': pct(b['v18']), 'voters': b['v18'], 'stations': 100, 'previous': None},
            {'order': 3, 'time': 'Escrutinio', 'turnout': pct(b['vf']), 'voters': b['vf'], 'stations': 100, 'previous': None},
        ]

    area = lambda code, name, b: {'code': code, 'name': name, 'census': b['census'], 'updates': updates(b)}  # noqa: E731
    write_json(out_dir / 'participacion.json', {
        'format': 'electosfera-participacion/1', 'kind': 'definitivo', 'updatedAt': updated_at, 'previousLabel': '', 'opened': 100,
        'national': area('ES', 'España', nat),
        'communities': [area(cc, COMMUNITY_NAMES[cc], ccaa_t[cc]) for cc in sorted(ccaa_t)],
        'provinces': [area(pr, province_names[pr], prov_t[pr]) for pr in sorted(prov_t)],
    })
    towns_by_province: dict[str, list[dict]] = defaultdict(list)
    for mun in sorted(town_t):
        towns_by_province[mun[:2]].append(area(mun, town_names.get(mun, mun), town_t[mun]))
    for prov, towns in towns_by_province.items():
        write_json(out_dir / f'participacion-{prov}.json', {
            'format': 'electosfera-participacion-municipios/1', 'kind': 'definitivo', 'updatedAt': updated_at,
            'previousLabel': '', 'province': prov, 'towns': towns,
        })
    return {'national': updates(nat)}


SMALL_WORDS = {'de', 'del', 'la', 'las', 'los', 'el', 'y', 'e', 'i', 'por', 'para', 'en', 'a', 'al', 'con', 'contra', 'sin', 'les', 'dels', 'per'}


def spanish_title(text: str) -> str:
    """«PARTIDO DE JUBILADOS POR EL FUTURO» -> «Partido de Jubilados por el Futuro»."""
    words = text.lower().split(' ')
    return ' '.join(w if i > 0 and w in SMALL_WORDS else w[:1].upper() + w[1:] for i, w in enumerate(words))


def candidacy_long_names(ym: str) -> dict[str, str]:
    """The full name of each candidacy of the Congress, by its acronym in upper case without accents."""
    from import_historical_generales import ascii_upper  # noqa: PLC0415

    rows: dict[int, dict[int, str]] = {}
    for r_idx, cells in iter_xlsx_rows(CACHE / ym / f'02_{ym}_1.zip', f'02_{ym}_1.xlsx'):
        if r_idx in (5, 6):
            rows[r_idx] = cells
        if r_idx >= 6:
            break
    names = {}
    for col, short in rows[6].items():
        if col < 14:
            continue
        full = ' '.join(rows[5].get(col, short).split())
        # The Ministry writes most names in capitals: «PARTIDO ANIMALISTA…» reads better as «Partido Animalista…».
        names[ascii_upper(short)] = spanish_title(full) if full.isupper() else full
    return names


def import_full(ym: str, out_dir: Path, updated_at: str, resolve: Resolver, province_names: dict[str, str]) -> dict:
    counts, town_names = import_municipalities(ym, out_dir, updated_at, resolve)
    elected = import_senate(ym, out_dir, updated_at, resolve, province_names)
    turnout = import_mesas(ym, out_dir, updated_at, resolve, province_names, town_names)
    return {'towns': sum(counts.values()), 'senateElected': elected, 'turnout': turnout['national'], 'longNames': candidacy_long_names(ym)}
