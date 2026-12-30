"""Comuns Sumar, Parlament de Catalunya 2024.

    python scripts/extract_comuns_cat_2024.py PDF .../programas/comuns.json [--depurar FILE]

Two columns. «N. Una Catalunya …» (Inter ExtraBold 36) opens a block and «N.M …» (16 pt) a section. A proposal starts
with «–» and its lines are indented; the subheadings «N.M.K …» (10 pt) only separate groups of proposals.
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
    text, size, font = row['text'], row['size'], row['font']
    if 'ExtraBold' in font and size >= 30:
        number = re.match(r'^\d\.\s+(.+)', text)
        return ('block', number.group(1)) if number else ('more', text)
    if 'ExtraBold' in font and size >= 15:
        number = re.match(r'^\d{1,2}\.\d{1,2}\.?\s+(.+)', text)
        return ('section', number.group(1)) if number else ('more', text)
    if font.startswith('Inter') and size >= 9:
        return 'resume', text
    if font.startswith('Inter'):
        return 'ignore', text
    return None


def mark(row):
    found = re.match(r'^[–-]\s+(.*)', row['text'])
    width = 278 if row['column'] else 0
    return found.group(1) if found and row['x'] - width < 44 else None


def follows(row, first):
    return row['x'] - row['column'] * 278 > first['x'] - first['column'] * 278 + 6


# Chapters where the words of the title give a wrong category.
OWN = [(r'sector públic fort|pimes|indústria|comerç|turística|construcció', 'empleo'),
       (r'justícia sexual', 'sanidad'), (r'municipalisme', 'territorio')]

FIGURES = [
    ('7 %', 'del PIB', 'Mínimo de inversión en sanidad', 'no inferior al 7% del PIB'),
    ('7 %', 'del PIB', 'Gasto en educación', 'la despesa en educació fins al 7% del PIB'),
    ('15.000', 'viviendas', 'Alquiler social en el parque público', 'en 15.000 habitatges nous de lloguer social'),
    ('10.000', 'viviendas', 'Promoción directa del INCASÒL', 'Construir 10.000 habitatges'),
    ('3 %', 'del PIB', 'Objetivo para I+D+I', 'destinats a R+D+I fins a assolir l’objectiu d’un 3% del PIB'),
    ('3.000', 'mossos más', 'Hasta 22.000 agentes en 2030', '3.000 mossos més'),
]
REPEALS = [
    ('Derogar la llei de desindexació de l’economia espanyola', 'Ley de desindexación de la economía española'),
    ('per derogar la LRSAL', 'Ley de Racionalización y Sostenibilidad de la Administración Local'),
]
DEADLINES = [('2030', '22.000 efectivos de Mossos', '22.000 efectius l’any 2030')]

CONFIG = {
    'figures': FIGURES, 'repeals': REPEALS, 'deadlines': DEADLINES,
    'pages': (4, 184), 'columns': 2, 'top': 20, 'bottom': 805, 'heading': heading, 'mark': mark, 'follows': follows,
    'keywords': OWN + KEYWORDS, 'territories': TERRITORIES, 'nouns': NOUNS,
    'head': head('comuns', 'Comuns Sumar', 'Comuns', '#7b2d8e', '#d7b5de', 'Programa electoral 2024',
                 'comuns-sumar-programa-2024.pdf',
                 'https://static1.ara.cat/ara/public/content/file/original/2024/0429/10/programacomuns12m-pdf.pdf',
                 '2024-04-26', NOTE, 'El PDF no se ha obtenido de la web del partido, sino de la copia que publicó el diario Ara.'),
}

if __name__ == '__main__':
    main(CONFIG)
