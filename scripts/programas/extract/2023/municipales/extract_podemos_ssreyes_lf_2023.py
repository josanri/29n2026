"""Extrae el resumen en lectura fácil del programa de Podemos - IU - Alianza Verde de San Sebastián de los Reyes para el 28M de 2023 (4 páginas).

Maquetación del PDF (Word, tipografía Calibri; lectura fácil, una frase por línea):
- Página 1: portada. Página 4: créditos de la adaptación (APADIS) y logo europeo de lectura fácil.
- Páginas 2 y 3: las diez propuestas. Cada una empieza con un título numerado en `Calibri-Bold` 12 pt («1. Vivienda.»,
  «10.  Solucionar el problema con Apadis.») y sigue con su texto en `Calibri` 14 pt sangrado (x >= 115).
- Las líneas vacías (espacios en `Calibri-Bold` 11 pt) y el texto de los créditos se omiten.

Uso: python scripts/programas/extract_podemos_ssreyes_lf_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

TOTAL = 10


def parse(doc):
    puntos, actual = [], None
    for numero in (2, 3):
        filas = []
        for b in doc[numero - 1].get_text('dict')['blocks']:
            for l in b.get('lines', []):
                s = sorted(l['spans'], key=lambda x: x['bbox'][0])
                t = ''.join(x['text'] for x in s).replace('\xad', '').strip()
                if t:
                    filas.append((l['bbox'][1], l['bbox'][0], s[0]['font'], round(s[0]['size'], 1), t))
        for y, x, fuente, tam, t in sorted(filas):
            if fuente.startswith('Calibri-Bold') and tam == 12.0 and re.match(r'^\d+\.', t):
                actual = {'apartado': 1, 'pagina': numero, 'titulo': re.sub(r'^\d+\.\s*', '', t).rstrip('. '), 'lineas': []}
                puntos.append(actual)
            elif tam == 14.0 and actual is not None and x >= 115:
                actual['lineas'].append(t)
    for p in puntos:
        p['texto'] = unir(p.pop('lineas'))
        assert p['texto'], p['titulo']
    return [{'titulo': 'Propuestas en lectura fácil', 'pagina': 2}], puntos


def presentacion(doc):
    lineas = []
    for b in doc[3].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            t = ''.join(x['text'] for x in l['spans']).strip()
            if t.startswith(('Resumen del programa', 'Adaptación y validación')):
                lineas.append(t)
    assert len(lineas) == 2, lineas
    return unir([l.rstrip('.') + '.' for l in lineas])


CFG = {
    'id': 'podemos-ssreyes', 'partido': 'Podemos - IU - Alianza Verde (San Sebastián de los Reyes)',
    'siglas': 'Podemos-IU-AV Sanse', 'comunidad': 'Comunidad de Madrid', 'color': '#7a2c85', 'claro': '#dec6e1',
    'programa': 'Programa en lectura fácil',
    'subtitulo': 'Resumen en lectura fácil del programa de Podemos, Izquierda Unida, Alianza Verde e independientes para las elecciones municipales de San Sebastián de los Reyes de 2023',
    'elecciones': 'Elecciones municipales · 28 de mayo de 2023',
    'pdf': '/programas/podemos-ssreyes-programa-lectura-facil-2023.pdf', 'paginas': 4, 'fecha': '2023-05-16',
    'fuente': 'https://mivotocuenta.es/wp-content/uploads/2023/05/pODEMOS-SS-REYES.pdf',
    'total': TOTAL, 'unidad': 'propuesta', 'presentacion': presentacion, 'presentacion_titulo': 'Qué es este documento',
    'observaciones': [
        'Es el resumen en lectura fácil del programa de la candidatura (no el programa completo), adaptado y validado por APADIS. La fuente es la web de la campaña «Mi voto cuenta», no la del partido.',
        'Cada punto numerado del documento es una propuesta (diez). No se recogen la portada ni los créditos.',
        'Ninguna de las diez propuestas concreta cifras, plazos ni derogaciones.',
    ],
    'categorias': {1: 'social'},
    'excepciones': {'vivienda': [1], 'energia': [2, 4, 6], 'empleo': [3], 'infraestructuras': [5, 8], 'democracia': [7],
                    'sanidad': [9]},
    'cifras': [], 'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF en lectura fácil que publicó la web «Mi voto cuenta» ({pdf}; la fecha es la de creación del '
        'archivo). Es un resumen del programa de Podemos, Izquierda Unida, Alianza Verde e independientes en San Sebastián de los Reyes, '
        'no el programa completo. Cada punto numerado del documento es una propuesta, numeradas del 1 al {n}; el título es el '
        'del punto y el texto, sus frases cortas. La categoría se ha leído propuesta a propuesta. Los colectivos, las palancas y los '
        'territorios se detectan con palabras clave, por eso son una aproximación. El número de página es el del PDF.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
