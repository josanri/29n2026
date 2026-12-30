"""Extrae el programa extenso del Partido Popular para las elecciones europeas (7J 2009, 84 páginas).

Maquetación del PDF (TimesNewRoman / SymbolMT, una columna):
- Páginas 2–3: índice.
- Páginas 4–9: capítulo I (Introducción).
- Páginas 10–84: 12 bloques (II a XIII).
- Propuestas: líneas iniciadas con viñeta `SymbolMT` (`•`) o `●` más su continuación en `TimesNewRomanPSMT` 12 pt.

Uso: python scripts/programas/extract_pp_eu_2009.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
    (10, 'Apostamos por la integración europea'),
    (12, 'Una nueva estrategia económica contra la crisis'),
    (23, 'Innovación, nuevas tecnologías y sociedad de la información'),
    (28, 'Educación y formación para el empleo'),
    (34, 'Bienestar social y lucha contra la exclusión'),
    (39, 'Cambio climático y política energética común'),
    (43, 'Redes de transportes e infraestructuras'),
    (48, 'Agricultura, ganadería y pesca'),
    (59, 'Política regional y cohesión territorial'),
    (62, 'Política presupuestaria europea'),
    (67, 'Seguridad, justicia e inmigración'),
    (77, 'Política exterior común'),
]


def limpiar_piezas(pagina):
    filas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            sp = sorted(l['spans'], key=lambda x: x['bbox'][0])
            if not sp:
                continue
            txt = ''.join(x['text'] for x in sp).strip()
            if not txt or re.fullmatch(r'\d{1,3}', txt):
                continue
            es_bullet = (sp[0]['font'] == 'SymbolMT' or txt.startswith('●')) and not txt.startswith('·')
            if es_bullet:
                txt = re.sub(r'^[•●▪\-–\s\uf000-\uf0ff]+', '', txt).strip()
                if not txt:
                    continue
            filas.append((l['bbox'][1], round(sp[0]['size'], 1), sp[0]['font'], sp[0]['color'], txt, es_bullet))
    filas.sort(key=lambda r: r[0])
    return filas


def presentacion(doc):
    piezas = []
    for pi in range(4, 8):
        for _, sz, fn, col, t, _ in limpiar_piezas(doc[pi - 1]):
            if col == 0x0 and sz == 12.0 and 'Bold' not in fn:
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
    for numero in range(10, len(doc) + 1):
        b_idx = bloque_de(numero)
        if actual and actual['apartado'] != b_idx:
            actual = None
        for _, sz, fn, col, t, es_bullet in limpiar_piezas(doc[numero - 1]):
            if col == 0xff and sz >= 12.0:
                actual = None
                continue
            if 'Bold' in fn and len(t) < 85 and not t.endswith('.') and not es_bullet:
                actual = None
                continue
            if es_bullet:
                actual = {'apartado': b_idx, 'pagina': numero, 'piezas': [t]}
                puntos.append(actual)
            elif actual is not None and sz <= 12.5 and col == 0x0:
                actual['piezas'].append(t)
    usados = sorted({p['apartado'] for p in puntos})
    mapa = {viejo: nuevo for nuevo, viejo in enumerate(usados, 1)}
    apartados = [apartados[v - 1] for v in usados]
    for p in puntos:
        p['apartado'] = mapa[p['apartado']]
    return apartados, puntos


CFG = {
    'id': 'pp', 'partido': 'Partido Popular', 'siglas': 'PP',
    'color': '#0056a6', 'claro': '#a8c8ea',
    'programa': 'Programa Electoral Extenso Europeas 2009',
    'subtitulo': 'Programa electoral del Partido Popular para las elecciones al Parlamento Europeo del 7 de junio de 2009',
    'elecciones': 'Elecciones al Parlamento Europeo · 7 de junio de 2009',
    'pdf': '/programas/pp-europeas-2009.pdf', 'paginas': 84, 'fecha': '2009-05-14',
    'fuente': 'https://web.archive.org/web/20090612004700id_/http://pp.es/pp_elecciones_europeas/pdf/p_extenso.pdf',
    'unidad': 'medida', 'presentacion': presentacion,
    'presentacion_titulo': 'I. Introducción',
    'observaciones': [
        'Recoge las propuestas encabezadas por viñeta en los 12 capítulos temáticos (II a XIII) del programa extenso del PP para las europeas del 7J de 2009 (copia de Wayback Machine).',
    ],
    'categorias': {
        1: 'exterior', 2: 'empleo', 3: 'innovacion', 4: 'educacion',
        5: 'social', 6: 'energia', 7: 'infraestructuras', 8: 'rural',
        9: 'territorio', 10: 'administracion', 11: 'seguridad', 12: 'exterior',
    },
    'excepciones': {},
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
