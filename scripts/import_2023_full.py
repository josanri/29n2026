#!/usr/bin/env python3
"""Import full official July 2023 (23J) general election archives (stdlib only).

Reads from `.cache/interior/2023/`:
  1. `02_202307_1.zip` (`02_202307_1.xlsx`) -> `public/2023/generales/resultados/datos/municipios-01.json`..`municipios-52.json`
  2. `03_202307_1.zip` (`03_202307_1.xlsx`) -> `public/2023/generales/resultados/datos/senado.json`
  3. `02202307_MESA.zip` (`03`/`05`/`09`/`10` `.DAT`) ->
       - `public/2023/generales/resultados/datos/distritos-{08019,28079,29067,41091,46250,48020,50297}.json`
       - `public/2023/generales/resultados/datos/participacion.json`
"""

from __future__ import annotations

import io
import json
import sys
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))

from import_2023_results import CANDIDACY_MAP, load_province_names  # noqa: E402

CACHE_DIR = ROOT / '.cache' / 'interior' / '2023'
OUT_DIR = ROOT / 'public' / '2023' / 'generales' / 'resultados' / 'datos'
UPDATED_AT = '2023-09-01T00:00:00.000Z'

DISTRICT_TOWNS = ('08019', '28079', '29067', '41091', '46250', '48020', '50297')

COMMUNITY_NAMES: dict[str, str] = {
    '01': 'Andalucía',
    '02': 'Aragón',
    '03': 'Asturias',
    '04': 'Illes Balears',
    '05': 'Canarias',
    '06': 'Cantabria',
    '07': 'Castilla-La Mancha',
    '08': 'Castilla y León',
    '09': 'Cataluña',
    '10': 'Extremadura',
    '11': 'Galicia',
    '12': 'Comunidad de Madrid',
    '13': 'Navarra',
    '14': 'País Vasco',
    '15': 'Región de Murcia',
    '16': 'La Rioja',
    '17': 'Comunitat Valenciana',
    '18': 'Ceuta',
    '19': 'Melilla',
}

# Regional and coalition acronym aliases found in MESA DAT and Senate XLSX
# that map to an existing key in CANDIDACY_MAP.
ACRONYM_ALIASES: dict[str, str] = {
    'PSC': 'PSOE',
    'PSIB-PSOE': 'PSOE',
    'PSdeG-PSOE': 'PSOE',
    'PSN-PSOE': 'PSOE',
    'PSE-EE (PSOE)': 'PSOE',
    'SUMAR ARAGÓN': 'SUMAR',
    'SUMAR - ECP': 'SUMAR',
    'SUMAR - COMPROMÍS': 'SUMAR',
    'MÉS PER MALLORCA-MÉS PER MENORCA-SUMAR': 'SUMAR',
    'MÉS PER MALLORCA-SUMAR': 'SUMAR',
    'MÉS PER MENORCA-SUMAR': 'SUMAR',
    'EH BILDU-INDEPENDENTZIA EZKERRETIK': 'EH Bildu',
    'ERC-ESQUERRES PER LA INDEPENDÈNCIA': 'ERC',
    'PCTC': 'PCTE',
    'PCTG': 'PCTE',
    'PCTE/ELAK': 'PCTE',
    'ESCONS EN BLANC': 'ESCAÑOS EN BLANCO',
}

# Senate-only insular candidacies not present in the Congress XLSX.
# Tuple: (results_id, display_acronym, display_name, color)
SENATE_EXTRA_PARTIES: dict[str, tuple[str, str, str, str]] = {
    'ASG': ('asg', 'ASG', 'Agrupación Socialista Gomera', '#d21a1a'),
    'A.H.I.': ('ahi', 'AHI', 'Agrupación Herreña Independiente', '#009c4c'),
    'PSOE-SUMAR-EUIB-ARA EIVISSA': (
        'x-eivissa-formentera-senat',
        'Eivissa i Formentera al Senat',
        'Eivissa i Formentera al Senat',
        '#8a857a',
    ),
    'ASAMBLEA HERREÑA': ('x-asamblea-herrena', 'ASAMBLEA HERREÑA', 'Asamblea Herreña', '#1e5128'),
}

