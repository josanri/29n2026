"""Sumar Euskadi, Basque Parliament 2024.

    python scripts/extract_sumar_pv_2024.py PDF .../programas/sumar.json [--depurar FILE]

A title in Roobert Bold 30 opens a block and «N.N.» in 15 pt a section. The measures are the numbered points.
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

state = {'page': 0}


def heading(row):
    text, size, font = row['text'], row['size'], row['font']
    if 'Bold' in font and size >= 24:
        wrapped = state['page'] == row['page']
        state['page'] = row['page']
        return ('more' if wrapped else 'block'), text.rstrip('.')
    if 'Bold' in font and size >= 14:
        number = re.match(r'^\d\.\d{1,2}\.?(?:\d\.)?\s*(.+)', text)
        return ('section', number.group(1)) if number else ('more', text)
    return None


def mark(row):
    found = re.match(r'^\d{1,3}\.\s+(.*)', row['text'])
    return found.group(1) if found and row['x'] < 80 and row['font'].startswith('Roobert') else None


CONFIG = {
    'pages': (12, 133), 'top': 20, 'bottom': 780, 'heading': heading, 'mark': mark, 'territories': TERRITORIES,
    'nouns': NOUNS,
    'keywords': [(r'envejec', 'social'), (r'vivir y convivir', 'vivienda'),
                 (r'distorsiones del mercado', 'vivienda'), (r'democracia económica', 'empleo'),
                 (r'justicia global', 'exterior'), (r'tiempo|política industrial|modelo productivo', 'empleo'), (r'turístic', 'empleo'),
                 (r'alimentación saludable', 'rural'), (r'personas mayores', 'social'),
                 (r'antirracista', 'inmigracion'), (r'autogobierno', 'territorio'),
                 (r'seguridad humana', 'seguridad')] + KEYWORDS,
    'follows': lambda row, first: row['x'] > first['x'] + 15,
    'head': head('sumar', 'Sumar', 'Sumar', '#e5007d', '#f7b3d7', 'Un programa para una nueva Euskadi',
                 'sumar-euskadi-2024.pdf',
                 'https://www.newtral.es/wp-content/uploads/2024/04/programa-electoral-Sumar-Euskadi.pdf', '2024-04-04',
                 'El PDF es la copia que publicó Newtral, no la web del partido.'),
}

CONFIG['figures'] = [
    ('7 %', 'del PIB', 'para la educación pública', 'Destinaremos el 7% del PIB a la educación pública'),
    ('1,5 %', 'del PIB', 'para la universidad pública', 'Destinaremos el 1,5% del PIB a la Universidad Pública'),
    ('20 %', 'de las viviendas', 'como parque público de alquiler en 2040', 'alcance el 20% de todas las viviendas'),
    ('32', 'horas semanales', 'de jornada sin reducción salarial', 'reducción de la jornada a 32 horas semanales'),
]
CONFIG['deadlines'] = [('2040', 'neutralidad climática', 'neutralidad climática en el año 2040')]
CONFIG['repeals'] = [('derogación de la Ley Mordaza', 'Ley Mordaza')]

if __name__ == '__main__':
    main(CONFIG)
