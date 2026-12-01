#!/usr/bin/env python3
"""Import official July 2023 (23J) Congress results from Ministerio del Interior XLSX.

Reads `.cache/interior/prov_2023/PROV_02_202307_1.xlsx` (stdlib only) and generates:
1. `public/2023/generales/resultados/datos/espana.json` (`electosfera-resultados/1`)
2. `src/data/2023/generales/presencia.json` (strictly 2023 candidacies)
3. `src/data/2023/generales/programas/<id>.json` (`vacio: true` stubs for the 47
   non-main 2023 candidacies; never overwrites the 12 main party program files).
"""

from __future__ import annotations

import json
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
XLSX_PATH = ROOT / '.cache' / 'interior' / 'prov_2023' / 'PROV_02_202307_1.xlsx'
PROVINCIAS_PATH = ROOT / 'src' / 'data' / '2026' / 'generales' / 'provincias.json'
ESPANA_OUT = ROOT / 'public' / '2023' / 'generales' / 'resultados' / 'datos' / 'espana.json'
PRESENCIA_OUT = ROOT / 'src' / 'data' / '2023' / 'generales' / 'presencia.json'
PROGRAMAS_DIR = ROOT / 'src' / 'data' / '2023' / 'generales' / 'programas'

MAIN_12_IDS = frozenset({
    'pp',
    'psoe',
    'sumar',
    'vox',
    'erc',
    'jxcat',
    'eh-bildu',
    'eaj-pnv',
    'bng',
    'cc',
    'upn',
    'adelante',
})

COMUNIDAD_POR_PROVINCIA: dict[str, str] = {
    '01': 'País Vasco',
    '02': 'Castilla-La Mancha',
    '03': 'Comunidad Valenciana',
    '04': 'Andalucía',
    '05': 'Castilla y León',
    '06': 'Extremadura',
    '07': 'Illes Balears',
    '08': 'Cataluña',
    '09': 'Castilla y León',
    '10': 'Extremadura',
    '11': 'Andalucía',
    '12': 'Comunidad Valenciana',
    '13': 'Castilla-La Mancha',
    '14': 'Andalucía',
    '15': 'Galicia',
    '16': 'Castilla-La Mancha',
    '17': 'Cataluña',
    '18': 'Andalucía',
    '19': 'Castilla-La Mancha',
    '20': 'País Vasco',
    '21': 'Andalucía',
    '22': 'Aragón',
    '23': 'Andalucía',
    '24': 'Castilla y León',
    '25': 'Cataluña',
    '26': 'La Rioja',
    '27': 'Galicia',
    '28': 'Madrid',
    '29': 'Andalucía',
    '30': 'Murcia',
    '31': 'Navarra',
    '32': 'Galicia',
    '33': 'Asturias',
    '34': 'Castilla y León',
    '35': 'Canarias',
    '36': 'Galicia',
    '37': 'Castilla y León',
    '38': 'Canarias',
    '39': 'Cantabria',
    '40': 'Castilla y León',
    '41': 'Andalucía',
    '42': 'Castilla y León',
    '43': 'Cataluña',
    '44': 'Aragón',
    '45': 'Castilla-La Mancha',
    '46': 'Comunidad Valenciana',
    '47': 'Castilla y León',
    '48': 'País Vasco',
    '49': 'Castilla y León',
    '50': 'Aragón',
    '51': 'Ceuta',
    '52': 'Melilla',
}

