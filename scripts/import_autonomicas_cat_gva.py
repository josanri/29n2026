"""Descarga y genera `provincias.json` y `municipios.json` para:
  - Cataluña (1980–2024, 14 convocatorias) desde Dades Obertes de la Generalitat (Socrata `ntc4-rnwr`).
  - Comunitat Valenciana (1987–2023, 10 convocatorias) desde Dades Obertes GVA (CKAN CSV oficiales).

Uso:
  python scripts/import_autonomicas_cat_gva.py
"""
from __future__ import annotations

import csv
import json
import re
import time
import unicodedata
import urllib.parse
import urllib.request
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / 'public' / 'archivo' / 'autonomicas'
USER_AGENT = 'Mozilla/5.0 (compatible; Electosfera/1.0)'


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


def resolve_party(raw_acr: str, raw_name: str, palette: dict[str, dict], fallback_color: str = '#666666') -> tuple[str, str, str | None]:
    for cand in (raw_acr, raw_name):
        k = norm_key(cand)
        if k in palette:
            p = palette[k]
            return p['acronym'], p['color'], p.get('color2')
    k_acr = norm_key(raw_acr)
    if len(k_acr) >= 5:
        for pk, p in palette.items():
            if len(pk) >= 5 and (k_acr.startswith(pk) or pk.startswith(k_acr)):
                return p['acronym'], p['color'], p.get('color2')
    return raw_acr.strip() or raw_name.strip(), fallback_color, None


def fetch_bytes(url: str, retries: int = 3, timeout: int = 45) -> bytes:
    last_err: Exception | None = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': USER_AGENT})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except Exception as err:
            last_err = err
            time.sleep(0.5 * (attempt + 1))
    raise RuntimeError(f'Failed {url}: {last_err}')


def decode_auto(raw: bytes) -> str:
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


# ---------- 1. CATALUÑA (1980–2024, Socrata ntc4-rnwr) ----------
CAT_ELECTIONS: dict[int, str] = {
    1980: 'A19801',
    1984: 'A19841',
    1988: 'A19881',
    1992: 'A19921',
    1995: 'A19951',
    1999: 'A19991',
    2003: 'A20031',
    2006: 'A20061',
    2010: 'A20101',
    2012: 'A20121',
    2015: 'A20151',
    2017: 'A20171',
    2021: 'A20211',
    2024: 'A20241',
}

CAT_PROVINCES: dict[str, str] = {
    '08': 'Barcelona',
    '17': 'Girona',
    '25': 'Lleida',
    '43': 'Tarragona',
}


