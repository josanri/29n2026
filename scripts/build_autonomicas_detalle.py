"""Genera `provincias.json` y `municipios.json` para elecciones autonómicas a partir de los CSV oficiales
ya descargados en `scripts/data/autonomicas/`.

Cobertura:
  - Castilla y León (1983–2026, 12 convocatorias): provincias.json (9) + municipios.json (~2.248)
  - Comunidad de Madrid (1991–2023, 10 convocatorias): municipios.json (179)
  - Comunidad Foral de Navarra (1983–2023, 11 convocatorias): municipios.json (272)
  - País Vasco (1980–2024, 13 convocatorias): provincias.json (3 territorios históricos, con escaños)
"""
from __future__ import annotations

import csv
import json
import re
import unicodedata
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / 'scripts' / 'data' / 'autonomicas'
OUT_DIR = ROOT / 'public' / 'archivo' / 'autonomicas'


def norm_key(text: str) -> str:
    s = unicodedata.normalize('NFKD', text)
    s = ''.join(ch for ch in s if not unicodedata.combining(ch))
    return re.sub(r'[^A-Z0-9]+', '', s.upper())


def load_palette(community: str, year: int) -> dict[str, dict]:
    path = OUT_DIR / community / str(year) / 'resumen.json'
    if not path.exists():
        return {}
    resumen = json.loads(path.read_text(encoding='utf-8'))
    by_key: dict[str, dict] = {}
    for p in resumen.get('parties', []):
        for field in (p.get('acronym', ''), p.get('name', '')):
            k = norm_key(field)
            if k and k not in by_key:
                by_key[k] = p
    return by_key


def resolve_party(raw: str, palette: dict[str, dict]) -> tuple[str, str, str | None]:
    raw = raw.strip().strip('"')
    k = norm_key(raw)
    hit = palette.get(k)
    if hit:
        return hit['acronym'], hit['color'], hit.get('color2')
    if len(k) >= 5:
        for pk, p in palette.items():
            if len(pk) >= 5 and (k.startswith(pk) or pk.startswith(k)):
                return p['acronym'], p['color'], p.get('color2')
    return raw, '#666666', None


def parse_int(val: str | None) -> int:
    if not val:
        return 0
    s = re.sub(r'[^\d-]', '', val.strip())
    return int(s) if s and s != '-' else 0


def parse_float(val: str | None) -> float:
    if not val:
        return 0.0
    s = val.strip().replace(',', '.')
    try:
        return float(s)
    except ValueError:
        return 0.0


def read_text_auto(path: Path) -> str:
    raw = path.read_bytes()
    for enc in ('utf-8-sig', 'cp1252', 'latin-1'):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode('latin-1', errors='replace')