MAIN_RESULTS_IDS = frozenset({
    'pp',
    'psoe',
    'vox',
    'sumar',
    'erc',
    'junts',
    'bildu',
    'pnv',
    'bng',
    'cc',
    'upn',
    'adelante',
})

# Anchor 5-digit INE municipality code -> (senate_code, display_name, province, seats)
ISLAND_ANCHORS: dict[str, tuple[str, str, str, int]] = {
    '07040': ('mallorca', 'Mallorca', '07', 3),
    '07032': ('menorca', 'Menorca', '07', 1),
    '07026': ('eivissa-formentera', 'Eivissa-Formentera', '07', 1),
    '35016': ('gran-canaria', 'Gran Canaria', '35', 3),
    '35017': ('fuerteventura', 'Fuerteventura', '35', 1),
    '35004': ('lanzarote', 'Lanzarote', '35', 1),
    '38038': ('tenerife', 'Tenerife', '38', 3),
    '38036': ('la-gomera', 'La Gomera', '38', 1),
    '38037': ('la-palma', 'La Palma', '38', 1),
    '38048': ('el-hierro', 'El Hierro', '38', 1),
}

EXPECTED_SENATE_ELECTED = {
    'pp': 120,
    'psoe': 72,
    'bildu': 4,
    'pnv': 4,
    'erc': 3,
    'junts': 1,
    'upn': 1,
    'asg': 1,
    'ahi': 1,
    'x-eivissa-formentera-senat': 1,
}

XLSX_NS = {'s': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
ROW_TAG = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}row'


def col_to_idx(col: str) -> int:
    n = 0
    for ch in col:
        n = n * 26 + (ord(ch) - ord('A') + 1)
    return n


def iter_xlsx_rows(zip_path: Path, xlsx_name: str):
    """Stream (row_index, {col_idx: str_value}) from an XLSX inside a ZIP."""
    with zipfile.ZipFile(zip_path) as outer:
        xlsx_bytes = outer.read(xlsx_name)
    with zipfile.ZipFile(io.BytesIO(xlsx_bytes)) as zf:
        shared: list[str] = []
        if 'xl/sharedStrings.xml' in zf.namelist():
            root = ET.fromstring(zf.read('xl/sharedStrings.xml'))
            for si in root.findall('s:si', XLSX_NS):
                shared.append(''.join(t.text or '' for t in si.findall('.//s:t', XLSX_NS)))
        with zf.open('xl/worksheets/sheet1.xml') as sf:
            for _event, elem in ET.iterparse(sf, events=('end',)):
                if elem.tag == ROW_TAG:
                    r_idx = int(elem.attrib['r'])
                    cells: dict[int, str] = {}
                    for c in elem.findall('s:c', XLSX_NS):
                        ref = c.attrib['r']
                        col = ''.join(ch for ch in ref if ch.isalpha())
                        t = c.attrib.get('t')
                        v = c.find('s:v', XLSX_NS)
                        if v is not None and v.text is not None:
                            cells[col_to_idx(col)] = shared[int(v.text)] if t == 's' else v.text
                    yield r_idx, cells
                    elem.clear()


def resolve_party(raw_acr: str) -> tuple[str, str, str, str]:
    """Return (results_id, display_acronym, display_name, color) for any 2023 acronym."""
    key = raw_acr.strip()
    if key in SENATE_EXTRA_PARTIES:
        return SENATE_EXTRA_PARTIES[key]
    canonical = ACRONYM_ALIASES.get(key, key)
    if canonical in CANDIDACY_MAP:
        _prog_id, res_id, disp_acr, disp_name, color, _light, _ambito = CANDIDACY_MAP[canonical]
        return res_id, disp_acr, disp_name, color
    raise KeyError(f'Unmapped 2023 candidacy acronym: {raw_acr!r}')


def write_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')


