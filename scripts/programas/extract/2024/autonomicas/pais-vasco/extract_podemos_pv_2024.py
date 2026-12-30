"""Elkarrekin Podemos, Basque Parliament 2024.

    python scripts/extract_podemos_pv_2024.py PDF .../programas/podemos.json [--depurar FILE]

«I. …» (18 pt) opens a block and «N. …» (14 pt) a section. A proposal starts with a Wingdings bullet and its lines
are indented; the «•» points are sub-points.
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


def heading(row):
    text, size, x = row['text'], row['size'], row['x']
    if row['y'] < 60 or row['y'] > 790:
        return 'ignore', text
    if size >= 20:
        return 'ignore', text
    if size >= 17 and x < 65:
        part = re.match(r'^(?:[IV]+\.|APÉNDICE:)\s*(.+)', text)
        if part:
            return 'block', part.group(1)
        number = re.match(r'^\d{1,2}\.\s*(.+)', text)
        return ('section', number.group(1)) if number else ('more', text)
    if size >= 14 and x < 65:
        number = re.match(r'^\d{1,2}(\.\d)?\.?\s*(.+)', text)
        return ('section', number.group(2)) if number else ('more', text)
    if row['font'].endswith('Md') and x < 65:
        number = re.match(r'^\d{1,2}\.\s*([A-ZÁÉÍÓÚÑ ,:]+)$', text) or re.match(r'^\d{1,2}\.\d\.?\s*(.+)', text)
        if number:
            return 'section', number.group(1)
    return None


def mark(row):
    return row['text'].lstrip('¡ ') if row['font'].startswith('Wingdings') and row['x'] < 85 else None


FIXED = {'Inclusión, justicia': 'social', 'Transición energética': 'energia', 'Transición agroecológica': 'rural', 'Conservación de la naturaleza': 'energia',
         'Agricultura': 'rural', 'Agua, ruido': 'energia', 'Modelo industrial': 'empleo',
         'Ordenación del territorio': 'territorio', 'Transporte': 'infraestructuras', 'Protección de los animales': 'rural',
         'Derecho a migrar': 'inmigracion'}


def category(section):
    for start, name in FIXED.items():
        if section['title'].lower().startswith(start.lower()):
            return name
    return None


def overrides(measures, sections):
    found = {}
    for number, measure in enumerate(measures, 1):
        name = category(sections[measure['section']])
        if name:
            found[number] = name
    return found


CONFIG = {
    'overrides': overrides,
    'pages': (4, 260), 'heading': heading, 'mark': mark, 'keywords': KEYWORDS, 'territories': TERRITORIES,
    'nouns': NOUNS, 'follows': lambda row, first: row['x'] > first['x'] + 5,
    'head': head('podemos', 'Elkarrekin Podemos', 'Podemos', '#6b2c91', '#cdb3de', 'Programa autonómico 2024-2028',
                 'elkarrekin-podemos-programa-2024.pdf', 'https://podemos.eus/images/programa/ProgramaAutonomico2024_es.pdf',
                 '2024-04-02', ''),
}

DATA = {
    'figures': [
        ('7 %', 'del PIB', 'de inversión en educación', 'cifra equivalente al 7% del PIB'),
        ('7 %', 'del PIB', 'de inversión en sanidad', 'hasta el 7% del PIB de Euskadi a lo largo'),
        ('25 %', 'más', 'de vivienda pública en alquiler asequible, como mínimo', 'Ampliaremos al menos en un 25% el parque de vivienda pública'),
        ('1.400', 'euros al mes', 'de salario mínimo en Euskadi en un máximo de 4 años', '(1.400 euros al mes)'),
        ('100 %', 'renovable', 'el sistema energético en 2045', 'basado al 100% en energías renovables para el año 2045'),
    ],
    'deadlines': [
        ('Primer año', 'decreto del derecho subjetivo a la vivienda', 'en el primer año de legislatura el decreto del Derecho subjetivo'),
        ('2025', 'reforma fiscal', 'implementar en 2025 una reforma fiscal'),
        ('2045', 'sistema energético 100 % renovable', 'basado al 100% en energías renovables para el año 2045'),
    ],
    'repeals': [
        ('Derogaremos la Ley actual', 'Ley de Educación vigente'),
        ('derogación del Real Decreto 15/97', 'Real Decreto 15/97'),
        ('derogación de la Ley de Amnistía', 'Ley de Amnistía de 1977'),
    ],
}
CONFIG.update(DATA)

if __name__ == '__main__':
    main(CONFIG)
