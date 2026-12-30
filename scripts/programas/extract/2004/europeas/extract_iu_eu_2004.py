"""Extrae el programa de Izquierda Unida para las elecciones europeas (13J 2004, 48 páginas).

Maquetación del PDF (ArialMT / SymbolMT, una columna):
- Páginas 2–13: introducción («1. Introducción: Necesitamos Europa... otra Europa»).
- Páginas 14–48: 7 bloques (2.1 a 2.7).
- Propuestas: líneas iniciadas con viñeta `SymbolMT` (`•`) más su continuación en `ArialMT` 11 pt.

Uso: python scripts/programas/extract_iu_eu_2004.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
    (14, 'Otra Constitución para Europa'),
    (17, 'Una Europa de paz y solidaridad'),
    (19, 'Otra política económica, políticas sociales y servicios públicos'),
    (35, 'Una Europa ecológica'),
    (39, 'Democratizar plenamente la Unión Europea'),
    (40, 'Una Europa de la igualdad y los derechos civiles'),
    (46, 'Libertad de comunicación y diversidad cultural'),
]


def limpiar_piezas(pagina):
    crudas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            sp = sorted(l['spans'], key=lambda x: x['bbox'][0])
            if not sp:
                continue
            txt = ''.join(x['text'] for x in sp).strip()
            if not txt:
                continue
            crudas.append((l['bbox'][1], l['bbox'][0], round(sp[0]['size'], 1), sp[0]['font'], txt))
    # Unir piezas que estén a la misma altura (la viñeta SymbolMT va en su propia línea unos pt antes/arriba)
    crudas.sort(key=lambda r: (r[0], r[1]))
    grupos = []
    for y, x, sz, fn, txt in crudas:
        if grupos and abs(y - grupos[-1]['y']) <= 3.5:
            grupos[-1]['items'].append((x, sz, fn, txt))
        else:
            grupos.append({'y': y, 'items': [(x, sz, fn, txt)]})
    filas = []
    for g in grupos:
        items = sorted(g['items'], key=lambda r: r[0])
        primero = items[0]
        es_bullet = primero[2] in ('SymbolMT', 'CourierNewPSMT') and bool(re.match(r'^[•o▪\-]\s*$', primero[3]))
        if es_bullet:
            rest = items[1:]
            if not rest:
                continue
            txt = ' '.join(r[3] for r in rest).strip()
            sz, fn = rest[0][1], rest[0][2]
        else:
            txt = ' '.join(r[3] for r in items).strip()
            es_bullet = primero[2] in ('SymbolMT', 'CourierNewPSMT') and bool(re.match(r'^[•o▪\-]\s*', txt))
            if es_bullet:
                txt = re.sub(r'^[•o▪\-–\s]+', '', txt).strip()
            sz, fn = primero[1], primero[2]
        if not txt or re.fullmatch(r'\d{1,3}', txt):
            continue
        filas.append((g['y'], sz, fn, txt, es_bullet))
    return filas


def presentacion(doc):
    piezas = []
    for pi in range(2, 6):
        for _, sz, fn, t, _ in limpiar_piezas(doc[pi - 1]):
            if sz <= 11.2 and 'Bold' not in fn:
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
    for numero in range(14, len(doc) + 1):
        b_idx = bloque_de(numero)
        if actual and actual['apartado'] != b_idx:
            actual = None
        for _, sz, fn, t, es_bullet in limpiar_piezas(doc[numero - 1]):
            if re.match(r'^2\.\d+\.', t) and (sz >= 11.5 or 'Bold' in fn):
                actual = None
                continue
            if es_bullet:
                actual = {'apartado': b_idx, 'pagina': numero, 'piezas': [t]}
                puntos.append(actual)
            elif actual is not None and sz <= 11.2 and 'Arial' in fn:
                if 'Bold' in fn and len(t) < 70 and not t.endswith('.'):
                    actual = None
                    continue
                actual['piezas'].append(t)
    usados = sorted({p['apartado'] for p in puntos})
    mapa = {viejo: nuevo for nuevo, viejo in enumerate(usados, 1)}
    apartados = [apartados[v - 1] for v in usados]
    for p in puntos:
        p['apartado'] = mapa[p['apartado']]
    return apartados, puntos


CFG = {
    'id': 'iu', 'partido': 'Izquierda Unida', 'siglas': 'IU',
    'color': '#d81e28', 'claro': '#f4b7ba',
    'programa': 'Necesitamos Europa... otra Europa',
    'subtitulo': 'Programa electoral de Izquierda Unida para las elecciones al Parlamento Europeo del 13 de junio de 2004',
    'elecciones': 'Elecciones al Parlamento Europeo · 13 de junio de 2004',
    'pdf': '/programas/iu-europeas-2004.pdf', 'paginas': 48, 'fecha': '2004-05-26',
    'fuente': 'https://izquierdaunida.org/wp-content/uploads/2020/11/PROGRAMA-ELECTORAL-IU-EUROPEAS-2004.pdf',
    'unidad': 'medida', 'presentacion': presentacion,
    'presentacion_titulo': 'Introducción: Necesitamos Europa... otra Europa',
    'observaciones': [
        'Recoge las propuestas encabezadas por viñeta en los 7 apartados programáticos (2.1 a 2.7) del programa europeo de Izquierda Unida para el 13J de 2004.',
    ],
    'categorias': {
        1: 'democracia', 2: 'exterior', 3: 'empleo', 4: 'energia',
        5: 'democracia', 6: 'social', 7: 'identidad',
    },
    'excepciones': {},
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
