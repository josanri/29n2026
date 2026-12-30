"""PSC, Parlament de Catalunya 2024.

    python scripts/extract_psc_cat_2024.py PDF .../programas/psc.json [--depurar FILE]

«Eix N.» (Aptos 14) and the chapters in Aptos Bold 16 open a block; «1.2.3. …» (Aptos Bold 12) a section. The
proposals are numbered («4.») with indented lines.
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
    text, size, x = row['text'], row['size'], row['x']
    if row['y'] < 60 or row['y'] > 780:
        return 'ignore', text
    if size == 14 and re.match(r'^Eix \d', text):
        return 'block', re.sub(r'^Eix \d+\.\s*', '', text)
    if 'Bold' in row['font'] and size >= 15 and x < 65:
        return 'block', re.sub(r'^\d+\.\s*', '', text)
    if 'Bold' in row['font'] and x < 65:
        number = re.match(r'^\d\.\s?\d(\.\s?\d)?\.?\s+(.+)', text)
        if number:
            return 'section', number.group(2)
        return ('more', text) if text == text.upper() and len(text) > 3 else None
    return None


def mark(row):
    found = re.match(r'^(\d{1,2})\.\s+(.*)', row['text'])
    return found.group(2) if found and 68 < row['x'] < 100 else None


def follows(row, first):
    return row['x'] > first['x'] + 8


# Chapters where the words of the title give a wrong category.
OWN = [
    (r'primària|llistes d’espera', 'sanidad'), (r'combatre les ocupacions', 'vivienda'),
    (r'criminalitat|estafes|protegir als que', 'seguridad'), (r'assistència jurídica|penitenciari', 'justicia'),
    (r'laïcitat', 'democracia'), (r'tercer sector', 'social'), (r'equipaments|formació professional', 'educacion'),
]

FIGURES = [
    ('4.000', 'viviendas al año', 'Ampliación del parque público', '4.000 habitatges anuals'),
    ('7 %', 'del PIB', 'Inversión en sanidad', 'fins a arribar al 7 % del PIB'),
    ('5.000', 'mossos más', 'Hasta 22.000 agentes', '5.000 mossos, arribant als 22.000'),
    ('3.500', 'bomberos', 'Efectivos en la próxima legislatura', 'Assolir els 3.500 bombers efectius'),
    ('2 %', 'del PIB', 'Investigación e innovación', 'per arribar al 2% del PIB a Catalunya'),
    ('10.000', 'plazas', 'Oferta pública de formación e inserción', 'Ampliar en 10.000 places'),
]
DEADLINES = [('Legislatura 2024-28', 'Incorporar 5.000 mossos', 'en el decurs de la legislatura 2024-28')]
REPEALS = [('Impulsar la derogació de la Llei de Racionalització', 'Ley de Racionalización y Sostenibilidad de la Administración Local')]

CONFIG = {
    'figures': FIGURES, 'deadlines': DEADLINES, 'repeals': REPEALS,
    'pages': (4, 149), 'top': 40, 'bottom': 800, 'heading': heading, 'mark': mark, 'follows': follows,
    'keywords': OWN + KEYWORDS, 'territories': TERRITORIES, 'nouns': NOUNS, 'presentation': (4, 5),
    'presentation_title': 'Una nova etapa per Catalunya',
    'head': head('psc', 'Partit dels Socialistes de Catalunya', 'PSC', '#e30613', '#f7b4b8', 'Programa electoral 2024',
                 'psc-programa-parlament-2024.pdf',
                 'https://static1.ara.cat/ara/public/content/file/original/2024/0429/10/programapsc12m-pdf.pdf',
                 '2024-04-24', NOTE, 'El PDF no se ha obtenido de la web del partido, sino de la copia que publicó el diario Ara.'),
}

if __name__ == '__main__':
    main(CONFIG)
