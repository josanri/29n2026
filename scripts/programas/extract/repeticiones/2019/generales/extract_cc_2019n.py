"""Extrae el manifiesto de CC-PNC-NC para las generales del 10 de noviembre de 2019.

El PDF (17 páginas, apaisado, una página de PDF = dos páginas del documento) no numera sus propuestas:
- Páginas 1 y 2: portada y acuerdo de coalición. Páginas 12 a 17: normas de la coalición y listas. Fuera.
- Páginas 3 a 11: manifiesto en dos columnas (x=71 y x=666), en Glober-Book de 12 puntos. Apartados en Glober-Heavy de
  12 puntos y mayúsculas («DERECHO AL EMPLEO…»). Desde «DERECHOS DE CANARIAS» (página 4, columna 2).
- Cada párrafo con sangría (27 puntos en sus dos primeras líneas) es una propuesta; un párrafo sin sangría al inicio de columna sigue al anterior.
- Cabeceras de 8 puntos y números de página en Glober-Heavy de 10: fuera.

Uso: python scripts/programas/extract_cc_2019n.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
from prog_lib import columnas, ejecutar, unir

CORTES = [0, 600]
BASE = [71, 666]


def parse(doc):
    apartados, puntos, actual = [], [], None
    dentro = False
    previa = False
    for numero in range(3, 12):
        for f in columnas(doc[numero - 1], CORTES):
            t = f['texto']
            if f['tamano'] < 10.5 or not t:
                continue
            titulo = 'Heavy' in f['fuente'] and f['tamano'] == 12.0 and t.isupper()
            if titulo:
                if t.startswith('DERECHOS DE CANARIAS') and not dentro and numero == 4:
                    dentro = True
                if not dentro:
                    continue
                if apartados and apartados[-1]['_y'] and apartados[-1]['_p'] == (numero, f['col']) \
                        and f['y'] - apartados[-1]['_y'] < 20:
                    apartados[-1]['titulo'] += ' ' + t
                else:
                    apartados.append({'titulo': t, 'pagina': numero, '_y': f['y'], '_p': (numero, f['col'])})
                apartados[-1]['_y'] = f['y']
                actual, previa = None, False
                continue
            if not dentro or not apartados:
                continue
            sangria = f['x'] - BASE[f['col']] > 15
            # Las dos primeras líneas del párrafo llevan sangría: solo la primera abre una propuesta.
            if sangria and not previa:
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [t]}
                puntos.append(actual)
            elif actual is not None:
                actual['piezas'].append(t)
            previa = sangria
    for a in apartados:
        a.pop('_y'), a.pop('_p')
    return apartados, puntos


def presentacion(doc):
    piezas = []
    for f in columnas(doc[2], CORTES):
        if f['texto'].startswith('DOS PARTIDOS'):
            break
        if f['tamano'] == 12.0 and 'Book' in f['fuente'] and f['y'] > 290 and f['col'] in (0, 1):
            piezas.append(f['texto'])
    return unir(piezas)


CFG = {
    'id': 'cc', 'partido': 'Coalición Canaria', 'siglas': 'CC', 'comunidad': 'Canarias', 'color': '#f4d03f',
    'claro': '#fcf3cf', 'programa': 'Hagamos fuerte a Canarias',
    'subtitulo': 'Manifiesto de CC-PNC-NC para las elecciones generales de noviembre de 2019',
    'elecciones': 'Elecciones generales · 10 de noviembre de 2019',
    'pdf': '/programas/cc-manifiesto-10n-2019.pdf', 'paginas': 17, 'fecha': '2019-10-11',
    'fuente': 'https://coalicioncanaria.org/wp-content/uploads/cc-pdf/programas-electorales/'
              '01%20Programa%20Electoral%20Elecciones%20Generales%20noviembre%202019.pdf',
    'total': 70, 'unidad': 'propuesta', 'presentacion': presentacion, 'presentacion_titulo': 'Introducción',
    'observaciones': [
        'El manifiesto de la coalición CC-PNC-NC no numera ni titula sus propuestas: cada párrafo con sangría '
        'de los apartados «Derechos…» es una propuesta, numerada por orden de aparición. Algunos párrafos '
        'describen la situación sin proponer nada; se recogen igual para no cortar el texto del apartado.',
        'No se recogen la introducción, el acuerdo de coalición, las normas de funcionamiento ni las listas.',
        'La taxonomía común no tiene una categoría de protección animal. Cada propuesta va a la categoría más cercana: el marco legal a «Justicia».',
    ],
    'categorias': {1: 'territorio', 2: 'empleo', 3: 'educacion', 4: 'social', 5: 'sanidad', 6: 'social',
                   7: 'identidad', 8: 'empleo', 9: 'infraestructuras', 10: 'energia', 11: 'exterior', 12: 'exterior',
                   13: 'inmigracion', 14: 'energia'},
    'excepciones': {'justicia': [70], 'rural': [31, 32, 33, 34], 'innovacion': [29, 35, 36], 'educacion': [48]},
    'cifras': [
        {'valor': '42 M€', 'unidad': 'al año', 'texto': 'para el convenio del Plan Especial de Infraestructura Educativa',
         'contexto': 'dotado con 42 millones de euros anuales'},
        {'valor': '10 %', 'unidad': 'de la cuota nacional', 'texto': 'de atún rojo para la flota atunera canaria, como mínimo',
         'contexto': 'al menos un 10% de la cuota nacional de atún rojo'},
    ],
    'plazos': [
        {'plazo': 'Inmediato', 'texto': 'Derogar los coeficientes reductores de las jubilaciones anticipadas',
         'prueba': 'derogación total e inmediata de los coeficientes'},
    ],
    'orden_plazos': ['Inmediato'],
    'deroga': {'derogación total e inmediata de los coeficientes': 'Coeficientes reductores de las jubilaciones anticipadas'},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
