"""Extrae el Programa de Juventud de Izquierda Unida para las elecciones europeas del 25 de mayo de 2014 (16 páginas).

Maquetación del PDF (InDesign, Neue Helvetica / Stag):
- Páginas 1 a 6 portada, índice e introducción. Cuerpo: páginas 7 a 16, en tres capítulos:
  1. Contra el paro, la precariedad y el exilio (páginas 7 a 12; las medidas empiezan en «Medidas.», página 9),
  2. Educación (páginas 13 y 14) y 3. Otras propuestas (páginas 15 y 16).
- Medida de los capítulos 1 y 3: apartado con letra «a.», «b.»… (`Stag-Semibold` 11 pt, x = 81) y texto sangrado (x = 98).
- Medida del capítulo 2: viñeta «•» (x = 103). Los puntos «1.», «2.», «3.» de la página 13 son análisis, no medidas.
- En el capítulo 3, los subtítulos `Stag-Semibold` 18 pt («En materia de vivienda:»…) fijan la categoría.

Uso: python scripts/programas/extract_iu_jovenes_eu_2014.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
from prog_lib import ejecutar, unir, titulo_y_texto

LETRA = re.compile(r'^[a-z]\.\s*')
VINETA = re.compile(r'^•\s*')
APARTADOS = [
    {'titulo': 'Contra el paro, la precariedad y el exilio', 'pagina': 9, 'paginas': (9, 12)},
    {'titulo': 'Educación', 'pagina': 13, 'paginas': (13, 14)},
    {'titulo': 'Otras propuestas', 'pagina': 15, 'paginas': (15, 16)},
]
SECCION = {'vivienda': 'vivienda', 'sanidad': 'sanidad', 'cultura': 'identidad', 'participación': 'democracia'}


def parse(doc):
    puntos, categorias = [], {}
    for i, a in enumerate(APARTADOS, 1):
        cur, seccion = None, None
        for numero in range(a['paginas'][0], a['paginas'][1] + 1):
            filas = []
            for b in doc[numero - 1].get_text('dict')['blocks']:
                for l in b.get('lines', []):
                    spans = [s for s in l['spans'] if s['text'].strip()]
                    texto = ''.join(s['text'] for s in l['spans']).replace('\t', ' ').replace('\xa0', ' ').strip()
                    if not spans or not texto or l['bbox'][1] < 100 or l['bbox'][1] > 770:
                        continue
                    filas.append({'x': l['bbox'][0], 'y': l['bbox'][1], 'texto': texto, 'tam': round(spans[0]['size']),
                                  'semi': 'Semibold' in spans[0]['font']})
            filas.sort(key=lambda f: f['y'])
            ordenadas, grupo = [], []
            for f in filas:
                if grupo and f['y'] - grupo[0]['y'] > 3:
                    ordenadas.extend(sorted(grupo, key=lambda g: g['x']))
                    grupo = []
                grupo.append(f)
            ordenadas.extend(sorted(grupo, key=lambda g: g['x']))
            filas = ordenadas
            for f in filas:
                t = f['texto']
                if f['tam'] == 18 and i == 3:
                    cur = None
                    seccion = next((v for k, v in SECCION.items() if k in t.lower()), None)
                    continue
                if f['tam'] >= 18 or (i == 1 and numero == 9 and f['y'] < 200):
                    cur = None  # título de capítulo o subtítulo «Medidas.»
                    continue
                if i == 2:
                    es_inicio = bool(VINETA.match(t)) and f['x'] < 110
                else:
                    es_inicio = f['semi'] and f['x'] < 90 and bool(LETRA.match(t))
                if es_inicio and not (i == 1 and numero == 9 and f['y'] < 200):
                    cur = {'apartado': i, 'pagina': numero, 'piezas': [(VINETA if i == 2 else LETRA).sub('', t)], 'sec': seccion}
                    puntos.append(cur)
                elif cur is not None and f['x'] > 90 and (i != 2 or f['x'] > 100 or True):
                    cur['piezas'].append(t)
                elif cur is not None and i == 1 and f['x'] < 90 and not f['semi']:
                    cur['piezas'].append(t)
    final = []
    categorias = {}
    for n, p in enumerate(puntos, 1):
        completo = unir([x for x in p['piezas'] if x])
        titulo, sigue = titulo_y_texto(completo)
        titulo = titulo.rstrip(' .:')
        if len(titulo) > 125:
            titulo = titulo[:122].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
            sigue = completo
        final.append({'apartado': p['apartado'], 'pagina': p['pagina'], 'titulo': titulo, 'texto': sigue})
        if p['sec']:
            categorias.setdefault(p['sec'], []).append(n)
    CFG['excepciones'] = categorias
    return [{'titulo': a['titulo'], 'pagina': a['pagina']} for a in APARTADOS], final


CFG = {
    'id': 'iu-jovenes', 'partido': 'Izquierda Unida (Programa de Juventud)', 'siglas': 'IU Jóvenes',
    'comunidad': 'España', 'color': '#c4161c', 'claro': '#f6d6d7',
    'programa': 'Programa de Juventud 2014',
    'subtitulo': 'Programa de Juventud del Área Federal de Juventud de Izquierda Unida para las elecciones europeas del 25 de mayo de 2014',
    'elecciones': 'Elecciones europeas · 25 de mayo de 2014',
    'pdf': '/programas/iu-programa-juventud-europeas-2014.pdf', 'paginas': 16,
    'fuente': 'https://izquierdaunida.org/wp-content/uploads/2020/11/PROGRAMA-ELECTORAL-IU-EUROPEAS-2014-JOVENES.pdf',
    'unidad': 'propuesta', 'presentacion': '', 'presentacion_titulo': 'Introducción',
    'observaciones': [
        'No es el programa electoral completo de IU para las europeas de 2014, sino el programa sectorial del Área Federal de Juventud. El programa general no está incorporado.',
        'Las medidas del capítulo «Contra el paro» y de «Otras propuestas» van con letra; las de «Educación», con viñeta. Cada una es una propuesta.',
    ],
    'categorias': {1: 'empleo', 2: 'educacion', 3: 'social'},
    'excepciones': {},
    'cifras': [], 'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF del Programa de Juventud de Izquierda Unida para las europeas de 2014 ({pdf}). Cada medida con letra '
        'o con viñeta es una propuesta y se numeran por su orden ({n} en total). El título es su primera frase. Los bloques son los '
        'tres capítulos con propuestas (la introducción y el análisis no tienen medidas) y la categoría es la de cada propuesta; en '
        '«Otras propuestas» la da su subtítulo. Los colectivos, las palancas y los territorios se detectan con palabras clave, por '
        'eso son una aproximación. El número de página es el del PDF.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
