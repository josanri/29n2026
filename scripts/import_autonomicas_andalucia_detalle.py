"""Extrae resultados por circunscripción (provincia) y municipio de Andalucía desde la API oficial SIEL.

Fuente oficial: Sistema de Información Electoral de Andalucía (SIEL), Junta de Andalucía
  https://ws040.juntadeandalucia.es/siel-api/v1
Licencia: CC BY 3.0 ES («Información obtenida del Portal de la Junta de Andalucía»).

Uso:
  python scripts/import_autonomicas_andalucia_detalle.py
  python scripts/import_autonomicas_andalucia_detalle.py --municipios 2022 2026
  python scripts/import_autonomicas_andalucia_detalle.py --municipios all
"""
from __future__ import annotations

import argparse
import json
import re
import time
import unicodedata
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_BASE = ROOT / 'public' / 'archivo' / 'autonomicas' / 'andalucia'
SIEL_BASE = 'https://ws040.juntadeandalucia.es/siel-api/v1'
USER_AGENT = 'Mozilla/5.0 (compatible; Electosfera/1.0)'

# Convocatorias autonómicas en SIEL (año -> clave fconvocatoria)
CONVOCATORIAS: dict[int, int] = {
    1982: 198205,
    1986: 198606,
    1990: 199006,
    1994: 199406,
    1996: 199603,
    2000: 200003,
    2004: 200403,
    2008: 200803,
    2012: 201203,
    2015: 201503,
    2018: 201812,
    2022: 202206,
    2026: 202605,
}

PROVINCES: list[tuple[int, str, str]] = [
    (4, '04', 'Almería'),
    (11, '11', 'Cádiz'),
    (14, '14', 'Córdoba'),
    (18, '18', 'Granada'),
    (21, '21', 'Huelva'),
    (23, '23', 'Jaén'),
    (29, '29', 'Málaga'),
    (41, '41', 'Sevilla'),
]

# Escaños por circunscripción en el Parlamento de Andalucía (109 en total).
# En 1982–2008 hubo pequeños ajustes por población; aquí guardamos los repartos oficiales.
SEATS_BY_YEAR: dict[int, dict[str, int]] = {
    2026: {'04': 12, '11': 15, '14': 12, '18': 13, '21': 11, '23': 11, '29': 17, '41': 18},
    2022: {'04': 12, '11': 15, '14': 12, '18': 13, '21': 11, '23': 11, '29': 17, '41': 18},
    2018: {'04': 12, '11': 15, '14': 12, '18': 13, '21': 11, '23': 11, '29': 17, '41': 18},
    2015: {'04': 12, '11': 15, '14': 12, '18': 13, '21': 11, '23': 11, '29': 17, '41': 18},
    2012: {'04': 12, '11': 15, '14': 12, '18': 13, '21': 11, '23': 11, '29': 17, '41': 18},
    2008: {'04': 12, '11': 15, '14': 12, '18': 13, '21': 11, '23': 12, '29': 16, '41': 18},
    2004: {'04': 11, '11': 15, '14': 13, '18': 13, '21': 11, '23': 12, '29': 16, '41': 18},
    2000: {'04': 11, '11': 15, '14': 13, '18': 13, '21': 11, '23': 12, '29': 16, '41': 18},
    1996: {'04': 11, '11': 15, '14': 13, '18': 13, '21': 11, '23': 12, '29': 15, '41': 19},
    1994: {'04': 11, '11': 15, '14': 13, '18': 13, '21': 11, '23': 12, '29': 16, '41': 18},
    1990: {'04': 11, '11': 15, '14': 13, '18': 13, '21': 11, '23': 12, '29': 16, '41': 18},
    1986: {'04': 11, '11': 15, '14': 13, '18': 13, '21': 11, '23': 13, '29': 15, '41': 18},
    1982: {'04': 11, '11': 15, '14': 13, '18': 13, '21': 11, '23': 13, '29': 15, '41': 18},
}


def norm_key(text: str) -> str:
    s = unicodedata.normalize('NFKD', text)
    s = ''.join(ch for ch in s if not unicodedata.combining(ch))
    return re.sub(r'[^A-Z0-9]+', '', s.upper())


def fetch_json(path: str, retries: int = 3) -> dict | list:
    url = f'{SIEL_BASE}{path}'
    last_err: Exception | None = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': USER_AGENT})
            with urllib.request.urlopen(req, timeout=20) as resp:
                return json.loads(resp.read().decode('utf-8'))
        except Exception as err:
            last_err = err
            time.sleep(0.4 * (attempt + 1))
    raise RuntimeError(f'SIEL request failed: {url}: {last_err}')