def import_municipalities() -> dict[str, int]:
    zip_path = CACHE_DIR / '02_202307_1.zip'
    party_cols: list[int] = []
    party_meta: dict[int, tuple[str, str, str, str]] = {}
    by_province: dict[str, list[dict]] = defaultdict(list)

    for r_idx, cells in iter_xlsx_rows(zip_path, '02_202307_1.xlsx'):
        if r_idx == 6:
            for col, val in sorted(cells.items()):
                if col >= 14:
                    party_cols.append(col)
                    party_meta[col] = resolve_party(val)
            continue
        if r_idx < 7:
            continue
        prov_raw = cells.get(2, '').strip()
        mun_raw = cells.get(4, '').strip()
        if not prov_raw.isdigit() or not mun_raw.isdigit():
            continue

        prov = prov_raw.zfill(2)
        code = f'{prov}{mun_raw.zfill(3)}'
        name = cells[5].strip()
        census = int(float(cells.get(8, 0)))
        voters = int(float(cells.get(9, 0)))
        valid = int(float(cells.get(10, 0)))
        cand_votes = int(float(cells.get(11, 0)))
        blank = int(float(cells.get(12, 0)))
        null_votes = int(float(cells.get(13, 0)))

        parties: list[dict] = []
        cand_sum = 0
        for col in party_cols:
            votes = int(float(cells.get(col, 0)))
            if votes <= 0:
                continue
            res_id, disp_acr, disp_name, color = party_meta[col]
            cand_sum += votes
            entry: dict = {
                'id': res_id,
                'acronym': disp_acr,
                'name': disp_name,
                'votes': votes,
            }
            if res_id not in MAIN_RESULTS_IDS:
                entry['color'] = color
            parties.append(entry)

        assert valid == cand_votes + blank, f'{code}: valid != cand + blank'
        assert voters == valid + null_votes, f'{code}: voters != valid + null'
        assert cand_sum == cand_votes, f'{code}: party sum {cand_sum} != {cand_votes}'

        parties.sort(key=lambda p: (-p['votes'], p['id']))
        by_province[prov].append({
            'code': code,
            'name': name,
            'seats': 0,
            'counted': 100,
            'census': census,
            'voters': voters,
            'null': null_votes,
            'blank': blank,
            'parties': parties,
        })

    assert len(by_province) == 52, f'Expected 52 provinces, got {len(by_province)}'
    counts: dict[str, int] = {}
    for prov in sorted(by_province.keys()):
        areas = sorted(by_province[prov], key=lambda a: a['code'])
        counts[prov] = len(areas)
        feed = {
            'format': 'electosfera-resultados/1',
            'kind': 'definitivo',
            'updatedAt': UPDATED_AT,
            'province': prov,
            'areas': areas,
        }
        write_json(OUT_DIR / f'municipios-{prov}.json', feed)

    return counts