def write_compact(path: Path, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')


def pack_municipios(muni_records: dict[str, dict]) -> dict:
    party_index: dict[str, int] = {}
    party_meta: list[dict] = []
    out_m: dict[str, dict] = {}
    for ine in sorted(muni_records):
        rec = muni_records[ine]
        rows = []
        for acr, color, color2, votes, share in rec['raw'][:6]:
            idx = party_index.get(acr)
            if idx is None:
                idx = len(party_meta)
                party_index[acr] = idx
                meta: dict = {'a': acr, 'c': color}
                if color2:
                    meta['c2'] = color2
                party_meta.append(meta)
            rows.append([idx, votes, share])
        entry: dict = {'n': rec['n'], 'v': rec['v'], 'p': rows}
        if rec.get('t') is not None:
            entry['t'] = rec['t']
        out_m[ine] = entry
    return {'parties': party_meta, 'm': out_m}


def dhondt(votes_by_party: list[tuple[str, int]], seats: int, valid_votes: int, threshold: float = 0.03) -> dict[str, int]:
    min_votes = valid_votes * threshold
    eligible = [(acr, v) for acr, v in votes_by_party if v >= min_votes and v > 0]
    if not eligible or seats <= 0:
        return {}
    quotients: list[tuple[float, int, str]] = []
    for acr, v in eligible:
        for d in range(1, seats + 1):
            quotients.append((v / d, v, acr))
    quotients.sort(key=lambda x: (x[0], x[1]), reverse=True)
    won: dict[str, int] = {}
    for _, _, acr in quotients[:seats]:
        won[acr] = won.get(acr, 0) + 1
    return won


# ---------- 1. CASTILLA Y LEÓN (1983–2026) ----------
CYL_PROVINCES: dict[str, tuple[str, str]] = {
    '05': ('05', 'Ávila'),
    '09': ('09', 'Burgos'),
    '24': ('24', 'León'),
    '34': ('34', 'Palencia'),
    '37': ('37', 'Salamanca'),
    '40': ('40', 'Segovia'),
    '42': ('42', 'Soria'),
    '47': ('47', 'Valladolid'),
    '49': ('49', 'Zamora'),
}

CYL_SEATS: dict[int, dict[str, int]] = {
    2026: {'05': 7, '09': 11, '24': 13, '34': 7, '37': 10, '40': 7, '42': 5, '47': 15, '49': 7},
    2022: {'05': 7, '09': 11, '24': 13, '34': 7, '37': 10, '40': 6, '42': 5, '47': 15, '49': 7},
    2019: {'05': 7, '09': 11, '24': 13, '34': 7, '37': 10, '40': 6, '42': 5, '47': 15, '49': 7},
    2015: {'05': 7, '09': 11, '24': 14, '34': 7, '37': 11, '40': 7, '42': 5, '47': 15, '49': 7},
    2011: {'05': 7, '09': 11, '24': 14, '34': 7, '37': 11, '40': 7, '42': 5, '47': 15, '49': 7},
    2007: {'05': 7, '09': 11, '24': 14, '34': 7, '37': 11, '40': 6, '42': 5, '47': 15, '49': 7},
    2003: {'05': 7, '09': 11, '24': 14, '34': 7, '37': 11, '40': 6, '42': 5, '47': 14, '49': 7},
    1999: {'05': 7, '09': 11, '24': 14, '34': 7, '37': 11, '40': 6, '42': 5, '47': 14, '49': 8},
    1995: {'05': 7, '09': 11, '24': 15, '34': 7, '37': 11, '40': 6, '42': 5, '47': 14, '49': 8},
    1991: {'05': 7, '09': 11, '24': 15, '34': 7, '37': 11, '40': 6, '42': 5, '47': 14, '49': 8},
    1987: {'05': 7, '09': 11, '24': 15, '34': 7, '37': 11, '40': 6, '42': 5, '47': 14, '49': 8},
    1983: {'05': 7, '09': 11, '24': 15, '34': 7, '37': 11, '40': 6, '42': 5, '47': 14, '49': 8},
}


def build_castilla_y_leon() -> None:
    folder = DATA_DIR / 'castilla-y-leon'
    for csv_path in sorted(folder.glob('*.csv')):
        if not csv_path.stem.isdigit():
            continue
        year = int(csv_path.stem)
        if not (OUT_DIR / 'castilla-y-leon' / str(year) / 'resumen.json').exists():
            continue
        palette = load_palette('castilla-y-leon', year)
        text = read_text_auto(csv_path)
        reader = csv.DictReader(text.splitlines(), delimiter=';')

        # Find column names dynamically (headers vary slightly across years)
        fields = reader.fieldnames or []
        col_mesa = next((f for f in fields if 'mesa' in norm_key(f).lower() and 'cod' in norm_key(f).lower()), None)
        col_cod = next((f for f in fields if 'cod' in norm_key(f).lower() and f != col_mesa), None)
        col_mun = next((f for f in fields if norm_key(f) == 'MUNICIPIO'), None)
        col_censo = next((f for f in fields if norm_key(f) == 'CENSO'), None)
        col_vot = next((f for f in fields if 'VOTANTE' in norm_key(f)), None)
        col_nul = next((f for f in fields if 'NULO' in norm_key(f)), None)
        col_bla = next((f for f in fields if 'BLANCO' in norm_key(f)), None)
        col_par = next((f for f in fields if 'PARTIDO' in norm_key(f)), None)
        col_votos = next((f for f in fields if 'VOTOS' in norm_key(f) and 'NULO' not in norm_key(f) and 'BLANCO' not in norm_key(f)), None)
        if not (col_mesa and col_par and col_votos):
            print(f'  [CyL {year}] skipping unrecognized columns: {fields}')
            continue

        # Each mesa appears once per party; track unique mesas for census/voters/nulls/blanks
        seen_mesas: set[str] = set()
        muni_totals: dict[str, list[int]] = defaultdict(lambda: [0, 0, 0, 0])  # census, voters, nulls, blanks
        muni_names: dict[str, str] = {}
        muni_votes: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
        muni_party_meta: dict[str, tuple[str, str | None]] = {}

        prov_totals: dict[str, list[int]] = defaultdict(lambda: [0, 0, 0, 0])
        prov_votes: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))

        for row in reader:
            mesa_code = (row.get(col_mesa) or '').strip()
            if len(mesa_code) < 6 or '-' not in mesa_code:
                continue
            parts = mesa_code.split('-')
            prov_code = parts[0].zfill(2)
            if prov_code not in CYL_PROVINCES:
                continue
            mun_code_raw = (row.get(col_cod) or parts[1]).strip() if col_cod else parts[1]
            mun_num = parse_int(mun_code_raw)
            if mun_num <= 0:
                continue
            ine = f'{prov_code}{mun_num:03d}'
            if ine not in muni_names and col_mun:
                muni_names[ine] = (row.get(col_mun) or '').strip().title()

            if mesa_code not in seen_mesas:
                seen_mesas.add(mesa_code)
                c = parse_int(row.get(col_censo)) if col_censo else 0
                v = parse_int(row.get(col_vot)) if col_vot else 0
                n = parse_int(row.get(col_nul)) if col_nul else 0
                b = parse_int(row.get(col_bla)) if col_bla else 0
                muni_totals[ine][0] += c
                muni_totals[ine][1] += v
                muni_totals[ine][2] += n
                muni_totals[ine][3] += b
                prov_totals[prov_code][0] += c
                prov_totals[prov_code][1] += v
                prov_totals[prov_code][2] += n
                prov_totals[prov_code][3] += b

            pv = parse_int(row.get(col_votos))
            if pv <= 0:
                continue
            raw_party = (row.get(col_par) or '').strip()
            if not raw_party:
                continue
            acr, color, color2 = resolve_party(raw_party, palette)
            muni_party_meta.setdefault(acr, (color, color2))
            muni_votes[ine][acr] += pv
            prov_votes[prov_code][acr] += pv

        # Write provincias.json
        seats_map = CYL_SEATS.get(year, CYL_SEATS[2022])
        prov_out = []
        for prov_code in sorted(CYL_PROVINCES):
            _, prov_name = CYL_PROVINCES[prov_code]
            c, v, n, b = prov_totals[prov_code]
            p_sum = sum(prov_votes[prov_code].values())
            valid = max(v - n, p_sum + b) if v > 0 else p_sum + b
            turnout = round((v / c) * 100, 2) if c > 0 else None
            p_list = []
            for acr, pv in sorted(prov_votes[prov_code].items(), key=lambda x: x[1], reverse=True):
                color, color2 = muni_party_meta[acr]
                share = round((pv / valid) * 100, 2) if valid > 0 else 0.0
                entry: dict = {'acronym': acr, 'votes': pv, 'share': share, 'color': color}
                if color2:
                    entry['color2'] = color2
                p_list.append(entry)
            p_seats = seats_map.get(prov_code, 0)
            won = dhondt([(p['acronym'], p['votes']) for p in p_list], p_seats, valid)
            for p in p_list:
                if p['acronym'] in won:
                    p['seats'] = won[p['acronym']]
            prov_out.append({
                'code': prov_code,
                'name': prov_name,
                'seats': p_seats,
                'census': c,
                'voters': v,
                'turnout': turnout,
                'valid': valid,
                'parties': p_list[:12],
            })
        write_compact(OUT_DIR / 'castilla-y-leon' / str(year) / 'provincias.json', prov_out)

        # Write municipios.json
        muni_recs: dict[str, dict] = {}
        for ine, pmap in muni_votes.items():
            c, v, n, b = muni_totals[ine]
            p_sum = sum(pmap.values())
            valid = max(v - n, p_sum + b) if v > 0 else p_sum + b
            turnout = round((v / c) * 100, 1) if c > 0 else None
            raw = []
            for acr, pv in sorted(pmap.items(), key=lambda x: x[1], reverse=True):
                color, color2 = muni_party_meta[acr]
                share = round((pv / valid) * 100, 1) if valid > 0 else 0.0
                raw.append((acr, color, color2, pv, share))
            muni_recs[ine] = {'n': muni_names.get(ine, ine), 'v': valid, 't': turnout, 'raw': raw}
        payload = pack_municipios(muni_recs)
        write_compact(OUT_DIR / 'castilla-y-leon' / str(year) / 'municipios.json', payload)
        print(f'Castilla y León {year}: {len(prov_out)} provincias, {len(payload["m"])} municipios')