def parse_conjunto(raw: str) -> tuple[str, str]:
    raw = raw.strip().strip('"')
    if ' - ' in raw:
        acr, name = raw.split(' - ', 1)
        return acr.strip().strip('"'), name.strip().strip('"')
    return raw, raw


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


def load_party_palette(year: int) -> tuple[dict[str, dict], list[dict]]:
    resumen_path = OUT_BASE / str(year) / 'resumen.json'
    if not resumen_path.exists():
        return {}, []
    resumen = json.loads(resumen_path.read_text(encoding='utf-8'))
    parties = resumen.get('parties', [])
    by_key: dict[str, dict] = {}
    for p in parties:
        for field in (p.get('acronym', ''), p.get('name', '')):
            k = norm_key(field)
            if k and k not in by_key:
                by_key[k] = p
    return by_key, parties


def resolve_party(raw_conjunto: str, palette: dict[str, dict]) -> tuple[str, str, str | None]:
    acr, name = parse_conjunto(raw_conjunto)
    for candidate in (acr, name):
        hit = palette.get(norm_key(candidate))
        if hit:
            return hit['acronym'], hit['color'], hit.get('color2')
    # Prefix fallback only for longer coalition names (e.g. "ADELANTE ANDALUCÍA-ANDALUCISTAS" -> "Adelante Andalucía")
    k_acr = norm_key(acr)
    if len(k_acr) >= 6:
        for k, hit in palette.items():
            if len(k) >= 6 and (k_acr.startswith(k) or k.startswith(k_acr)):
                return hit['acronym'], hit['color'], hit.get('color2')
    return acr, '#666666', None


