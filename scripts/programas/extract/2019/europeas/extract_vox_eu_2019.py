"""Extrae el programa de VOX para las elecciones al Parlamento Europeo (26M 2019, 25 páginas).

Maquetación del PDF (Open Sans, color azul oscuro 0x312783, texto con acentos NFD):
- Páginas 2 a 7 (hasta «SOBERANÍA Y LIBERTAD POLÍTICA»): Preámbulo.
- Páginas 7 a 24: 15 bloques en negrita mayúsculas (`OpenSans-Bold` 11 pt) que agrupan exactamente
  100 medidas numeradas (`1.` a `100.`). La cabecera de página (y < 90) se omite.

Uso: python scripts/programas/extract_vox_eu_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
import unicodedata
from prog_lib import ejecutar, unir

TOTAL = 100
BLOQUES_TITULOS = {
    'SOBERANÍA Y LIBERTAD POLÍTICA',
    'VALORES Y LIBERTADES',
    'RELACIONES INTERNACIONALES',
    'INMIGRACIÓN',
    'ASILO',
    'LIBERTAD, SEGURIDAD Y JUSTICIA',
    'TERRORISMO',
    'MEDIO RURAL',
    'COMERCIO INTERNACIONAL',
    'AGRICULTURA',
    'INNOVACIÓN',
    'MEDIOAMBIENTE',
    'MERCADO ÚNICO DIGITAL',
    'EDUCACIÓN Y MERCADO LABORAL',
    'DEFENSA',
}


def lineas_pag(pagina):
    filas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = sorted(l['spans'], key=lambda x: x['bbox'][0])
            txt = unicodedata.normalize('NFC', ''.join(x['text'] for x in s)).strip()
            if not txt or l['bbox'][1] < 85 or l['bbox'][1] > 780:
                continue
            filas.append((l['bbox'][1], round(s[0]['size'], 1), s[0]['font'], txt))
    filas.sort()
    return filas


def presentacion(doc):
    piezas = []
    for numero in range(2, 8):
        for _, sz, fn, t in lineas_pag(doc[numero - 1]):
            if t == 'PREÁMBULO':
                continue
            if t in BLOQUES_TITULOS:
                return unir(piezas)
            if sz == 11.0:
                piezas.append(t)
    return unir(piezas)


def parse(doc):
    apartados, puntos, actual = [], [], None
    en_cuerpo = False
    for numero in range(7, len(doc)):
        for _, sz, fn, t in lineas_pag(doc[numero - 1]):
            if sz != 11.0:
                continue
            if 'Bold' in fn and t in BLOQUES_TITULOS:
                en_cuerpo = True
                apartados.append({'titulo': t, 'pagina': numero})
                actual = None
                continue
            if not en_cuerpo:
                continue
            m = re.match(r'^(\d+)\.\s+(.*)', t)
            if m and int(m.group(1)) == len(puntos) + 1:
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [m.group(2)]}
                puntos.append(actual)
            elif actual is not None:
                actual['piezas'].append(t)
    return apartados, puntos


CFG = {
    'id': 'vox', 'partido': 'VOX', 'siglas': 'VOX',
    'color': '#63be21', 'claro': '#c5eaa9',
    'programa': 'Programa electoral para las elecciones europeas de 2019',
    'subtitulo': 'Cien medidas de VOX para las elecciones al Parlamento Europeo del 26 de mayo de 2019',
    'elecciones': 'Elecciones al Parlamento Europeo · 26 de mayo de 2019',
    'pdf': '/programas/vox-europeas-2019.pdf', 'paginas': 25, 'fecha': '2019-05-06',
    'fuente': 'https://www.voxespana.es/wp-content/uploads/2019/05/Programa-Europeas-2019_web.pdf',
    'total': TOTAL, 'unidad': 'medida', 'presentacion': presentacion,
    'presentacion_titulo': 'Preámbulo',
    'retoques_titulos': {},
    'observaciones': [
        'Recoge las 100 medidas numeradas en los 15 bloques del programa oficial de VOX para las elecciones europeas del 26M de 2019.',
    ],
    'categorias': {
        1: 'territorio', 2: 'identidad', 3: 'exterior', 4: 'inmigracion', 5: 'inmigracion',
        6: 'justicia', 7: 'seguridad', 8: 'rural', 9: 'empleo', 10: 'rural',
        11: 'innovacion', 12: 'energia', 13: 'innovacion', 14: 'educacion', 15: 'seguridad',
    },
    'excepciones': {},
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
