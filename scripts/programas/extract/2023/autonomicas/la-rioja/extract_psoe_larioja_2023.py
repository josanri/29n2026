"""Extrae el programa autonómico del PSOE de La Rioja para las elecciones del 28 de mayo de 2023 (75 páginas).

Maquetación del PDF (Arial 11 pt):
- Cinco ejes (`Arial-BoldMT` 15 pt, «1. / …») y, dentro de cada eje, áreas «/ SANIDAD» (`Arial-BoldMT` 12 pt, a veces en dos líneas).
- Propuesta: viñeta Wingdings («») en x = 103 (línea aparte con el mismo y), texto en x = 121 y líneas siguientes también en x = 121.
  Los párrafos en prosa y los subtítulos de 11 pt no son propuestas.
- Cabecera (y < 100) y pie «/N/» (y > 745) se omiten. El eje 5 no tiene áreas y se toma como un bloque.

Uso: python scripts/programas/extract_psoe_larioja_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

PRIMERA = 5
VINETA = '\uf0a7'
PARRAFOS = ('VIVIENDA', 'CIENCIA', 'AVANCE DIGITAL', 'COOPERACIÓN AL DESARROLLO')  # áreas sin viñetas: cada párrafo es una propuesta


def lineas(pagina):
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = [s for s in l['spans'] if s['text'].strip()]
            texto = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
            if spans and texto and 100 < l['bbox'][1] < 745:
                yield l['bbox'][1], l['bbox'][0], texto, spans[0]['font'], spans[0]['size']


def titulo_bloque(texto):
    texto = re.sub(r'^\d\.\s*/?\s*', '', texto).lstrip('/ ').strip()
    texto = re.split(r'[:.]\s', texto)[0].strip() if len(texto) > 70 else texto.rstrip(':')
    texto = texto.capitalize() if texto.isupper() else texto
    return texto


def parse(doc):
    bloques, actual, ultimo = [], None, None
    for numero in range(PRIMERA, len(doc) + 1):
        previo = None
        for y, x, texto, fuente, tam in sorted(lineas(doc[numero - 1])):
            es_area = 'Bold' in fuente and 11.5 <= tam < 13 and texto.startswith('/')
            es_eje = 'Bold' in fuente and tam >= 14.5 and re.match(r'^\d\.', texto)
            if es_area or es_eje:
                actual = {'texto': texto, 'pagina': numero, 'vinetas': [], 'parrafos': [], 'eje': bool(es_eje)}
                bloques.append(actual)
                ultimo = (numero, y)
                previo = None
                continue
            if actual is not None and 'Bold' in fuente and 11.5 <= tam and ultimo and ultimo[0] == numero and y - ultimo[1] < 20 and not texto.startswith('/'):
                actual['texto'] += ' ' + texto  # el título sigue en la línea siguiente
                ultimo = (numero, y)
                continue
            ultimo = None
            if actual is None:
                continue
            if texto == VINETA or (VINETA in texto and len(texto) < 3):
                actual['vinetas'].append({'pagina': numero, 'piezas': []})
                previo = 'vineta'
            elif previo == 'vineta' and x > 110 and actual['vinetas']:
                actual['vinetas'][-1]['piezas'].append(texto)
            else:
                if x < 100 and 'Bold' not in fuente and any(k in actual['texto'] for k in PARRAFOS):
                    ps = actual['parrafos']
                    if previo == 'parrafo' and ps and ps[-1]['pagina'] == numero and 0 < y - ps[-1]['y'] < 19:
                        ps[-1]['piezas'].append(texto)
                    else:
                        ps.append({'pagina': numero, 'piezas': [texto]})
                    ps[-1]['y'] = y
                    previo = 'parrafo'
                else:
                    previo = None
    apartados, puntos = [], []
    for b in bloques:
        elementos = [v for v in (b['vinetas'] or b['parrafos']) if unir(v['piezas'])]
        if not elementos:
            continue
        apartados.append({'titulo': titulo_bloque(b['texto']), 'pagina': b['pagina']})
        for v in elementos:
            completo = unir(v['piezas'])
            titulo = re.split(r'(?<=[a-záéíóúñ)])[.:;]\s', completo, maxsplit=1)[0].rstrip('.:;')
            if len(titulo) > 120:
                titulo = titulo[:117].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
            puntos.append({'apartado': len(apartados), 'pagina': v['pagina'], 'titulo': titulo, 'texto': completo})
    return apartados, puntos


CFG = {
    'id': 'psoe', 'partido': 'PSOE de La Rioja', 'siglas': 'PSOE',
    'comunidad': 'La Rioja', 'color': '#e30613', 'claro': '#f7c0c4',
    'programa': 'Programa autonómico La Rioja 2023',
    'subtitulo': 'Programa autonómico del PSOE de La Rioja para las elecciones al Parlamento de La Rioja del 28 de mayo de 2023',
    'elecciones': 'Elecciones al Parlamento de La Rioja · 28 de mayo de 2023',
    'pdf': '/programas/psoe-programa-la-rioja-2023.pdf', 'paginas': 75,
    'fuente': 'https://psoelarioja.es/wp-content/uploads/2023/05/PSOE-LA-RIOJA-PROGRAMA-ELECTORAL-2023-.pdf',
    'unidad': 'propuesta', 'presentacion': '', 'presentacion_titulo': 'Programa electoral',
    'observaciones': [
        'El programa tiene cinco ejes con áreas dentro. Cada viñeta de un área cuenta como una propuesta. Los párrafos en prosa y los subtítulos no se cuentan.',
        'Las áreas que solo tienen prosa, sin viñetas, no aparecen como bloque.',
    ],
    'categorias': {1: 'sanidad', 2: 'educacion', 3: 'social', 4: 'familia', 5: 'social', 6: 'social', 7: 'social', 8: 'inmigracion', 9: 'exterior', 10: 'identidad', 11: 'social', 12: 'social', 13: 'empleo', 14: 'empleo', 15: 'empleo', 16: 'empleo', 17: 'empleo', 18: 'innovacion', 19: 'innovacion', 20: 'educacion', 21: 'rural', 22: 'vivienda', 23: 'energia', 24: 'energia', 25: 'infraestructuras', 26: 'territorio'},
    'retoques_titulos': {'Lgtbi': 'LGTBI', 'politicas': 'políticas', 'demografico': 'demográfico'},
    'excepciones': {}, 'cifras': [], 'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF del programa autonómico del PSOE de La Rioja ({pdf}). Cada área «/ …» es un bloque y cada '
        'viñeta es una propuesta ({n} en total); el título es su primera frase. La prosa que introduce cada área no se cuenta. La '
        'categoría es la de cada área. Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso '
        'son una aproximación. El número de página es el del PDF.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA.replace('{pdf}', CFG['pdf']).replace('{n}', str(len(datos['medidas'])))
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
