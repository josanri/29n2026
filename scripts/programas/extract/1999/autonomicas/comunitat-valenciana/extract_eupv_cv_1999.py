"""Extrae las propuestas del programa de Esquerra Unida del País Valencià (EUPV) para las Corts Valencianes de 1999 (103 páginas).

Maquetación del PDF:
- Times New Roman 10 para el texto y 12 para los números. Los apartados grandes se titulan en Arial Black 23 pt (con letras repetidas o
  partidas, por eso no se usan), los temas en Arial Bold 18 pt (a veces en dos líneas) y los subtemas en Arial Bold 12 o Bold Italic 10.
- Las propuestas van numeradas «N.» (Times 12, x ~ 54 a 66) con el texto a la derecha (x ~ 84); el número puede ir un punto por encima del
  texto. La numeración se reinicia en cada tema. Las viñetas («¡» en Wingdings) son parte de la propuesta.
- Las páginas 1 a 6 son portada e índice (con asteriscos); la prosa de diagnóstico y las listas sin número no cuentan.
- Un título en Arial (cualquier tamaño) cierra la propuesta anterior.

Uso: python scripts/programas/extract_eupv_cv_1999.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

PRIMERA = 7
MARCA = re.compile(r'^(\d{1,2})\.$')


def lineas(pagina):
    crudas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            sp = l['spans'][0]
            t = re.sub(r'\s+', ' ', ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ')).strip()
            y, x = l['bbox'][1], l['bbox'][0]
            if not t or y > 800 or y < 30:
                continue
            if re.fullmatch(r'\d{1,3}', t) and x > 440:
                continue  # número de página
            crudas.append({'y': y, 'x': x, 'texto': t, 'arial': sp['font'].startswith('Arial'), 'negro': 'Black' in sp['font'],
                           'tam': round(sp['size']), 'wing': sp['font'].startswith('Wingdings')})
    crudas.sort(key=lambda r: (r['y'], r['x']))
    marcas = [r for r in crudas if MARCA.match(r['texto']) and r['tam'] == 12 and not r['arial'] and r['x'] < 80]
    cuerpo = [r for r in crudas if r not in marcas]
    for m in marcas:
        cerca = [r for r in cuerpo if abs(r['y'] - m['y']) < 9 and r['x'] > m['x'] and not r['arial']]
        if cerca:
            min(cerca, key=lambda r: abs(r['y'] - m['y']))['marca'] = True
    return cuerpo


def parse(doc):
    apartados, items, actual, y_tema = [], [], None, None
    for numero in range(PRIMERA, len(doc) + 1):
        y_tema = None
        for r in lineas(doc[numero - 1]):
            if r['negro']:
                actual, y_tema = None, None
                continue
            if r['arial']:
                actual = None
                if r['tam'] == 18:
                    if y_tema is not None and r['y'] - y_tema < 26 and apartados:
                        apartados[-1]['titulo'] += ' ' + r['texto']
                    else:
                        apartados.append({'titulo': r['texto'], 'pagina': numero})
                    y_tema = r['y']
                else:
                    y_tema = None
                continue
            y_tema = None
            if not apartados:
                continue
            if r.get('marca'):
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [r['texto']]}
                items.append(actual)
            elif actual is not None:
                actual['piezas'].append(('- ' if r['wing'] else '') + re.sub(r'^[¡§]\s*', '', r['texto']))
    usados = sorted({it['apartado'] for it in items})
    nuevo = {v: i for i, v in enumerate(usados, 1)}
    apartados = [apartados[v - 1] for v in usados]
    puntos = []
    for it in items:
        texto = unir(it['piezas'])
        if len(texto) < 15:
            continue
        titulo = re.split(r'(?<=[a-záéíóúñ0-9)])[.:]\s', texto, maxsplit=1)[0].rstrip('.:')
        if len(titulo) > 120:
            titulo = titulo[:117].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
        puntos.append({'apartado': nuevo[it['apartado']], 'pagina': it['pagina'], 'titulo': titulo, 'texto': texto})
    return apartados, puntos


CFG = {
    'id': 'eupv', 'partido': 'Esquerra Unida del País Valencià (EUPV)', 'siglas': 'EUPV',
    'comunidad': 'Comunitat Valenciana', 'color': '#c8102e', 'claro': '#efb3bd',
    'programa': 'Programa para las elecciones autonómicas 1999',
    'subtitulo': 'Programa de Esquerra Unida del País Valencià para las elecciones a las Corts Valencianes del 13 de junio de 1999',
    'elecciones': 'Elecciones a las Corts Valencianes · 13 de junio de 1999',
    'pdf': '/programas/eupv-programa-autonomicas-1999.pdf', 'paginas': 103,
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/corts_valencianes/1999/eupv99.pdf',
    'unidad': 'propuesta', 'presentacion': '', 'presentacion_titulo': 'Programa electoral',
    'observaciones': [
        'El PDF procede de la Biblioteca de la Generalitat Valenciana, no de la web del partido.',
        'Se cuentan como propuesta los puntos numerados de cada tema; la numeración se reinicia en cada tema. La prosa de diagnóstico y los temas sin puntos numerados no se cuentan.',
    ],
    'categorias': {1: 'empleo', 2: 'educacion', 3: 'democracia', 4: 'social', 5: 'social', 6: 'exterior', 7: 'rural', 8: 'inmigracion', 9: 'territorio', 10: 'energia', 11: 'democracia', 12: 'empleo', 13: 'empleo', 14: 'vivienda', 15: 'defensa', 16: 'educacion', 17: 'identidad', 18: 'social', 19: 'social', 20: 'familia', 21: 'social', 22: 'social', 23: 'social', 24: 'sanidad', 25: 'sanidad', 26: 'sanidad', 27: 'empleo', 28: 'sanidad', 29: 'sanidad', 30: 'sanidad', 31: 'educacion', 32: 'educacion', 33: 'educacion', 34: 'educacion', 35: 'educacion', 36: 'educacion', 37: 'identidad', 38: 'identidad', 39: 'identidad', 40: 'social', 41: 'democracia', 42: 'energia', 43: 'territorio', 44: 'rural', 45: 'empleo', 46: 'identidad', 47: 'administracion', 48: 'exterior', 49: 'exterior', 50: 'inmigracion', 51: 'inmigracion'},
    'excepciones': {}, 'cifras': [], 'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF del programa de EUPV de 1999 ({pdf}). Cada tema con puntos numerados es un bloque y cada punto '
        'es una propuesta ({n} en total); el título es su primera frase. La prosa de diagnóstico no se cuenta. La categoría es la del '
        'tema. Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. El número '
        'de página es el del PDF.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA.replace('{pdf}', CFG['pdf']).replace('{n}', str(len(datos['medidas'])))
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
