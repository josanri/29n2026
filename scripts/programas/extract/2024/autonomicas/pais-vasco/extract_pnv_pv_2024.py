"""EAJ-PNV, Basque Parliament 2024 (Spanish version).

    python scripts/extract_pnv_pv_2024.py PDF .../programas/pnv.json [--depurar FILE]

Two columns. The running title at the top of each page names the subject; a commitment starts with its number
(«5.-»). The lines are not indented: a gap between lines ends the commitment.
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

state = {'section': '', 'y': 0, 'page': 0, 'column': 0}


def heading(row):
    text, size, font = row['text'], row['size'], row['font']
    if row['y'] > 780 or (row['y'] < 60 and size < 15):
        return 'ignore', text
    if font.startswith('Antarctica') and size >= 15:
        # The title page of a part, in several lines.
        wrapped = state.get('part') == row['page']
        state['part'] = row['page']
        return ('more' if wrapped else 'block'), text
    if font.startswith('Antarctica') and row['y'] < 98 and text == text.upper() and len(text) > 3:
        if text == state['section']:
            return 'ignore', text
        state['section'] = text
        return 'section', text
    if font.startswith('Antarctica') and row['y'] < 115:
        return 'ignore', text
    if 'Semibold' in font:
        return ('ignore', text) if text.isdigit() else ('resume', text)
    return None


def mark(row):
    found = re.match(r'^\d{1,3}\.-\s*(.*)', row['text'])
    if not found:
        return None
    state.update(y=row['y'], page=row['page'], column=row['column'])
    return found.group(1)


def follows(row, first):
    same = row['page'] == state['page'] and row['column'] == state['column']
    if (same and 0 < row['y'] - state['y'] < 18) or (not same and row['text'][:1].islower()):
        state.update(y=row['y'], page=row['page'], column=row['column'])
        return True
    return False


CONFIG = {
    'pages': (12, 78), 'columns': 2, 'heading': heading, 'mark': mark, 'follows': follows, 'keywords': KEYWORDS,
    'territories': TERRITORIES, 'nouns': NOUNS, 'presentation': (5,), 'presentation_title': 'Cuatro años decisivos',
    'head': head('pnv', 'Euzko Alderdi Jeltzalea - Partido Nacionalista Vasco', 'EAJ-PNV', '#008d3c', '#a9dbbc',
                 'Elige bienestar', 'eaj-pnv-compromisos-2024-2028.pdf',
                 'https://www.eaj-pnv.eus/es/adjuntos-documentos/21243/pdf/programa-electoral-21a', '2024-04-01', ''),
}
CONFIG['head']['unidadMedida'], CONFIG['head']['unidadMedidas'] = 'compromiso', 'compromisos'

DATA = {
    'figures': [
        ('48', 'horas', 'plazo máximo para la cita con el médico de familia', 'plazo máximo de 48 horas'),
        ('800', 'millones de euros', 'en infraestructuras de la escuela pública', 'al menos 800 millones de euros'),
        ('7.000', 'viviendas', 'en alquiler hasta 2030, con un 40 % para menores de 36 años', 'habilitación de 7.000 viviendas en régimen de alquiler hasta 2030'),
        ('1.000', 'millones de euros', 'de capital del fondo Finkatuz al final de la legislatura', 'hasta los 1.000 millones de euros'),
        ('24', 'semanas', 'de permiso de maternidad y paternidad', 'permisos de maternidad y paternidad hasta las 24 semanas'),
        ('3 %', 'del PIB', 'de inversión en ciencia en 2030', 'equivalente al 3% del PIB en 2030'),
    ],
    'deadlines': [
        ('100 días', 'Plan de Gobierno', 'primeros 100 días de gestión'),
        ('2030', '7.000 viviendas en alquiler', 'habilitación de 7.000 viviendas en régimen de alquiler hasta 2030'),
        ('2035', 'reducir un 35 % el consumo energético', 'reducir un 35% el consumo energético en 2035'),
    ],
    'repeals': [
    ],
}
CONFIG.update(DATA)

if __name__ == '__main__':
    main(CONFIG)
