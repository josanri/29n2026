#!/usr/bin/env python3
"""Import the official Congress results of the general elections of 2016 and 2019 (stdlib only).

Elections (oldest first; each one is compared with the one before it):
  - 20 December 2015 (20D): only the base of the comparison of 26J, which repeated it (no pages).
    `.cache/interior/prov_2015/PROV_02_201512_1.zip`. Podemos and IU ran apart in 20D and together (Unidos Podemos)
    in 26J, so the 20D lists of both count in the family `unidas-podemos`, and Democràcia i Llibertat counts as CDC.
  - `repeticiones/2016/generales`    26 June 2016 (26J)       `.cache/interior/prov_2016/PROV_02_201606_1.zip`
  - `2019/generales` 28 April 2019 (28A)      `.cache/interior/prov_2019/PROV_02_201904_1.zip`
  - `repeticiones/2019/generales` 10 November 2019 (10N)   `.cache/interior/prov_2019/PROV_02_201911_1.xlsx`

For each election it writes, in `src/data/<election>/`:
  - `eleccion.ts`, `congreso.ts`, `senado.ts`, `calendario.ts`, `resultados.ts`: the same shape as 2023.
  - `resultados-previos.json`: the seats and shares of the election before (empty for 2016).
  - `presencia.json`: the regions of the provinces (no candidacy pages yet).
and `public/<election>/generales/resultados/datos/espana.json` (`electosfera-resultados/1`). With the full archives in
`.cache/interior/<yyyymm>/`, `scripts/import_historical_full.py` adds the municipalities, the Senate, the districts and
the turnout of the day. `calendario.ts` is written only when it does not exist: its events are edited by hand.

Party ids are families: a joint list (Unidas Podemos with its regional confluences) is one party. A candidacy with
no seats keeps its own id (`x-...`). Nothing is guessed across elections beyond these families.
"""

from __future__ import annotations

import json
import re
import sys
import unicodedata
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))

from import_2023_results import read_xlsx_rows  # noqa: E402
import sys as _sys; from pathlib import Path as _Path; _sys.path.insert(0, str(_Path(__file__).resolve().parents[1]))
from party_colors import color_of  # noqa: E402

CACHE = ROOT / '.cache' / 'interior'
PROVINCIAS = ROOT / 'src' / 'data' / '2026' / 'generales' / 'provincias.json'

ELECTIONS = [
    {
        'id': None, 'year': 2015, 'date': '2015-12-20', 'longDate': '20 de diciembre de 2015', 'shortName': '20D',
        'zip': CACHE / 'prov_2015' / 'PROV_02_201512_1.zip', 'label': 'diciembre de 2015',
    },
    {
        'id': 'repeticiones/2016/generales', 'year': 2016, 'date': '2016-06-26', 'longDate': '26 de junio de 2016',
        'shortName': '26J', 'zip': CACHE / 'prov_2016' / 'PROV_02_201606_1.zip', 'label': 'junio de 2016', 'ym': '201606',
    },
    {
        'id': '2019/generales', 'year': 2019, 'date': '2019-04-28', 'longDate': '28 de abril de 2019',
        'shortName': '28A', 'zip': CACHE / 'prov_2019' / 'PROV_02_201904_1.zip', 'label': 'abril de 2019', 'ym': '201904',
    },
    {
        'id': 'repeticiones/2019/generales', 'year': 2019, 'date': '2019-11-10', 'longDate': '10 de noviembre de 2019',
        'shortName': '10N', 'xlsx': CACHE / 'prov_2019' / 'PROV_02_201911_1.xlsx', 'label': 'noviembre de 2019', 'ym': '201911',
    },
]

