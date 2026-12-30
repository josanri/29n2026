"""VOX, Parlament de Catalunya 2024.

    python scripts/extract_vox_cat_2024.py PDF .../programas/vox.json [--depurar FILE]

Each chapter has a title in Montserrat Bold 21. A proposal starts with «▶» and its lines are indented. The program is
written in Spanish.
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

from regional_catalan import TERRITORIES, head
from regional_generic import main

# (page of the title, category)
CHAPTERS = {4: 'democracia', 7: 'seguridad', 12: 'educacion', 15: 'justicia', 19: 'fiscalidad', 23: 'vivienda',
            27: 'identidad', 31: 'empleo', 34: 'rural', 37: 'infraestructuras', 40: 'sanidad', 45: 'identidad'}


def heading(row):
    if row['size'] >= 17:
        if row['text'].isdigit():
            return 'ignore', row['text']
        if heading.page != row['page']:
            heading.page = row['page']
            return 'block', row['text']
        return 'more', row['text']
    return None


heading.page = 0


def mark(row):
    return row['text'].lstrip('▶ ') if row['text'].startswith('▶') else None


FIGURES, DEADLINES = [], []
REPEALS = [
    ('Derogaremos toda la legislación aprobada por la Generalitat', 'Legislación de la Generalitat que indica la medida'),
    ('Derogaremos las leyes de género', 'Leyes de género'),
    ('Derogaremos la Ley 11/2014', 'Ley 11/2014'),
    ('derogando la ley de educación de Cataluña', 'Ley de Educación de Cataluña y normas de normalización lingüística'),
    ('la derogación de su nefasta Ley por el derecho a la vivienda', 'Ley por el Derecho a la Vivienda'),
]

CONFIG = {
    'figures': FIGURES, 'repeals': REPEALS, 'deadlines': DEADLINES,
    'pages': (4, 49), 'bottom': 790, 'heading': heading, 'mark': mark, 'keywords': [], 'territories': TERRITORIES,
    'follows': lambda row, first: row['x'] > first['x'] + 8,
    'category': lambda section: CHAPTERS[max(p for p in CHAPTERS if p <= section['page'])],
    'head': head('vox', 'VOX Cataluña', 'VOX', '#63be21', '#c5eaa9', 'Programa Parlament 2024',
                 'vox-programa-parlament-2024.pdf',
                 'https://img.beteve.cat/wp-content/uploads/2024/05/programa-electoral-vox-eleccions-catalunya-2024-060524.pdf', '2024-04-26',
                 'La categoría de cada medida sale de su capítulo. Los colectivos, las palancas y los territorios se '
                 'detectan con palabras clave. El número de página es el del PDF.',
                 'El PDF no se ha obtenido de la web del partido, sino de la copia que publicó betevé.'),
}
CONFIG['head']['unidadMedida'], CONFIG['head']['unidadMedidas'] = 'medida', 'medidas'

if __name__ == '__main__':
    main(CONFIG)
