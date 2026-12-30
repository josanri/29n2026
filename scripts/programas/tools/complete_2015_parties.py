#!/usr/bin/env python3
"""Write the parties of 20D 2015 that have no program: `presencia.json` and an empty program for each one.

    python scripts/complete_2015_parties.py

`import_historical_generales.py` imported 20D 2015 only as the base of the comparison of 26J, so 2015 had no
`presencia.json` parties and no empty programs, and its pages showed 3 parties (the analysed programs) out of 53.
This script does for 2015 what that script does for 26J, 28A and 10N, from the files that 2015 already has:

- The Congress: `public/2015/generales/resultados/datos/espana.json` (the party ids, acronyms and provinces).
- The Senate and the full names: `public/2015/generales/datos-electorales/candidaturas.json` (the BOE lists). A Senate
  list belongs to the party whose Congress list in the same province has the same name. A party that ran only for
  the Senate gets no program, as in 26J.

A program file with an analysed program (`vacio` false) is kept. The id of a program is the id of its party in the
results without `x-`, as in `import_historical_generales.py`, except in `PROGRAM_IDS_2015`: the results of 2015 cut
the acronyms at 11 letters («RECORTES CE»), and the party keeps the id it has in 26J and later («recortes-cero»), so
that its history joins the elections. Each empty program lists the id of its results in `resultados`.
"""

from __future__ import annotations

# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts'))
sys.path.insert(0, str(ROOT / 'scripts' / 'resultados'))

from import_historical_generales import OTHER_COLOR, light_color, program_id  # noqa: E402
import sys as _sys; from pathlib import Path as _Path; _sys.path.insert(0, str(_Path(__file__).resolve().parents[2]))
from party_colors import color_of  # noqa: E402

ELECTION_ID = '2015/generales'
LONG_DATE = '20 de diciembre de 2015'
FOLDER = ROOT / 'src' / 'data' / '2015' / 'generales'
RESULTS = ROOT / 'public' / '2015' / 'generales' / 'resultados' / 'datos' / 'espana.json'
CANDIDACIES = ROOT / 'public' / '2015' / 'generales' / 'datos-electorales' / 'candidaturas.json'
REGIONS = ROOT / 'src' / 'data' / '2023' / 'generales' / 'presencia.json'

# The lists of a family in the BOE, by their name: the results join them in one party id.
FAMILY_NAMES: dict[str, str] = {
    'pp': r'PARTIDO POPULAR|PARTIT POPULAR',
    'psoe': r'SOCIALIST',
    'unidas-podemos': r'PODEMOS|EN COMU PODEM|EN MAREA',
    'cs': r'CIUDADANOS.{0,3}PARTIDO DE LA CIUDADANIA|CIUTADANS',
    'iu': r'UNIDAD POPULAR|UNITAT POPULAR',
    'erc': r'ESQUERRA REPUBLICANA',
    'cdc': r'DEMOCRACIA I LLIBERTAT',
    'pnv': r'EUZKO ALDERDI',
    'bildu': r'EUSKAL HERRIA BILDU',
    'pacma': r'ANIMALISTA',
    'upyd': r'UNION PROGRESO Y DEMOCRACIA',
    'cc': r'COALICION CANARIA',
    'bng': r'^NOS-CANDIDATURA GALEGA',
    'vox': r'^VOX',
    'gbai': r'^GEROA BAI',
}

# The names of a list whose BOE names differ by region: «EZKERRA-X LA IZQUIERDA» (Navarra), «X LA IZQUIERDA-LOS
# VERDES» (Madrid) and «X A ESQUERDA» (Ourense) are one list in the results («X LA IZQUIE»).
NAMES: dict[str, tuple[str, str]] = {
    'x-x-la-izquie': ('X LA IZQUIERDA', 'X la Izquierda'),
}

# The id of a 2015 party in later elections, or a full id for an acronym the results cut: results id -> program id.
PROGRAM_IDS_2015: dict[str, str] = {
    'x-recortes-ce': 'recortes-cero',
    'x-centro-mode': 'centro-moderado',
    'x-fe-de-las-j': 'fe-de-las-jons',
    'x-ifem': 'i-fem',
    'x-independien': 'independientes-fia',
    'x-canarias-de': 'canarias-decide',
    'x-x-la-izquie': 'x-la-izquierda',
}


def program_id_2015(pid: str) -> str:
    return PROGRAM_IDS_2015.get(pid) or program_id(pid, ELECTION_ID)


def plain(text: str) -> str:
    """Upper case without accents and with one space: «Unió Democràtica» and «UNIO DEMOCRATICA» compare well."""
    text = unicodedata.normalize('NFD', text)
    text = ''.join(c for c in text if unicodedata.category(c) != 'Mn')
    return ' '.join(text.upper().replace('’', "'").split())


def letters(text: str) -> str:
    return re.sub(r'[^A-Z0-9+]', '', plain(text))


def split_name(text: str) -> tuple[str, str]:
    """(name, acronym) of a BOE list: «PARTIDO HUMANISTA (PH)» gives («PARTIDO HUMANISTA», «PH»)."""
    match = re.match(r'^(.*?)\s*\(([^()]*)\)\s*$', text.strip())
    if not match:
        return text.strip(), ''
    return match.group(1).strip(), match.group(2).strip()


def title_case(text: str) -> str:
    """«PARTIDO HUMANISTA» reads better as «Partido Humanista»; a name with lower case letters is kept."""
    if not text.isupper():
        return text
    small = {'de', 'del', 'la', 'las', 'los', 'el', 'y', 'e', 'i', 'o', 'en', 'con', 'por', 'a', 'da', 'dos', 'dels'}
    words = text.lower().split(' ')
    words = [w if i > 0 and w in small else w[:1].upper() + w[1:] for i, w in enumerate(words)]
    # «RECORTES CERO-GRUPO VERDE»: the word after a hyphen starts with a capital letter too.
    return re.sub(r'-(\w)', lambda m: '-' + m.group(1).upper(), ' '.join(words))