# Colors and names of the families. Colors of the 2023 catalogue are kept when the party ran in 2023.
FAMILIES: dict[str, tuple[str, str, str]] = {
    'psoe': ('PSOE', 'Partido Socialista Obrero Español', '#e30613'),
    'pp': ('PP', 'Partido Popular', '#1d84ce'),
    'vox': ('VOX', 'Vox', '#63be21'),
    'cs': ('Cs', 'Ciudadanos', '#f48f1d'),
    'unidas-podemos': ('UP', 'Unidas Podemos', '#7a2c85'),
    'mas-pais': ('Más País', 'Más País', '#00b7a8'),
    'compromis': ('Compromís', 'Compromís', '#f0861e'),
    'erc': ('ERC', 'Esquerra Republicana de Catalunya', '#ffa51f'),
    'cdc': ('CDC', 'Convergència Democràtica de Catalunya', '#0a4a9e'),
    'junts': ('Junts', 'Junts per Catalunya', '#00a99d'),
    'pnv': ('EAJ-PNV', 'Partido Nacionalista Vasco', '#2e8b57'),
    'bildu': ('EH Bildu', 'Euskal Herria Bildu', '#00c1a2'),
    'bng': ('BNG', 'Bloque Nacionalista Galego', '#5bb5e6'),
    'cc': ('CC', 'Coalición Canaria', '#f4d03f'),
    'upn': ('UPN', 'Navarra Suma', '#1b4a8a'),
    'pacma': ('PACMA', 'Partido Animalista Contra el Maltrato Animal', '#0BEC52'),
    'upyd': ('UPyD', 'Unión, Progreso y Democracia', '#e91e8c'),
    'cup': ('CUP', 'Candidatura d\'Unitat Popular', '#fff200'),
    'prc': ('PRC', 'Partido Regionalista de Cantabria', '#bfcd16'),  # logo before May 2025
    'teruel-existe': ('Teruel Existe', 'Teruel Existe', '#6b7280'),
    'recortes-cero': ('Recortes Cero', 'Recortes Cero', '#00843d'),
    'asg': ('ASG', 'Agrupación Socialista Gomera', '#d21a1a'),
    'ahi': ('AHI', 'Agrupación Herreña Independiente', '#009c4c'),
}
OTHER_COLOR = '#8c8c8c'

# The names a family had in one election, when they are not the names above: the page of an election uses the names
# of that election. Unidos Podemos (2016) became Unidas Podemos in 2019; UPN ran in 2019 inside Navarra Suma (NA+).
ERA_NAMES: dict[str, dict[str, tuple[str, str]]] = {
    'repeticiones/2016/generales': {'unidas-podemos': ('UP', 'Unidos Podemos')},
    '2019/generales': {'upn': ('NA+', 'Navarra Suma'), 'junts': ('JxCat', 'Junts per Catalunya')},
    'repeticiones/2019/generales': {'upn': ('NA+', 'Navarra Suma'), 'junts': ('JxCat', 'Junts per Catalunya')},
}

# The program id of a family, when it is not the family id. A party has the same program id in all the elections
# (the 2023 ids: `eh-bildu`, `eaj-pnv`, `jxcat`), so that its history joins them (`src/lib/party-history.ts`).
# Navarra Suma (UPN, PP and Cs) is a coalition, not UPN: it has an id of its own.
PROGRAM_IDS: dict[str, str] = {'unidas-podemos': 'podemos', 'bildu': 'eh-bildu', 'pnv': 'eaj-pnv', 'junts': 'jxcat'}
ERA_PROGRAM_IDS: dict[str, dict[str, str]] = {
    '2019/generales': {'upn': 'navarra-suma'},
    'repeticiones/2019/generales': {'upn': 'navarra-suma'},
}


def program_id(key: str, election_id: str) -> str:
    """The program id of a party id of the results (`x-` lists use their slug)."""
    if key.startswith('x-'):
        return key[2:]
    return ERA_PROGRAM_IDS.get(election_id, {}).get(key) or PROGRAM_IDS.get(key, key)

# The name of a family in some provinces, when it runs there with another list (`regionalAcronyms`).
CATALONIA = ['08', '17', '25', '43']
GALICIA = ['15', '27', '32', '36']
VALENCIA = ['03', '12', '46']
REGIONAL_ACRONYMS: dict[str, dict[str, dict[str, str]]] = {
    'repeticiones/2016/generales': {
        'psoe': {p: 'PSC' for p in CATALONIA},
        'unidas-podemos': {**{p: 'ECP' for p in CATALONIA}, **{p: 'En Marea' for p in GALICIA}, **{p: 'À la valenciana' for p in VALENCIA}},
    },
    '2019/generales': {
        'psoe': {p: 'PSC' for p in CATALONIA},
        'unidas-podemos': {**{p: 'ECP' for p in CATALONIA}, **{p: 'En Común' for p in GALICIA}},
    },
    'repeticiones/2019/generales': {
        'psoe': {p: 'PSC' for p in CATALONIA},
        'unidas-podemos': {**{p: 'ECP' for p in CATALONIA}, **{p: 'En Común' for p in GALICIA}},
    },
}


def names_of(family: str, election_id: str | None) -> tuple[str, str, str]:
    """(acronym, name, color) of a family in one election."""
    acronym, name, color = FAMILIES[family]
    era = ERA_NAMES.get(election_id or '', {}).get(family)
    return (era[0], era[1], color) if era else (acronym, name, color)


