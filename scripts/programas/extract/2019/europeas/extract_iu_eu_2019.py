"""Extrae el programa de Izquierda Unida para las elecciones al Parlamento Europeo (26M 2019, 130 páginas).

Maquetación del PDF (IBM Plex Sans / Izquierda Beta):
- Página 2: índice.
- Páginas 3 a 130: 9 bloques numerados del 1 al 10 sin bloque 7 (`IzquierdaBeta-Book` 19,7 pt) con análisis
  introductorio y propuestas encabezadas por viñeta (`SymbolMT` `•`, ~558 propuestas). La cabecera de página
  (`PÁGINA X | PROGRAMA DE IZQUIERDA UNIDA...`, y < 60) se omite.

Uso: python scripts/programas/extract_iu_eu_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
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


def filas_pag(pagina):
    raw = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = sorted(l['spans'], key=lambda x: x['bbox'][0])
            txt = ''.join(x['text'] for x in s).strip()
            if not txt or l['bbox'][1] < 60 or l['bbox'][1] > 800:
                continue
            raw.append((l['bbox'][1], l['bbox'][0], round(s[0]['size'], 1), s[0]['font'], txt))
    raw.sort(key=lambda r: r[0])
    grupos = []
    for r in raw:
        if grupos and abs(grupos[-1][0][0] - r[0]) < 3.5:
            grupos[-1].append(r)
        else:
            grupos.append([r])
    filas = []
    for g in grupos:
        g.sort(key=lambda r: r[1])
        es_bullet = any(r[3] == 'SymbolMT' for r in g)
        texto = ' '.join(r[4] for r in g if r[3] != 'SymbolMT').strip()
        # Si hay viñeta, el x relevante es el del texto o de la viñeta
        x_texto = min((r[1] for r in g if r[3] != 'SymbolMT'), default=g[0][1])
        filas.append({
            'y': g[0][0], 'x': x_texto, 'tamano': g[0][2], 'fuente': g[0][3],
            'es_bullet': es_bullet, 'texto': texto,
        })
    return filas


def parse(doc):
    apartados, puntos, actual = [], [], None
    for numero in range(3, len(doc) + 1):
        for f in filas_pag(doc[numero - 1]):
            t = f['texto']
            if not t:
                continue
            if f['tamano'] >= 19.0 and 'IzquierdaBeta' in f['fuente']:
                if t.startswith('BLOQUE'):
                    titulo = re.sub(r'^BLOQUE\s+\d+\s*[-–—]\s*', '', t).strip()
                    apartados.append({'titulo': titulo, 'pagina': numero})
                elif apartados and apartados[-1]['pagina'] == numero:
                    apartados[-1]['titulo'] += ' ' + t
                actual = None
                continue
            if f['tamano'] >= 13.5 or (f['tamano'] == 10.9 and f['x'] < 80):
                actual = None
                continue
            if f['es_bullet'] and apartados:
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [t]}
                puntos.append(actual)
            elif actual is not None and f['tamano'] == 11.0:
                if f['x'] < 92:
                    actual = None
                else:
                    actual['piezas'].append(t)

    return apartados, puntos


CFG = {
    'id': 'iu', 'partido': 'Izquierda Unida', 'siglas': 'IU',
    'resultados': ['PODEMOS-IU'],
    'color': '#d81e28', 'claro': '#f4b7ba',
    'programa': 'Programa de Izquierda Unida para las Elecciones al Parlamento Europeo de 2019',
    'subtitulo': 'Programa completo de Izquierda Unida para las elecciones al Parlamento Europeo del 26 de mayo de 2019',
    'elecciones': 'Elecciones al Parlamento Europeo · 26 de mayo de 2019',
    'pdf': '/programas/iu-europeas-2019.pdf', 'paginas': 130, 'fecha': '2019-05-06',
    'fuente': 'https://izquierdaunida.org/wp-content/uploads/2019/05/Programa-completo-IU-Europeas-2019.pdf',
    'total': 558, 'unidad': 'medida', 'presentacion': lambda _d: '',
    'presentacion_titulo': 'Programa de Izquierda Unida para las Elecciones al Parlamento Europeo de 2019',
    'retoques_titulos': {},
    'observaciones': [
        'Recoge las propuestas encabezadas por viñeta en los 9 bloques temáticos del programa completo de Izquierda Unida para las europeas del 26M de 2019 (el documento original salta del bloque 6 al 8).',
    ],
    'categorias': {
        1: 'empleo', 2: 'democracia', 3: 'social', 4: 'social', 5: 'energia',
        6: 'rural', 7: 'justicia', 8: 'identidad', 9: 'exterior',
    },
    'excepciones': {},
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
