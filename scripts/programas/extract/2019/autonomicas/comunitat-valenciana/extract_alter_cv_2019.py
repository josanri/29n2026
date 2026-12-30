"""Extrae las propuestas del programa de Alternativa Republicana (ALTER) para las Corts Valencianes de 2019 (9 páginas).

Maquetación del PDF:
- Times New Roman. Los temas se titulan con una línea de 14 o 15 pt (a veces en dos líneas). Cada propuesta es una viñeta «•»
  (OpenSymbol, x = 75) con el texto a su derecha (x = 93); la viñeta puede quedar un punto por encima del texto.
- La página 1 es una imagen y la introducción de la página 2 (antes del primer tema) no cuenta.
- Las líneas con las palabras separadas por muchos espacios se normalizan.

Uso: python scripts/programas/extract_alter_cv_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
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


def lineas(pagina):
    crudas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            sp = l['spans'][0]
            t = re.sub(r'\s+', ' ', ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ')).strip()
            if t:
                crudas.append({'y': l['bbox'][1], 'x': l['bbox'][0], 'texto': t, 'tam': round(sp['size']),
                               'vineta': sp['font'].startswith('OpenSymbol')})
    cuerpo = [r for r in crudas if not r['vineta']]
    for m in [r for r in crudas if r['vineta']]:
        cerca = [r for r in cuerpo if abs(r['y'] - m['y']) < 8 and r['x'] > m['x']]
        if cerca:
            min(cerca, key=lambda r: abs(r['y'] - m['y']))['vineta'] = True
    return sorted(cuerpo, key=lambda r: (r['y'], r['x']))


def parse(doc):
    apartados, items, actual, y_tema = [], [], None, None
    for numero in range(2, len(doc) + 1):
        for r in lineas(doc[numero - 1]):
            if r['tam'] >= 14 and not r['texto'].startswith('PROGRAMA ELECTORAL') and not r['texto'].startswith('LAS CORTES'):
                if y_tema is not None and r['y'] - y_tema < 22 and apartados:
                    apartados[-1]['titulo'] += ' ' + r['texto']
                else:
                    apartados.append({'titulo': r['texto'], 'pagina': numero})
                y_tema = r['y']
                actual = None
                continue
            y_tema = None
            if not apartados:
                continue
            if r['vineta']:
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [r['texto']]}
                items.append(actual)
            elif actual is not None:
                actual['piezas'].append(r['texto'])
    usados = sorted({it['apartado'] for it in items if it['piezas']})
    nuevo = {v: i for i, v in enumerate(usados, 1)}
    apartados = [apartados[v - 1] for v in usados]
    puntos = []
    for it in items:
        if not it['piezas']:
            continue
        texto = unir(it['piezas'])
        titulo = re.split(r'(?<=[a-záéíóúñ0-9)])[.:]\s', texto, maxsplit=1)[0].rstrip('.:')
        if len(titulo) > 120:
            titulo = titulo[:117].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
        puntos.append({'apartado': nuevo[it['apartado']], 'pagina': it['pagina'], 'titulo': titulo, 'texto': texto})
    return apartados, puntos


CFG = {
    'id': 'alter', 'partido': 'Alternativa Republicana (ALTER)', 'siglas': 'ALTER',
    'comunidad': 'Comunitat Valenciana', 'color': '#7b2d8e', 'claro': '#d8b8e0',
    'programa': 'Programa electoral 2019',
    'subtitulo': 'Programa de Alternativa Republicana para las elecciones a las Corts Valencianes del 28 de abril de 2019',
    'elecciones': 'Elecciones a las Corts Valencianes · 28 de abril de 2019',
    'pdf': '/programas/alter-programa-corts-2019.pdf', 'paginas': 9,
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/corts_valencianes/2019/dp_alternativa_republicana.pdf',
    'unidad': 'propuesta', 'presentacion': '', 'presentacion_titulo': 'Programa electoral',
    'observaciones': [
        'El PDF procede de la Biblioteca de la Generalitat Valenciana, no de la web del partido.',
        'Cada viñeta se cuenta como una propuesta. La introducción no se cuenta.',
    ],
    'categorias': {1: 'democracia', 2: 'territorio', 3: 'educacion', 4: 'justicia', 5: 'energia', 6: 'sanidad', 7: 'empleo', 8: 'social', 9: 'infraestructuras', 10: 'social'},
    'excepciones': {}, 'cifras': [], 'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF del programa de Alternativa Republicana ({pdf}). Cada tema es un bloque y cada viñeta es una '
        'propuesta ({n} en total); el título es su primera frase. La introducción no se cuenta. La categoría es la del tema. Los '
        'colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. El número de '
        'página es el del PDF.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA.replace('{pdf}', CFG['pdf']).replace('{n}', str(len(datos['medidas'])))
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
