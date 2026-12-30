"""Extrae el programa de Izquierda Unida para las elecciones europeas (13J 1999, 112 páginas).

Maquetación del PDF (Arial / Wingdings, una columna):
- Páginas 2–4: índice.
- Páginas 5–10: introducción de Julio Anguita.
- Páginas 11–111: bloques A–G y anexos I–VII.
- Propuestas: líneas iniciadas con viñeta `Wingdings` (`§`) más su continuación en `Arial` 11.2 pt.

Uso: python scripts/programas/extract_iu_eu_1999.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
    (11, 'El proceso histórico de la construcción europea'),
    (14, 'Propuesta institucional para la Unión Europea'),
    (22, 'La ciudadanía de la Unión Europea'),
    (24, 'Migraciones, refugio y asilo'),
    (31, 'Aspectos económicos y sociales'),
    (56, 'Europa igualitaria y sostenible: medio ambiente'),
    (66, 'Política internacional'),
    (81, 'Anexo: Comunicación y cultura'),
    (88, 'Anexo: CCAA y municipios en la Unión Europea'),
    (90, 'Anexo: Servicios públicos en la Unión Europea'),
    (95, 'Anexo: Mujer'),
    (96, 'Anexo: Bienestar social y políticas sociales'),
    (104, 'Anexo: Declaración Izquierda Unitaria Europea'),
    (106, 'Anexo: Convención Europea por el Pleno Empleo'),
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
            if 'C/Olimpo 35' in txt or 'www.izquierda-unida.es' in txt:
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
    for numero in range(11, len(doc)):
        b_idx = bloque_de(numero)
        if actual and actual['apartado'] != b_idx:
            actual = None
        for _, sz, fn, col, t, es_bullet in limpiar_piezas(doc[numero - 1]):
            if sz >= 13.0 or (sz >= 11.2 and 'Bold' in fn and re.match(r'^([A-G]-\d|[IVX]+\.)', t)):
                actual = None
                continue
            if es_bullet:
                actual = {'apartado': b_idx, 'pagina': numero, 'piezas': [t]}
                puntos.append(actual)
            elif actual is not None and sz <= 11.5 and 'Arial' in fn:
                if t.isupper() and len(t) > 12:
                    actual = None
                    continue
                actual['piezas'].append(t)
    usados = sorted({p['apartado'] for p in puntos})
    mapa = {viejo: nuevo for nuevo, viejo in enumerate(usados, 1)}
    apartados_orig = apartados
    apartados = [apartados_orig[v - 1] for v in usados]
    for p in puntos:
        p['apartado'] = mapa[p['apartado']]
    return apartados, puntos


CFG = {
    'id': 'iu', 'partido': 'Izquierda Unida', 'siglas': 'IU',
    'color': '#d81e28', 'claro': '#f4b7ba',
    'programa': 'Por la Europa de los Ciudadanos',
    'subtitulo': 'Programa electoral de Izquierda Unida para las elecciones al Parlamento Europeo del 13 de junio de 1999',
    'elecciones': 'Elecciones al Parlamento Europeo · 13 de junio de 1999',
    'pdf': '/programas/iu-europeas-1999.pdf', 'paginas': 112, 'fecha': '1999-05-25',
    'fuente': 'https://izquierdaunida.org/wp-content/uploads/2020/11/PROGRAMA-ELECTORAL-IU-EUROPEAS-1999.pdf',
    'unidad': 'medida', 'presentacion': presentacion,
    'presentacion_titulo': 'Introducción (Julio Anguita)',
    'observaciones': [
        'Recoge las propuestas encabezadas por viñeta en los bloques y anexos del programa europeo de Izquierda Unida para el 13J de 1999.',
        'La fecha del PDF (1999-05-25) procede del nombre interno del archivo original («250599.PDF»).',
    ],
    'categorias': {
        1: 'democracia', 2: 'democracia', 3: 'inmigracion', 4: 'empleo',
        5: 'energia', 6: 'exterior', 7: 'identidad', 8: 'territorio',
        9: 'administracion', 10: 'social', 11: 'social', 12: 'empleo',
    },
    'excepciones': {},
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
