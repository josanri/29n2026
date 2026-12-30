"""Extrae «20 punts per Europa», el programa de CiU / Coalició per Europa para las europeas (25M 2014, 8 pp.).

Maquetación del PDF (Arial 12 pt, en catalán):
- Página 1: portada («20 PUNTS PER EUROPA»).
- Páginas 2 a 8: 20 ejes numerados (`1. DRET A DECIDIR` a `20. DEMOCRÀCIA` en `Arial,Bold` 12 pt) con su desarrollo
  íntegro en `Arial` 12 pt.

Uso: python scripts/programas/extract_ciu_eu_2014.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

TOTAL = 20


def parse(doc):
    apartados = [{'titulo': '20 punts per Europa', 'pagina': 2}]
    puntos, actual = [], None
    for numero in range(2, len(doc) + 1):
        filas = []
        for b in doc[numero - 1].get_text('dict')['blocks']:
            for l in b.get('lines', []):
                s = sorted(l['spans'], key=lambda x: x['bbox'][0])
                txt = ''.join(x['text'] for x in s).strip()
                if not txt or l['bbox'][1] < 60 or l['bbox'][1] > 790:
                    continue
                filas.append((l['bbox'][1], round(s[0]['size'], 1), s[0]['font'], txt))
        filas.sort()
        for y, sz, fn, t in filas:
            if 'Bold' in fn and sz == 12.0:
                m = re.match(r'^(\d+)\.\s*(.*)', t)
                if m:
                    tit = m.group(2).strip()
                    tit = tit[:1].upper() + tit[1:].lower()
                    actual = {'apartado': 1, 'pagina': numero, 'titulo': tit, 'piezas': []}
                    puntos.append(actual)
                    continue
            if actual is not None and sz == 12.0:
                actual['piezas'].append(t)

    limpios = [
        {'apartado': p['apartado'], 'pagina': p['pagina'], 'titulo': p['titulo'], 'texto': unir(p['piezas'])}
        for p in puntos
    ]
    return apartados, limpios


CFG = {
    'id': 'ciu', 'partido': 'Convergència i Unió', 'siglas': 'CiU',
    'resultados': ['CEU'],
    'color': '#1b4f9c', 'claro': '#b6cde9',
    'programa': '20 punts per Europa',
    'subtitulo': 'Programa electoral de CiU (Coalició per Europa) para las elecciones al Parlamento Europeo del 25 de mayo de 2014',
    'elecciones': 'Elecciones al Parlamento Europeo · 25 de mayo de 2014',
    'pdf': '/programas/ciu-20-punts-per-europa-2014.pdf', 'paginas': 8, 'fecha': '2014-05-01',
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/parlamento_europeo/2014/ciu_coalicio_europeas2014.pdf',
    'total': TOTAL, 'unidad': 'medida', 'presentacion': lambda _d: '',
    'presentacion_titulo': '20 punts per Europa',
    'retoques_titulos': {},
    'observaciones': [
        'Recoge los 20 puntos del programa electoral de Convergència i Unió en catalán (original) para el 25M de 2014 (concurrió en Coalició per Europa, CEU).',
    ],
    'categorias': {1: 'exterior'},
    'excepciones': {
        'territorio': [1],
        'social': [2, 10, 12],
        'empleo': [3, 8, 17],
        'fiscalidad': [4],
        'innovacion': [5],
        'familia': [6],
        'infraestructuras': [7],
        'justicia': [9],
        'identidad': [11],
        'rural': [13],
        'seguridad': [14],
        'inmigracion': [15],
        'sanidad': [16],
        'democracia': [20],
    },
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
