"""Extrae las acciones del programa electoral del PRC para Cantabria 2011-2015 (138 páginas).

Maquetación del PDF:
- Los temas van en Helvetica Neue Bold 14 (a veces en dos líneas); los subtemas, en Bold 12 (se ignoran como bloque).
- Las acciones y compromisos son viñetas «•» en Helvetica Neue Light 12, con las líneas siguientes sangradas (x ~ 71).
- La prosa de balance y de diagnóstico no se cuenta. Las páginas 1 a 5 son portada y presentación.

Uso: python scripts/programas/extract_prc_cantabria_2011.py <pdf> <salida.json>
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

PRIMERA = 6


def parse(doc):
    apartados, items, actual, y_tit = [], [], None, None
    for numero in range(PRIMERA, len(doc) + 1):
        y_tit = None
        crudas = []
        for b in doc[numero - 1].get_text('dict')['blocks']:
            for l in b.get('lines', []):
                sp = l['spans'][0]
                t = re.sub(r'\s+', ' ', ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ')).strip()
                if t:
                    crudas.append({'x': l['bbox'][0], 'y': l['bbox'][1], 'texto': t, 'tam': round(sp['size']), 'neg': 'Bold' in sp['font']})
        for r in sorted(crudas, key=lambda r: (r['y'], r['x'])):
            t = r['texto']
            if r['y'] > 790 or r['y'] < 40:
                continue
            if r['neg'] and r['tam'] == 14:
                if y_tit is not None and r['y'] - y_tit < 24 and apartados:
                    apartados[-1]['titulo'] += ' ' + t
                else:
                    apartados.append({'titulo': t, 'pagina': numero})
                y_tit = r['y']
                actual = None
                continue
            y_tit = None
            if not apartados:
                continue
            if t.startswith('•'):
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [re.sub(r'^•\s*', '', t)]}
                items.append(actual)
            elif actual is not None and r['x'] > 65 and r['tam'] == 12 and not r['neg']:
                actual['piezas'].append(t)
            else:
                actual = None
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
    'id': 'prc', 'partido': 'Partido Regionalista de Cantabria (PRC)', 'siglas': 'PRC',
    'comunidad': 'Cantabria', 'color': '#a0b800', 'claro': '#e0e9a0',
    'programa': 'Programa electoral Cantabria 2011-2015',
    'subtitulo': 'Programa electoral del Partido Regionalista de Cantabria para las elecciones autonómicas de 2011-2015',
    'elecciones': 'Elecciones al Parlamento de Cantabria · 22 de mayo de 2011',
    'pdf': '/programas/prc-programa-cantabria-2011.pdf', 'paginas': 138,
    'fuente': 'https://parlamento-cantabria.es/sites/default/files/Programa%20elecoral%20PRC.pdf',
    'unidad': 'medida', 'presentacion': '', 'presentacion_titulo': 'Programa electoral',
    'observaciones': [
        'El PDF procede del Parlamento de Cantabria, no de la web del partido.',
        'Se cuentan como medidas las viñetas de «acciones y compromisos» de cada tema; el balance de gestión y la prosa de diagnóstico no se cuentan.',
    ],
    'categorias': {1: 'administracion', 2: 'empleo', 3: 'empleo', 4: 'empleo', 5: 'empleo', 6: 'empleo', 7: 'fiscalidad', 8: 'fiscalidad', 9: 'innovacion', 10: 'empleo', 11: 'social', 12: 'inmigracion', 13: 'familia', 14: 'social', 15: 'social', 16: 'sanidad', 17: 'seguridad', 18: 'justicia', 19: 'vivienda', 20: 'territorio', 21: 'rural', 22: 'rural', 23: 'rural', 24: 'energia', 25: 'energia', 26: 'territorio', 27: 'identidad', 28: 'identidad', 29: 'social', 30: 'educacion', 31: 'educacion', 32: 'educacion', 33: 'educacion', 34: 'administracion', 35: 'exterior', 36: 'administracion', 37: 'administracion'},
    'retoques_titulos': {'prc': 'PRC', 'pymes': 'PYMES'},
    'excepciones': {}, 'cifras': [], 'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF del programa del PRC de 2011 ({pdf}). Cada tema es un bloque y cada viñeta de acciones '
        'y compromisos es una medida ({n} en total); el título es su primera frase. El balance de gestión y la prosa de diagnóstico no '
        'se cuentan. La categoría es la del tema. Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son '
        'una aproximación. El número de página es el del PDF.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA.replace('{pdf}', CFG['pdf']).replace('{n}', str(len(datos['medidas'])))
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
