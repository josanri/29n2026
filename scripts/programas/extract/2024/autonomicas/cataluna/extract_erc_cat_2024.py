"""ERC, Parlament de Catalunya 2024.

    python scripts/extract_erc_cat_2024.py PDF .../programas/erc.json [--depurar FILE]

«N. AL COSTAT DE LA GENT» (Arial Bold 18) opens a block and a title in Arial Bold 14 capitals a section. Only the
numbered proposals of «b) Propostes» and «c) Horitzó» count: «a) Feina feta» is the record of the government.
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re

from regional_catalan import KEYWORDS, NOTE, NOUNS, TERRITORIES, head
from regional_generic import main


def heading(row):
    text, size, bold = row['text'], row['size'], 'Bold' in row['font']
    if bold and size >= 16:
        number = re.match(r'^\d\. AL COSTAT DE LA GENT\.?\s*(.*)', text)
        if number:
            return 'block', number.group(1)
        return ('more', text) if text.startswith('GUANY') else ('skip', text)
    if bold and size == 14:
        return ('section', text) if text == text.upper() else ('ignore', text)
    if bold and size == 12:
        if text.startswith('a)'):
            return 'skip', text
        if re.match(r'^[bc]\)', text):
            return 'resume', text
    if row['font'].startswith('Calibri') or row['y'] < 70:
        return 'ignore', text
    return None


def mark(row):
    found = re.match(r'^(\d{1,2})\.\s+(.*)', row['text'])
    return found.group(2) if found and row['x'] < 95 else None


FIGURES = [
    ('1.000', 'M€ al año', 'Mínimo para políticas de vivienda', 'un mínim de 1.000 M€ anuals'),
    ('10.000', 'viviendas al año', 'Parque de alquiler asequible', '10.000 nous habitatges cada any'),
    ('1.700', 'viviendas', 'Vivienda pública en Barcelona', '1.700 nous habitatges públics a Barcelona'),
    ('100', 'millones de euros', 'Dotación inicial del Fons Arrels', 'dotació inicial de 100 milions d’euros'),
    ('3 %', 'del PIB', 'Objetivo de financiación de la investigación', 'un finançament del 3% del PIB en recerca'),
]

CONFIG = {
    'figures': FIGURES,
    'pages': (11, 169), 'heading': heading, 'mark': mark, 'keywords': KEYWORDS, 'territories': TERRITORIES, 'nouns': NOUNS + ('UE', 'LGTBI'),
    'follows': lambda row, first: True if row['size'] >= 10 else None, 'presentation': (5,), 'presentation_title': 'Presentació',
    'head': head('erc', 'Esquerra Republicana de Catalunya', 'ERC', '#f5a300', '#fbdc99', 'Guanya Catalunya',
                 'erc-guanya-catalunya-2024.pdf', 'https://locals.esquerra.cat/documents/programa-electoral_12m.pdf',
                 '2024-04-18', NOTE + ' Solo cuentan las propuestas numeradas; el balance de gobierno («Feina feta») queda fuera.'),
}

if __name__ == '__main__':
    main(CONFIG)
