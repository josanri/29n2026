"""Extrae las «ideas fuerza» del resumen en lectura fácil del programa del PSN-PSOE para las elecciones forales de Navarra del 28 de mayo de 2023 (16 páginas).

Maquetación del PDF:
- Páginas 1 a 12: portada, explicaciones de la lectura fácil, qué quiere conseguir el partido y los valores; no son propuestas.
- «Las 12 ideas fuerza» (página 13 en adelante): cada idea empieza con «N.» en x = 103 y sigue en x = 121 (o x = 120 para un
  segundo párrafo de la misma idea).
- Los recuadros de glosario van en el margen derecho (x > 380) y no cuentan. Pie «Página N de 16» (y > 770).

Uso: python scripts/programas/extract_psn_navarra_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

NUM = re.compile(r'^(\d{1,2})\.\s+(.*)$')


def lineas(pagina):
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            texto = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
            if texto and 60 < l['bbox'][1] < 770 and l['bbox'][0] < 380:
                yield l['bbox'][1], l['bbox'][0], texto


def parse(doc):
    ideas, actual = [], None
    for numero in range(13, len(doc) + 1):
        for y, x, texto in sorted(lineas(doc[numero - 1])):
            if numero == 13 and y < 420:
                continue  # título «Las 12 ideas fuerza»
            m = NUM.match(texto)
            if m and x < 110 and int(m.group(1)) == len(ideas) + 1:
                actual = {'pagina': numero, 'piezas': [m.group(2)]}
                ideas.append(actual)
            elif actual is not None and x > 100:
                actual['piezas'].append(texto)
    assert len(ideas) == 12, len(ideas)
    puntos = []
    for i in ideas:
        completo = unir(i['piezas']).replace('*', '')
        titulo = re.split(r'(?<=[a-záéíóúñ)])[.:]\s', completo, maxsplit=1)[0].rstrip('.:')
        if len(titulo) > 120:
            titulo = titulo[:117].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
        puntos.append({'apartado': 1, 'pagina': i['pagina'], 'titulo': titulo, 'texto': completo})
    return [{'titulo': 'Las 12 ideas fuerza', 'pagina': 13}], puntos


CFG = {
    'id': 'psn', 'partido': 'PSN-PSOE', 'siglas': 'PSN-PSOE',
    'comunidad': 'Navarra', 'color': '#e30613', 'claro': '#f7c0c4',
    'programa': 'Ideas fuerza 2023 (lectura fácil)',
    'subtitulo': 'Resumen en lectura fácil del programa del PSN-PSOE para las elecciones al Parlamento de Navarra del 28 de mayo de 2023',
    'elecciones': 'Elecciones al Parlamento de Navarra · 28 de mayo de 2023',
    'pdf': '/programas/psn-lectura-facil-navarra-2023.pdf', 'paginas': 16,
    'fuente': 'https://mivotocuenta.es/wp-content/uploads/2023/05/PSN.pdf',
    'unidad': 'propuesta', 'presentacion': '', 'presentacion_titulo': 'Programa electoral',
    'observaciones': [
        'Es el resumen en lectura fácil del programa, adaptado por la Oficina de Accesibilidad Cognitiva de Navarra y validado por ANFAS; solo recoge las doce ideas fuerza. El programa completo está en la web del partido y no se ha incorporado.',
        'El PDF procede de Mi voto cuenta, no de la web del partido. Las propuestas son las doce ideas fuerza, que son declaraciones generales más que medidas concretas.',
    ],
    'categorias': {1: 'social'},
    'excepciones': {'democracia': [9, 12], 'territorio': [10, 11], 'infraestructuras': [6], 'innovacion': [7], 'energia': [8]},
    'cifras': [], 'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF del resumen en lectura fácil del programa del PSN-PSOE ({pdf}). Solo se recogen las doce ideas '
        'fuerza numeradas, que forman un solo bloque ({n} en total); el título es la primera frase de cada idea. La explicación de '
        'la lectura fácil, los valores y los recuadros de glosario no se cuentan. La categoría se ha leído idea por idea. Los '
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
