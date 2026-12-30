"""Extrae el programa de Izquierda Unida para las elecciones europeas (12J 1994, 69 páginas).

Maquetación del PDF (Arial / Wingdings, una columna):
- Páginas 2–4: índice.
- Páginas 5–10: introducción.
- Páginas 11–69: 5 bloques (A. Modelo político, B. Modelo económico, C. Modelo de bienestar,
  D. Modelo de comunicación y cultura, E. Modelo de paz y solidaridad).
- Propuestas: líneas iniciadas con viñeta `Wingdings` (`§`) más su continuación en `Arial` 11.2 pt.

Uso: python scripts/programas/extract_iu_eu_1994.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

BLOQUES = [
    (11, 'Modelo político'),
    (22, 'Modelo económico'),
    (43, 'Modelo de bienestar'),
    (55, 'Modelo de comunicación y cultura'),
    (62, 'Modelo de paz y solidaridad'),
]


def limpiar_piezas(pagina):
    filas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            sp = sorted(l['spans'], key=lambda x: x['bbox'][0])
            if not sp:
                continue
            txt = ''.join(x['text'] for x in sp).strip()
            if not txt:
                continue
            if re.fullmatch(r'\d{1,3}', txt):
                continue
            es_bullet = sp[0]['font'] == 'Wingdings'
            if es_bullet:
                txt = re.sub(r'^[§•\-–\s\x00-\x1f\uf000-\uf0ff]+', '', txt).strip()
                if not txt:
                    continue
            filas.append((l['bbox'][1], round(sp[0]['size'], 1), sp[0]['font'], sp[0]['color'], txt, es_bullet))
    filas.sort(key=lambda r: r[0])
    return filas


def presentacion(doc):
    piezas = []
    for pi in range(5, 11):
        for _, sz, fn, _, t, _ in limpiar_piezas(doc[pi - 1]):
            if sz <= 11.5 and 'Arial' in fn and 'Bold' not in fn:
                piezas.append(t)
    return unir(piezas)


def bloque_de(pagina):
    b_idx = 0
    for i, (pag_ini, _) in enumerate(BLOQUES, 1):
        if pagina >= pag_ini:
            b_idx = i
    return b_idx


def parse(doc):
    apartados = [{'titulo': tit, 'pagina': pag} for pag, tit in BLOQUES]
    puntos = []
    actual = None
    for numero in range(11, len(doc) + 1):
        b_idx = bloque_de(numero)
        if actual and actual['apartado'] != b_idx:
            actual = None
        for _, sz, fn, col, t, es_bullet in limpiar_piezas(doc[numero - 1]):
            if re.match(r'^[A-E]\.\s*MODELO', t, re.I) or (sz >= 12.0 and 'Bold' in fn):
                actual = None
                continue
            if es_bullet:
                actual = {'apartado': b_idx, 'pagina': numero, 'piezas': [t]}
                puntos.append(actual)
            elif actual is not None and sz <= 11.5 and 'Arial' in fn:
                # Cortar en encabezados de anexo o subsección muy cortos en mayúsculas
                if t.isupper() and len(t) > 10:
                    actual = None
                    continue
                actual['piezas'].append(t)
    # Poda de posibles bloques sin medidas
    usados = sorted({p['apartado'] for p in puntos})
    mapa = {viejo: nuevo for nuevo, viejo in enumerate(usados, 1)}
    apartados = [apartados[v - 1] for v in usados]
    for p in puntos:
        p['apartado'] = mapa[p['apartado']]
    return apartados, puntos


CFG = {
    'id': 'iu', 'partido': 'Izquierda Unida', 'siglas': 'IU',
    'color': '#d81e28', 'claro': '#f4b7ba',
    'programa': 'Programa Electoral Elecciones Europeas 1994',
    'subtitulo': 'Programa electoral de Izquierda Unida para las elecciones al Parlamento Europeo del 12 de junio de 1994',
    'elecciones': 'Elecciones al Parlamento Europeo · 12 de junio de 1994',
    'pdf': '/programas/iu-europeas-1994.pdf', 'paginas': 69, 'fecha': '1994-06-01',
    'fuente': 'https://izquierdaunida.org/wp-content/uploads/2020/11/PROGRAMA-ELECTORAL-IU-EUROPEAS-1994.pdf',
    'unidad': 'medida', 'presentacion': presentacion,
    'presentacion_titulo': 'Introducción',
    'observaciones': [
        'Recoge las propuestas encabezadas por viñeta en los 5 bloques del programa europeo de Izquierda Unida para el 12J de 1994.',
    ],
    'categorias': {
        1: 'democracia', 2: 'innovacion', 3: 'social', 4: 'identidad', 5: 'exterior',
    },
    'excepciones': {},
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
