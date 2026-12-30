"""Extrae el programa de Izquierda Unida para las elecciones europeas (7J 2009, 52 páginas).

Maquetación del PDF (TradeGothic / Wingdings3, dos columnas x < 290 y x >= 290):
- Página 2: presentación («Queridos amigos y amigas»).
- Páginas 5 a 52: 5 bloques (`A` a `E`, letra 34,2 pt + título `TradeGothic-Bold` 26,6 pt) que agrupan
  las propuestas encabezadas por viñeta (`Wingdings3` 8,6 pt). El pie de página (`y > 760`) se omite.

Uso: python scripts/programas/extract_iu_eu_2009.py <pdf> <salida.json> [--depurar <volcado.txt>]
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


def filas_pag_2col(pagina):
    raw = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = sorted(l['spans'], key=lambda x: x['bbox'][0])
            txt = ''.join(x['text'] for x in s).strip()
            if not txt or l['bbox'][1] > 760:
                continue
            es_bullet = s[0]['font'] == 'Wingdings3'
            limpio = re.sub(r'^[\x00-\x1f\uf000-\uf0ff]+\s*', '', txt) if es_bullet else txt
            if not limpio:
                continue
            col_idx = 0 if l['bbox'][0] < 290 else 1
            raw.append((col_idx, l['bbox'][1], l['bbox'][0], round(s[0]['size'], 1), s[0]['color'], s[0]['font'], limpio, es_bullet))
    raw.sort(key=lambda r: (r[0], r[1], r[2]))
    return raw


def presentacion(doc):
    piezas = []
    for _, _, _, sz, _, fn, t, _ in filas_pag_2col(doc[1]):
        if sz <= 11.0 and 'TradeGothic' in fn:
            piezas.append(t)
    return unir(piezas)


def parse(doc):
    apartados, puntos, actual = [], [], None
    for numero in range(5, len(doc) + 1):
        # Detectar portadilla de bloque (34.2pt letra A-E + 26.6pt título)
        tit_bloque = []
        es_portadilla = False
        for _, y, x, sz, col, fn, t, _ in filas_pag_2col(doc[numero - 1]):
            if sz == 34.2 and re.match(r'^[A-E]$', t):
                es_portadilla = True
            elif sz == 26.6 and 'Bold' in fn:
                tit_bloque.append((y, t))
        if es_portadilla and tit_bloque:
            tit_bloque.sort()
            apartados.append({'titulo': ' '.join(t for _, t in tit_bloque), 'pagina': numero})
            actual = None
            continue

        for col_idx, y, x, sz, col, fn, t, es_bullet in filas_pag_2col(doc[numero - 1]):
            if sz >= 13.5 or (sz == 11.4 and col == 0xe41937):
                actual = None
                continue
            if not apartados:
                continue
            if es_bullet:
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [t]}
                puntos.append(actual)
            elif actual is not None and 9.0 <= sz <= 10.6:
                actual['piezas'].append(t)

    return apartados, puntos


CFG = {
    'id': 'iu', 'partido': 'Izquierda Unida', 'siglas': 'IU',
    'color': '#d81e28', 'claro': '#f4b7ba',
    'programa': 'Programa Electoral Elecciones Europeas 2009',
    'subtitulo': 'Programa electoral de Izquierda Unida para las elecciones al Parlamento Europeo del 7 de junio de 2009',
    'elecciones': 'Elecciones al Parlamento Europeo · 7 de junio de 2009',
    'pdf': '/programas/iu-europeas-2009.pdf', 'paginas': 52, 'fecha': '2009-05-01',
    'fuente': 'https://izquierdaunida.org/descargar-adjunto/6d7F_gkDIlgLZrUJAlkasw,,',
    'total': 280, 'unidad': 'medida', 'presentacion': presentacion,
    'presentacion_titulo': 'Presentación',
    'retoques_titulos': {},
    'observaciones': [
        'Recoge las propuestas encabezadas por viñeta en los 5 bloques del programa europeo de Izquierda Unida para el 7J de 2009 (concurrió en coalición IU-ICV-EUiA-BA).',
    ],
    'categorias': {
        1: 'democracia', 2: 'empleo', 3: 'social', 4: 'justicia', 5: 'exterior',
    },
    'excepciones': {},
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
