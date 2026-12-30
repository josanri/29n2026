"""Extrae «España por Europa», el programa del PP para las elecciones europeas (25M 2014, 119 páginas).

Maquetación del PDF (Adobe InDesign, tipografía Gotham / VAGRounded):
- Páginas 3 a 23: Manifiesto electoral, «Un Partido fuerte en la UE» y «Más España en Europa» (presentación).
- Páginas 26 a 117: 24 capítulos (`4.1` a `7.3` en `GothamRounded-Medium` 19 pt blanco) agrupados en 4 bloques
  principales; cada capítulo incluye «LAS RAZONES» y «NUESTRAS SOLUCIONES», con 260 propuestas numeradas
  (`Gotham-Ultra` 14 pt azul `0x79c1` + texto en `GothamBook` 12 pt).

Uso: python scripts/programas/extract_pp_eu_2014.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

TOTAL = 260


def filas_pag(pagina):
    filas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = sorted(l['spans'], key=lambda x: x['bbox'][0])
            txt = ''.join(x['text'] for x in s).strip()
            if not txt or l['bbox'][1] > 785:
                continue
            filas.append((l['bbox'][1], l['bbox'][0], round(s[0]['size'], 1), s[0]['color'], s[0]['font'], txt))
    filas.sort(key=lambda r: (r[0], r[1]))
    return filas


def presentacion(doc):
    piezas = []
    for numero in range(4, 15):
        for _, _, sz, col, fn, t in filas_pag(doc[numero - 1]):
            if 'GothamBook' in fn and 11.5 <= sz <= 12.5 and col == 0x231f20:
                piezas.append(t)
    return unir(piezas)


def parse(doc):
    apartados, puntos, actual = [], [], None
    en_soluciones = False
    for numero in range(25, len(doc) + 1):
        for y, x, sz, col, fn, t in filas_pag(doc[numero - 1]):
            # Títulos de capítulo (4.1..7.3 en 19pt blanco)
            if sz == 19.0 and col == 0xffffff and 'GothamRounded' in fn:
                if re.match(r'^\d+\.\d+', t):
                    titulo = re.sub(r'^\d+\.\d+\.?\s*', '', t).strip()
                    apartados.append({'titulo': titulo, 'pagina': numero})
                    actual = None
                    en_soluciones = False
                elif apartados and apartados[-1]['pagina'] == numero:
                    apartados[-1]['titulo'] += ' ' + t
                continue
            if 'GothamBold' in fn and sz >= 15.0:
                if 'SOLUCIONES' in t.upper():
                    en_soluciones = True
                    actual = None
                elif 'RAZONES' in t.upper():
                    en_soluciones = False
                    actual = None
                continue
            if not en_soluciones or not apartados:
                continue
            if fn == 'Gotham-Ultra' and sz == 14.0 and re.match(r'^\d+\.\s*', t):
                cuerpo = re.sub(r'^\d+\.\s*', '', t).strip()
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [cuerpo]}
                puntos.append(actual)
            elif actual is not None and 'GothamBook' in fn and 11.5 <= sz <= 12.5 and x >= 80:
                actual['piezas'].append(t)

    return apartados, puntos


CFG = {
    'id': 'pp', 'partido': 'Partido Popular', 'siglas': 'PP',
    'color': '#1d84ce', 'claro': '#bfddf5',
    'programa': 'España por Europa',
    'subtitulo': 'Programa electoral del Partido Popular para las elecciones al Parlamento Europeo del 25 de mayo de 2014',
    'elecciones': 'Elecciones al Parlamento Europeo · 25 de mayo de 2014',
    'pdf': '/programas/pp-espana-por-europa-2014.pdf', 'paginas': 119, 'fecha': '2014-04-28',
    'fuente': 'https://www.pp.es/storage/2014/04/programa_electoral_europeas_2014.pdf',
    'total': TOTAL, 'unidad': 'medida', 'presentacion': presentacion,
    'presentacion_titulo': 'Manifiesto electoral «España por Europa»',
    'retoques_titulos': {'Xxi': 'XXI'},
    'observaciones': [
        'Recoge las 260 propuestas numeradas en «Nuestras soluciones» a lo largo de los 24 capítulos sectoriales del programa del PP para el 25M de 2014.',
    ],
    'categorias': {
        1: 'social', 2: 'familia', 3: 'social', 4: 'social', 5: 'educacion',
        6: 'familia', 7: 'social', 8: 'social', 9: 'identidad', 10: 'social',
        11: 'empleo', 12: 'empleo', 13: 'fiscalidad', 14: 'empleo', 15: 'energia',
        16: 'innovacion', 17: 'rural', 18: 'rural', 19: 'infraestructuras', 20: 'empleo',
        21: 'energia', 22: 'democracia', 23: 'seguridad', 24: 'exterior',
    },
    'excepciones': {},
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