# ---------- 2. COMUNIDAD DE MADRID (1991–2023) ----------
def build_madrid() -> None:
    muni_csv = DATA_DIR / 'madrid' / 'municipios.csv'
    votos_csv = DATA_DIR / 'madrid' / 'votos.csv'
    if not (muni_csv.exists() and votos_csv.exists()):
        return

    # Aggregate census/voters/valid per (year, ine)
    stats: dict[int, dict[str, dict[str, int]]] = defaultdict(lambda: defaultdict(dict))
    names: dict[str, str] = {}
    for row in csv.DictReader(read_text_auto(muni_csv).splitlines(), delimiter=';'):
        if (row.get('Tipo territorio') or '').strip() != 'Municipios':
            continue
        year_s = (row.get('Año') or '').strip()
        if not year_s.isdigit():
            continue
        year = int(year_s)
        code_raw = (row.get('Código territorio') or '').strip()
        if len(code_raw) < 3:
            continue
        ine = f'28{code_raw[:3]}'
        names.setdefault(ine, (row.get('Territorio') or '').strip())
        medida = norm_key(row.get('Medida') or '')
        val = parse_int(row.get('Valor'))
        if 'ELECTOR' in medida or 'CENSO' in medida:
            stats[year][ine]['census'] = val
        elif 'VOTANTE' in medida:
            stats[year][ine]['voters'] = val
        elif 'VALIDO' in medida:
            stats[year][ine]['valid'] = val

    # Aggregate party votes per (year, ine)
    votes_by_year: dict[int, dict[str, dict[str, int]]] = defaultdict(lambda: defaultdict(dict))
    for row in csv.DictReader(read_text_auto(votos_csv).splitlines(), delimiter=';'):
        if (row.get('Tipo territorio') or '').strip() != 'Municipios':
            continue
        year_s = (row.get('Año') or '').strip()
        if not year_s.isdigit():
            continue
        year = int(year_s)
        code_raw = (row.get('Código territorio') or '').strip()
        if len(code_raw) < 3:
            continue
        ine = f'28{code_raw[:3]}'
        names.setdefault(ine, (row.get('Territorio') or '').strip())
        cand = (row.get('Candidatura') or '').strip()
        val = parse_int(row.get('Valor'))
        if cand and val > 0:
            votes_by_year[year][ine][cand] = votes_by_year[year][ine].get(cand, 0) + val

    for year in sorted(votes_by_year):
        if not (OUT_DIR / 'madrid' / str(year) / 'resumen.json').exists():
            continue
        palette = load_palette('madrid', year)
        muni_recs: dict[str, dict] = {}
        for ine, cmap in votes_by_year[year].items():
            st = stats[year].get(ine, {})
            c = st.get('census', 0)
            v = st.get('voters', 0)
            valid = st.get('valid') or sum(cmap.values())
            turnout = round((v / c) * 100, 1) if c > 0 and v > 0 else None
            resolved: dict[str, list] = {}
            for cand, pv in cmap.items():
                acr, color, color2 = resolve_party(cand, palette)
                if acr in resolved:
                    resolved[acr][3] += pv
                else:
                    resolved[acr] = [acr, color, color2, pv]
            raw = []
            for acr, color, color2, pv in sorted(resolved.values(), key=lambda x: x[3], reverse=True):
                share = round((pv / valid) * 100, 1) if valid > 0 else 0.0
                raw.append((acr, color, color2, pv, share))
            muni_recs[ine] = {'n': names.get(ine, ine), 'v': valid, 't': turnout, 'raw': raw}
        payload = pack_municipios(muni_recs)
        write_compact(OUT_DIR / 'madrid' / str(year) / 'municipios.json', payload)
        print(f'Madrid {year}: {len(payload["m"])} municipios')