def build_cataluna() -> None:
    base_url = 'https://analisi.transparenciacatalunya.cat/resource/ntc4-rnwr.json'
    for year, eid in sorted(CAT_ELECTIONS.items()):
        if not (OUT_DIR / 'cataluna' / str(year) / 'resumen.json').exists():
            continue
        palette = load_palette('cataluna', year)

        # 1. Provinces (PR)
        q_pr = urllib.parse.urlencode({
            'id_eleccio': eid,
            'id_nivell_territorial': 'PR',
            '$select': 'territori_codi,territori_nom,candidatura_sigles,candidatura_denominacio,vots,escons,candidatura_color',
            '$limit': '500',
        })
        pr_rows = json.loads(decode_auto(fetch_bytes(f'{base_url}?{q_pr}')))
        prov_map: dict[str, dict[str, dict]] = defaultdict(dict)
        for r in pr_rows:
            pcode = str(r.get('territori_codi') or '').zfill(2)
            if pcode not in CAT_PROVINCES:
                continue
            v = int(float(r.get('vots') or 0))
            if v <= 0:
                continue
            seats = int(float(r.get('escons') or 0))
            raw_acr = (r.get('candidatura_sigles') or '').strip()
            raw_name = (r.get('candidatura_denominacio') or '').strip()
            fb_color = (r.get('candidatura_color') or '#666666').strip()
            if not fb_color.startswith('#'):
                fb_color = '#666666'
            acr, color, color2 = resolve_party(raw_acr, raw_name, palette, fb_color)
            if acr in prov_map[pcode]:
                prov_map[pcode][acr]['votes'] += v
                prov_map[pcode][acr]['seats'] = prov_map[pcode][acr].get('seats', 0) + seats
            else:
                entry: dict = {'acronym': acr, 'votes': v, 'share': 0.0, 'color': color}
                if color2:
                    entry['color2'] = color2
                if seats > 0:
                    entry['seats'] = seats
                prov_map[pcode][acr] = entry

        prov_out = []
        for pcode in ('08', '17', '25', '43'):
            plist = sorted(prov_map[pcode].values(), key=lambda x: x['votes'], reverse=True)
            valid = sum(p['votes'] for p in plist)
            for p in plist:
                p['share'] = round((p['votes'] / valid) * 100, 2) if valid > 0 else 0.0
                if p.get('seats') == 0:
                    p.pop('seats', None)
            prov_out.append({
                'code': pcode,
                'name': CAT_PROVINCES[pcode],
                'seats': sum(p.get('seats', 0) for p in plist),
                'valid': valid,
                'parties': plist[:12],
            })
        write_compact(OUT_DIR / 'cataluna' / str(year) / 'provincias.json', prov_out)

        # 2. Municipalities (MU)
        q_mu = urllib.parse.urlencode({
            'id_eleccio': eid,
            'id_nivell_territorial': 'MU',
            '$select': 'territori_codi,territori_nom,candidatura_sigles,candidatura_denominacio,vots,candidatura_color',
            '$limit': '50000',
        })
        mu_rows = json.loads(decode_auto(fetch_bytes(f'{base_url}?{q_mu}')))
        muni_votes: dict[str, dict[str, list]] = defaultdict(dict)
        muni_names: dict[str, str] = {}
        for r in mu_rows:
            raw_code = str(r.get('territori_codi') or '').strip()
            if len(raw_code) < 5:
                continue
            ine = raw_code[:5]
            if ine[:2] not in CAT_PROVINCES:
                continue
            v = int(float(r.get('vots') or 0))
            if v <= 0:
                continue
            muni_names.setdefault(ine, (r.get('territori_nom') or ine).strip())
            raw_acr = (r.get('candidatura_sigles') or '').strip()
            raw_name = (r.get('candidatura_denominacio') or '').strip()
            fb_color = (r.get('candidatura_color') or '#666666').strip()
            if not fb_color.startswith('#'):
                fb_color = '#666666'
            acr, color, color2 = resolve_party(raw_acr, raw_name, palette, fb_color)
            if acr in muni_votes[ine]:
                muni_votes[ine][acr][3] += v
            else:
                muni_votes[ine][acr] = [acr, color, color2, v]

        muni_recs: dict[str, dict] = {}
        for ine, cmap in muni_votes.items():
            valid = sum(x[3] for x in cmap.values())
            raw = []
            for acr, color, color2, pv in sorted(cmap.values(), key=lambda x: x[3], reverse=True):
                share = round((pv / valid) * 100, 1) if valid > 0 else 0.0
                raw.append((acr, color, color2, pv, share))
            muni_recs[ine] = {'n': muni_names.get(ine, ine), 'v': valid, 'raw': raw}

        payload = pack_municipios(muni_recs)
        write_compact(OUT_DIR / 'cataluna' / str(year) / 'municipios.json', payload)
        print(f'Cataluña {year}: {len(prov_out)} provincias, {len(payload["m"])} municipios', flush=True)


# ---------- 2. COMUNITAT VALENCIANA (1987–2023, GVA CKAN CSVs) ----------
GVA_PROVINCES: dict[str, str] = {
    '03': 'Alacant/Alicante',
    '12': 'Castelló/Castellón',
    '46': 'València/Valencia',
}

