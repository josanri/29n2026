"""Extrae «Nuestros Compromisos», el programa del PP para las elecciones europeas (9J 2024, 22 páginas).

Maquetación del PDF (Adobe InDesign, tipografía Druk Condensed y Montserrat, dos columnas):
- Página 2: presentación («Europa es un proyecto de libertad»).
- Páginas 4 a 21: 4 bloques («Desafío Democrático», «Desafío Social y Cultural», «Desafío Económico e Industrial»
  y «Desafío Geoestratégico» en `DrukCondensed-Super` 77 pt) con 80 compromisos numerados (`1.` a `80.` en
  `Montserrat-Black` 11 pt cian + continuación del título en `Montserrat-SemiBold` 11 pt azul oscuro y cuerpo en
  `Montserrat-Regular` 11 pt negro). Las páginas van a dos columnas (x < 280 izquierda, x >= 280 derecha) y los
  compromisos se ordenan por su número impreso del 1 al 80.

Uso: python scripts/programas/extract_pp_eu_2024.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

TOTAL = 80


def presentacion(doc):
    cols = [[], []]
    for b in doc[1].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = sorted(l['spans'], key=lambda x: x['bbox'][0])
            txt = ''.join(x['text'] for x in s).strip()
            if not txt or round(s[0]['size'], 1) != 11.0 or s[0]['color'] != 0x231f20:
                continue
            cols[0 if l['bbox'][0] < 280 else 1].append((l['bbox'][1], txt))
    cols[0].sort()
    cols[1].sort()
    return unir([t for _, t in cols[0]] + [t for _, t in cols[1]])


def parse(doc):
    apartados, puntos, actual = [], [], None
    for numero in range(4, 22):
        # Leer en orden de columnas (izquierda x < 280, derecha x >= 280)
        filas = []
        for b in doc[numero - 1].get_text('dict')['blocks']:
            for l in b.get('lines', []):
                s = sorted(l['spans'], key=lambda x: x['bbox'][0])
                txt = ''.join(x['text'] for x in s).strip()
                if not txt or l['bbox'][1] > 790:
                    continue
                fn, sz, col = s[0]['font'], round(s[0]['size'], 1), s[0]['color']
                filas.append((0 if l['bbox'][0] < 280 else 1, l['bbox'][1], fn, sz, col, txt))
        filas.sort(key=lambda r: (r[0], r[1]))

        for cidx, y, fn, sz, col, t in filas:
            if sz >= 70.0 and 'Druk' in fn:
                if t == 'PROPUESTAS':
                    actual = None
                    continue
                if apartados and apartados[-1]['pagina'] == numero:
                    apartados[-1]['titulo'] += ' ' + t
                else:
                    apartados.append({'titulo': t, 'pagina': numero})
                actual = None
                continue
            if fn == 'Montserrat-Black' and sz == 11.0 and col == 0x68cce7:
                m = re.match(r'^(\d+)\.\s*(.*)', t)
                if m:
                    actual = {
                        'pdf_n': int(m.group(1)), 'apartado': len(apartados), 'pagina': numero,
                        'titulo': m.group(2), 'piezas': [],
                    }
                    puntos.append(actual)
                    continue
            if actual is not None and sz == 11.0:
                if fn == 'Montserrat-SemiBold' and col == 0x2f518e and not actual['piezas']:
                    actual['titulo'] += ' ' + t
                elif col == 0x231f20:
                    actual['piezas'].append(t)

    # Ordenar estrictamente por el número impreso (1..80)
    puntos.sort(key=lambda p: p['pdf_n'])
    limpios = [
        {'apartado': p['apartado'], 'pagina': p['pagina'], 'titulo': p['titulo'], 'texto': unir(p['piezas'])}
        for p in puntos
    ]
    return apartados, limpios


CFG = {
    'id': 'pp', 'partido': 'Partido Popular', 'siglas': 'PP',
    'color': '#1d84ce', 'claro': '#bfddf5',
    'programa': 'Nuestros Compromisos',
    'subtitulo': 'Programa electoral del Partido Popular para las elecciones al Parlamento Europeo del 9 de junio de 2024',
    'elecciones': 'Elecciones al Parlamento Europeo · 9 de junio de 2024',
    'pdf': '/programas/pp-nuestros-compromisos-europeas-2024.pdf', 'paginas': 22, 'fecha': '2024-06-03',
    'fuente': 'https://www.pp.es/storage/2024/06/nuestros_compromisos.pdf',
    'total': TOTAL, 'unidad': 'compromiso', 'presentacion': presentacion,
    'presentacion_titulo': 'Europa es un proyecto de libertad',
    'retoques_titulos': {},
    'observaciones': [
        'Recoge los 80 compromisos numerados en los cuatro desafíos del documento oficial del PP para el 9J de 2024.',
    ],
    'categorias': {
        1: 'democracia', 2: 'social', 3: 'empleo', 4: 'exterior',
    },
    'excepciones': {},
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
