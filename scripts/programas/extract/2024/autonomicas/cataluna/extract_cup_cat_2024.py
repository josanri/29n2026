"""CUP, Parlament de Catalunya 2024.

    python scripts/extract_cup_cat_2024.py PDF .../programas/cup.json [--depurar FILE]

«N. …» (Sole Sans 41) opens a block and «N.M …» (16 pt) a section. The proposals are the points of a list: the bullet
is drawn, so a point is a line that starts 12 pt to the right of the prose, with the next lines 2 pt further.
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
    text, size = row['text'], row['size']
    if size >= 30:
        number = re.match(r'^\d\.\s+(.+)', text)
        return ('block', number.group(1)) if number else ('more', text)
    if size >= 15 and row['font'].startswith('SoleSans'):
        number = re.match(r'^\d(\.\d{1,2})+\.?\s+(.+)', text)
        if number:
            return ('resume', text) if number.group(2).startswith('INTRODUCCI') else ('section', number.group(2))
        return 'more', text
    if row['font'].startswith('SoleSans'):
        return 'ignore', text
    return None


def mark(row):
    text = row['text'].lstrip('• ')
    return text if (81.5 < row['x'] < 84 or row['text'].startswith('•')) and row['size'] == 10 else None


FIGURES = [
    ('3 %', 'del PIB', 'Investigación y desarrollo', 'Arribar al 3% del PIB en I+D'),
    ('1,5 %', 'del PIB', 'Presupuesto exclusivo de vivienda', 'un pressupost d’un 1,5% del PIB'),
    ('6 %', 'del PIB', 'Inversión que indica la medida', 'Garantir el 6% del PIB en inversió'),
]
DEADLINES = []
REPEALS = [
    ('Derogar les concessions d’explotacions de mines d’aigua', 'Concesiones de minas de agua a embotelladoras'),
    ('Derogar immediatament la Llei 10/2015', 'Ley 10/2015 de formación y cualificación profesionales'),
]

CONFIG = {
    'figures': FIGURES, 'repeals': REPEALS, 'deadlines': DEADLINES,
    'pages': (4, 117), 'bottom': 775, 'heading': heading, 'mark': mark, 'keywords': KEYWORDS,
    'follows': lambda row, first: row['x'] > first['x'] + 1, 'territories': TERRITORIES, 'nouns': NOUNS,
    'head': head('cup', 'Candidatura d’Unitat Popular', 'CUP', '#ffed00', '#fff7a3', 'Passem a l’acció',
                 'cup-passem-a-laccio-2024.pdf',
                 'https://static1.ara.cat/ara/public/content/file/original/2024/0502/15/programa-electoral-cup-12-m-pdf.pdf',
                 '2024-05-02', NOTE, 'El PDF no se ha obtenido de la web del partido, sino de la copia que publicó el diario Ara.'),
}

if __name__ == '__main__':
    main(CONFIG)
