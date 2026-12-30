"""Extrae «Por la Europa de las personas: Reinicia Europa», programa de EQUO para las europeas (25M 2014, 72 pp.).

Maquetación del PDF (Arial):
- Páginas 1 a 4: introducción («Por la Europa de las personas: Reinicia Europa»).
- Páginas 5 a 72: 6 bloques principales (`Arial,Bold` 18 pt: `1. Democracia...` a `6. Juventud`), subdivididos en
  apartados (`Arial` 14 pt) que contienen 273 medidas numeradas (`1.1.1`, `1.1.2`, ..., `6.x.y`).

Uso: python scripts/programas/extract_equo_eu_2014.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

TOTAL = 273


def filas_pag(pagina):
    filas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = sorted(l['spans'], key=lambda x: x['bbox'][0])
            txt = ''.join(x['text'] for x in s).strip()
            if not txt or l['bbox'][1] < 85 or l['bbox'][1] > 730:
                continue
            filas.append((l['bbox'][1], l['bbox'][0], round(s[0]['size'], 1), s[0]['font'], txt))
    filas.sort(key=lambda r: (r[0], r[1]))
    return filas


def presentacion(doc):
    piezas = []
    for numero in range(1, 5):
        for _, _, sz, fn, t in filas_pag(doc[numero - 1]):
            if sz == 11.0:
                piezas.append(t)
    return unir(piezas)


def parse(doc):
    apartados, puntos, actual = [], [], None
    for numero in range(5, len(doc) + 1):
        for y, x, sz, fn, t in filas_pag(doc[numero - 1]):
            if sz == 18.0 and 'Bold' in fn:
                if re.match(r'^\d+\.\s', t):
                    titulo = re.sub(r'^\d+\.\s*', '', t).rstrip(':').strip()
                    apartados.append({'titulo': titulo, 'pagina': numero})
                elif apartados and apartados[-1]['pagina'] == numero:
                    apartados[-1]['titulo'] = (apartados[-1]['titulo'] + ' ' + t).rstrip(':').strip()
                actual = None
                continue
            if sz == 14.0:
                actual = None
                continue
            if not apartados:
                continue
            m = re.match(r'^(\d+\.\d+\.\d+)\.?\s+(.*)', t)
            if sz == 11.0 and m:
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [m.group(2)]}
                puntos.append(actual)
            elif actual is not None and sz == 11.0:
                actual['piezas'].append(t)

    return apartados, puntos


CFG = {
    'id': 'equo', 'partido': 'EQUO', 'siglas': 'EQUO',
    'resultados': ['PRIMAVERA EUROPEA'],
    'color': '#78be20', 'claro': '#cde9a8',
    'programa': 'Por la Europa de las personas: Reinicia Europa',
    'subtitulo': 'Programa electoral de EQUO para las elecciones al Parlamento Europeo del 25 de mayo de 2014 (coalición Primavera Europea)',
    'elecciones': 'Elecciones al Parlamento Europeo · 25 de mayo de 2014',
    'pdf': '/programas/equo-europeas-2014.pdf', 'paginas': 72, 'fecha': '2014-05-01',
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/parlamento_europeo/2014/equo_europeas2014.pdf',
    'total': TOTAL, 'unidad': 'medida', 'presentacion': presentacion,
    'presentacion_titulo': 'Por la Europa de las personas: Reinicia Europa',
    'retoques_titulos': {},
    'observaciones': [
        'Recoge las 273 medidas numeradas en los 6 bloques del programa europeo de EQUO para el 25M de 2014 (concurrió en coalición bajo Primavera Europea).',
    ],
    'categorias': {
        1: 'democracia', 2: 'social', 3: 'empleo', 4: 'energia', 5: 'exterior', 6: 'familia',
    },
    'excepciones': {},
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
