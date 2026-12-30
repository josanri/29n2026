"""Extrae el resumen del programa de EAJ-PNV / Galeusca para las europeas (13J 2004, 3 páginas).

Maquetación del PDF (Arial 12 pt):
- Página 1: «INTRODUCCION.-» (presentación).
- Páginas 1 a 3: «PUNTOS PARA EUSKADI EN EUROPA.-» con 12 puntos numerados (`1.` a `12.` en `Arial,Bold` 12 pt).

Uso: python scripts/programas/extract_pnv_eu_2004.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
from prog_lib import ejecutar, unir

TOTAL = 12


def lineas_doc(doc):
    out = []
    for numero in range(1, len(doc) + 1):
        filas = []
        for b in doc[numero - 1].get_text('dict')['blocks']:
            for l in b.get('lines', []):
                s = sorted(l['spans'], key=lambda x: x['bbox'][0])
                txt = ''.join(x['text'] for x in s).strip()
                if txt:
                    filas.append((l['bbox'][1], 'Bold' in s[0]['font'], txt))
        filas.sort()
        for _, bold, txt in filas:
            out.append((numero, bold, txt))
    return out


def presentacion(doc):
    piezas = []
    en_intro = False
    for _, bold, t in lineas_doc(doc):
        if t.startswith('INTRODUCCION'):
            en_intro = True
            continue
        if t.startswith('PUNTOS PARA EUSKADI'):
            break
        if en_intro:
            piezas.append(t)
    return unir(piezas)


def parse(doc):
    apartados = [{'titulo': 'Puntos para Euskadi en Europa', 'pagina': 1}]
    puntos, actual = [], None
    en_puntos = False
    for numero, bold, t in lineas_doc(doc):
        if t.startswith('PUNTOS PARA EUSKADI'):
            en_puntos = True
            continue
        if not en_puntos:
            continue
        if bold:
            m = re.match(r'^(\d+)\.\s*(.*)', t)
            if m:
                actual = {'apartado': 1, 'pagina': numero, 'titulo': m.group(2).rstrip('.'), 'piezas': []}
                puntos.append(actual)
            elif actual is not None and not actual['piezas']:
                actual['titulo'] = (actual['titulo'] + ' ' + t).rstrip('.')
        elif actual is not None:
            actual['piezas'].append(t)

    limpios = [
        {'apartado': p['apartado'], 'pagina': p['pagina'], 'titulo': p['titulo'], 'texto': unir(p['piezas'])}
        for p in puntos
    ]
    return apartados, limpios


CFG = {
    'id': 'pnv', 'partido': 'EAJ-PNV', 'siglas': 'EAJ-PNV',
    'resultados': ['GALEUSCA'],
    'color': '#00833e', 'claro': '#a6dfc0',
    'programa': 'Resumen del Programa Electoral de EAJ-PNV para el 13-J',
    'subtitulo': 'Resumen del programa electoral de EAJ-PNV (Galeusca Pueblos de Europa) para las elecciones al Parlamento Europeo del 13 de junio de 2004',
    'elecciones': 'Elecciones al Parlamento Europeo · 13 de junio de 2004',
    'pdf': '/programas/pnv-galeusca-europeas-2004.pdf', 'paginas': 3, 'fecha': '2004-06-01',
    'fuente': 'https://www.eaj-pnv.eus/adjuntos/pnvDocumentos/17_archivo.pdf',
    'total': TOTAL, 'unidad': 'medida', 'presentacion': presentacion,
    'presentacion_titulo': 'Introducción · Galeusca Pueblos de Europa',
    'retoques_titulos': {},
    'observaciones': [
        'Resumen oficial de 3 páginas con los 12 puntos de EAJ-PNV (coalición Galeusca Pueblos de Europa) para las elecciones europeas del 13J de 2004.',
    ],
    'categorias': {1: 'territorio'},
    'excepciones': {
        'democracia': [2, 11],
        'empleo': [4, 5, 7],
        'infraestructuras': [6],
        'social': [8],
        'identidad': [9, 10],
        'exterior': [12],
    },
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
