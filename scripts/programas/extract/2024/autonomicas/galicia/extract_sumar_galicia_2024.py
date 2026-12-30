"""Extrae el programa de Sumar Galicia para las elecciones gallegas del 18 de febrero de 2024 (113 páginas, en gallego).

Maquetación del PDF (Roobert):
- Cinco partes con portada (títulos de 43 a 53 pt); las páginas 1 a 6 son portada, índice y presentación.
- Capítulo: `Roobert-Bold` 20 pt. Propuesta: `Roobert-Bold` 13 pt «N.Título» (el título puede seguir en otra línea de 13 pt).
- Cuerpo: `Roobert-Regular` 11 pt en x = 72. Notas al pie: 9 pt al final de la página. Las llamadas a nota son de 6 a 7 pt y se omiten.
- La numeración repite 246 a 251 en las páginas 78 y 79 (error del PDF): se cuentan las propuestas por orden, no por número.

Uso: python scripts/programas/extract_sumar_galicia_2024.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
NUM = re.compile(r'^(\d{1,3})\.\s*(.*)$')


def lineas(pagina):
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = [s for s in l['spans'] if s['text'].strip() and s['size'] >= 10]
            texto = ''.join(s['text'] for s in spans).replace('\xa0', ' ').strip()
            if spans and texto and l['bbox'][1] < 785:
                yield l['bbox'][1], l['bbox'][0], texto, spans[0]['font'], spans[0]['size']


def parse(doc):
    apartados, puntos = [], []
    actual = None
    abierto = False  # el título de la propuesta puede seguir en la línea siguiente
    for numero in range(PRIMERA, len(doc) + 1):
        for y, x, texto, fuente, tam in sorted(lineas(doc[numero - 1])):
            if tam >= 19:
                if tam < 30 and 'Bold' in fuente:
                    apartados.append({'titulo': texto, 'pagina': numero})
                actual, abierto = None, False
                continue
            if 'Bold' in fuente and 12 <= tam <= 14:
                m = NUM.match(texto)
                if m:
                    actual = {'apartado': len(apartados), 'pagina': numero, 'titulo': m.group(2).strip(), 'partes': []}
                    puntos.append(actual)
                    abierto = True
                elif abierto and actual is not None:
                    actual['titulo'] += ' ' + texto
                continue
            abierto = False
            if actual is not None and tam < 12:
                actual['partes'].append(texto)
    final = []
    for p in puntos:
        texto = unir(p['partes'])
        titulo = unir([p['titulo']]).rstrip('.')
        final.append({'apartado': p['apartado'], 'pagina': p['pagina'], 'titulo': titulo, 'texto': texto})
    return apartados, final


CATEGORIAS = {
    1: 'social', 2: 'social', 3: 'social', 4: 'familia', 5: 'social', 6: 'inmigracion', 7: 'sanidad', 8: 'social',
    9: 'identidad', 10: 'identidad', 11: 'identidad', 12: 'educacion', 13: 'educacion', 14: 'social', 15: 'empleo',
    16: 'empleo', 17: 'empleo', 18: 'innovacion', 19: 'rural', 20: 'rural', 21: 'empleo', 22: 'infraestructuras',
    23: 'infraestructuras', 24: 'infraestructuras', 25: 'vivienda', 26: 'infraestructuras', 27: 'energia', 28: 'energia',
    29: 'energia', 30: 'energia', 31: 'energia', 32: 'territorio', 33: 'democracia', 34: 'fiscalidad', 35: 'exterior',
    36: 'innovacion', 37: 'democracia', 38: 'seguridad', 39: 'administracion',
}

CFG = {
    'id': 'sumar', 'partido': 'Sumar Galicia', 'siglas': 'Sumar',
    'comunidad': 'Galicia', 'color': '#e5007d', 'claro': '#f7c3de',
    'programa': 'Un proxecto de país para todas as persoas',
    'subtitulo': 'Programa electoral de Sumar Galicia para as eleccións ao Parlamento de Galicia do 18 de febreiro de 2024',
    'elecciones': 'Elecciones al Parlamento de Galicia · 18 de febrero de 2024',
    'pdf': '/programas/sumar-galicia-programa-2024.pdf', 'paginas': 113,
    'fecha': '2024-02-06',
    'fuente': 'https://movementosumargalicia.gal/wp-content/uploads/2024/02/20240206_PROGRAMA_V3.pdf',
    'unidad': 'propuesta', 'presentacion': '', 'presentacion_titulo': 'Programa electoral',
    'observaciones': [
        'El programa está en gallego y aquí se extrae en gallego. Falta la traducción al castellano.',
        'Cada propuesta lleva un número y un título. La numeración del PDF repite los números 246 a 251; aquí se cuentan por orden.',
    ],
    'categorias': CATEGORIAS,
    'excepciones': {}, 'cifras': [], 'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF del programa de Sumar Galicia ({pdf}), en gallego. Cada propuesta lleva un número y un título; '
        'cada capítulo es un bloque ({n} propuestas en total). El título de la propuesta es el del PDF y el texto es el párrafo que lo sigue. '
        'Las notas al pie y sus llamadas no se cuentan. La categoría es la de cada capítulo. Los colectivos, las palancas y los '
        'territorios se detectan con palabras clave en castellano, por eso son una aproximación en un texto gallego. '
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