# ---------- 3. COMUNIDAD FORAL DE NAVARRA (1983–2023) ----------
NAVARRA_META_COLS = {
    'CODCIR', 'CODMUN', 'CODIGO', 'CMUNICIPIO', 'MUNICIPIO', 'CENSO', 'CERTIFALTA', 'CENSOTOTAL',
    'VOTOSTOTALES', 'VOTOS', 'PARTICIPACION', 'VOTOSNULOS', 'NULOS', 'VOTOSBLANCOS', 'BLANCOS', 'BLANCO',
    'ABSTENCION', 'ABSTENCIONES', 'VOTOSVALIDOS', 'VALIDOS', 'VOTOSCANDIDATURAS', 'ACANDID',
}


def build_navarra() -> None:
    folder = DATA_DIR / 'navarra'
    for csv_path in sorted(folder.glob('*.csv')):
        if not csv_path.stem.isdigit():
            continue
        year = int(csv_path.stem)
        if not (OUT_DIR / 'navarra' / str(year) / 'resumen.json').exists():
            continue
        palette = load_palette('navarra', year)
        text = read_text_auto(csv_path)
        first_line = text.splitlines()[0] if text else ''
        delim = ';' if first_line.count(';') > first_line.count(',') else ','
        reader = csv.DictReader(text.splitlines(), delimiter=delim)
        fields = reader.fieldnames or []

        col_mun = next((f for f in fields if norm_key(f) in ('CODMUN', 'CODIGO', 'CMUNICIPIO')), None)
        col_name = next((f for f in fields if norm_key(f) == 'MUNICIPIO'), None)
        col_censo = next((f for f in fields if norm_key(f) in ('CENSOTOTAL', 'CENSO')), None)
        col_vot = next((f for f in fields if norm_key(f) in ('VOTOSTOTALES', 'VOTOS', 'PARTICIPACION')), None)
        col_val = next((f for f in fields if norm_key(f) in ('VOTOSVALIDOS', 'VALIDOS')), None)
        party_cols = [f for f in fields if f and norm_key(f) not in NAVARRA_META_COLS]
        if not (col_mun and party_cols):
            continue

        muni_recs: dict[str, dict] = {}
        for row in reader:
            mnum = parse_int(row.get(col_mun))
            if mnum <= 0 or mnum >= 990:
                continue
            ine = f'31{mnum:03d}'
            mname = (row.get(col_name) or '').strip() if col_name else ine
            c = parse_int(row.get(col_censo)) if col_censo else 0
            v = parse_int(row.get(col_vot)) if col_vot else 0
            valid = parse_int(row.get(col_val)) if col_val else 0
            turnout = round((v / c) * 100, 1) if c > 0 and v > 0 else None

            resolved: dict[str, list] = {}
            for pcol in party_cols:
                pv = parse_int(row.get(pcol))
                if pv <= 0:
                    continue
                acr, color, color2 = resolve_party(pcol.replace('_', ' '), palette)
                if acr in resolved:
                    resolved[acr][3] += pv
                else:
                    resolved[acr] = [acr, color, color2, pv]
            if not resolved:
                continue
            if valid <= 0:
                valid = sum(x[3] for x in resolved.values())
            raw = []
            for acr, color, color2, pv in sorted(resolved.values(), key=lambda x: x[3], reverse=True):
                share = round((pv / valid) * 100, 1) if valid > 0 else 0.0
                raw.append((acr, color, color2, pv, share))
            muni_recs[ine] = {'n': mname, 'v': valid, 't': turnout, 'raw': raw}

        payload = pack_municipios(muni_recs)
        write_compact(OUT_DIR / 'navarra' / str(year) / 'municipios.json', payload)
        print(f'Navarra {year}: {len(payload["m"])} municipios')


