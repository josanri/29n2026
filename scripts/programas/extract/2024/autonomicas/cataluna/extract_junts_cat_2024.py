"""Junts+ per Catalunya, Parlament de Catalunya 2024.

    python scripts/extract_junts_cat_2024.py PDF .../programas/junts.json [--depurar FILE]

Three columns. «►UN PAÍS …» (Arial Black 48) opens a block and a title in Benton Sans Condensed Medium 14 a section.
A proposal starts with «►» (Arial Black 12) and its lines are indented.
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

STEP = 261  # Distance between two columns.


def heading(row):
    text, size, font = row['text'], row['size'], row['font']
    if size >= 40 and 'Arial' in font:
        return 'block', text.lstrip('► ')
    if 'CondMedium' in font and size == 14:
        return 'section', text
    if size >= 17:
        return 'skip', text
    return None


def heading_with_wraps():
    state = {'y': -100, 'column': -1, 'page': -1}

    def wrapped(row):
        found = heading(row)
        if found and found[0] == 'section':
            same = state['page'] == row['page'] and state['column'] == row['column'] and 0 < row['y'] - state['y'] < 20
            state.update(page=row['page'], column=row['column'], y=row['y'])
            return ('more' if same else 'section'), row['text']
        return found

    return wrapped


def mark(row):
    return row['text'].lstrip('► ') if row['text'].startswith('►') and row['size'] == 12 else None


def follows(row, first):
    return row['x'] - row['column'] * STEP > first['x'] - first['column'] * STEP + 8 and row['size'] <= 12


# The chapters start with a long statement («Un país …») on these pages; a title without a known word takes theirs.
CHAPTERS = [(11, 'identidad'), (21, 'democracia'), (35, 'exterior'), (48, 'empleo'), (88, 'energia'), (101, 'rural'),
            (111, 'administracion'), (150, 'educacion'), (182, 'sanidad'), (205, 'social'), (216, 'familia')]
OWN = [(r'seguretat social', 'social')]


def category(section):
    return next((c for k, c in OWN + KEYWORDS if re.search(k, section['title'], re.I)),
                next((c for page, c in reversed(CHAPTERS) if section['page'] >= page), 'identidad'))


FIGURES = [('8 %', 'del PIB', 'Gasto sanitario, con un 25 % para primaria', 'un 8% del PIB')]
REPEALS, DEADLINES = [], []

CONFIG = {
    'figures': FIGURES, 'repeals': REPEALS, 'deadlines': DEADLINES,
    'category': category,
    'pages': (9, 230), 'columns': 3, 'top': 40, 'bottom': 560, 'heading': heading_with_wraps(), 'mark': mark,
    'follows': follows, 'keywords': KEYWORDS, 'territories': TERRITORIES, 'nouns': NOUNS, 'default': 'territorio',
    'head': head('junts', 'Junts+ Puigdemont per Catalunya', 'Junts', '#20c0b2', '#b7ebe7',
                 'Un nou començament', 'junts-un-nou-comencament-2024.pdf',
                 'https://static1.ara.cat/ara/public/content/file/original/2024/0429/10/programajunts12m-pdf.pdf',
                 '2024-04-26', NOTE, 'El PDF no se ha obtenido de la web del partido, sino de la copia que publicó el diario Ara.'),
    'presentation': (3,), 'presentation_title': 'Preàmbul',
}

if __name__ == '__main__':
    main(CONFIG)