GVA_SEATS: dict[int, dict[str, int]] = {
    2023: {'03': 35, '12': 24, '46': 40},
    2019: {'03': 35, '12': 24, '46': 40},
    2015: {'03': 35, '12': 24, '46': 40},
    2011: {'03': 35, '12': 24, '46': 40},
    2007: {'03': 35, '12': 24, '46': 40},
    2003: {'03': 30, '12': 22, '46': 37},
    1999: {'03': 30, '12': 22, '46': 37},
    1995: {'03': 30, '12': 22, '46': 37},
    1991: {'03': 30, '12': 22, '46': 37},
    1987: {'03': 29, '12': 23, '46': 37},
}


def build_comunitat_valenciana() -> None:
    search_url = 'https://dadesobertes.gva.es/api/3/action/package_search?q=elecciones+corts&rows=20'
    catalog = json.loads(decode_auto(fetch_bytes(search_url)))
    year_to_csv: dict[int, str] = {}
    for pkg in catalog['result']['results']:
        m = re.search(r'(19\d\d|20\d\d)', pkg.get('title', ''))
        if not m:
            continue
        yr = int(m.group(1))
        for res in pkg.get('resources', []):
            if (res.get('format') or '').upper() == 'CSV' and res.get('url'):
                year_to_csv[yr] = res['url']
                break

    for year in sorted(year_to_csv):
        if not (OUT_DIR / 'comunitat-valenciana' / str(year) / 'resumen.json').exists():
            continue
        palette = load_palette('comunitat-valenciana', year)
        text = decode_auto(fetch_bytes(year_to_csv[year], timeout=60))
        first_line = text.splitlines()[0] if text else ''
        delim = ';' if first_line.count(';') > first_line.count(',') else ','
        reader = csv.DictReader(text.splitlines(), delimiter=delim)

        seen_mesas: set[str] = set()
        muni_totals: dict[str, list[int]] = defaultdict(lambda: [0, 0, 0, 0])  # census, voters, nulls, blanks
        muni_names: dict[str, str] = {}
        muni_votes: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
        prov_totals: dict[str, list[int]] = defaultdict(lambda: [0, 0, 0, 0])
        prov_votes: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
        party_meta_map: dict[str, tuple[str, str | None]] = {}
        regional_votes: dict[str, int] = defaultdict(int)

        for row in reader:
            cprov_raw = (row.get('CProv') or row.get('CPROV') or row.get('COD_PROV') or '').strip()
            if not cprov_raw.isdigit():
                continue
            pcode = cprov_raw.zfill(2)
            if pcode not in GVA_PROVINCES:
                continue
            cmun_raw = (row.get('CMun') or row.get('CMUN') or '').strip()
            codimuni_raw = (row.get('Codimuni') or row.get('COD_MUNICIPIO') or '').strip()
            if cmun_raw.isdigit():
                ine = f'{pcode}{int(cmun_raw):03d}'
            elif codimuni_raw.isdigit():
                ine = codimuni_raw.zfill(5)
            else:
                continue
            mname = (row.get('Desc_municipi') or row.get('DESC_MUNICIPI') or row.get('MUNICIPIO') or '').strip()
            if mname:
                muni_names.setdefault(ine, mname)

            mesa_part = (row.get('CodiMesa') or row.get('CODIMESA') or '').strip()
            if not mesa_part:
                mesa_part = f"{(row.get('DISTRITO') or '').strip()}-{(row.get('SECCION') or '').strip()}-{(row.get('MESA') or '').strip()}"
            mesa_id = f'{ine}-{mesa_part}'
            if mesa_id not in seen_mesas:
                seen_mesas.add(mesa_id)
                c = int(re.sub(r'[^\d]', '', row.get('CENS') or row.get('CENSO') or '0') or 0)
                v = int(re.sub(r'[^\d]', '', row.get('VOTANTS') or row.get('VOTANTES') or '0') or 0)
                n = int(re.sub(r'[^\d]', '', row.get('V_NULS') or row.get('NULOS') or '0') or 0)
                b = int(re.sub(r'[^\d]', '', row.get('V_BLANC') or row.get('BLANCOS') or '0') or 0)
                muni_totals[ine][0] += c
                muni_totals[ine][1] += v
                muni_totals[ine][2] += n
                muni_totals[ine][3] += b
                prov_totals[pcode][0] += c
                prov_totals[pcode][1] += v
                prov_totals[pcode][2] += n
                prov_totals[pcode][3] += b

            pv = int(re.sub(r'[^\d]', '', row.get('V_CAND') or row.get('VOTOS') or '0') or 0)
            if pv <= 0:
                continue
            raw_acr = (row.get('SIGLES_CANDIDATURA') or row.get('CANDIDATO_SIGLAS') or '').strip()
            raw_name = (row.get('DESC_CANDIDATURA') or row.get('CANDIDATO_DESC') or '').strip()
            acr, color, color2 = resolve_party(raw_acr, raw_name, palette)
            party_meta_map.setdefault(acr, (color, color2))
            muni_votes[ine][acr] += pv
            prov_votes[pcode][acr] += pv
            regional_votes[acr] += pv

        # Comunitat Valenciana uses a 5% regional threshold on valid votes for Les Corts!
        total_regional_valid = sum(max(t[1] - t[2], sum(prov_votes[pc].values()) + t[3]) for pc, t in prov_totals.items())
        eligible_regional = {acr for acr, rv in regional_votes.items() if total_regional_valid > 0 and rv >= total_regional_valid * 0.05}

        seats_map = GVA_SEATS.get(year, GVA_SEATS[2023])
        prov_out = []
        for pcode in ('03', '12', '46'):
            c, v, n, b = prov_totals[pcode]
            p_sum = sum(prov_votes[pcode].values())
            valid = max(v - n, p_sum + b) if v > 0 else p_sum + b
            turnout = round((v / c) * 100, 2) if c > 0 else None
            plist = []
            for acr, pv in sorted(prov_votes[pcode].items(), key=lambda x: x[1], reverse=True):
                color, color2 = party_meta_map[acr]
                share = round((pv / valid) * 100, 2) if valid > 0 else 0.0
                entry: dict = {'acronym': acr, 'votes': pv, 'share': share, 'color': color}
                if color2:
                    entry['color2'] = color2
                plist.append(entry)
            p_seats = seats_map.get(pcode, 0)
            won = dhondt([(p['acronym'], p['votes']) for p in plist if p['acronym'] in eligible_regional], p_seats, valid, threshold=0.0)
            for p in plist:
                if p['acronym'] in won:
                    p['seats'] = won[p['acronym']]
            prov_out.append({
                'code': pcode,
                'name': GVA_PROVINCES[pcode],
                'seats': p_seats,
                'census': c,
                'voters': v,
                'turnout': turnout,
                'valid': valid,
                'parties': plist[:12],
            })
        write_compact(OUT_DIR / 'comunitat-valenciana' / str(year) / 'provincias.json', prov_out)

        muni_recs: dict[str, dict] = {}
        for ine, pmap in muni_votes.items():
            c, v, n, b = muni_totals[ine]
            p_sum = sum(pmap.values())
            valid = max(v - n, p_sum + b) if v > 0 else p_sum + b
            turnout = round((v / c) * 100, 1) if c > 0 else None
            raw = []
            for acr, pv in sorted(pmap.items(), key=lambda x: x[1], reverse=True):
                color, color2 = party_meta_map[acr]
                share = round((pv / valid) * 100, 1) if valid > 0 else 0.0
                raw.append((acr, color, color2, pv, share))
            muni_recs[ine] = {'n': muni_names.get(ine, ine), 'v': valid, 't': turnout, 'raw': raw}

        payload = pack_municipios(muni_recs)
        write_compact(OUT_DIR / 'comunitat-valenciana' / str(year) / 'municipios.json', payload)
        print(f'Comunitat Valenciana {year}: {len(prov_out)} provincias, {len(payload["m"])} municipios', flush=True)


def main() -> None:
    build_cataluna()
    build_comunitat_valenciana()


if __name__ == '__main__':
    main()