# Mapping from the exact acronym in Row 5 of PROV_02_202307_1.xlsx to:
# (program_id, results_id, display_acronym, display_name, color, light_color, ambito)
# For parties that also ran in 2026, slug and colors match src/data/2026/generales/programas/.
CANDIDACY_MAP: dict[str, tuple[str, str, str, str, str, str, str]] = {
    # 12 main parties
    'PP': ('pp', 'pp', 'PP', 'Partido Popular', '#1d84ce', '#a8d3f2', 'estatal'),
    'PSOE': ('psoe', 'psoe', 'PSOE', 'Partido Socialista Obrero Español', '#e30613', '#f2a4a9', 'estatal'),
    'VOX': ('vox', 'vox', 'VOX', 'Vox', '#63be21', '#c4e19f', 'estatal'),
    'SUMAR': ('sumar', 'sumar', 'SUMAR', 'Sumar', '#e6007e', '#f7a6d1', 'estatal'),
    'ERC': ('erc', 'erc', 'ERC', 'Esquerra Republicana de Catalunya', '#ffa51f', '#f7d15b', 'autonomico'),
    'JxCAT - JUNTS': ('jxcat', 'junts', 'Junts', 'Junts per Catalunya', '#00a99d', '#9ac3cb', 'autonomico'),
    'EH Bildu': ('eh-bildu', 'bildu', 'EH Bildu', 'Euskal Herria Bildu', '#00c1a2', '#99e6da', 'autonomico'),
    'EAJ-PNV': ('eaj-pnv', 'pnv', 'EAJ-PNV', 'Partido Nacionalista Vasco', '#2e8b57', '#8ccda1', 'autonomico'),
    'B.N.G.': ('bng', 'bng', 'BNG', 'Bloque Nacionalista Galego', '#5bb5e6', '#b8e0f5', 'autonomico'),
    'CCa': ('cc', 'cc', 'CC', 'Coalición Canaria', '#f4d03f', '#fae9a6', 'autonomico'),
    'U.P.N.': ('upn', 'upn', 'UPN', 'Unión del Pueblo Navarro', '#1b4a8a', '#91b2d6', 'autonomico'),
    'ADELANTE ANDALUCÍA': ('adelante', 'adelante', 'AA', 'Adelante Andalucía', '#00a35a', '#24c87f', 'autonomico'),
    # 14 other candidacies that also ran in 2026 (reusing exact 2026 slug and colors)
    'PACMA': ('pacma', 'x-pacma', 'PACMA', 'Partido Animalista Con el Medio Ambiente', '#0BEC52', '#91F6B1', 'estatal'),
    'FO': ('fo', 'x-fo', 'FO', 'Frente Obrero', '#b01c24', '#e8787e', 'estatal'),
    'PUM+J': ('mundo-mas-justo', 'x-mundo-mas-justo', 'PUM+J', 'Por un Mundo Más Justo', '#E7B88A', '#F3DCC4', 'estatal'),
    'PCTE': ('pcte', 'x-pcte', 'PCTE', 'Partido Comunista de los Trabajadores de España', '#e3061a', '#f28f98', 'estatal'),
    'GBAI': ('geroa-bai', 'x-geroa-bai', 'GBAI', 'Geroa Bai', '#3a5a98', '#a6b5d1', 'autonomico'),
    'SY': ('soria-ya', 'x-soria-ya', 'SY', 'Soria ¡Ya!', '#c8102c', '#e693a0', 'autonomico'),
    'ESCAÑOS EN BLANCO': ('escanos-en-blanco', 'x-escanos-en-blanco', 'ESCAÑOS EN BLANCO', 'Escaños en Blanco', '#000000', '#FFFFFF', 'estatal'),
    'FE de las JONS': ('fe-jons', 'x-fe-jons', 'FE de las JONS', 'Falange Española de las J.O.N.S.', '#DA141C', '#EE9599', 'estatal'),
    'PH': ('ph', 'x-ph', 'PH', 'Partido Humanista', '#ea5b1f', '#f8a57a', 'estatal'),
    'PARTIDO AUTÓNOMOS': ('autonomos', 'x-autonomos', 'PARTIDO AUTÓNOMOS', 'Partido Autónomos', '#00C19F', '#00C19F', 'estatal'),
    'PREPAL': ('prepal', 'x-prepal', 'PREPAL', 'Partido Regionalista del País Leonés', '#d20062', '#f2b2d0', 'autonomico'),
    'F.I.A.': ('fia', 'x-fia', 'FIA', 'Federación de los Independientes de Aragón', '#C63C3E', '#FDE5E5', 'autonomico'),
    '3e': ('tercera-edad', 'x-tercera-edad', '3e', 'Tercera Edad en Acción', '#a7513a', '#d7b1a6', 'estatal'),
    'PUEDE': ('puede', 'x-puede', 'PUEDE', 'Partido Unionista Estado de España', '#3E6C2B', '#A8BDA0', 'estatal'),
    # 33 candidacies specific to 2023
    'CUP-PR': ('cup', 'x-cup', 'CUP-PR', "Candidatura d'Unitat Popular - Per la Ruptura", '#ffed00', '#fff799', 'autonomico'),
    'NC-bc': ('nc-bc', 'x-nc-bc', 'NC-bc', 'Nueva Canarias - Bloque Canarista', '#78be20', '#c9e5a6', 'autonomico'),
    'PDeCAT-E-CiU': ('pdecat-espai-ciu', 'x-pdecat-espai-ciu', 'PDeCAT-E-CiU', 'Partit Demòcrata Europeu Català - Espai CiU', '#0033a0', '#99add9', 'autonomico'),
    'RECORTES CERO': ('recortes-cero', 'x-recortes-cero', 'RECORTES CERO', 'Recortes Cero', '#00843d', '#99ceb1', 'estatal'),
    'U.P.L.': ('upl', 'x-upl', 'UPL', 'Unión del Pueblo Leonés', '#8b1d41', '#d1a5b3', 'autonomico'),
    'EXISTE': ('aragon-existe', 'x-aragon-existe', 'EXISTE', 'Aragón Existe - Coalición Existe', '#2b9348', '#a0cead', 'autonomico'),
    'JM+': ('jaen-merece-mas', 'x-jaen-merece-mas', 'JM+', 'Jaén Merece Más', '#6a2c91', '#c3abd3', 'autonomico'),
    'XAV': ('por-avila', 'x-por-avila', 'XAV', 'Por Ávila', '#ffd100', '#ffed99', 'autonomico'),
    'BQEX': ('bloque-extremeno', 'x-bloque-extremeno', 'BQEX', 'Bloque Extremeño', '#008542', '#99ceb3', 'autonomico'),
    'CJ': ('caminando-juntos', 'x-caminando-juntos', 'CJ', 'Caminando Juntos', '#1d4f91', '#a5b9d3', 'estatal'),
    'PAR': ('par', 'x-par', 'PAR', 'Partido Aragonés', '#f7c600', '#fce899', 'autonomico'),
    'ESPAÑA VACIADA': ('espana-vaciada', 'x-espana-vaciada', 'ESPAÑA VACIADA', 'España Vaciada', '#2b9348', '#a0cead', 'estatal'),
    'ASTURIAS EXISTE EV': ('asturias-existe', 'x-asturias-existe', 'ASTURIAS EXISTE EV', 'Asturias Existe - España Vaciada', '#2b9348', '#a0cead', 'autonomico'),
    'XH': ('por-huelva', 'x-por-huelva', 'XH', 'Por Huelva', '#0077b6', '#99c9e2', 'autonomico'),
    'VP': ('vamos-palencia', 'x-vamos-palencia', 'VP', 'Vamos Palencia', '#7c2d84', '#cbabcd', 'autonomico'),
    'Zsi': ('zamora-si', 'x-zamora-si', 'Zsi', 'Zamora Sí', '#c8102e', '#e99fab', 'autonomico'),
    'VB': ('via-burgalesa', 'x-via-burgalesa', 'VB', 'Vía Burgalesa', '#8c1d40', '#d1a5b3', 'autonomico'),
    'POR MI REGIÓN': ('por-mi-region', 'x-por-mi-region', 'POR MI REGIÓN', 'Por Mi Región', '#0082ca', '#99cde9', 'autonomico'),
    'AHORA CANARIAS-PCPC': ('ahora-canarias-pcpc', 'x-ahora-canarias-pcpc', 'AHORA CANARIAS-PCPC', 'Ahora Canarias - Partido Comunista del Pueblo Canario', '#ed2a24', '#fde4e2', 'autonomico'),
    'EVB': ('estat-valencia-benestar', 'x-estat-valencia-benestar', 'EVB', 'Estat Valencià del Benestar', '#e67e22', '#f5cba7', 'autonomico'),
    'CpM': ('cpm', 'x-cpm', 'CpM', 'Coalición por Melilla', '#009739', '#99d5af', 'autonomico'),
    'JxG': ('juntos-por-granada', 'x-juntos-por-granada', 'JxG', 'Juntos por Granada', '#1b7a43', '#a4cab4', 'autonomico'),
    'EV-PCAS-TC': ('ev-pcas-tc', 'x-ev-pcas-tc', 'EV-PCAS-TC', 'España Vaciada - Partido Castellano - Tierra Comunera', '#7d2948', '#cba9b6', 'autonomico'),
    'Somos Cc': ('somos-caceres', 'x-somos-caceres', 'Somos Cc', 'Somos Cáceres', '#008060', '#99ccbf', 'autonomico'),
    'ALM': ('almerienses', 'x-almerienses', 'ALM', 'Almerienses - Regionalistas pro Almería', '#b81d24', '#e3a5a7', 'autonomico'),
    'Ud.Ca': ('unidad-castellana', 'x-unidad-castellana', 'Ud.Ca', 'Unidad Castellana', '#6d2c91', '#c5abd3', 'autonomico'),
    'GITV': ('palencia-tierra-viva', 'x-palencia-tierra-viva', 'GITV', 'Grupo Independiente Palencia Tierra Viva', '#5c8001', '#becc99', 'autonomico'),
    'EVC': ('entre-veins-catalunya', 'x-entre-veins-catalunya', 'EVC', 'Entre Veïns Catalunya', '#2c6e91', '#abc5d3', 'autonomico'),
    'LB': ('libres', 'x-libres', 'LB', 'Libres', '#2c5f8a', '#abbfd0', 'estatal'),
    'UNIDOS SI': ('unidos-si', 'x-unidos-si', 'UNIDOS SI', 'Unidos por la Solidaridad Internacional', '#1f6f78', '#a5c5c9', 'estatal'),
    '+RDS+': ('rds', 'x-rds', '+RDS+', 'Referéndum Sistema Dinero', '#4a6b5d', '#b7c4be', 'estatal'),
    'CCD': ('ccd', 'x-ccd', 'CCD', 'Coalición de Centro Democrático', '#009fe3', '#99d9f4', 'estatal'),
    'FUERZA CÍVICA': ('fuerza-civica', 'x-fuerza-civica', 'FUERZA CÍVICA', 'Fuerza Cívica', '#5c6b73', '#bec4c7', 'estatal'),
}

