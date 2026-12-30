"""Extrae el programa de gobierno del PPdeG para las elecciones gallegas del 18 de febrero de 2024 (edición en gallego, 183 páginas).

Maquetación del PDF:
- Cuatro partes con portada (páginas 13, 58, 113 y 168); las páginas 5 a 12 son una introducción narrativa sin propuestas.
- Capítulo: título en `GothicE-Bold` 30 pt (a veces en varias líneas), a mitad de página; lo que sigue es suyo.
- Propuesta: número en `Antonio-Light` 18 pt en el margen (x < 75) y texto en `HelveticaNeue` 12 pt en x = 103 o 104.
  El número va centrado en el bloque, así que su y no sirve para emparejar: las propuestas se emparejan por orden.
- Los párrafos narrativos (x = 57) y las viñetas de logros (x = 74 y 85) no son propuestas.
- Las listas con «›» en x >= 115 son parte de la propuesta anterior.
- El capítulo «Reforzo do autogoberno» termina con «Demandaremos ao Goberno de España», que se trata como un capítulo.

Uso: python scripts/programas/extract_pp_galicia_2024.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

PRIMERA, ULTIMA = 14, 176
DEMANDAS = 'Demandas ao Goberno de España'
MAYUS = 'A-ZÁÉÍÓÚÑÜ'


def unir_guion(piezas):
    """Como `unir`, pero también junta las palabras en mayúsculas partidas con guion al final de línea."""
    resultado = []
    for pieza in piezas:
        if resultado and re.search(rf'[{MAYUS}]-$', resultado[-1]) and re.match(rf'[{MAYUS}]', pieza.strip()):
            resultado[-1] = resultado[-1][:-1] + pieza.strip()
        else:
            resultado.append(pieza)
    return unir(resultado)


def titulo_de(completo):
    """La frase en mayúsculas con que empieza la propuesta; si no la hay, la primera frase."""
    fichas = completo.split()
    n = 0
    while n < len(fichas) and fichas[n].upper() == fichas[n] and re.search(rf'[{MAYUS}]', fichas[n]):
        n += 1
    titulo = ' '.join(fichas[:n]) if n >= 3 else re.split(r'(?<=[a-záéíóúñ)])[.:;]\s', completo, maxsplit=1)[0]
    titulo = titulo.strip(' .:,;')
    if len(titulo) > 120:
        titulo = titulo[:117].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
    return titulo


CATEGORIAS = {
    1: 'familia', 2: 'social', 3: 'vivienda', 4: 'educacion', 5: 'educacion', 6: 'educacion', 7: 'educacion', 8: 'educacion',
    9: 'sanidad', 10: 'sanidad', 11: 'sanidad', 12: 'sanidad', 13: 'sanidad', 14: 'social', 15: 'social', 16: 'social',
    17: 'social', 18: 'social', 19: 'social', 20: 'social', 21: 'fiscalidad', 22: 'empleo', 23: 'empleo', 24: 'empleo',
    25: 'empleo', 26: 'empleo', 27: 'empleo', 28: 'empleo', 29: 'empleo', 30: 'social', 31: 'rural', 32: 'rural',
    33: 'rural', 34: 'rural', 35: 'rural', 36: 'rural', 37: 'rural', 38: 'rural', 39: 'rural', 40: 'rural', 41: 'rural',
    42: 'rural', 43: 'rural', 44: 'rural', 45: 'administracion', 46: 'sanidad', 47: 'innovacion', 48: 'energia',
    49: 'energia', 50: 'energia', 51: 'infraestructuras', 52: 'emergencias', 53: 'energia', 54: 'energia',
    55: 'infraestructuras', 56: 'infraestructuras', 57: 'identidad', 58: 'identidad', 59: 'identidad', 60: 'empleo',
    61: 'empleo', 62: 'identidad', 63: 'social', 64: 'seguridad', 65: 'justicia', 66: 'administracion',
    67: 'administracion', 68: 'administracion', 69: 'exterior', 70: 'innovacion', 71: 'exterior', 72: 'territorio',
    73: 'territorio',
}


def lineas(pagina):
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = [s for s in l['spans'] if s['text'].strip()]
            texto = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
            if spans and texto and l['bbox'][1] < 795:
                yield l['bbox'][1], l['bbox'][0], texto, spans[0]['font'], spans[0]['size']


def parse(doc):
    capitulos = []  # {'titulo','pagina','marcas':int,'parrafos':[[lineas]]}
    actual = None
    for numero in range(PRIMERA, ULTIMA + 1):
        previo_y = None
        titulo_abierto = False
        for y, x, texto, fuente, tam in sorted(lineas(doc[numero - 1])):
            if 'GothicE' in fuente and 29 <= tam <= 31:
                if titulo_abierto and previo_y is not None and y - previo_y < 35:
                    actual['titulo'] += ' ' + texto
                else:
                    actual = {'titulo': texto, 'pagina': numero, 'marcas': 0, 'parrafos': []}
                    capitulos.append(actual)
                titulo_abierto, previo_y = True, y
                continue
            titulo_abierto = False
            if actual is None or tam > 17 and not re.fullmatch(r'\d+', texto):
                if re.match(r'DEMANDAREMOS AO GOBERNO', texto):
                    actual = {'titulo': DEMANDAS, 'pagina': numero, 'marcas': 0, 'parrafos': [], 'zona': True}
                    capitulos.append(actual)
                elif tam > 17 and x < 80:
                    actual['zona'] = True  # frase que abre las propuestas del capítulo
                continue
            if not actual.get('zona'):
                if 'Light' in fuente and tam >= 17 and re.fullmatch(r'\d{1,2}', texto) and x < 80:
                    actual['zona'] = True  # un número sin frase previa también abre la zona de propuestas
                else:
                    continue
            if 'Light' in fuente and tam >= 17 and re.fullmatch(r'\d{1,2}', texto) and x < 80:
                if not (int(texto) == actual.get('ultimo') and actual.get('ultima_pagina') != numero):
                    actual['marcas'] += 1  # un número repetido en otra página es la marca de una propuesta larga partida
                actual['ultimo'], actual['ultima_pagina'] = int(texto), numero
                continue
            if 'Helvetica' not in fuente or tam < 11 or tam > 13:
                continue
            if 99 <= x <= 110:
                parrafos = actual['parrafos']
                nuevo = not parrafos or parrafos[-1]['y1'] is None or y - parrafos[-1]['y1'] > 24 or parrafos[-1]['ult'] != numero
                if nuevo and parrafos and parrafos[-1]['ult'] != numero and (texto[:1].islower() or parrafos[-1]['sub'] and y < 110):
                    nuevo = False  # continuación de una propuesta partida entre dos páginas
                if not nuevo:
                    parrafos[-1]['ult'] = numero
                if nuevo:
                    parrafos.append({'pagina': numero, 'ult': numero, 'y1': y, 'lineas': [texto], 'sub': [], 'cola': []})
                elif parrafos[-1]['sub']:
                    # texto que sigue a una lista: se guarda como párrafo final de la misma propuesta
                    cola = parrafos[-1]['cola']
                    if cola and (y - parrafos[-1]['y1'] < 24 or y < parrafos[-1]['y1']):
                        cola[-1].append(texto)
                    else:
                        cola.append([texto])
                    parrafos[-1]['y1'] = y
                else:
                    parrafos[-1]['lineas'].append(texto)
                    parrafos[-1]['y1'] = y
            elif x >= 115 and actual['parrafos']:
                p = actual['parrafos'][-1]
                if texto.startswith('›') or re.match(r'^[a-z]\.\s', texto) or not p['sub']:
                    p['sub'].append([texto.lstrip('› ').strip()])
                else:
                    p['sub'][-1].append(texto)
                p['y1'] = y
    apartados, puntos = [], []
    for c in capitulos:
        if not c['parrafos'] and not c['marcas']:
            continue
        if len(c['parrafos']) != c['marcas']: print('DESAJUSTE', c['titulo'], c['pagina'], len(c['parrafos']), c['marcas'], [(q['pagina'], round(q['y1']), q['lineas'][0][:25]) for q in c['parrafos']])
        apartados.append({'titulo': c['titulo'], 'pagina': c['pagina']})
        for p in c['parrafos']:
            completo = unir_guion(p['lineas'])
            partes = [completo] + ['– ' + unir_guion(x) for x in p['sub']] + [unir_guion(c) for c in p['cola']]
            puntos.append({'apartado': len(apartados), 'pagina': p['pagina'], 'titulo': titulo_de(completo), 'texto': '\n\n'.join(partes)})
    return apartados, puntos


CFG = {
    'id': 'pp', 'partido': 'Partido Popular de Galicia', 'siglas': 'PPdeG',
    'comunidad': 'Galicia', 'color': '#0056a7', 'claro': '#c6dcf2',
    'programa': 'Rumbo á Galicia da nova década. Programa de Goberno 2024-2028',
    'subtitulo': 'Programa de goberno do PPdeG para as eleccións ao Parlamento de Galicia do 18 de febreiro de 2024',
    'elecciones': 'Elecciones al Parlamento de Galicia · 18 de febrero de 2024',
    'pdf': '/programas/pp-galicia-programa-goberno-2024.pdf', 'paginas': 183,
    'fecha': '2024-01-27',
    'fuente': 'https://rueda.gal/wp-content/uploads/2024/01/PROGRAMA-Rueda-2024_Xen_GAL-4.pdf',
    'unidad': 'propuesta', 'presentacion': '', 'presentacion_titulo': 'Programa de goberno',
    'observaciones': [
        'El programa está en gallego y aquí se extrae en gallego. Falta la traducción al castellano.',
        'El PDF es la edición en gallego, recuperada del archivo de Internet porque la web de la candidatura ya no la sirve. La edición en castellano no se pudo obtener.',
        'Se extraen las propuestas numeradas de cada capítulo. Las páginas 5 a 12 son una introducción narrativa y los logros de la legislatura anterior; no se cuentan como propuestas. Las peticiones al Gobierno de España van como un capítulo aparte.',
    ],
    'categorias': CATEGORIAS,
    'retoques_titulos': {'Lgtbi': 'LGTBI', 'A galicia': 'A Galicia', 'galicia residente': 'Galicia residente', 'en europa': 'en Europa', 'de santiago': 'de Santiago', 'unión europea': 'Unión Europea', 'goberno de españa': 'Goberno de España'},
    'excepciones': {}, 'cifras': [], 'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF del programa de goberno del PPdeG ({pdf}), en gallego. Cada propuesta lleva un número en el margen y '
        'cada capítulo tiene su título; los capítulos son los bloques ({n} propuestas en total). El título de la propuesta es su primera '
        'frase y el texto es el resto; las listas con viñeta de una propuesta van como párrafos que empiezan por «– ». Las páginas de '
        'introducción y los logros de la legislatura anterior no se cuentan. La categoría es la de cada capítulo. Los colectivos, las '
        'palancas y los territorios se detectan con palabras clave en castellano, por eso son una aproximación en un texto gallego. '
        'El número de página es el del PDF.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA.replace('{pdf}', CFG['pdf']).replace('{n}', str(len(datos['medidas'])))
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