# ---------- 4. PAÍS VASCO (1980–2024, 3 territorios históricos) ----------
PV_FILES: dict[int, str] = {
    1980: 'CirP80_c.csv',
    1984: 'CirP84_c.csv',
    1986: 'CirP86_c.csv',
    1990: 'CirP90_c.csv',
    1994: 'CirP94_c.csv',
    1998: 'CirP98_c.csv',
    2001: 'CirP01_c.csv',
    2005: 'CirP05_c.csv',
    2009: 'CirP09_c.csv',
    2012: 'CirP12_c.csv',
    2016: 'CirP16_c.csv',
    2020: 'CirP20_c.csv',
    2024: 'CirPV24_c.csv',
}

def match_pv_th(raw: str) -> tuple[str, str] | None:
    k = norm_key(raw)
    if 'ARABA' in k or 'ALAVA' in k:
        return ('01', 'Araba/Álava')
    if 'BIZKAIA' in k or 'VIZCAYA' in k:
        return ('48', 'Bizkaia')
    if 'GIPUZKOA' in k or 'GUIPUZCOA' in k:
        return ('20', 'Gipuzkoa')
    return None


PV_META_COLS = {'AMBITO', 'TH', 'NOTA', 'CENSO', 'VOTANTES', 'VOTOS', 'NULOS', 'VALIDOS', 'BLANCOS', 'VOTOSCANDIDATURA', 'VOTOSCAND', 'VOTOSCANDIDATURAS', 'ABSTENCION'}