EXPECTED_SEATS = {
    'pp': 137,
    'psoe': 121,
    'vox': 33,
    'sumar': 31,
    'erc': 7,
    'junts': 7,
    'bildu': 6,
    'pnv': 5,
    'bng': 1,
    'cc': 1,
    'upn': 1,
}


def col_to_idx(col: str) -> int:
    n = 0
    for ch in col:
        n = n * 26 + (ord(ch) - ord('A') + 1)
    return n


def read_xlsx_rows(path: Path) -> dict[int, dict[int, str]]:
    ns = {'s': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
    with zipfile.ZipFile(path) as zf:
        shared: list[str] = []
        if 'xl/sharedStrings.xml' in zf.namelist():
            root = ET.fromstring(zf.read('xl/sharedStrings.xml'))
            for si in root.findall('s:si', ns):
                shared.append(''.join(t.text or '' for t in si.findall('.//s:t', ns)))
        sheet = ET.fromstring(zf.read('xl/worksheets/sheet1.xml'))
        rows: dict[int, dict[int, str]] = {}
        for row in sheet.findall('.//s:sheetData/s:row', ns):
            r_idx = int(row.attrib['r'])
            cells: dict[int, str] = {}
            for c in row.findall('s:c', ns):
                ref = c.attrib['r']
                col = ''.join(ch for ch in ref if ch.isalpha())
                t = c.attrib.get('t')
                v = c.find('s:v', ns)
                if v is not None and v.text is not None:
                    cells[col_to_idx(col)] = shared[int(v.text)] if t == 's' else v.text
            rows[r_idx] = cells
    return rows


def load_province_names() -> dict[str, str]:
    data = json.loads(PROVINCIAS_PATH.read_text(encoding='utf-8'))
    return {p['codigo']: p['nombre'] for p in data['provincias']}


def main() -> None:
    if not XLSX_PATH.exists():
        raise FileNotFoundError(f'Missing source spreadsheet: {XLSX_PATH}')

    rows = read_xlsx_rows(XLSX_PATH)
    province_names = load_province_names()

    raw_names = rows[4]
    raw_acronyms = rows[5]
    party_cols = sorted(raw_names.keys())
    if len(party_cols) != 59:
        raise ValueError(f'Expected 59 candidacies, found {len(party_cols)}')

    for col in party_cols:
        acr = raw_acronyms[col].strip()
        if acr not in CANDIDACY_MAP:
            raise KeyError(f'Unmapped candidacy acronym in spreadsheet: {acr!r} ({raw_names[col]!r})')

    prov_rows = [r for r in sorted(rows.keys()) if r >= 7 and 2 in rows[r] and rows[r][2].isdigit()]
    if len(prov_rows) != 52:
        raise ValueError(f'Expected 52 provinces, found {len(prov_rows)}')

    areas: list[dict] = []
    presence_provinces: dict[str, set[str]] = {
        CANDIDACY_MAP[raw_acronyms[c].strip()][0]: set() for c in party_cols
    }
    national_votes: Counter[str] = Counter()
    national_seats: Counter[str] = Counter()

    tot_census = 0
    tot_voters = 0
    tot_null = 0
    tot_blank = 0
    tot_cand_votes = 0

    for r in prov_rows:
        row = rows[r]
        code = row[2].strip().zfill(2)
        census = int(float(row[8]))
        voters = int(float(row[11]))
        valid = int(float(row[12]))
        cand_votes = int(float(row[13]))
        blank = int(float(row[14]))
        null_votes = int(float(row[15]))

        parties: list[dict] = []
        area_seats = 0
        area_cand_sum = 0

        for col in party_cols:
            votes = int(float(row.get(col, 0)))
            seats = int(float(row.get(col + 1, 0)))
            if votes <= 0 and seats <= 0:
                continue

            raw_acr = raw_acronyms[col].strip()
            prog_id, res_id, disp_acr, disp_name, color, _light, _ambito = CANDIDACY_MAP[raw_acr]

            presence_provinces[prog_id].add(code)
            national_votes[res_id] += votes
            national_seats[res_id] += seats
            area_seats += seats
            area_cand_sum += votes

            entry: dict = {
                'id': res_id,
                'acronym': disp_acr,
                'name': disp_name,
                'votes': votes,
                'seats': seats,
            }
            if res_id.startswith('x-'):
                entry['color'] = color
            parties.append(entry)

        assert valid == cand_votes + blank, f'{code}: valid != cand + blank'
        assert voters == valid + null_votes, f'{code}: voters != valid + null'
        assert area_cand_sum == cand_votes, f'{code}: party sum {area_cand_sum} != {cand_votes}'

        parties.sort(key=lambda p: (-p['seats'], -p['votes'], p['id']))

        areas.append({
            'code': code,
            'name': province_names[code],
            'seats': area_seats,
            'counted': 100,
            'census': census,
            'voters': voters,
            'null': null_votes,
            'blank': blank,
            'parties': parties,
        })

        tot_census += census
        tot_voters += voters
        tot_null += null_votes
        tot_blank += blank
        tot_cand_votes += cand_votes

    areas.sort(key=lambda a: a['code'])

    total_seats = sum(a['seats'] for a in areas)
    assert total_seats == 350, f'Expected 350 seats, got {total_seats}'
    for pid, expected in EXPECTED_SEATS.items():
        actual = national_seats[pid]
        assert actual == expected, f'Seat mismatch for {pid}: expected {expected}, got {actual}'

    # 1. Write public/2023/generales/resultados/datos/espana.json
    feed = {
        'format': 'electosfera-resultados/1',
        'kind': 'definitivo',
        'updatedAt': '2023-09-01T00:00:00.000Z',
        'counted': 100,
        'areas': areas,
    }
    ESPANA_OUT.parent.mkdir(parents=True, exist_ok=True)
    ESPANA_OUT.write_text(json.dumps(feed, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')

    # 2. Write src/data/2023/generales/presencia.json
    partidos_presencia: dict[str, dict] = {}
    for col in party_cols:
        raw_acr = raw_acronyms[col].strip()
        prog_id, _res_id, _disp_acr, _disp_name, _color, _light, ambito = CANDIDACY_MAP[raw_acr]
        provs = sorted(presence_provinces[prog_id])
        region_counts = Counter(COMUNIDAD_POR_PROVINCIA[p] for p in provs)
        comunidades = sorted(region_counts, key=lambda c: (-region_counts[c], c))
        partidos_presencia[prog_id] = {
            'ambito': ambito,
            'comunidades': comunidades,
            'congreso': provs,
            'senado': [],
        }

    presencia_doc = {
        'comunidadPorProvincia': COMUNIDAD_POR_PROVINCIA,
        'partidos': dict(sorted(partidos_presencia.items())),
    }
    PRESENCIA_OUT.write_text(json.dumps(presencia_doc, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')

    # 3. Create vacio:true stubs for non-main 2023 candidacies (never touch the 12 main files)
    PROGRAMAS_DIR.mkdir(parents=True, exist_ok=True)
    stubs_written = 0
    for col in party_cols:
        raw_acr = raw_acronyms[col].strip()
        prog_id, _res_id, disp_acr, disp_name, color, light_color, ambito = CANDIDACY_MAP[raw_acr]
        if prog_id in MAIN_12_IDS:
            continue
        stub_path = PROGRAMAS_DIR / f'{prog_id}.json'
        stub: dict = {
            'id': prog_id,
            'partido': disp_name,
            'siglas': disp_acr,
            'color': color,
            'colorClaro': light_color,
            'programa': '',
            'subtitulo': 'Programa vacío',
            'elecciones': 'Elecciones generales · 23 de julio de 2023',
            'vacio': True,
            'pdf': '',
            'paginas': 0,
            'unidadMedida': 'medida',
            'unidadMedidas': 'medidas',
            'presentacion': {
                'titulo': '',
                'texto': '',
            },
            'cifras': [],
            'plazos': [],
            'ordenPlazos': [],
            'verbos': [],
            'bloques': [],
            'secciones': [],
            'medidas': [],
        }
        if ambito == 'autonomico':
            stub['comunidad'] = partidos_presencia[prog_id]['comunidades'][0]
        stub_path.write_text(json.dumps(stub, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        stubs_written += 1

    print(f'Provinces: {len(areas)}')
    print(f'Census: {tot_census:,} | Voters: {tot_voters:,} | Valid: {tot_cand_votes + tot_blank:,} | Cand: {tot_cand_votes:,} | Blank: {tot_blank:,} | Null: {tot_null:,}')
    print(f'Total seats: {total_seats}')
    print('Seat winners:', ', '.join(f'{k.upper()} {v}' for k, v in national_seats.most_common() if v > 0))
    print(f'Total candidacies in presencia.json: {len(partidos_presencia)}')
    print(f'Stub program JSONs written (excluding 12 main): {stubs_written}')


if __name__ == '__main__':
    main()