def ascii_upper(text: str) -> str:
    """Upper case without accents, so that «MÁS PAÍS» and «M PAIS» compare well."""
    decomposed = unicodedata.normalize('NFKD', text)
    return ''.join(ch for ch in decomposed if not unicodedata.combining(ch)).upper().strip()


def family_of(label: str) -> str | None:
    """The family id of a candidacy label of the Ministry of the Interior, or `None` for a candidacy of its own."""
    s = ascii_upper(label)
    # Senate lists of the islands: the AHI senator of El Hierro ran with CC in 2016 (CCa-AHI), and the PSOE with
    # Nueva Canarias in Gran Canaria (PSOE-NCa).
    if s in ('AHI', 'A.H.I.', 'CCA-AHI'):
        return 'ahi'
    if s == 'PSOE' or s.startswith('PSOE-') or s.startswith('PSC') or s.endswith('-PSOE') or s.startswith('PSE-EE'):
        return 'psoe'
    if s == 'PP' or s.startswith('PP-') or s == 'UPN-PP':
        return 'pp'
    # 20D 2015 only: Unidad Popular (IU) joined Podemos in Unidos Podemos for 26J; DL was the list of CDC.
    if s.startswith('IU-UPEC'):
        return 'unidas-podemos'
    if s == 'DL':
        return 'cdc'
    if s == 'NOS':
        return 'bng'
    if s == 'ASG':
        return 'asg'
    if s in ('AHI', 'A.H.I.'):
        return 'ahi'
    if s == 'VOX':
        return 'vox'
    if s in ('CS', "C'S") or s.startswith('CIUDADANOS'):
        return 'cs'
    # En Marea ran inside Unidos Podemos in 2016 (PODEMOS-EN MAREA-ANOVA-EU) and alone, without Podemos, in April 2019.
    if s.startswith('PODEMOS') or s.startswith('ECP') or s.startswith('EN COM') \
            or s.startswith('UNIDAS PODEMOS'):
        return 'unidas-podemos'
    if s.startswith('MAS PAIS') or s.startswith('M PAIS') or s.startswith('M PA'):
        return 'mas-pais'
    if s.startswith('MAS COMPROM') or s.startswith('MES COMPROM') or s.startswith('COMPROMIS'):
        return 'compromis'
    if s.startswith('ERC'):
        return 'erc'
    if s == 'CDC':
        return 'cdc'
    if s.startswith('JXCAT'):
        return 'junts'
    if s.startswith('EAJ-PNV'):
        return 'pnv'
    if s.startswith('EH BILDU'):
        return 'bildu'
    if s == 'BNG' or s.startswith('BNG-'):
        return 'bng'
    if s.startswith('CCA-PNC') or s.startswith('CCA-NUEVA') or s.startswith('COALICION CANARIA'):
        return 'cc'
    if s == 'NA+':
        return 'upn'
    if s == 'PACMA':
        return 'pacma'
    if s == 'UPYD':
        return 'upyd'
    if s.startswith('CUP'):
        return 'cup'
    if s == 'PRC':
        return 'prc'
    if 'TERUEL EXISTE' in s:
        return 'teruel-existe'
    if s.startswith('RECORTES CERO'):
        return 'recortes-cero'
    return None


def slug(text: str) -> str:
    s = ascii_upper(text).lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


def ensure_xlsx(election: dict) -> Path:
    """The XLSX of the election. A zip of the cache is unpacked next to it, as the 2023 importer expects."""
    if 'xlsx' in election:
        return election['xlsx']
    zip_path: Path = election['zip']
    xlsx_path = zip_path.with_suffix('.xlsx')
    if not xlsx_path.exists():
        with zipfile.ZipFile(zip_path) as zf:
            names = [n for n in zf.namelist() if n.lower().endswith('.xlsx')]
            if len(names) != 1:
                raise ValueError(f'{zip_path} must hold one XLSX, found {names}')
            xlsx_path.write_bytes(zf.read(names[0]))
    return xlsx_path


def read_election(election: dict) -> dict:
    rows = read_xlsx_rows(ensure_xlsx(election))
    header = rows[5]
    candidacy_columns = sorted(c for c in header if c >= 17 and c % 2 == 1)
    provinces = [r for r in sorted(rows) if r >= 7 and rows[r].get(2, '').strip().isdigit()]

    areas = []
    for r in provinces:
        row = rows[r]
        code = row[2].strip().zfill(2)
        parties = []
        for col in candidacy_columns:
            votes = int(float(row.get(col, '0') or 0))
            seats = int(float(row.get(col + 1, '0') or 0))
            if votes == 0 and seats == 0:
                continue
            label = header[col].strip()
            family = family_of(label)
            parties.append({'label': label, 'family': family, 'votes': votes, 'seats': seats})
        areas.append({
            'code': code,
            'name': row[3].strip(),
            'seats': sum(p['seats'] for p in parties),
            'census': int(float(row[8])),
            'voters': int(float(row[12])),
            'valid': int(float(row[13])),
            'blank': int(float(row[15])),
            'null': int(float(row[16])),
            'parties': parties,
        })
    return {'areas': areas}


