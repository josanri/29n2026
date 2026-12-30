"""EH Bildu, Basque Parliament 2024 (Spanish version).

    python scripts/extract_bildu_pv_2024.py PDF .../programas/eh-bildu.json [--depurar FILE]

A title in Circular Air Bold 35 opens a block; one in 20 or 15 pt, a section. The proposals are the numbered and
«•» points at the margin after «Compromisos para 2028» (the «Diagnóstico» parts are not read). The numbers restart in each section.
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
import sys

from regional_basque import KEYWORDS, NOUNS, TERRITORIES, head
from regional_generic import main
from regional_numbered import open_pdf, page_rows

# The commitments of a block start after «Compromisos para 2028»; each «Diagnóstico» closes them.
state = {'at': None, 'open': False}


def heading(row):
    text, size, font = row['text'], row['size'], row['font']
    if row['y'] < 55 or row['y'] > 790:
        return 'ignore', text
    if 'Circular' in font and size >= 15:
        kind = 'block' if size >= 30 else 'section'
        if kind == 'block':
            state['open'] = False
        previous = state['at']
        state['at'] = (row['page'], row['y'], size)
        if previous and previous[0] == row['page'] and previous[2] == size and 0 < row['y'] - previous[1] < size * 1.6:
            return 'more', text
        return kind, text
    if re.match(r'^Compromisos para (el )?2028$', text):
        state['open'] = True
        return 'resume', text
    if text == 'Diagnóstico':
        state['open'] = False
        return 'skip', text
    return None


def group_headers():
    """The points at the margin («2. Pueblo educador.») that only head the decimal points («2.1 …») below them."""
    doc, found, last = open_pdf(sys.argv[1]), set(), None
    for index in range(16, len(doc)):
        for row in page_rows(doc[index], 30, 800, columns=1):
            if row['x'] < 72 and re.match(r'^\d{1,2}\.\s', row['text']):
                last = (index + 1, round(row['y']))
            elif row['x'] < 100 and re.match(r'^\d{1,2}\.1\s', row['text']) and last:
                found.add(last)
                last = None
    return found


def mark(row):
    if not state['open']:
        return None
    point = re.match(r'^(?:\d{1,2}\.|•)(?!\d)\s*(.*)', row['text'])
    if point and row['x'] < 72:
        return None if (row['page'], round(row['y'])) in HEADERS else point.group(1)
    decimal = re.match(r'^\d{1,2}\.\d{1,2}\.?\s+(.*)', row['text'])
    return decimal.group(1) if decimal and row['x'] < 100 else None


HEADERS = group_headers() if len(sys.argv) > 1 else set()
CONFIG = {
    'pages': (14, 140), 'first_block': 'Reforzar la soberanía estratégica', 'top': 30, 'heading': heading, 'mark': mark, 'territories': TERRITORIES, 'nouns': NOUNS,
    'keywords': [(r'administración pública(?! y)', 'administracion'), (r'intergeneracional', 'social'),
                 (r'lingü', 'identidad'), (r'pensiones', 'social'), (r'conocimiento', 'innovacion'),
                 (r'estatus político', 'territorio'), (r'ararteko|resolución del conflicto', 'democracia'),
                 (r'feminis|lgbti|discapacidad', 'social'), (r'identidad', 'identidad'),
                 (r'libertades democráticas', 'seguridad'), (r'desarrollo económico', 'empleo'),
                 (r'transición ecosocial', 'energia')] + KEYWORDS,
    'follows': lambda row, first: row['x'] > first['x'] + 8,
    'head': head('eh-bildu', 'EH Bildu', 'EH Bildu', '#00a88f', '#a8e0d6', 'Soluciones nuevas. Un futuro juntas',
                 'eh-bildu-programa-2024.pdf',
                 'https://pello.eus/wp-content/uploads/2024/04/Programa_de_Gobierno_EH_Bildu_CAS.pdf', '2024-04-03',
                 'El PDF es la versión en castellano de la web de su candidato (pello.eus).'),
}
CONFIG['head']['unidadMedida'], CONFIG['head']['unidadMedidas'] = 'propuesta', 'propuestas'

CONFIG['figures'] = [
    ('500', 'viviendas al año', 'de protección pública adquiridas', 'Adquirir 500 viviendas de protección pública al año'),
    ('1.400', 'euros', 'de salario mínimo en la contratación con dinero público', 'Salario mínimo de 1.400 euros en las contrataciones'),
    ('200', 'euros al mes', 'de prestación universal por cada hijo', 'prestación universal de 200 euros por crianza'),
    ('1.080', 'euros', 'de pensión mínima', 'como mínimo, de 1.080 euros'),
    ('15.000', 'plazas públicas', 'nuevas en la legislatura, como mínimo', 'al menos 15.000 nuevas plazas públicas'),
]
CONFIG['deadlines'] = [('2028', 'retirar el amianto de los edificios públicos', 'amianto de todos los edificios públicos antes del 2028')]
CONFIG['repeals'] = [('Derogar el decreto sobre derechos y obligaciones del alumnado', 'Decreto de derechos y obligaciones del alumnado')]

if __name__ == '__main__':
    main(CONFIG)
