"""PP, Basque Parliament 2024.

    python scripts/extract_pp_pv_2024.py PDF .../programas/pp.json [--depurar FILE]

A title in Steradian 26-27 opens a block and a title in capitals of 20 pt a section. A proposal starts with «·» at the
margin; the «·» points with an indent are its sub-points.
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

from regional_basque import KEYWORDS, NOUNS, TERRITORIES, head
from regional_generic import main

state = {'block': 0, 'section': None}


def heading(row):
    text, size = row['text'], row['size']
    if size >= 24 and text.startswith('POR LA EUSKADI'):
        state['block'] = row['page']
        return 'block', 'Por la Euskadi de las personas'
    if size >= 24 and text == 'DE LAS PERSONAS':
        return 'ignore', text
    if size >= 24:
        wrapped = state['block'] == row['page']
        state['block'] = row['page']
        return ('more' if wrapped else 'block'), text.rstrip('.')
    if 19 <= size <= 21 and not text.startswith('·') and text.isupper():
        previous = state['section']
        state['section'] = (row['page'], row['y'])
        wrapped = previous and previous[0] == row['page'] and 0 < row['y'] - previous[1] < 30
        return ('more' if wrapped else 'section'), text.rstrip('.:')
    return None


def mark(row):
    return row['text'].lstrip('· ') if row['text'].startswith('·') and row['x'] < 65 else None


CONFIG = {
    'pages': (9, 148), 'top': 30, 'bottom': 835, 'heading': heading, 'mark': mark, 'territories': TERRITORIES,
    'nouns': NOUNS,
    'keywords': [(r'sistema fiscal', 'fiscalidad'), (r'economía social', 'empleo'), (r'adicciones|prevención|crónicos', 'sanidad'),
                 (r'economía abierta', 'empleo'), (r'euskadi de las personas', 'social'),
                 (r'agricultura|ganadería', 'rural'), (r'medio ambiente', 'energia')] + KEYWORDS,
    'follows': lambda row, first: True if row['size'] <= 14.6 and row['x'] >= first['x'] - 2 else (
        True if row['text'].startswith('·') else False),
    'head': head('pp', 'PP', 'PP', '#0066b3', '#a9cdec', 'Programa electoral Euskadi 2024', 'pp-euskadi-2024.pdf',
                 'https://www.pp.es/storage/2024/03/deandres_programa.pdf', '2024-03-31', ''),
}
CONFIG['head']['unidadMedida'], CONFIG['head']['unidadMedidas'] = 'propuesta', 'propuestas'

CONFIG['figures'] = [
    ('50 %', 'de las cotizaciones', 'bonificadas al autónomo por su primer trabajador', 'bonificando el 50% de las cotizaciones'),
    ('35', 'horas al año', 'de formación para cada agente', 'Garantizaremos 35 horas de formación anual'),
    ('20 %', 'de producción eólica', 'como objetivo', 'alcanzar el 20% de la producción eólica'),
]
CONFIG['repeals'] = [('Derogaremos el nuevo Decreto para la normalización del uso del Eu',
                      'Decreto de normalización del euskera en el sector público')]

if __name__ == '__main__':
    main(CONFIG)