def party_key(party: dict) -> str:
    return party['family'] or f"x-{slug(party['label'])}"


# The order of the hemicycle, from the left to the right. A family that is not here goes just before the PP.
HEMICYCLE_ORDER = [
    'cup', 'bildu', 'erc', 'unidas-podemos', 'mas-pais', 'compromis', 'bng', 'psoe', 'asg', 'ahi', 'teruel-existe',
    'prc', 'pnv', 'cdc', 'junts', 'cc', 'cs', 'upn', 'pp', 'vox',
]


def hemicycle_key(family: str) -> float:
    return HEMICYCLE_ORDER.index(family) if family in HEMICYCLE_ORDER else HEMICYCLE_ORDER.index('pp') - 0.5


def resolver(election_id: str):
    """(id, acronym, name, color) of a candidacy label of the Ministry, in the names of this election."""
    def resolve(label: str) -> tuple[str, str, str, str]:
        family = family_of(label)
        if family:
            return (family, *names_of(family, election_id))
        clean = label.strip()
        return (f'x-{slug(clean)}', clean, clean, color_of(slug(clean)))
    return resolve


def merged_parties(parties: list[dict], election_id: str) -> list[dict]:
    """One entry per party of a province: the candidacies of one family (a joint list) add their votes and seats."""
    merged: dict[str, dict] = {}
    for p in parties:
        key = party_key(p)
        if key not in merged:
            name, full, color = names_of(key, election_id) if key in FAMILIES else (p['label'], p['label'], color_of(key))
            merged[key] = {'id': key, 'acronym': name, 'name': full, 'votes': 0, 'seats': 0, 'color': color}
        merged[key]['votes'] += p['votes']
        merged[key]['seats'] += p['seats']
    return sorted(merged.values(), key=lambda entry: -entry['votes'])


def aggregate(areas: list[dict]) -> dict:
    """Votes and seats per party id, in Spain."""
    spain_votes: dict[str, int] = {}
    spain_seats: dict[str, int] = {}
    valid_spain = 0
    for area in areas:
        valid_spain += area['valid']
        for p in area['parties']:
            key = party_key(p)
            spain_votes[key] = spain_votes.get(key, 0) + p['votes']
            spain_seats[key] = spain_seats.get(key, 0) + p['seats']
    return {'votes': spain_votes, 'seats': spain_seats, 'valid': valid_spain}


def province_seats(areas: list[dict]) -> dict[str, dict[str, int]]:
    result: dict[str, dict[str, int]] = {}
    for area in areas:
        won: dict[str, int] = {}
        for p in area['parties']:
            if p['seats'] > 0:
                key = party_key(p)
                won[key] = won.get(key, 0) + p['seats']
        result[area['code']] = dict(sorted(won.items(), key=lambda kv: -kv[1]))
    return result


def province_shares(areas: list[dict]) -> dict[str, dict[str, float]]:
    result: dict[str, dict[str, float]] = {}
    for area in areas:
        votes: dict[str, int] = {}
        for p in area['parties']:
            key = party_key(p)
            votes[key] = votes.get(key, 0) + p['votes']
        result[area['code']] = {k: round(v / area['valid'] * 100, 2) for k, v in sorted(votes.items(), key=lambda kv: -kv[1]) if v > 0}
    return result


def ts_string(value: str) -> str:
    return "'" + value.replace('\\', '\\\\').replace("'", "\\'") + "'"


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8')


# State-wide parties with lists in fewer than 26 provinces.
STATE_WIDE = {
    'ccd', 'contigo', 'dn', 'eb', 'fe-de-las-jons', 'i-fem', 'izqp', 'mas-pais', 'p-lib',
    'pact', 'pcoe', 'pcpe', 'pdsje', 'ph', 'pum-j', 'sain', 'verdes', 'x-la-izquierda',
}


