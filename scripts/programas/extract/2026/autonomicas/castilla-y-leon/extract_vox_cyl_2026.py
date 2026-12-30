"""Vox, Cortes of Castilla y León 2026.

    python scripts/extract_vox_cyl_2026.py PDF .../programas/vox.json [--depurar FILE]

A title in Gotham Condensed 20 («1. …») opens a block, with a prose introduction. «Medidas:» starts the list, and a
measure starts with its number in Gotham Black 9. The numbers are the printed ones.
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

from regional_basque import KEYWORDS
from regional_generic import main

BLOCKS = [
    ('Alternativa al bipartidismo, corrupción y leyes ideológicas', 'democracia'),
    ('Sanidad y servicios públicos', 'sanidad'),
    ('Prioridad nacional en las ayudas e inmigración', 'inmigracion'),
    ('Sector primario y productos de nuestra tierra', 'rural'),
    ('Modo de vida, patrimonio natural, caza y tradiciones', 'rural'),
    ('Trabajadores, reindustrialización y soberanía energética', 'empleo'),
    ('Infraestructuras', 'infraestructuras'),
    ('Familias, natalidad y despoblación', 'familia'),
    ('Vivienda', 'vivienda'),
    ('Jóvenes y educación', 'educacion'),
    ('Fin del despilfarro político', 'administracion'),
    ('Impuestos y burocracia', 'fiscalidad'),
]
expected = []


def heading(row):
    text, size, font = row['text'], row['size'], row['font']
    if row['y'] > 555:
        return 'ignore', text
    if 'Condensed' in font and size >= 19:
        number = re.match(r'^(\d{1,2})\.', text)
        if number:
            return 'block', BLOCKS[int(number.group(1)) - 1][0]
        return 'ignore', text
    if text.startswith('Medidas'):
        return 'resume', text
    return None


def mark(row):
    number = re.match(r'^(\d{1,3})\.\s*(.*)', row['text'])
    if number and 'Black' in row['font'] and row['x'] < 75 and int(number.group(1)) == len(expected) + 1:
        expected.append(number.group(1))
        return number.group(2)
    return None


CONFIG = {
    'pages': (6, 171), 'top': 40, 'bottom': 560, 'heading': heading, 'mark': mark, 'keywords': KEYWORDS,
    'category': lambda section: dict(BLOCKS).get(section['title'], 'social'),
    'follows': lambda row, first: row['x'] > first['x'] + 8,
    'territories': {'Castilla y León': r'\bCastilla y Le[oó]n\b|\bcastellano', 'España': r'\bEspa[ñn]a\b',
                    'Unión Europea': r'\bUni[oó]n Europea\b|\bUE\b|\bEuropa\b'},
    'head': {
        'id': 'vox', 'partido': 'Vox', 'siglas': 'Vox', 'comunidad': 'Castilla y León', 'color': '#63be21',
        'colorClaro': '#c9eaa8', 'programa': 'Un programa con sentido común',
        'subtitulo': 'Programa de Vox para las elecciones a las Cortes de Castilla y León del 15 de marzo de 2026',
        'elecciones': 'Elecciones a las Cortes de Castilla y León · 15 de marzo de 2026',
        'pdf': '/programas/vox-sentido-comun-2026.pdf',
        'fuentePdf': 'https://www.voxespana.es/wp-content/uploads/2026/02/Programa-Electoral-VOX-CYL-2026.pdf',
        'fechaPdf': '2026-02-27',
        'notaMetodo': 'Las medidas y sus números son los del PDF. La categoría de cada medida sale de su capítulo. Los '
                      'colectivos, las palancas y los territorios se detectan con palabras clave.',
        'observaciones': [],
    },
}

CONFIG['figures'] = [
    ('3.000', 'euros', 'de deducción en el IRPF por el tercer hijo y siguientes', '3.000 € por el tercero y siguientes'),
    ('25 %', 'de la tierra cultivable', 'como superficie regable', 'ampliar la superficie regable al 25%'),
    ('20 %', 'de las vacantes', 'de la escala Ejecutiva de las policías locales, para militares', 'no inferior al 20% de las vacantes'),
]
CONFIG['repeals'] = [
    ('derogación de la Ley nacional de Cambio Climático', 'Ley de Cambio Climático y Transición Energética'),
    ('derogaremos todas las leyes que impongan adoctrinamiento', 'Leyes que «impongan adoctrinamiento»'),
    ('Derogaremos el punto 4 del artículo 7', 'Artículo 7.4 de la ley 1/2002'),
]

if __name__ == '__main__':
    main(CONFIG)