def extract_provinces(year: int, fconv: int) -> list[dict]:
    palette, _ = load_party_palette(year)
    seats_map = SEATS_BY_YEAR.get(year, SEATS_BY_YEAR[2022])

    def fetch_prov(prov_num: int, prov_code: str, prov_name: str) -> dict:
        res = fetch_json(f'/resumen/provincia?cautonoma=1&provincia={prov_num}&tconvocatoria=5&fconvocatoria={fconv}')
        esc = fetch_json(f'/escrutinio/ambito/provincia?cautonoma=1&provincia={prov_num}&tconvocatoria=5&fconvocatoria={fconv}')
        census = res.get('censo') or 0
        voters = res.get('votosescrutados') or 0
        valid = res.get('votosvalidos') or 0
        turnout = round((voters / census) * 100, 2) if census > 0 else None

        raw_votes = esc.get('votos') or []
        by_acr: dict[str, dict] = {}
        for item in raw_votes:
            v = int(item.get('numvotos') or 0)
            if v <= 0:
                continue
            acr, color, color2 = resolve_party(item.get('conjunto', ''), palette)
            existing = by_acr.get(acr)
            if existing:
                existing['votes'] += v
            else:
                entry: dict = {'acronym': acr, 'votes': v, 'share': 0.0, 'color': color}
                if color2:
                    entry['color2'] = color2
                by_acr[acr] = entry
        parsed = list(by_acr.values())
        for p in parsed:
            p['share'] = round((p['votes'] / valid) * 100, 2) if valid > 0 else 0.0
        parsed.sort(key=lambda x: x['votes'], reverse=True)

        prov_seats = seats_map.get(prov_code, 0)
        won = dhondt([(p['acronym'], p['votes']) for p in parsed], prov_seats, valid)
        for p in parsed:
            if p['acronym'] in won:
                p['seats'] = won[p['acronym']]

        return {
            'code': prov_code,
            'name': prov_name,
            'seats': prov_seats,
            'census': census,
            'voters': voters,
            'turnout': turnout,
            'valid': valid,
            'parties': parsed[:12],
        }

    results: dict[str, dict] = {}
    with ThreadPoolExecutor(max_workers=8) as pool:
        futs = {pool.submit(fetch_prov, num, code, name): code for num, code, name in PROVINCES}
        for fut in as_completed(futs):
            row = fut.result()
            results[row['code']] = row

    ordered = [results[code] for _, code, _ in PROVINCES]
    out_path = OUT_BASE / str(year) / 'provincias.json'
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(ordered, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
    return ordered


def extract_municipios(year: int, fconv: int) -> dict:
    palette, _ = load_party_palette(year)

    # 1. Fetch municipality list for each of the 8 provinces
    tasks: list[tuple[int, str, int, str]] = []
    for prov_num, prov_code, _ in PROVINCES:
        opts = fetch_json(f'/opciones/municipio?cautonoma=1&provincia={prov_num}&tconvocatoria=5&fconvocatoria={fconv}')
        for item in opts:
            mun_num = int(item['clave'])
            if mun_num <= 0:
                continue
            tasks.append((prov_num, prov_code, mun_num, item['valor'].strip()))

    # 2. Fetch escrutinio + resumen for each municipality concurrently
    party_index: dict[str, int] = {}
    party_meta: list[dict] = []
    muni_data: dict[str, dict] = {}

    def fetch_muni(prov_num: int, prov_code: str, mun_num: int, mun_name: str) -> tuple[str, dict] | None:
        try:
            esc = fetch_json(
                f'/escrutinio/ambito/municipio?cautonoma=1&provincia={prov_num}&municipio={mun_num}&tconvocatoria=5&fconvocatoria={fconv}',
                retries=2,
            )
        except Exception:
            return None
        valid = 0
        turnout = None
        try:
            res = fetch_json(
                f'/resumen/municipio?cautonoma=1&provincia={prov_num}&municipio={mun_num}&tconvocatoria=5&fconvocatoria={fconv}',
                retries=2,
            )
            valid = int(res.get('votosvalidos') or 0)
            census = int(res.get('censo') or 0)
            voters = int(res.get('votosescrutados') or 0)
            turnout = round((voters / census) * 100, 1) if census > 0 else None
        except Exception:
            pass
        raw_votes = esc.get('votos') or []
        top: list[tuple[str, str, str | None, int, float]] = []
        for item in raw_votes:
            v = int(item.get('numvotos') or 0)
            if v <= 0:
                continue
            acr, color, color2 = resolve_party(item.get('conjunto', ''), palette)
            share = round((v / valid) * 100, 1) if valid > 0 else round(float(item.get('porcentajeVotos') or 0), 1)
            top.append((acr, color, color2, v, share))
        if not top:
            return None
        top.sort(key=lambda x: x[3], reverse=True)
        ine = f'{prov_code}{mun_num:03d}'
        return ine, {'n': mun_name, 'v': valid or sum(x[3] for x in top), 't': turnout, 'raw': top[:6]}

    done = 0
    skipped = 0
    with ThreadPoolExecutor(max_workers=12) as pool:
        futs = [pool.submit(fetch_muni, *t) for t in tasks]
        for fut in as_completed(futs):
            item = fut.result()
            done += 1
            if done % 150 == 0 or done == len(tasks):
                print(f'  [{year}] municipios: {done}/{len(tasks)} (skipped={skipped})', flush=True)
            if not item:
                skipped += 1
                continue
            ine, rec = item
            p_rows = []
            for acr, color, color2, v, share in rec['raw']:
                idx = party_index.get(acr)
                if idx is None:
                    idx = len(party_meta)
                    party_index[acr] = idx
                    meta = {'a': acr, 'c': color}
                    if color2:
                        meta['c2'] = color2
                    party_meta.append(meta)
                p_rows.append([idx, v, share])
            entry: dict = {'n': rec['n'], 'v': rec['v'], 'p': p_rows}
            if rec['t'] is not None:
                entry['t'] = rec['t']
            muni_data[ine] = entry

    payload = {'parties': party_meta, 'm': dict(sorted(muni_data.items()))}
    out_path = OUT_BASE / str(year) / 'municipios.json'
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
    return payload


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--years', nargs='*', default=['all'], help='Years for provincias.json (or "all")')
    parser.add_argument('--municipios', nargs='*', default=['2026', '2022'], help='Years for municipios.json (or "all" or "none")')
    args = parser.parse_args()

    prov_years = sorted(CONVOCATORIAS) if 'all' in args.years else [int(y) for y in args.years]
    muni_years = (
        []
        if 'none' in args.municipios
        else sorted(CONVOCATORIAS)
        if 'all' in args.municipios
        else [int(y) for y in args.municipios]
    )

    for year in prov_years:
        fconv = CONVOCATORIAS[year]
        rows = extract_provinces(year, fconv)
        total_seats = sum(sum(p.get('seats', 0) for p in r['parties']) for r in rows)
        print(f'Andalucía {year}: {len(rows)} provincias, {total_seats} escaños -> provincias.json', flush=True)

    for year in muni_years:
        fconv = CONVOCATORIAS[year]
        payload = extract_municipios(year, fconv)
        print(f'Andalucía {year}: {len(payload["m"])} municipios -> municipios.json', flush=True)


if __name__ == '__main__':
    main()
