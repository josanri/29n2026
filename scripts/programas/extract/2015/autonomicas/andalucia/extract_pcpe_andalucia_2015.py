"""Extrae el programa del PCPE para las elecciones andaluzas del 22 de marzo de 2015 (9 páginas, a dos columnas).

Maquetación del PDF (Adobe Caslon):
- Páginas 1 a 5 (hasta los principios): análisis de la crisis y llamamientos; no son propuestas.
- Dos columnas (x < 200 y x > 300). Se lee la columna izquierda entera y después la derecha.
- Principios (páginas 5 y 6) y medidas (desde la página 7): título en `Bold` 13 pt, en una o varias líneas. En las medidas el título
  acaba en «:» y el texto sigue en la misma línea.
- Página 9: la parte final de la columna derecha (y > 262) es el cartel de cierre y se omite.

Uso: python scripts/programas/extract_pcpe_andalucia_2015.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

MAYUS = 'A-ZÁÉÍÓÚÑÜ'


def unir_guion(piezas):
    resultado = []
    for pieza in piezas:
        if resultado and re.search(rf'[{MAYUS}]-$', resultado[-1]) and re.match(rf'[{MAYUS}]', pieza.strip()):
            resultado[-1] = resultado[-1][:-1] + pieza.strip()
        else:
            resultado.append(pieza)
    return unir(resultado)


def lineas(pagina, numero):
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = [s for s in l['spans'] if s['text'].strip()]
            texto = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
            y, x = l['bbox'][1], l['bbox'][0]
            if not spans or not texto or y < 160 or y > 800:
                continue
            if any(k in spans[0]['font'] for k in ('ArtBrush', 'Blk-Ident', 'Identi')):
                continue
            if numero == 9 and x > 200 and y > 262:
                continue
            yield (0 if x < 200 else 1), y, texto, 'Bold' in spans[0]['font'] and spans[0]['size'] >= 12.9


def parse(doc):
    elementos = []  # {'pagina','encabezado':[...],'cuerpo':[...]}
    actual = None
    for numero in range(5, 10):
        previo = None  # (col, y) del último encabezado
        for col, y, texto, es_titulo in sorted(lineas(doc[numero - 1], numero)):
            if es_titulo:
                if actual is not None and previo is not None and previo[0] == col and y - previo[1] < 20 and not actual['cuerpo']:
                    actual['encabezado'].append(texto)
                else:
                    actual = {'pagina': numero, 'encabezado': [texto], 'cuerpo': []}
                    elementos.append(actual)
                previo = (col, y)
            elif actual is not None:
                actual['cuerpo'].append(texto)
                previo = None
    fusionados = []
    for e in elementos:
        anterior = fusionados[-1] if fusionados else None
        if anterior and not anterior['cuerpo'] and ':' not in ' '.join(anterior['encabezado']) and anterior['pagina'] == e['pagina'] and ':' in ' '.join(e['encabezado']):
            anterior['encabezado'] += e['encabezado']
            anterior['cuerpo'] = e['cuerpo']
        else:
            fusionados.append(e)
    elementos = fusionados
    apartados = [{'titulo': 'Principios', 'pagina': 5}, {'titulo': 'Medidas', 'pagina': 7}]
    puntos = []
    for e in elementos:
        completo = unir_guion(e['encabezado'] + e['cuerpo'])
        encabezado = unir_guion(e['encabezado'])
        if ':' in encabezado:
            titulo = encabezado.split(':', 1)[0].strip()
            apartado = 2
        else:
            titulo = encabezado.rstrip('.')
            apartado = 1 if e['pagina'] < 7 else 2
        resto = completo[len(encabezado.split(':', 1)[0]) + 1:].strip() if ':' in encabezado else unir_guion(e['cuerpo'])
        puntos.append({'apartado': apartado, 'pagina': e['pagina'], 'titulo': titulo, 'texto': resto or completo})
    return apartados, puntos


CFG = {
    'id': 'pcpe', 'partido': 'Partido Comunista de los Pueblos de España', 'siglas': 'PCPE',
    'comunidad': 'Andalucía', 'color': '#b3111b', 'claro': '#f0c5c8',
    'programa': 'Programa electoral Andalucía 2015',
    'subtitulo': 'Programa del PCPE para las elecciones al Parlamento de Andalucía del 22 de marzo de 2015',
    'elecciones': 'Elecciones al Parlamento de Andalucía · 22 de marzo de 2015',
    'pdf': '/programas/pcpe-programa-andalucia-2015.pdf', 'paginas': 9,
    'fuente': 'https://pcpe.es/wp-content/uploads/2015/03/programa_ELECCIONES_ANDALUZAS_2015.pdf',
    'unidad': 'propuesta', 'presentacion': '', 'presentacion_titulo': 'Programa electoral',
    'observaciones': [
        'El programa está maquetado a dos columnas. Las cuatro primeras páginas y media son un análisis de la crisis y no se cuentan como propuestas.',
        'Cada propuesta lleva un título en negrita. Los principios generales (socialización de los medios de producción, economía planificada, igualdad, internacionalismo) van en un bloque aparte.',
    ],
    'categorias': {1: 'democracia', 2: 'social'},
    'excepciones': {'defensa': [5], 'democracia': [6, 7, 17], 'rural': [8], 'empleo': [10], 'vivienda': [12], 'energia': [13, 14], 'educacion': [16], 'justicia': [18], 'exterior': [19], 'inmigracion': [20]}, 'cifras': [], 'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF del programa del PCPE para Andalucía 2015 ({pdf}), que va a dos columnas: se lee la izquierda '
        'y después la derecha. Cada título en negrita abre una propuesta ({n} en total); en las medidas el título llega hasta los dos '
        'puntos y el texto es lo que sigue. El análisis inicial y el cartel final no se cuentan. La categoría de cada propuesta se asigna '
        'una a una. Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. '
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