def party_of(name: str, area_parties: list[dict]) -> str | None:
    """The id of the results party of one Congress list of the BOE, in its province."""
    full = plain(name)
    ids = {p['id'] for p in area_parties}
    for family, pattern in FAMILY_NAMES.items():
        if family in ids and re.search(pattern, full):
            return family
    _, acronym = split_name(name)
    keys = [letters(acronym), letters(split_name(name)[0])]
    for p in area_parties:
        if not p['id'].startswith('x-'):
            continue
        short = letters(p['acronym'])
        if len(short) >= 2 and any(k.startswith(short) or (len(short) >= 4 and short in k) for k in keys if k):
            return p['id']
    return None


# State-wide parties with lists in fewer than 26 provinces.
STATE_WIDE = {
    'ccd', 'contigo', 'dn', 'eb', 'fe-de-las-jons', 'i-fem', 'izqp', 'mas-pais', 'p-lib',
    'pact', 'pcoe', 'pcpe', 'pdsje', 'ph', 'pum-j', 'sain', 'verdes', 'x-la-izquierda',
}


def main() -> None:
    regions: dict[str, str] = json.loads(REGIONS.read_text(encoding='utf-8'))['comunidadPorProvincia']
    results = json.loads(RESULTS.read_text(encoding='utf-8'))
    boe = json.loads(CANDIDACIES.read_text(encoding='utf-8'))['provincias']
    area_by_code = {a['code']: a for a in results['areas']}

    congress: dict[str, set[str]] = {}
    senate: dict[str, set[str]] = {}
    label: dict[str, dict] = {}
    names: dict[str, list[str]] = {}
    unmatched: list[str] = []
    for a in results['areas']:
        for p in a['parties']:
            if p['votes'] > 0:
                congress.setdefault(p['id'], set()).add(a['code'])
                label.setdefault(p['id'], p)

    for province in boe:
        code = province['codigo']
        area = area_by_code.get(code)
        if area is None:
            continue
        lists = province['candidaturas']
        by_name: dict[str, str] = {}
        for c in lists:
            if c['camara'] != 'Congreso':
                continue
            pid = party_of(c['partido'], area['parties'])
            if pid is None:
                unmatched.append(f"{code} Congreso: {c['partido']}")
                continue
            by_name[plain(c['partido'])] = pid
            names.setdefault(pid, []).append(c['partido'])
        for c in lists:
            if c['camara'] != 'Senado':
                continue
            pid = by_name.get(plain(c['partido'])) or party_of(c['partido'], area['parties'])
            if pid is not None:
                senate.setdefault(pid, set()).add(code)

    parties = {}
    for pid in sorted(congress):
        provinces = sorted(congress[pid] | senate.get(pid, set()))
        counts: dict[str, int] = {}
        for code in provinces:
            counts[regions[code]] = counts.get(regions[code], 0) + 1
        parties[program_id_2015(pid)] = {
            'ambito': 'estatal' if len(provinces) >= 26 or program_id_2015(pid) in STATE_WIDE else 'autonomico',
            'comunidades': sorted(counts, key=lambda r: (-counts[r], r)),
            'congreso': sorted(congress[pid]),
            'senado': sorted(senate.get(pid, set())),
        }

    presence_path = FOLDER / 'presencia.json'
    presence = json.loads(presence_path.read_text(encoding='utf-8'))
    presence['partidos'] = parties
    presence_path.write_text(json.dumps(presence, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')

    out = FOLDER / 'programas'
    written = 0
    for pid, party in label.items():
        program = program_id_2015(pid)
        path = out / f'{program}.json'
        old = out / f'{program_id(pid, ELECTION_ID)}.json'
        if old != path and old.exists():
            old.unlink()
        if path.exists() and not json.loads(path.read_text(encoding='utf-8')).get('vacio'):
            continue
        if pid in NAMES:
            acronym, name = NAMES[pid]
            color = color_of(program)
        elif pid.startswith('x-') and names.get(pid):
            # The most common BOE name of the list: the results cut the acronyms at 11 letters («RECORTES CE»).
            common = max(set(names[pid]), key=names[pid].count)
            long_name, acronym = split_name(common)
            name = title_case(long_name)
            acronym = acronym or party['acronym']
            color = color_of(program)
        else:
            name, acronym, color = party['name'], party['acronym'], party.get('color') or color_of(program)
        doc = {
            'id': program, 'partido': name, 'siglas': acronym, 'color': color, 'colorClaro': light_color(color),
            'programa': '', 'subtitulo': 'Programa vacío', 'elecciones': f'Elecciones generales · {LONG_DATE}',
            'vacio': True, 'pdf': '', 'paginas': 0, 'unidadMedida': 'medida', 'unidadMedidas': 'medidas',
            'presentacion': {'titulo': '', 'texto': ''}, 'cifras': [], 'plazos': [], 'ordenPlazos': [], 'verbos': [],
            'bloques': [], 'secciones': [], 'medidas': [],
        }
        # The id of its lists in the results: a short acronym («DN», «PT») or a cut one does not match by its text.
        doc['resultados'] = [pid]
        info = parties[program]
        if info['ambito'] == 'autonomico' and info['comunidades']:
            doc['comunidad'] = info['comunidades'][0]
        path.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        written += 1

    print(f'presencia: {len(parties)} partidos; {written} programas vacíos')
    for line in unmatched:
        print(f'   sin partido en los resultados: {line}')


if __name__ == '__main__':
    main()
