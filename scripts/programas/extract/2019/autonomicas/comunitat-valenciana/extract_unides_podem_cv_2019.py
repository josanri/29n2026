"""Extrae las medidas del programa de Unides Podem - Esquerra Unida para las Corts Valencianes de 2019 (290 páginas).

Maquetación del PDF (páginas pequeñas de 419 x 595 pt):
- Cinco capítulos, cada uno con una página de portada de título en 20 pt (Gotham Bold), y dentro de cada uno temas con un rótulo en
  Gotham Bold 9 pt en mayúsculas (a veces en dos líneas). En la primera página de cada capítulo el rótulo del capítulo se repite
  a 9 pt (y < 100) y no es un tema.
- Las medidas van numeradas de forma continua (001 a 854) en Gotham Bold 15 pt. El número puede ir solo en su línea o seguido del título de
  la medida en negrita; el texto sigue en Merriweather 8 pt a x = 99. La prosa de introducción de cada tema es Merriweather 9 pt y no cuenta.
- Cabecera (y < 45) y pie (y > 545) no cuentan.

Uso: python scripts/programas/extract_unides_podem_cv_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

MARCA = re.compile(r'^(\d{1,3})(?:\s+(.*))?$')
PRIMERA = 11


def lineas(pagina):
    res = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            sp = l['spans'][0]
            t = ''.join(s['text'] for s in l['spans']).replace('\t', ' ').replace('\xa0', ' ').strip()
            y = l['bbox'][1]
            if t and 45 < y < 545:
                res.append({'y': y, 'x': l['bbox'][0], 'texto': t, 'tam': round(sp['size']), 'gotham': 'Gotham' in sp['font']})
    return sorted(res, key=lambda r: r['y'])


def parse(doc):
    apartados, items, actual, rotulo, y_rot = [], [], None, None, None
    for numero in range(PRIMERA, len(doc) + 1):
        y_rot = None
        for r in lineas(doc[numero - 1]):
            if r['gotham'] and r['tam'] == 9:
                if r['y'] < 100 and numero in (11, 33, 141, 205, 263) or r['texto'].startswith(('ÍNDICE',)):
                    continue
                if y_rot is not None and r['y'] - y_rot < 16 and apartados:
                    apartados[-1]['titulo'] += ' ' + r['texto']
                else:
                    apartados.append({'titulo': r['texto'], 'pagina': numero})
                y_rot = r['y']
                actual = None
                continue
            y_rot = None
            if r['gotham'] and r['tam'] == 15:
                m = MARCA.match(r['texto'])
                if m and apartados:
                    actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [m.group(2)] if m.group(2) else []}
                    items.append(actual)
                elif actual is not None:
                    actual['piezas'].append(r['texto'])
                continue
            if r['gotham']:
                continue
            if r['tam'] >= 9:
                actual = None  # prosa de introducción
                continue
            if actual is not None:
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
    'id': 'unides-podem', 'partido': 'Unides Podem - Esquerra Unida', 'siglas': 'Unides Podem',
    'comunidad': 'Comunitat Valenciana', 'color': '#6b1f7b', 'claro': '#d9bfe0',
    'programa': 'Programa electoral 2019',
    'subtitulo': 'Programa de Unides Podem - Esquerra Unida para las elecciones a las Corts Valencianes del 28 de abril de 2019',
    'elecciones': 'Elecciones a las Corts Valencianes · 28 de abril de 2019',
    'pdf': '/programas/unides-podem-programa-corts-2019.pdf', 'paginas': 290,
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/corts_valencianes/2019/unides_podem_eupv.pdf',
    'unidad': 'medida', 'presentacion': '', 'presentacion_titulo': 'Programa electoral',
    'observaciones': [
        'El PDF procede de la Biblioteca de la Generalitat Valenciana, no de la web del partido.',
        'Las medidas son las numeradas del programa. Cada tema es un bloque; la prosa de introducción de cada tema no se cuenta.',
    ],
    'retoques_titulos': {'lgtbi': 'LGTBI', 'finançament': 'Financiación', 'politicas': 'Políticas', 'bru': 'BRU'},
    'categorias': {1: 'democracia', 2: 'administracion', 3: 'democracia', 4: 'democracia', 5: 'democracia', 6: 'democracia', 7: 'democracia', 8: 'democracia', 9: 'educacion', 10: 'educacion', 11: 'educacion', 12: 'educacion', 13: 'innovacion', 14: 'educacion', 15: 'social', 16: 'sanidad', 17: 'sanidad', 18: 'social', 19: 'justicia', 20: 'identidad', 21: 'exterior', 22: 'social', 23: 'social', 24: 'social', 25: 'social', 26: 'social', 27: 'identidad', 28: 'inmigracion', 29: 'energia', 30: 'rural', 31: 'social', 32: 'empleo', 33: 'fiscalidad', 34: 'empleo', 35: 'energia', 36: 'fiscalidad'},
    'excepciones': {}, 'cifras': [], 'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF del programa de Unides Podem - Esquerra Unida ({pdf}). Cada tema es un bloque y cada medida '
        'numerada es una medida ({n} en total); el título es su primera frase. La prosa de introducción de cada tema no se cuenta. '
        'La categoría es la del capítulo o la del tema. Los colectivos, las palancas y los territorios se detectan con palabras '
        'clave, por eso son una aproximación. El número de página es el del PDF.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA.replace('{pdf}', CFG['pdf']).replace('{n}', str(len(datos['medidas'])))
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
