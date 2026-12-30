"""PSE-EE, Basque Parliament 2024.

    python scripts/extract_pse_pv_2024.py PDF .../programas/psoe.json [--depurar FILE]

A title in Brandon Bold 30 opens a block and one in Brandon Black 12 a section. The proposals are the points of the
lists («•»).
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re

from regional_basque import KEYWORDS, NOUNS, TERRITORIES, head
from regional_generic import main

state = {'page': 0, 'y': 0}


def heading(row):
    text, size, font = row['text'], row['size'], row['font']
    if row['y'] < 45 or row['y'] > 790:
        return 'ignore', text
    if size >= 24:
        wrapped = state['page'] == row['page'] and 0 < row['y'] - state['y'] < 45
        state.update(page=row['page'], y=row['y'])
        return ('more' if wrapped else 'block'), text
    if 'Black' in font and not text.startswith('•'):
        wrapped = state.get('black') and state['black'][0] == row['page'] and 0 < row['y'] - state['black'][1] < 20
        state['black'] = (row['page'], row['y'])
        if wrapped:
            return 'more', text.rstrip('.:')
        return 'section', re.sub(r'^\d{1,2}\.\s*', '', text).rstrip('.:')
    return None


def mark(row):
    return row['text'].lstrip('• ') if row['text'].startswith('•') else None


FIXED = {'Trastornos de la Conducta Alimentaria': 'sanidad', 'Seguridad y Salud': 'empleo',
         'Unas políticas de bienestar': 'social', 'Una economía innovadora': 'empleo'}


def overrides(measures, sections):
    found = {}
    for number, measure in enumerate(measures, 1):
        for start, category in FIXED.items():
            if sections[measure['section']]['title'].startswith(start):
                found[number] = category
    return found


CONFIG = {
    'overrides': overrides,
    'pages': (5, 140), 'heading': heading, 'mark': mark, 'keywords': KEYWORDS, 'territories': TERRITORIES,
    'nouns': NOUNS, 'follows': lambda row, first: row['x'] > first['x'] + 5,
    'head': head('psoe', 'PSE-EE (PSOE)', 'PSE-EE', '#e30613', '#f7b4b8', 'Cambia el guion',
                 'pse-ee-cambia-el-guion-2024.pdf',
                 'https://www.cambiaelguion.eus/wp-content/uploads/2024/03/2024-PSOE-programa-electoral-autonomicas.pdf',
                 '2024-03-14', 'El PDF viene de la web de campaña del partido (cambiaelguion.eus).'),
}
CONFIG['head']['unidadMedida'], CONFIG['head']['unidadMedidas'] = 'propuesta', 'propuestas'

DATA = {
    'figures': [
        ('90 %', 'de continuidad', 'del profesorado en cada centro público', 'continuidad del profesorado de cada centro público hasta un 90%'),
        ('100 %', 'de escolarización', 'oferta pública a partir de los 2 años', 'escolarización del 100% a partir de los 2 años'),
        ('5 %', 'de mejora', 'en las competencias básicas', 'Mejorar un 5% en las competencias básicas'),
    ],
    'deadlines': [
        ('2030', 'neutralidad en carbono', 'ser neutras en carbono en 2030'),
        ('2040', 'región europea líder en innovación', 'Conseguir en innovación para 2040'),
    ],
    'repeals': [
    ],
}
CONFIG.update(DATA)

if __name__ == '__main__':
    main(CONFIG)