def import_senate(province_names: dict[str, str]) -> dict:
    zip_path = CACHE_DIR / '03_202307_1.zip'
    cand_names: dict[int, str] = {}
    cand_party: dict[int, tuple[str, str, str, str]] = {}

    # Non-island province accumulators
    prov_totals: dict[str, dict[str, int]] = defaultdict(lambda: {'census': 0, 'voters': 0, 'null': 0, 'blank': 0})
    prov_cand_votes: dict[str, Counter[int]] = defaultdict(Counter)

    # Island province municipality rows for connected-component clustering
    island_rows: dict[str, list[tuple[str, dict[str, int], dict[int, int]]]] = defaultdict(list)

    for r_idx, cells in iter_xlsx_rows(zip_path, '03_202307_1.xlsx'):
        if r_idx == 5:
            for col, val in cells.items():
                if col >= 14:
                    cand_names[col] = val.strip()
            continue
        if r_idx == 7:
            for col, val in cells.items():
                if col >= 14:
                    cand_party[col] = resolve_party(val)
            continue
        if r_idx < 8:
            continue

        prov_raw = cells.get(2, '').strip()
        mun_raw = cells.get(4, '').strip()
        if not prov_raw.isdigit() or not mun_raw.isdigit():
            continue

        prov = prov_raw.zfill(2)
        code = f'{prov}{mun_raw.zfill(3)}'
        stats = {
            'census': int(float(cells.get(8, 0))),
            'voters': int(float(cells.get(9, 0))),
            'blank': int(float(cells.get(12, 0))),
            'null': int(float(cells.get(13, 0))),
        }
        nz_votes = {
            col: int(float(val))
            for col, val in cells.items()
            if col >= 14 and int(float(val)) > 0
        }

        if prov in ('07', '35', '38'):
            island_rows[prov].append((code, stats, nz_votes))
        else:
            acc = prov_totals[prov]
            for k in ('census', 'voters', 'null', 'blank'):
                acc[k] += stats[k]
            vc = prov_cand_votes[prov]
            for col, v in nz_votes.items():
                vc[col] += v

    areas: list[dict] = []

    def build_area(
        area_code: str,
        area_name: str,
        prov: str,
        seats: int,
        stats: dict[str, int],
        votes_by_col: dict[int, int],
    ) -> dict:
        cands: list[dict] = []
        for col, votes in votes_by_col.items():
            if votes <= 0:
                continue
            res_id, disp_acr, _disp_name, color = cand_party[col]
            item: dict = {
                'name': cand_names[col],
                'partyId': res_id,
                'acronym': disp_acr,
                'votes': votes,
                'elected': False,
            }
            if res_id not in MAIN_RESULTS_IDS:
                item['color'] = color
            cands.append(item)

        cands.sort(key=lambda c: (-c['votes'], c['name']))
        for idx in range(min(seats, len(cands))):
            cands[idx]['elected'] = True

        return {
            'code': area_code,
            'name': area_name,
            'province': prov,
            'seats': seats,
            'counted': 100,
            'census': stats['census'],
            'voters': stats['voters'],
            'null': stats['null'],
            'blank': stats['blank'],
            'candidates': cands,
        }

    # 49 non-island constituencies (47 provinces + Ceuta + Melilla)
    for prov in sorted(prov_totals.keys()):
        seats = 2 if prov in ('51', '52') else 4
        areas.append(build_area(prov, province_names[prov], prov, seats, prov_totals[prov], prov_cand_votes[prov]))

    # 10 island constituencies via candidate connected components
    for prov in ('07', '35', '38'):
        clusters: list[dict] = []
        for code, stats, nz_votes in island_rows[prov]:
            cols = set(nz_votes.keys())
            matched = [i for i, cl in enumerate(clusters) if cl['cols'] & cols]
            if not matched:
                clusters.append({'cols': cols, 'rows': [(code, stats, nz_votes)]})
            else:
                base = clusters[matched[0]]
                base['cols'].update(cols)
                base['rows'].append((code, stats, nz_votes))
                for idx in reversed(matched[1:]):
                    other = clusters.pop(idx)
                    base['cols'].update(other['cols'])
                    base['rows'].extend(other['rows'])

        for cl in clusters:
            mun_codes = {r[0] for r in cl['rows']}
            matches = [ISLAND_ANCHORS[m] for m in mun_codes if m in ISLAND_ANCHORS]
            assert len(matches) == 1, f'Island cluster anchor mismatch in {prov}: {matches}'
            area_code, area_name, area_prov, seats = matches[0]
            stats_sum = {'census': 0, 'voters': 0, 'null': 0, 'blank': 0}
            vc: Counter[int] = Counter()
            for _code, st, nz in cl['rows']:
                for k in ('census', 'voters', 'null', 'blank'):
                    stats_sum[k] += st[k]
                for col, v in nz.items():
                    vc[col] += v
            areas.append(build_area(area_code, area_name, area_prov, seats, stats_sum, vc))

    areas.sort(key=lambda a: a['code'])
    assert len(areas) == 59, f'Expected 59 Senate constituencies, got {len(areas)}'

    elected_by_party: Counter[str] = Counter()
    total_elected = 0
    for a in areas:
        elected_in_area = [c for c in a['candidates'] if c['elected']]
        assert len(elected_in_area) == a['seats'], f"{a['code']}: elected != seats"
        total_elected += len(elected_in_area)
        for c in elected_in_area:
            elected_by_party[c['partyId']] += 1

    assert total_elected == 208, f'Expected 208 elected senators, got {total_elected}'
    for pid, expected in EXPECTED_SENATE_ELECTED.items():
        actual = elected_by_party[pid]
        assert actual == expected, f'Senate seats mismatch for {pid}: expected {expected}, got {actual}'

    feed = {
        'format': 'electosfera-senado/1',
        'kind': 'definitivo',
        'updatedAt': UPDATED_AT,
        'areas': areas,
    }
    write_json(OUT_DIR / 'senado.json', feed)
    return {'constituencies': len(areas), 'elected': total_elected, 'by_party': dict(elected_by_party)}


