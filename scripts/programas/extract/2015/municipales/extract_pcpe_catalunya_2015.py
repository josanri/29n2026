"""Extrae el tríptico del PCPC (PCPE en Cataluña) para las elecciones municipales del 24 de mayo de 2015 (2 páginas).

Maquetación del PDF (apaisado, tres columnas en la página 2, en catalán):
- Página 1 portada. Página 2: introducción en la primera columna (x = 41) y, en las otras dos (x = 324 y x = 608),
  los cinco «ejes centrales» del programa.
- Eje: título en negrita oblicua de 10 pt «N) …» (puede ocupar dos líneas) y texto de 9,6 pt.
- «Només amb el teu vot no serveix…» (negrita de 13 pt) cierra los ejes y abre el llamamiento final.

Uso: python scripts/programas/extract_pcpe_catalunya_2015.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import json
import re
import sys
from prog_lib import ejecutar, unir

TITULO = re.compile(r'^(\d)\)\s*(.*)$')


def parse(doc):
    filas = []
    for b in doc[1].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = [s for s in l['spans'] if s['text'].strip()]
            texto = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
            if not spans or not texto or l['bbox'][0] < 320:
                continue
            columna = 1 if l['bbox'][0] < 600 else 2
            filas.append({'col': columna, 'y': l['bbox'][1], 'texto': texto, 'tam': round(spans[0]['size'], 1),
                          'negrita': 'Bold' in spans[0]['font']})
    filas.sort(key=lambda f: (f['col'], f['y']))
    ejes, actual, previa = [], None, None
    for f in filas:
        if f['tam'] >= 12.5 and f['negrita']:
            break  # llamamiento final
        m = TITULO.match(f['texto']) if f['negrita'] else None
        if m:
            actual = {'n': int(m.group(1)), 'titulo': [m.group(2)], 'parrafos': [[]]}
            ejes.append(actual)
        elif actual is not None:
            if f['negrita'] and f['tam'] == 10.0 and not actual['parrafos'][0]:
                actual['titulo'].append(f['texto'])
            else:
                if previa is not None and f['y'] - previa > 13 and actual['parrafos'][-1] and f['col'] == previa_col:
                    actual['parrafos'].append([])
                actual['parrafos'][-1].append(f['texto'])
        previa, previa_col = f['y'], f['col']
    assert [e['n'] for e in ejes] == [1, 2, 3, 4, 5], [e['n'] for e in ejes]
    final = []
    for e in ejes:
        parrafos = [unir(p) for p in e['parrafos'] if p]
        final.append({'apartado': 1, 'pagina': 2, 'titulo': unir(e['titulo']).rstrip('.:'), 'texto': '\n\n'.join(parrafos)})
    return [{'titulo': 'Els eixos centrals del programa', 'pagina': 2}], final


CFG = {
    'id': 'pcpe-catalunya', 'partido': 'Partit Comunista del Poble de Catalunya', 'siglas': 'PCPC',
    'comunidad': 'Cataluña', 'color': '#b3141b', 'claro': '#f6d6d7',
    'programa': 'La veu de la classe obrera',
    'subtitulo': 'Tríptico del Partit Comunista del Poble de Catalunya (PCPC) para las elecciones municipales del 24 de mayo de 2015',
    'elecciones': 'Elecciones municipales · 24 de mayo de 2015',
    'pdf': '/programas/pcpe-catalunya-triptic-municipal-2015.pdf', 'paginas': 2,
    'fuente': 'https://pcpe.es/wp-content/uploads/2015/05/tripticCatala.pdf',
    'unidad': 'propuesta', 'presentacion': '', 'presentacion_titulo': 'Programa electoral',
    'observaciones': [
        'Tríptico de campaña en catalán del PCPC, el partido hermano del PCPE en Cataluña. No es un programa detallado: recoge los cinco ejes centrales de su propuesta y la introducción política.',
        'Cada eje es una propuesta y se publica entero, en el idioma original. Falta la traducción al castellano.',
    ],
    'categorias': {1: 'social'},
    'excepciones': {'social': [1], 'democracia': [2], 'administracion': [3], 'empleo': [4], 'exterior': [5]},
    'cifras': [], 'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae del tríptico en catalán del PCPC ({pdf}). Es un folleto de campaña, no un programa detallado. Los cinco '
        'ejes centrales numerados son las propuestas ({n} en total); el título es el del eje y el texto es el del eje entero. Todos '
        'forman un solo bloque. La categoría es la de cada eje, leído uno a uno. Los colectivos, las palancas y los territorios se '
        'detectan con palabras clave, por eso son una aproximación. El número de página es el del PDF.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
