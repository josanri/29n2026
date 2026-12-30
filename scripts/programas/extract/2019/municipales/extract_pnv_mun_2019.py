"""Extrae el programa municipal y foral 2019–2023 de EAJ-PNV (26M 2019, 35 páginas, en euskera).

Maquetación del PDF (Adobe InDesign, dos columnas x < 280 y x >= 280, tipografías Brandon Grotesque y Avenir Next):
- Páginas 4 a 8: «Sarrera» (presentación).
- Páginas 9 a 33: 5 grandes bloques (`BrandonGrotesque-Bold` 13 pt verde `0x47a55c`) divididos en ámbitos
  temáticos (`BrandonGrotesque-Regular` 11 pt verde `0x47a55c`, p. ej. `INDUSTRIA`, `LEHEN SEKTOREA`, `KULTURA`...)
  con su texto en `AvenirNext-Regular` 9 pt.

Uso: python scripts/programas/extract_pnv_mun_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

from prog_lib import ejecutar, unir


def filas_2col(pagina):
    # Separar cabeceras de bloque (13pt verde) para que aparezcan antes que las columnas en esa página
    cabeceras, cols = [], [[], []]
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = sorted(l['spans'], key=lambda x: x['bbox'][0])
            txt = ''.join(x['text'] for x in s).strip()
            if not txt or l['bbox'][1] < 55 or l['bbox'][1] > 805:
                continue
            sz = round(s[0]['size'], 1)
            col = s[0]['color']
            fn = s[0]['font']
            if sz == 13.0 and col == 0x47a55c and 'Bold' in fn:
                cabeceras.append((l['bbox'][1], l['bbox'][0], sz, col, fn, txt))
            elif sz in (9.0, 11.0, 11.1):
                cidx = 0 if l['bbox'][0] < 280 else 1
                cols[cidx].append((l['bbox'][1], l['bbox'][0], sz, col, fn, txt))
    cabeceras.sort()
    cols[0].sort()
    cols[1].sort()
    return cabeceras + cols[0] + cols[1]


def presentacion(doc):
    piezas = []
    for numero in range(4, 9):
        for _, _, sz, col, fn, t in filas_2col(doc[numero - 1]):
            if sz == 9.0 and 'AvenirNext' in fn:
                piezas.append(t)
    return unir(piezas)


def parse(doc):
    apartados, puntos, actual = [], [], None
    for numero in range(9, 34):
        for y, x, sz, col, fn, t in filas_2col(doc[numero - 1]):
            if sz == 13.0 and col == 0x47a55c and 'Bold' in fn:
                if apartados and apartados[-1]['pagina'] == numero:
                    apartados[-1]['titulo'] += ' ' + t
                else:
                    apartados.append({'titulo': t, 'pagina': numero})
                actual = None
                continue
            if not apartados:
                continue
            if sz in (11.0, 11.1) and col == 0x47a55c and 'BrandonGrotesque-Regular' in fn:
                if actual is not None and not actual['piezas'] and actual['pagina'] == numero:
                    actual['titulo'] = unir([actual['titulo'], t])
                else:
                    actual = {'apartado': len(apartados), 'pagina': numero, 'titulo': t, 'piezas': []}
                    puntos.append(actual)
                continue
            if actual is not None and sz == 9.0 and 'AvenirNext' in fn:
                actual['piezas'].append(t)

    limpios = []
    for p in puntos:
        texto = unir(p['piezas'])
        if not texto:
            continue
        tit = p['titulo'].strip()
        tit = tit[:1].upper() + tit[1:].lower()
        tit = tit.replace('i+g+b', 'I+G+b')
        limpios.append({
            'apartado': p['apartado'], 'pagina': p['pagina'],
            'titulo': tit, 'texto': texto,
        })
    return apartados, limpios


CFG = {
    'id': 'pnv', 'partido': 'EAJ-PNV', 'siglas': 'EAJ-PNV',
    'color': '#00833e', 'claro': '#a6dfc0',
    'programa': 'Hauteskunde Programa · Udal eta Batzar Nagusietarako 2019–2023',
    'subtitulo': 'Programa electoral de EAJ-PNV para las elecciones municipales y forales del 26 de mayo de 2019 (en euskera)',
    'elecciones': 'Elecciones municipales · 26 de mayo de 2019',
    'pdf': '/programas/pnv-municipales-2019.pdf', 'paginas': 35, 'fecha': '2019-05-01',
    'fuente': 'https://www.eaj-pnv.eus/adjuntos/pdfs/hauteskunde19/eaj-pnv-hauteskunde-programa-2019.pdf',
    'total': 37, 'unidad': 'medida', 'presentacion': presentacion,
    'presentacion_titulo': 'Sarrera',
    'retoques_titulos': {'Eudel': 'EUDEL'},
    'observaciones': [
        'Recoge los ámbitos sectoriales de los 5 bloques del programa municipal y foral 2019–2023 de EAJ-PNV (en euskera, original).',
    ],
    'categorias': {
        1: 'empleo', 2: 'energia', 3: 'social', 4: 'democracia', 5: 'territorio',
    },
    'excepciones': {},
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