def build_pais_vasco() -> None:
    folder = DATA_DIR / 'pais-vasco'
    for year, fname in sorted(PV_FILES.items()):
        path = folder / fname
        if not path.exists() or not (OUT_DIR / 'pais-vasco' / str(year) / 'resumen.json').exists():
            continue
        palette = load_palette('pais-vasco', year)
        text = read_text_auto(path)
        first_line = text.splitlines()[0] if text else ''
        delim = ';' if first_line.count(';') >= first_line.count(',') else ','
        rows = list(csv.reader(text.splitlines(), delimiter=delim))
        if len(rows) < 4:
            continue

        seats_per_th = 20 if year == 1980 else 25
        prov_by_code: dict[str, dict] = {}

        # Format A (2016, 2024): 2-row header with "LISTADO DE RESULTADOS..." on row 0
        if 'LISTADO' in norm_key(rows[0][0] if rows[0] else ''):
            header_parties = rows[0]
            header_metrics = rows[1]
            party_blocks: list[tuple[str, int, int | None]] = []
            i = 8
            while i < len(header_parties):
                pname = header_parties[i].strip()
                if not pname:
                    i += 1
                    continue
                votes_col = i
                seats_col = None
                j = i
                while j < len(header_parties) and header_parties[j].strip() == pname:
                    m = norm_key(header_metrics[j] if j < len(header_metrics) else '')
                    if 'ESCAN' in m:
                        seats_col = j
                    j += 1
                party_blocks.append((pname, votes_col, seats_col))
                i = j

            for r in rows[2:]:
                if not r or not r[0].strip():
                    continue
                th = match_pv_th(r[0])
                if not th:
                    continue
                code, name = th
                census = parse_int(r[1]) if len(r) > 1 else 0
                voters = parse_int(r[2]) if len(r) > 2 else 0
                valid = parse_int(r[4]) if len(r) > 4 else 0
                turnout = round((voters / census) * 100, 2) if census > 0 else None
                parties = []
                total_seats = 0
                for pname, vcol, scol in party_blocks:
                    pv = parse_int(r[vcol]) if vcol < len(r) else 0
                    if pv <= 0:
                        continue
                    seats = parse_int(r[scol]) if (scol is not None and scol < len(r)) else 0
                    acr, color, color2 = resolve_party(pname, palette)
                    share = round((pv / valid) * 100, 2) if valid > 0 else 0.0
                    entry: dict = {'acronym': acr, 'votes': pv, 'share': share, 'color': color}
                    if color2:
                        entry['color2'] = color2
                    if seats > 0:
                        entry['seats'] = seats
                        total_seats += seats
                    parties.append(entry)
                parties.sort(key=lambda x: x['votes'], reverse=True)
                prov_by_code[code] = {
                    'code': code, 'name': name, 'seats': total_seats or seats_per_th,
                    'census': census, 'voters': voters, 'turnout': turnout, 'valid': valid, 'parties': parties[:12],
                }
        else:
            # Format B (1980–2012, 2020): single header row with one column per party
            header = rows[0]
            col_censo = next((i for i, h in enumerate(header) if norm_key(h) == 'CENSO'), None)
            col_vot = next((i for i, h in enumerate(header) if norm_key(h) in ('VOTANTES', 'VOTOS')), None)
            col_val = next((i for i, h in enumerate(header) if norm_key(h) == 'VALIDOS'), None)
            party_cols = [(i, h.strip()) for i, h in enumerate(header) if h.strip() and norm_key(h) not in PV_META_COLS]

            for r in rows[1:]:
                if not r or not r[0].strip():
                    continue
                th = match_pv_th(r[0])
                if not th:
                    continue
                code, name = th
                census = parse_int(r[col_censo]) if col_censo is not None and col_censo < len(r) else 0
                voters = parse_int(r[col_vot]) if col_vot is not None and col_vot < len(r) else 0
                valid = parse_int(r[col_val]) if col_val is not None and col_val < len(r) else 0
                turnout = round((voters / census) * 100, 2) if census > 0 else None
                by_acr: dict[str, dict] = {}
                for idx, pname in party_cols:
                    pv = parse_int(r[idx]) if idx < len(r) else 0
                    if pv <= 0:
                        continue
                    acr, color, color2 = resolve_party(pname, palette)
                    if acr in by_acr:
                        by_acr[acr]['votes'] += pv
                    else:
                        entry: dict = {'acronym': acr, 'votes': pv, 'share': 0.0, 'color': color}
                        if color2:
                            entry['color2'] = color2
                        by_acr[acr] = entry
                parties = sorted(by_acr.values(), key=lambda x: x['votes'], reverse=True)
                if valid <= 0:
                    valid = sum(p['votes'] for p in parties)
                for p in parties:
                    p['share'] = round((p['votes'] / valid) * 100, 2) if valid > 0 else 0.0
                won = dhondt([(p['acronym'], p['votes']) for p in parties], seats_per_th, valid, threshold=0.03)
                for p in parties:
                    if p['acronym'] in won:
                        p['seats'] = won[p['acronym']]
                prov_by_code[code] = {
                    'code': code, 'name': name, 'seats': seats_per_th,
                    'census': census, 'voters': voters, 'turnout': turnout, 'valid': valid, 'parties': parties[:12],
                }

        ordered = [prov_by_code[c] for c in ('01', '48', '20') if c in prov_by_code]
        if ordered:
            write_compact(OUT_DIR / 'pais-vasco' / str(year) / 'provincias.json', ordered)
            print(f'País Vasco {year}: {len(ordered)} territorios históricos')


def main() -> None:
    build_castilla_y_leon()
    build_madrid()
    build_navarra()
    build_pais_vasco()


if __name__ == '__main__':
    main()
