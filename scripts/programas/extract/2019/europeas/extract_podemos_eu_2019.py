"""Extrae el programa de Podemos para las elecciones al Parlamento Europeo (26M 2019, 88 páginas).

Maquetación del PDF (tipografía Gotham, morado 0x612d62 / 0x714272):
- Páginas 5 y 6: presentación («Programa de Podemos para una Europa con más democracia...»).
- Páginas 9 a 87: 12 capítulos numerados (`Gotham-Medium` 16 pt morado `0x612d62`) agrupados en 3 ejes,
  con 227 medidas numeradas (`1.` a `227.` en `Gotham-Medium` 14 pt `0x714272`, título en `Gotham-Medium`
  12 pt `0x3c3c3b` y desarrollo en `Gotham-Light` 12 pt `0x3c3c3b`).

Uso: python scripts/programas/extract_podemos_eu_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

TOTAL = 227


def filas_pag(pagina):
    raw = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = sorted(l['spans'], key=lambda x: x['bbox'][0])
            txt = ''.join(x['text'] for x in s).strip()
            if not txt or l['bbox'][1] < 55 or l['bbox'][1] > 780:
                continue
            raw.append((l['bbox'][1], l['bbox'][0], round(s[0]['size'], 1), s[0]['color'], s[0]['font'], txt, s))
    raw.sort(key=lambda r: (r[0], r[1]))
    return raw


def presentacion(doc):
    piezas = []
    for numero in (5, 6):
        for _, _, sz, col, fn, t, _ in filas_pag(doc[numero - 1]):
            if sz == 12.0 and 'Light' in fn:
                piezas.append(t)
    return unir(piezas)


def parse(doc):
    apartados, puntos, actual = [], [], None
    for numero in range(9, len(doc) + 1):
        for y, x, sz, col, fn, t, spans in filas_pag(doc[numero - 1]):
            if sz == 20.0:
                actual = None
                continue
            if sz == 16.0 and col == 0x612d62 and fn == 'Gotham-Medium':
                m = re.match(r'^(\d+)\.\s*(.*)', t)
                if m:
                    apartados.append({'titulo': m.group(2), 'pagina': numero})
                elif apartados and apartados[-1]['pagina'] == numero:
                    apartados[-1]['titulo'] += ' ' + t
                actual = None
                continue
            if sz == 14.0 and col == 0x612d62:
                # Subtítulo de sección (1.1, 1.2, ...)
                actual = None
                continue
            if sz == 14.0 and col == 0x714272 and re.match(r'^\d+\.$', t):
                num = int(t[:-1])
                assert num == len(puntos) + 1, f'Esperada medida {len(puntos) + 1}, hallada {num} en p.{numero}'
                actual = {'apartado': len(apartados), 'pagina': numero, 'titulo_piezas': [], 'piezas': []}
                puntos.append(actual)
                continue
            if actual is not None and sz == 12.0 and col == 0x3c3c3b:
                if not actual['piezas'] and any(sp['font'] == 'Gotham-Medium' for sp in spans):
                    med = ''.join(sp['text'] for sp in spans if sp['font'] == 'Gotham-Medium').strip()
                    lig = ''.join(sp['text'] for sp in spans if sp['font'] != 'Gotham-Medium').strip()
                    if med:
                        actual['titulo_piezas'].append(med)
                    if lig:
                        actual['piezas'].append(lig)
                else:
                    actual['piezas'].append(t)

    limpios = []
    for p in puntos:
        titulo = unir(p['titulo_piezas']).rstrip('.')
        texto = unir(p['piezas'])
        if not titulo and texto:
            limpios.append({'apartado': p['apartado'], 'pagina': p['pagina'], 'piezas': [texto]})
        else:
            limpios.append({'apartado': p['apartado'], 'pagina': p['pagina'], 'titulo': titulo, 'texto': texto})
    return apartados, limpios


CFG = {
    'id': 'podemos', 'partido': 'Podemos', 'siglas': 'Podemos',
    'color': '#672f6c', 'claro': '#d5b9d8',
    'programa': 'Para una Europa con más democracia, derechos, justicia y futuro',
    'subtitulo': 'Programa electoral de Podemos para las elecciones al Parlamento Europeo del 26 de mayo de 2019',
    'elecciones': 'Elecciones al Parlamento Europeo · 26 de mayo de 2019',
    'pdf': '/programas/podemos-europeas-2019.pdf', 'paginas': 88, 'fecha': '2019-05-06',
    'fuente': 'https://podemos.info/wp-content/uploads/2019/05/Programa_completo_europeas_Podemos.pdf',
    'total': TOTAL, 'unidad': 'medida', 'presentacion': presentacion,
    'presentacion_titulo': 'Programa de Podemos para una Europa con más democracia, derechos, justicia y futuro',
    'retoques_titulos': {},
    'observaciones': [
        'Recoge las 227 medidas numeradas en los 12 capítulos del programa europeo de Podemos para el 26M de 2019.',
    ],
    'categorias': {
        1: 'democracia', 2: 'empleo', 3: 'justicia', 4: 'social', 5: 'social',
        6: 'inmigracion', 7: 'exterior', 8: 'exterior', 9: 'energia', 10: 'rural',
        11: 'territorio', 12: 'identidad',
    },
    'excepciones': {},
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
