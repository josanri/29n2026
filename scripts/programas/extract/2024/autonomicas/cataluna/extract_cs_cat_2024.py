"""Ciutadans, Parlament de Catalunya 2024.

    python scripts/extract_cs_cat_2024.py PDF .../programas/cs.json [--depurar FILE]

A short document in Spanish with numbered measures; each of its four parts has a title in Circular Black 19.
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re

from regional_catalan import TERRITORIES, head
from regional_generic import main

PARTS = {2: 'identidad', 5: 'empleo', 8: 'vivienda', 11: 'seguridad'}
state = {'page': 0}


def heading(row):
    if row['size'] >= 18 and 'Black' in row['font'] and row['size'] < 22:
        if state['page'] != row['page']:
            state['page'] = row['page']
            return 'block', row['text']
        return 'more', row['text']
    return None


def mark(row):
    found = re.match(r'^(\d{1,3})\s+(.*)', row['text'])
    return found.group(2) if found and row['size'] >= 20 else None


# Words of each measure, since each part of the document mixes several subjects.
OWN = [
    (r'okupa|desaloj', 'vivienda'), (r'amnist|constitu|separatis|independen', 'democracia'),
    (r'lengua|biling|español', 'identidad'), (r'sanidad|salud|médic|sanitari|hospital', 'sanidad'),
    (r'escuela|educa|alumn|universi|guarder', 'educacion'), (r'vivienda|alquiler|hipoteca', 'vivienda'),
    (r'mosso|polic|delincu|penitenciari|segurid', 'seguridad'), (r'justicia|juzgado', 'justicia'),
    (r'agua|hídric|sequ[íi]|desalad|rodalies|transporte|infraestruct', 'infraestructuras'),
    (r'impuesto|fiscal|irpf|deducci|bonificaci', 'fiscalidad'), (r'agricult|rural|ganader|campo', 'rural'),
    (r'energ|climát|ambient|nuclear', 'energia'), (r'administraci|trámite|burocra|funcionari', 'administracion'),
    (r'I\+D|investigaci|innovaci|digital', 'innovacion'), (r'empresa|empleo|autónom|turism|industri|econom', 'empleo'),
    (r'famili|natalidad|hijos|infan', 'familia'),
]


def overrides(measures, sections):
    out = {}
    for n, item in enumerate(measures, 1):
        found = next((c for k, c in OWN if re.search(k, f"{item['title']} {item['text']}", re.I)), None)
        out[n] = found or PARTS[max(p for p in PARTS if p <= sections[item['section']]['page'])]
    return out


FIGURES = [
    ('2 %', 'del PIB', 'Presupuesto público en I+D+i', 'objetivo europeo del 2% del PIB'),
    ('2,2 %', 'del PIB', 'Inversión en infancia', 'hasta alcanzar el 2,2% del PIB'),
]
DEADLINES = [('24 horas', 'Desalojo de viviendas ocupadas', 'desalojado en el plazo de 24 horas')]
REPEALS = [('Derogaremos todas las normas que persiguen desincentivar', 'Normas lingüísticas que indica la medida')]

CONFIG = {
    'figures': FIGURES, 'repeals': REPEALS, 'deadlines': DEADLINES,
    'pages': (2, 13), 'top': 20, 'bottom': 815, 'heading': heading, 'mark': mark, 'keywords': [], 'territories': TERRITORIES,
    'follows': lambda row, first: row['x'] > 75 and row['size'] <= 12, 'overrides': overrides,
    'category': lambda section: PARTS[max(p for p in PARTS if p <= section['page'])],
    'head': head('cs', 'Ciutadans', 'Cs', '#eb6109', '#f9c3a0', 'Medidas esenciales para Cataluña',
                 'cs-medidas-esenciales-2024.pdf',
                 'https://static1.ara.cat/ara/public/content/file/original/2024/0502/15/programa-electoral-ciutadans-12-m-pdf.pdf',
                 '2024-04-30', 'La categoría de cada medida sale de sus palabras y, si no hay ninguna, de su capítulo. '
                 'Los colectivos, las palancas y los territorios se detectan con palabras clave. El número de página es el del PDF.',
                 'El PDF no se ha obtenido de la web del partido, sino de la copia que publicó el diario Ara.'),
}
CONFIG['head']['unidadMedida'], CONFIG['head']['unidadMedidas'] = 'medida', 'medidas'

if __name__ == '__main__':
    main(CONFIG)