def import_districts_and_turnout(province_names: dict[str, str]) -> dict:
    zip_path = CACHE_DIR / '02202307_MESA.zip'
    town_set = set(DISTRICT_TOWNS)

    with zipfile.ZipFile(zip_path) as zf:
        # 1. Candidacy catalog (03022307.DAT)
        cand_map: dict[str, tuple[str, str, str, str]] = {}
        for line in zf.read('03022307.DAT').decode('latin-1').splitlines():
            if len(line) < 64:
                continue
            code = line[8:14].strip()
            acr = line[14:64].strip()
            if code:
                cand_map[code] = resolve_party(acr)

        # 2. District names (05022307.DAT)
        district_names: dict[tuple[str, str], str] = {}
        for line in zf.read('05022307.DAT').decode('latin-1').splitlines():
            if len(line) < 118:
                continue
            mun = line[11:16]
            dist = line[16:18]
            if mun in town_set and dist != '99':
                district_names[(mun, dist)] = line[18:118].strip().upper()

        # 3. Mesa totals (09022307.DAT) -> districts + turnout
        dist_stats: dict[str, dict[str, dict[str, int]]] = defaultdict(
            lambda: defaultdict(lambda: {'census': 0, 'voters': 0, 'null': 0, 'blank': 0})
        )
        nat_t = {'census': 0, 'v14': 0, 'v18': 0, 'vf': 0}
        ccaa_t: dict[str, dict[str, int]] = defaultdict(lambda: {'census': 0, 'v14': 0, 'v18': 0, 'vf': 0})
        prov_t: dict[str, dict[str, int]] = defaultdict(lambda: {'census': 0, 'v14': 0, 'v18': 0, 'vf': 0})

        mesa_count = 0
        for line in zf.read('09022307.DAT').decode('latin-1').splitlines():
            if len(line) < 86:
                continue
            ccaa = line[9:11]
            prov = line[11:13]
            town = line[13:16]
            if prov == '99' or town == '999':
                continue
            dist = line[16:18]
            census_ine = int(line[23:30])
            census_scr = int(line[30:37])
            census = census_scr or census_ine
            v14 = int(line[51:58])
            v18 = int(line[58:65])
            blank = int(line[65:72])
            null_votes = int(line[72:79])
            party_votes = int(line[79:86])
            voters = blank + null_votes + party_votes
            mesa_count += 1

            # Turnout accumulators
            for bucket in (nat_t, ccaa_t[ccaa], prov_t[prov]):
                bucket['census'] += census
                bucket['v14'] += v14
                bucket['v18'] += v18
                bucket['vf'] += voters

            mun = f'{prov}{town}'
            if mun in town_set:
                ds = dist_stats[mun][dist]
                ds['census'] += census
                ds['voters'] += voters
                ds['null'] += null_votes
                ds['blank'] += blank

        # 4. Mesa party votes (10022307.DAT) -> districts only
        dist_party_votes: dict[str, dict[str, Counter[str]]] = defaultdict(lambda: defaultdict(Counter))
        for line in zf.read('10022307.DAT').decode('latin-1').splitlines():
            if len(line) < 36:
                continue
            mun = line[11:16]
            if mun not in town_set:
                continue
            dist = line[16:18]
            party_code = line[23:29].strip()
            votes = int(line[29:36])
            if votes <= 0:
                continue
            res_id = cand_map[party_code][0]
            dist_party_votes[mun][dist][res_id] += votes

    # Build lookup by results_id for party metadata
    meta_by_res_id: dict[str, tuple[str, str, str]] = {}
    for _code, (res_id, disp_acr, disp_name, color) in cand_map.items():
        if res_id not in meta_by_res_id:
            meta_by_res_id[res_id] = (disp_acr, disp_name, color)

    district_counts: dict[str, int] = {}
    for mun in DISTRICT_TOWNS:
        prov = mun[:2]
        areas: list[dict] = []
        for dist in sorted(dist_stats[mun].keys()):
            st = dist_stats[mun][dist]
            parties: list[dict] = []
            for res_id, votes in dist_party_votes[mun][dist].items():
                disp_acr, disp_name, color = meta_by_res_id[res_id]
                entry: dict = {
                    'id': res_id,
                    'acronym': disp_acr,
                    'name': disp_name,
                    'votes': votes,
                }
                if res_id not in MAIN_RESULTS_IDS:
                    entry['color'] = color
                parties.append(entry)
            parties.sort(key=lambda p: (-p['votes'], p['id']))
            areas.append({
                'code': f'{mun}{dist}',
                'name': district_names[(mun, dist)],
                'seats': 0,
                'counted': 100,
                'census': st['census'],
                'voters': st['voters'],
                'null': st['null'],
                'blank': st['blank'],
                'parties': parties,
            })
        district_counts[mun] = len(areas)
        feed = {
            'format': 'electosfera-resultados/1',
            'kind': 'definitivo',
            'updatedAt': UPDATED_AT,
            'province': prov,
            'municipality': mun,
            'areas': areas,
        }
        write_json(OUT_DIR / f'distritos-{mun}.json', feed)

    # 5. Turnout feed (participacion.json)
    def build_turnout_area(code: str, name: str, b: dict[str, int]) -> dict:
        c = b['census']
        return {
            'code': code,
            'name': name,
            'census': c,
            'updates': [
                {
                    'order': 1,
                    'time': '14:00',
                    'turnout': round(b['v14'] / c * 100, 2) if c else 0.0,
                    'voters': b['v14'],
                    'stations': 100,
                    'previous': None,
                },
                {
                    'order': 2,
                    'time': '18:00',
                    'turnout': round(b['v18'] / c * 100, 2) if c else 0.0,
                    'voters': b['v18'],
                    'stations': 100,
                    'previous': None,
                },
                {
                    'order': 3,
                    'time': 'Escrutinio',
                    'turnout': round(b['vf'] / c * 100, 2) if c else 0.0,
                    'voters': b['vf'],
                    'stations': 100,
                    'previous': None,
                },
            ],
        }

    turnout_feed = {
        'format': 'electosfera-participacion/1',
        'kind': 'definitivo',
        'updatedAt': UPDATED_AT,
        'previousLabel': '',
        'opened': 100,
        'national': build_turnout_area('ES', 'España', nat_t),
        'communities': [
            build_turnout_area(cc, COMMUNITY_NAMES[cc], ccaa_t[cc])
            for cc in sorted(ccaa_t.keys())
        ],
        'provinces': [
            build_turnout_area(pr, province_names[pr], prov_t[pr])
            for pr in sorted(prov_t.keys())
        ],
    }
    write_json(OUT_DIR / 'participacion.json', turnout_feed)

    return {
        'mesas': mesa_count,
        'districts': district_counts,
        'turnout_national': turnout_feed['national'],
    }


def main() -> None:
    province_names = load_province_names()

    print('1. Importing municipalities (02_202307_1.zip)...')
    mun_counts = import_municipalities()
    total_mun = sum(mun_counts.values())
    print(f'   Wrote {len(mun_counts)} province files, {total_mun:,} municipalities total.')

    print('2. Importing Senate (03_202307_1.zip)...')
    senate_info = import_senate(province_names)
    print(f"   Wrote senado.json: {senate_info['constituencies']} constituencies, {senate_info['elected']} elected senators.")
    print('   Elected by party:', senate_info['by_party'])

    print('3. Importing districts and turnout (02202307_MESA.zip)...')
    mesa_info = import_districts_and_turnout(province_names)
    print(f"   Processed {mesa_info['mesas']:,} non-CERA polling stations.")
    print(f"   Wrote {len(mesa_info['districts'])} district files: {mesa_info['districts']}")
    nat = mesa_info['turnout_national']
    print(
        f"   Wrote participacion.json: census={nat['census']:,}, "
        f"14:00={nat['updates'][0]['turnout']}%, "
        f"18:00={nat['updates'][1]['turnout']}%, "
        f"final={nat['updates'][2]['turnout']}%."
    )


if __name__ == '__main__':
    main()
