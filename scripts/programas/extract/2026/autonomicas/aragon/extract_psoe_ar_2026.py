"""PSOE, Cortes of Aragón 2026.

    python scripts/extract_psoe_ar_2026.py PDF .../programas/psoe.json [--depurar FILE]

A title in Larken ExtraBold 72 opens a block and one in Larken Bold 14 a section. A measure starts with a keycap sign
(EmojiOne font) and its first sentence is its title.
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re

from regional_basque import KEYWORDS
from regional_generic import main

state = {'page': 0}


def heading(row):
    text, size, font = row['text'], row['size'], row['font']
    if row['y'] < 60 or row['y'] > 790:
        return 'ignore', text
    if size >= 100:
        return 'ignore', text
    if size >= 60:
        wrapped = state['page'] == row['page']
        state['page'] = row['page']
        return ('more' if wrapped else 'block'), text
    if size >= 17:
        return 'ignore', text
    if size >= 14 and 'Bold' in font and row['x'] < 90:
        return 'section', text
    return None


def mark(row):
    return re.sub(r'^[^\wÁÉÍÓÚÑ¿«“]+', '', row['text']) if 'EmojiOne' in row['font'] else None


CONFIG = {
    'pages': (4, 36), 'heading': heading, 'mark': mark, 'keywords': [(r'turismo|industria', 'empleo'), (r'agenda urbana', 'territorio'),
                 (r'cooperación', 'exterior')] + KEYWORDS,
    'follows': lambda row, first: row['x'] > first['x'] + 10,
    'territories': {'Aragón': r'\bArag[oó]n\b|\baragon[eé]s', 'España': r'\bEspa[ñn]a\b|\bEstado\b',
                    'Unión Europea': r'\bUni[oó]n Europea\b|\bUE\b|\bEuropa\b'},
    'nouns': ('Aragón', 'Europa'),
    'figures': [
        ('3', 'días', 'como máximo para la cita médica', 'Cita médica en menos de 3 días'),
        ('25 %', 'del presupuesto sanitario', 'para la atención primaria', 'alcanzaremos el 25 % del presupuesto sanitario'),
        ('5 %', 'del PIB regional', 'de inversión en educación', 'blindando el 5% del PIB regional'),
        ('3', 'meses', 'como máximo para tramitar la dependencia', 'Máximo 3 meses para tramitar la dependencia'),
        ('2 %', 'del presupuesto', 'para la cultura', 'hasta el 2% del presupuesto'),
    ],
    'head': {
        'id': 'psoe', 'partido': 'PSOE Aragón', 'siglas': 'PSOE', 'comunidad': 'Aragón', 'color': '#e30613',
        'colorClaro': '#f7b4b8', 'programa': 'Por Aragón, por tus derechos',
        'subtitulo': 'Programa del PSOE para las elecciones a las Cortes de Aragón del 8 de febrero de 2026',
        'elecciones': 'Elecciones a las Cortes de Aragón · 8 de febrero de 2026',
        'pdf': '/programas/psoe-por-aragon-2026.pdf',
        'fuentePdf': 'https://aragonpsoe.es/wp-content/uploads/2026/01/Programa-Electoral-PSOE-Aragon-2026-2030.pdf',
        'fechaPdf': '2026-01-28',
        'notaMetodo': 'Cada punto de las listas del PDF es una medida. La categoría sale del título de su apartado. Los '
                      'colectivos, las palancas y los territorios se detectan con palabras clave.',
        'observaciones': [],
    },
}

if __name__ == '__main__':
    main(CONFIG)