def presence(areas: list[dict], senate_feed: Path, regions: dict[str, str], election_id: str) -> dict:
    """The provinces where each party had a list, keyed by the id of its program (`presencia.json`)."""
    congress: dict[str, set[str]] = {}
    for area in areas:
        for p in area['parties']:
            if p['votes'] > 0:
                congress.setdefault(party_key(p), set()).add(area['code'])
    senate: dict[str, set[str]] = {}
    if senate_feed.exists():
        for area in json.loads(senate_feed.read_text(encoding='utf-8'))['areas']:
            for c in area['candidates']:
                senate.setdefault(c['partyId'], set()).add(area['province'])
    parties = {}
    for family in sorted(set(congress) | set(senate)):
        provinces = sorted(congress.get(family, set()) | senate.get(family, set()))
        counts: dict[str, int] = {}
        for code in provinces:
            counts[regions[code]] = counts.get(regions[code], 0) + 1
        parties[program_id(family, election_id)] = {
            'ambito': 'estatal' if len(provinces) >= 26 or program_id(family, election_id) in STATE_WIDE else 'autonomico',
            'comunidades': sorted(counts, key=lambda r: (-counts[r], r)),
            'congreso': sorted(congress.get(family, set())),
            'senado': sorted(senate.get(family, set())),
        }
    return {'comunidadPorProvincia': regions, 'partidos': parties}


def light_color(color: str) -> str:
    """The color mixed with 75 % of white: the `colorClaro` of a program."""
    r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
    return '#' + ''.join(f'{round(c + (255 - c) * 0.75):02x}' for c in (r, g, b))


def write_empty_programs(folder: Path, election_id: str, election: dict, areas: list[dict], long_names: dict[str, str], presence_of: dict) -> None:
    """An empty program (`vacio`) for each candidacy of the Congress that has no program file, as in 23J: its page
    shows its results. A file with an analysed program is kept: other scripts write those."""
    seen: dict[str, str] = {}
    for area in areas:
        for p in area['parties']:
            if p['votes'] > 0:
                seen.setdefault(party_key(p), p['label'])
    out = folder / 'programas'
    out.mkdir(parents=True, exist_ok=True)
    written = 0
    for key, label in seen.items():
        pid = program_id(key, election_id)
        path = out / f'{pid}.json'
        if path.exists() and not json.loads(path.read_text(encoding='utf-8')).get('vacio'):
            continue
        if key in FAMILIES:
            acronym, name, color = names_of(key, election_id)
        else:
            acronym = label.strip()
            name = long_names.get(ascii_upper(acronym), acronym)
            color = color_of(pid)
        info = presence_of.get(pid, {})
        doc = {
            'id': pid, 'partido': name, 'siglas': acronym, 'color': color, 'colorClaro': light_color(color),
            'programa': '', 'subtitulo': 'Programa vacío', 'elecciones': f"Elecciones generales · {election['longDate']}",
            'vacio': True, 'pdf': '', 'paginas': 0, 'unidadMedida': 'medida', 'unidadMedidas': 'medidas',
            'presentacion': {'titulo': '', 'texto': ''}, 'cifras': [], 'plazos': [], 'ordenPlazos': [], 'verbos': [],
            'bloques': [], 'secciones': [], 'medidas': [],
        }
        if info.get('ambito') == 'autonomico' and info.get('comunidades'):
            doc['comunidad'] = info['comunidades'][0]
        path.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        written += 1
    print(f'   {written} empty programs')


SENATE_ISLANDS_TS = """const ISLANDS: SenateConstituency[] = [
  { code: 'mallorca', name: 'Mallorca', province: '07', seats: 3, share: 0.77 },
  { code: 'menorca', name: 'Menorca', province: '07', seats: 1, share: 0.085 },
  { code: 'eivissa-formentera', name: 'Eivissa-Formentera', province: '07', seats: 1, share: 0.145, aliases: ['Ibiza-Formentera', 'Eivissa i Formentera'] },
  { code: 'gran-canaria', name: 'Gran Canaria', province: '35', seats: 3, share: 0.76 },
  { code: 'lanzarote', name: 'Lanzarote', province: '35', seats: 1, share: 0.14 },
  { code: 'fuerteventura', name: 'Fuerteventura', province: '35', seats: 1, share: 0.1 },
  { code: 'tenerife', name: 'Tenerife', province: '38', seats: 3, share: 0.89 },
  { code: 'la-palma', name: 'La Palma', province: '38', seats: 1, share: 0.08 },
  { code: 'la-gomera', name: 'La Gomera', province: '38', seats: 1, share: 0.02 },
  { code: 'el-hierro', name: 'El Hierro', province: '38', seats: 1, share: 0.01 },
];
const ISLAND_PROVINCES = new Set(ISLANDS.map((island) => island.province));"""


