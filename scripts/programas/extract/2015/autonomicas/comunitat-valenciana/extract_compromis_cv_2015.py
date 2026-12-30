"""Extrae las propuestas del programa de Compromís para las Corts Valencianes de 2015 (versión en castellano, 84 páginas).

Maquetación del PDF:
- Dos columnas (izquierda x ~ 36, derecha x ~ 304); se lee la izquierda y luego la derecha de cada página.
- Cada tema empieza con un rótulo en negrita de 17 o 19 pt («TURISMO», «SANIDAD»…), que puede ocupar varias líneas. En el programa
  joven (páginas 77 a 79) los rótulos son de 15 pt.
- Las propuestas van numeradas «N.» con tabulador; la numeración se reinicia en cada tema. Los apartados «a.», «b.»… sangrados dentro de una propuesta son propuestas aparte. El texto sigue sangrado 18 pt. Las listas de
  principios de 16 pt (páginas 8, 16 y 64) y la prosa de introducción de cada tema no cuentan.
- Las páginas 1 a 5 son portada, índice y presentación; desde la 80 son las conclusiones.
- Cabecera (y < 40) y pie (y > 800) no cuentan. Palabras partidas con guion blando al final de línea.

Uso: python scripts/programas/extract_compromis_cv_2015.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

LETRA = re.compile(r'^([a-z])\.\s+(.*)$')
NUM = re.compile(r'^(\d{1,2})\.\s+(.*)$')
PRIMERA, ULTIMA = 6, 79


def lineas(pagina, numero):
    res = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            sp = l['spans'][0]
            t = ''.join(s['text'] for s in l['spans']).replace('\t', ' ').replace('\xa0', ' ').strip()
            y, x = l['bbox'][1], l['bbox'][0]
            if not t or y < 40 or y > 800:
                continue
            res.append({'y': y, 'x': x, 'texto': t, 'tam': round(sp['size']), 'negrita': 'Bold' in sp['font'],
                        'col': 0 if x < 290 else 1})
    return sorted(res, key=lambda r: (r['col'], r['y']))


def parse(doc):
    apartados, items, actual, ultimo, rotulo, letra = [], [], None, 0, None, 'a'
    for numero in range(PRIMERA, ULTIMA + 1):
        previa = None
        for r in lineas(doc[numero - 1], numero):
            titulo = r['negrita'] and (r['tam'] in (17, 19) or (r['tam'] == 15 and numero >= 77)) and not re.match(r'^\d', r['texto'])
            if titulo and r['texto'] not in ('MÁS INFO',):
                if rotulo is not None and previa is rotulo and r['col'] == rotulo['col'] and r['y'] - rotulo['y'] < 30:
                    rotulo['texto'] += ' ' + r['texto']
                    rotulo['y'] = r['y']
                    apartados[-1]['titulo'] = rotulo['texto']
                else:
                    rotulo = {'texto': r['texto'], 'y': r['y'], 'col': r['col']}
                    apartados.append({'titulo': r['texto'], 'pagina': numero})
                    actual, ultimo = None, 0
                previa = rotulo
                continue
            previa = None
            if r['tam'] > 13 or not apartados:
                continue
            m = NUM.match(r['texto'])
            borde = 36 if r['col'] == 0 else 304
            if m and r['x'] < borde + 8 and (int(m.group(1)) == ultimo + 1 or int(m.group(1)) == 1):
                ultimo = int(m.group(1))
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [m.group(2)]}
                items.append(actual)
            elif (ml := LETRA.match(r['texto'])) and borde + 10 < r['x'] < borde + 26 and (ml.group(1) == 'a' or ord(ml.group(1)) == ord(letra) + 1):
                letra = ml.group(1)
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [ml.group(2)]}
                items.append(actual)
            elif actual is not None and r['x'] > borde + 8:
                actual['piezas'].append(r['texto'])
    for a in apartados:
        if a['pagina'] >= 77:
            a['titulo'] = 'Programa joven: ' + a['titulo'].lower()
    # los temas sin propuestas numeradas (solo prosa) no son bloques
    usados = sorted({it['apartado'] for it in items})
    nuevo = {viejo: i for i, viejo in enumerate(usados, 1)}
    apartados = [apartados[v - 1] for v in usados]
    for it in items:
        it['apartado'] = nuevo[it['apartado']]
    puntos = []
    for it in items:
        texto = unir(it['piezas'])
        titulo = re.split(r'(?<=[a-záéíóúñ0-9)])[.:]\s', texto, maxsplit=1)[0].rstrip('.:')
        if len(titulo) > 120:
            titulo = titulo[:117].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
        puntos.append({'apartado': it['apartado'], 'pagina': it['pagina'], 'titulo': titulo, 'texto': texto})
    return apartados, puntos


CFG = {
    'id': 'compromis', 'partido': 'Compromís', 'siglas': 'Compromís',
    'comunidad': 'Comunitat Valenciana', 'color': '#e8731a', 'claro': '#f6cfa8',
    'programa': 'Programa electoral 2015-2019 (#conValentía)',
    'subtitulo': 'Programa de Compromís para las elecciones a las Corts Valencianes del 24 de mayo de 2015',
    'elecciones': 'Elecciones a las Corts Valencianes · 24 de mayo de 2015',
    'pdf': '/programas/compromis-programa-corts-2015.pdf', 'paginas': 84,
    'fuente': 'https://ambvalentia.compromis.net/files/2015/05/ProgramaCorts2015CAS.pdf',
    'unidad': 'propuesta', 'presentacion': '', 'presentacion_titulo': 'Programa electoral',
    'observaciones': [
        'Es la versión en castellano del programa. Cada punto numerado de un tema se cuenta como una propuesta; la numeración se reinicia en cada tema.',
        'La presentación, la prosa de introducción de cada tema, las listas de principios de las páginas de apertura de cada parte y las conclusiones no se cuentan.',
    ],
    'retoques_titulos': {'i+d+i': 'I+D+i', 'lgtbi': 'LGTBI'},
    'categorias': {1: 'fiscalidad', 2: 'democracia', 3: 'social', 4: 'social', 5: 'empleo', 6: 'fiscalidad', 7: 'empleo', 8: 'innovacion', 9: 'energia', 10: 'empleo', 11: 'empleo', 12: 'empleo', 13: 'empleo', 14: 'empleo', 15: 'empleo', 16: 'fiscalidad', 17: 'rural', 18: 'sanidad', 19: 'social', 20: 'empleo', 21: 'social', 22: 'social', 23: 'exterior', 24: 'vivienda', 25: 'educacion', 26: 'educacion', 27: 'identidad', 28: 'identidad', 29: 'democracia', 30: 'social', 31: 'administracion', 32: 'seguridad', 33: 'justicia', 34: 'energia', 35: 'energia', 36: 'energia', 37: 'energia', 38: 'infraestructuras', 39: 'energia', 40: 'social', 41: 'educacion', 42: 'vivienda', 43: 'infraestructuras', 44: 'empleo', 45: 'social', 46: 'sanidad', 47: 'social', 48: 'identidad', 49: 'democracia', 50: 'exterior'},
    'excepciones': {}, 'cifras': [], 'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF en castellano del programa de Compromís ({pdf}). Cada tema es un bloque y cada punto numerado '
        'es una propuesta ({n} en total); el título es su primera frase. La prosa de introducción de cada tema, las listas de '
        'principios y las conclusiones no se cuentan. La categoría es la del tema. Los colectivos, las palancas y los territorios se '
        'detectan con palabras clave, por eso son una aproximación. El número de página es el del PDF.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA.replace('{pdf}', CFG['pdf']).replace('{n}', str(len(datos['medidas'])))
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
