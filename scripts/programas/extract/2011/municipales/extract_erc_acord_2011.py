"""Extrae el programa de Acord d'Esquerra (ERC Agramunt) para las elecciones municipales de 2011 (2 páginas).

Maquetación del PDF (PDFCreator / Word, fuente Calibri 12 pt):
- Cabecera de página 1: «PROGRAMA ELECTORAL ACORD D’ESQUERRA / MUNICIPALS 2011» (y ≈ 29,8).
- 11 bloques en `Calibri,Bold` 12 pt (x ≈ 28,3): GOVERN, ECONOMIA, URBANISME, SERVEIS I EQUIPAMENTS,
  PROMOCIÓ ECONÒMICA I TURISME, BENESTAR SOCIAL, SALUT I EDUCACIÓ, MEDI AMBIENT I AGRICULTURA,
  NUCLIS AGREGATS, CULTURA I FESTES, ASSOCIACIONISME, ESPORTS I JOVENTUT.
- 61 propuestas encabezadas por guion «-» (`MicrosoftSansSerif` 12 pt, x ≈ 46,3) y texto en `Calibri` 12 pt (x ≈ 64,3).

Uso: python scripts/programas/extract_erc_acord_2011.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import json
import sys
from prog_lib import ejecutar, unir

APARTADOS_TOTAL = 11


def lineas_pagina(pagina):
    filas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = sorted(l['spans'], key=lambda s: s['bbox'][0])
            texto = ''.join(s['text'] for s in spans).replace('\xa0', ' ').strip()
            if not texto:
                continue
            filas.append({
                'x': l['bbox'][0], 'y': l['bbox'][1], 'texto': texto,
                'fuente': spans[0]['font'], 'tam': round(spans[0]['size'], 1),
            })
    filas.sort(key=lambda f: (round(f['y'], 1), f['x']))
    return filas


def parse(doc):
    apartados, puntos = [], []
    actual = None

    def cerrar():
        nonlocal actual
        if actual and actual['piezas']:
            puntos.append({
                'apartado': actual['apartado'],
                'pagina': actual['pagina'],
                'piezas': [unir(actual['piezas'])],
            })
        actual = None

    for numero in range(1, len(doc) + 1):
        ls = lineas_pagina(doc[numero - 1])
        ys_guion = [l['y'] for l in ls if l['texto'] == '-' and l['x'] < 55]
        for l in ls:
            t, x, y, fuente = l['texto'], l['x'], l['y'], l['fuente']
            if numero == 1 and y < 40:
                continue
            if t == '-' and x < 55:
                continue
            if 'Bold' in fuente and x < 40:
                cerrar()
                apartados.append({'titulo': t, 'pagina': numero})
                continue
            if x >= 60:
                es_nuevo = any(abs(y - yg) < 6 for yg in ys_guion)
                if es_nuevo:
                    cerrar()
                    actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [t]}
                elif actual is not None:
                    actual['piezas'].append(t)
    cerrar()
    assert len(apartados) == APARTADOS_TOTAL, f'Esperados {APARTADOS_TOTAL} apartados, hay {len(apartados)}'
    return apartados, puntos


CFG = {
    'id': 'erc-acord-agramunt', 'partido': 'Acord d’Esquerra (ERC Agramunt)', 'siglas': 'Acord d’Esquerra',
    'comunidad': 'Cataluña', 'color': '#ffb232', 'claro': '#ffdfa8',
    'programa': 'Programa electoral Municipals 2011',
    'subtitulo': 'Programa electoral d’Acord d’Esquerra (ERC Agramunt) per a les eleccions municipals del 22 de maig de 2011',
    'elecciones': 'Elecciones municipales · 22 de mayo de 2011',
    'pdf': '/programas/erc-acord-agramunt-municipals-2011.pdf', 'paginas': 2, 'fecha': '2012-01-05',
    'fuente': 'https://locals.esquerra.cat/documents/programa-acord-desquerra-2011-2015.pdf',
    'unidad': 'propuesta', 'total': 61,
    'presentacion': '', 'presentacion_titulo': 'Programa electoral',
    'observaciones': [
        'Programa de la candidatura Acord d’Esquerra (ERC) al Ayuntamiento de Agramunt para las municipales de 2011, en catalán.',
        'El PDF no numera sus propuestas: cada guion dentro de los 11 apartados es una propuesta (61 en total). La fecha del archivo PDF (2012-01-05) corresponde a su publicación digital posterior.',
    ],
    'categorias': {
        1: 'democracia',        # GOVERN
        2: 'administracion',    # ECONOMIA
        3: 'infraestructuras',  # URBANISME
        4: 'infraestructuras',  # SERVEIS I EQUIPAMENTS
        5: 'empleo',            # PROMOCIÓ ECONÒMICA I TURISME
        6: 'social',            # BENESTAR SOCIAL, SALUT I EDUCACIÓ
        7: 'energia',           # MEDI AMBIENT I AGRICULTURA
        8: 'administracion',    # NUCLIS AGREGATS
        9: 'identidad',         # CULTURA I FESTES
        10: 'social',           # ASSOCIACIONISME
        11: 'identidad',        # ESPORTS I JOVENTUT
    },
    'excepciones': {
        'administracion': [5],
        'energia': [6, 44],
        'seguridad': [7, 35],
        'sanidad': [18, 31],
        'familia': [19, 29],
        'social': [20, 57, 58],
        'identidad': [21, 32],
        'democracia': [23, 46, 47],
        'innovacion': [27, 28],
        'rural': [40, 41, 42],
        'fiscalidad': [45],
    },
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

NOTA = (
    'El texto se extrae del PDF del programa electoral de Acord d’Esquerra (ERC Agramunt) para las municipales de 2011 '
    '({pdf}; la fecha del metadato corresponde a la creación posterior del archivo), redactado en catalán. '
    'El original no numera sus propuestas: aquí cada punto encabezado por guion en los 11 apartados es una propuesta '
    '({n} en total). La categoría es la de cada propuesta, leída una a una. Los colectivos, las palancas y los '
    'territorios se detectan con palabras clave, por eso son una aproximación. El número de página es el del PDF.'
)

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