def main() -> None:
    from import_historical_full import import_full  # noqa: PLC0415

    provinces = {p['codigo']: p['nombre'] for p in json.loads(PROVINCIAS.read_text(encoding='utf-8'))['provincias']}
    regions = json.loads((ROOT / 'src' / 'data' / '2023' / 'generales' / 'presencia.json').read_text(encoding='utf-8'))['comunidadPorProvincia']
    previous: dict | None = None
    previous_election: dict | None = None
    for election in ELECTIONS:
        data = read_election(election)
        areas = data['areas']
        if len(areas) != 52 or sum(a['seats'] for a in areas) != 350:
            raise ValueError(f"{election['shortName']}: expected 52 provinces and 350 seats")
        totals = aggregate(areas)
        seats_by_family = totals['seats']
        seats_total = sum(seats_by_family.values())
        if seats_total != 350:
            raise ValueError(f"{election['shortName']}: seats by party add to {seats_total}")
        seats_province = province_seats(areas)
        shares_province = province_shares(areas)
        spain_shares = {k: round(v / totals['valid'] * 100, 2) for k, v in sorted(totals['votes'].items(), key=lambda kv: -kv[1]) if v > 0}

        eid = election['id']
        if eid is None:
            # 20D 2015: only the base of the comparison of 26J.
            previous = {'seats': seats_province, 'shares': shares_province, 'spain': spain_shares, 'partySeats': seats_by_family, 'senate': {}}
            previous_election = {'shortName': election['shortName'], 'label': election['label']}
            print(f"{election['shortName']} (base): {dict((k, v) for k, v in seats_by_family.items() if v)}")
            continue

        folder = ROOT / 'src' / 'data' / eid
        public = ROOT / 'public' / eid / 'resultados' / 'datos'
        ran = sorted([k for k, v in seats_by_family.items() if v > 0], key=hemicycle_key)
        unknown = [k for k in ran if k not in FAMILIES]
        if unknown:
            raise ValueError(f'{eid}: parties with seats and no family: {unknown}')

        espana = {
            'format': 'electosfera-resultados/1',
            'kind': 'definitivo',
            'updatedAt': election['date'] + 'T00:00:00.000Z',
            'counted': 100,
            'areas': [
                {
                    'code': a['code'],
                    'name': provinces.get(a['code'], a['name']),
                    'seats': a['seats'],
                    'counted': 100,
                    'census': a['census'],
                    'voters': a['voters'],
                    'null': a['null'],
                    'blank': a['blank'],
                    'parties': merged_parties(a['parties'], eid),
                }
                for a in areas
            ],
        }
        write(public / 'espana.json', json.dumps(espana, ensure_ascii=False, indent=1) + '\n')

        # The municipalities, the Senate, the districts and the turnout, from the full archives.
        full = import_full(election['ym'], public, election['date'] + 'T00:00:00.000Z', resolver(eid), provinces)
        senate_elected: dict[str, int] = dict(full['senateElected'])
        senate_unknown = [k for k in senate_elected if k.startswith('x-')]
        if senate_unknown:
            raise ValueError(f'{eid}: senators of candidacies with no family: {senate_unknown}')

        prev = previous or {}
        write(folder / 'resultados-previos.json', json.dumps({
            'seats': prev.get('seats', {}),
            'shares': prev.get('shares', {}),
            'spainShares': prev.get('spain', {}),
            'partySeats': prev.get('partySeats', {}),
            'senateSeats': prev.get('senate', {}),
        }, ensure_ascii=False, indent=1) + '\n')
        party_presence = presence(areas, public / 'senado.json', regions, eid)
        write(folder / 'presencia.json', json.dumps(party_presence, ensure_ascii=False, indent=1) + '\n')
        write_empty_programs(folder, eid, election, areas, full['longNames'], party_presence['partidos'])

        prev_short = previous_election['shortName'] if previous_election else ''
        prev_label = previous_election['label'] if previous_election else ''

        def program(k: str) -> str:
            return program_id(k, eid)

        write(folder / 'eleccion.ts', f"""import type {{ ElectionInfo }} from '@/lib/election-data';

/** The election of this folder. The interface and the texts of the site take its names from here. */
export const election = {{
  id: '{eid}',
  year: {election['year']},
  kind: 'generales',
  place: 'España',
  shortName: '{election['shortName']}',
  name: 'Elecciones generales',
  date: '{election['date']}',
  longDate: '{election['longDate']}',
  sections: ['generales'],
}} as const satisfies ElectionInfo;

/** «Elecciones generales · {election['longDate']}». */
export const electionLabel = `${{election.name}} · ${{election.longDate}}`;
""")

        groups = []
        for k in ran:
            name, full_name, color = names_of(k, eid)
            s = seats_by_family[k]
            groups.append(
                f"  {{ id: {ts_string(k)}, acronym: {ts_string(name)}, name: {ts_string(full_name)}, seatsNow: {s}, "
                f"seats2023: {s}, color: {ts_string(color)}, programId: {ts_string(program(k))} }},"
            )
        write(folder / 'congreso.ts', f"""/**
 * Groups of the Congress of Deputies elected on {election['longDate']} ({election['shortName']}). Seats come from the
 * results of the Ministry of the Interior: the lists of one family add their seats (PSC with the PSOE, the confluences
 * with Podemos). The names are the names of that election. The order is the hemicycle, from the left to the right.
 * Generated by `scripts/import_historical_generales.py`.
 */
import type {{ CongressGroup }} from '@/lib/election-data';

export const CONGRESS_SEATS = 350;
export const ABSOLUTE_MAJORITY = 176;

export const congressGroups: CongressGroup[] = [
{chr(10).join(groups)}
];
""")

        senate_groups = []
        for k in sorted(senate_elected, key=hemicycle_key):
            name, full_name, color = names_of(k, eid)
            s = senate_elected[k]
            senate_groups.append(
                f"  {{ id: {ts_string(k)}, acronym: {ts_string(name)}, name: {ts_string(full_name)}, seatsNow: {s}, "
                f"seats2023: {s}, seatsAutonomous: 0, color: {ts_string(color)}, programId: {ts_string(program(k))} }},"
            )
        senate_summary = ', '.join(f'{names_of(k, eid)[0]} {v}' for k, v in sorted(senate_elected.items(), key=lambda kv: -kv[1]))
        write(folder / 'senado.ts', f"""/**
 * The senators elected on {election['longDate']} ({election['shortName']}): 208 in 59 constituencies, from the
 * results of the Ministry of the Interior (`03_{election['ym']}_1.xlsx`: the most voted candidates of each
 * constituency): {senate_summary}.
 *
 * The other 58 senators are designated by the regional parliaments (art. 69.5 CE) on their own calendar, and the
 * sources do not agree on their party at the start of this legislature. The groups hold only the 208 elected ones
 * (`seatsAutonomous` is 0), and the pages say so. Generated by `scripts/import_historical_generales.py`.
 */
import type {{ SenateGroup }} from '@/lib/election-data';

export const SENATE_SEATS = 266;
export const SENATE_ELECTED_SEATS = 208;
export const SENATE_AUTONOMOUS_SEATS = 58;
export const SENATE_ABSOLUTE_MAJORITY = 134;
export const SENATE_THREE_FIFTHS = 160;
export const SENATE_TWO_THIRDS = 178;

export const senateGroups: SenateGroup[] = [
{chr(10).join(senate_groups)}
];
""")

        calendar_path = folder / 'calendario.ts'
        if not calendar_path.exists():
            write(calendar_path, f"""/**
 * Calendar of the general election of {election['longDate']}.
 */
import type {{ CalendarEvent, ScheduleItem }} from '@/lib/election-data';

export const OFFICIAL_SITE = 'https://infoelectoral.interior.gob.es/es/elecciones-celebradas/area-de-descargas/';
export const OFFICIAL_RESULTS_SITE = 'https://infoelectoral.interior.gob.es/es/elecciones-celebradas/area-de-descargas/';
export const ELECTION_DAY_SCHEDULE: ScheduleItem[] = [];
export const OFFICIAL_EMAIL = 'infoelectoral@interior.es';
export const ELECTION_DATE = '{election['date']}';
export const calendarEvents: CalendarEvent[] = [];
""")

        parties_ts = []
        regional = REGIONAL_ACRONYMS.get(eid, {})
        listed = ran + [k for k in sorted(senate_elected, key=hemicycle_key) if k not in ran]
        for k in listed:
            name, full_name, color = names_of(k, eid)
            prev_s = prev.get('partySeats', {}).get(k, 0)
            prev_senate = prev.get('senate', {}).get(k, 0)
            parties_ts.append(
                f"  {{\n    id: {ts_string(k)},\n    acronym: {ts_string(name)},\n    name: {ts_string(full_name)},\n"
                f"    color: {ts_string(color)},\n    seats2023: {prev_s},\n    seatsPrevious: {prev_s},\n"
                f"    senateSeatsPrevious: {prev_senate},\n    aliases: [],\n    programId: {ts_string(program(k))},\n  }},"
            )
        constituency_seats = {code: sum(v.values()) for code, v in seats_province.items()}
        merged_note = (
            '\n * In 20D 2015 Podemos (with its confluences) and IU ran apart: both count in Unidos Podemos, and Democràcia i'
            '\n * Llibertat counts as CDC.' if prev_short == '20D' else ''
        )
        write(folder / 'resultados.ts', f"""/**
 * Official results of the general election of {election['longDate']} ({election['shortName']}).
 * Source: Ministerio del Interior (`PROV_02` Congress by constituency, `02_{election['ym']}_1` by municipality,
 * `03_{election['ym']}_1` Senate, `02{election['ym']}_MESA` districts and turnout), with
 * `scripts/import_historical_generales.py`.
 */
import previous from './resultados-previos.json';
import {{ OFFICIAL_RESULTS_SITE }} from './calendario.ts';
import type {{ ResultsStatus, ResultsParty, SenateConstituency }} from '@/lib/election-data';

export const resultsConfig = {{
  status: 'definitivo' as ResultsStatus,
  opensAt: '{election['date']}T20:00:00+02:00',
  /** Results by constituency, in the path of the election. */
  feedUrl: '/resultados/datos/espana.json',
  /** The candidates of the 59 Senate constituencies. */
  senateFeedUrl: '/resultados/datos/senado.json',
  /** Results by municipality of a province: `{{provincia}}` is its two-digit INE code. */
  municipalFeedUrl: '/resultados/datos/municipios-{{provincia}}.json',
  /** Results by district of the big cities: `{{municipio}}` is its five-digit INE code. */
  districtFeedUrl: '/resultados/datos/distritos-{{municipio}}.json',
  districtMapUrl: '/mapas/distritos/{{municipio}}.json',
  districtTowns: ['08019', '28079', '29067', '41091', '46250', '48020', '50297'],
  /** The turnout of the day: the updates of 14:00 and 18:00, and the count. */
  turnoutFeedUrl: '/resultados/datos/participacion.json',
  turnoutTownsFeedUrl: '/resultados/datos/participacion-{{provincia}}.json',
  municipalMapUrl: '/mapas/municipios/{{provincia}}.json',
  refreshSeconds: 60,
  source: {{ name: 'Ministerio del Interior', url: OFFICIAL_RESULTS_SITE }},
}} as const;

/** Seats of each constituency in the Congress (INE code of the province). The sum is 350. */
export const constituencySeats: Record<string, number> = {json.dumps(constituency_seats, sort_keys=True)};

/** The name of a party in some constituencies, when it runs there with another list. */
export const regionalAcronyms: Record<string, Record<string, string>> = {json.dumps(regional, ensure_ascii=False, sort_keys=True)};

/**
 * The previous general election ({prev_label or 'none'}) is the base of the comparison.{merged_note}
 */
export const previousElection = {{ year: '{prev_short}', label: '{prev_label}' }} as const;
export const constituencySeatsPrevious: Record<string, Record<string, number>> = previous.seats;
export const constituencySharesPrevious: Record<string, Record<string, number>> = previous.shares;
export const spainSharesPrevious: Record<string, number> = previous.spainShares;

/** The 59 Senate constituencies (LOREG, art. 165): 47 provinces with 4, Ceuta and Melilla with 2 and 10 islands. */
{SENATE_ISLANDS_TS}

export const senateConstituencies: SenateConstituency[] = [
  ...Object.keys(constituencySeats)
    .filter((code) => !ISLAND_PROVINCES.has(code))
    .map((code) => ({{ code, name: code, province: code, seats: code === '51' || code === '52' ? 2 : 4 }})),
  ...ISLANDS,
];

/** The senators elected directly: 208. */
export const senateElectedSeats = senateConstituencies.reduce((sum, constituency) => sum + constituency.seats, 0);

/** The families with deputies or senators, in the order of the hemicycle. */
export const resultsParties: ResultsParty[] = [
{chr(10).join(parties_ts)}
];

export const OTHER_PARTY_COLOR = '{OTHER_COLOR}';
""")

        previous = {'seats': seats_province, 'shares': shares_province, 'spain': spain_shares, 'partySeats': seats_by_family, 'senate': senate_elected}
        previous_election = {'shortName': election['shortName'], 'label': election['label']}
        print(f"{eid}: Congress {dict((k, seats_by_family[k]) for k in ran)}")
        print(f"   Senate {senate_elected}; {full['towns']} towns; turnout {[u['turnout'] for u in full['turnout']]}")


if __name__ == '__main__':
    main()
