"""Extrae «Luchar por ti», el programa de Coalición Canaria para las generales del 20 de diciembre de 2015 (71 páginas).

Estructura del PDF (595×595 pt, InDesign):
- Páginas 1 a 6: portada, portadilla, índice y separador.
- Páginas 7 a 11: «INTRODUCCIÓN» (pasa a `presentacion`).
- Páginas 13 a 65: 21 capítulos temáticos numerados en HelveticaNeue-Medium 53 pt azul (0x53aeda), con título en
  HelveticaNeue-Medium 14 pt.
  * Trece capítulos (2, 4, 5, 8, 9, 10, 11, 13, 16, 17, 18, 19 y 21) enumeran sus propuestas con viñetas «•» en
    DIN-Regular 18 pt: se extrae cada viñeta con sus líneas de continuación (sangradas 18 pt respecto al margen).
  * Ocho capítulos (1, 3, 6, 7, 12, 14, 15 y 20) están redactados en párrafos corridos sin viñetas: cada párrafo se
    recoge como propuesta por orden de aparición, igual que en el manifiesto de CC de noviembre de 2019.
- Páginas 66 a 69: capítulo 22 «CÓDIGO ÉTICO» (compromiso interno de los cargos de CC-PNC). Fuera.
- Cabeceras blancas («ELECCIONES DICIEMBRE 2015», «PROGRAMA»), separadores «Tiempo de Canarias» y números de página
  en el pie (y > 540): fuera.

Uso: python scripts/programas/extract_cc_2015.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
from prog_lib import ejecutar, unir

CAPS_PROSA = {1, 3, 6, 7, 12, 14, 15, 20}


def lineas_pag(pagina):
    filas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = sorted(l['spans'], key=lambda s: s['bbox'][0])
            txt = ''.join(s['text'] for s in spans).strip()
            if not txt:
                continue
            s0 = spans[0]
            if s0['color'] == 0xffffff or l['bbox'][1] > 540:
                continue
            filas.append({
                'x': l['bbox'][0], 'y': l['bbox'][1],
                'fuente': s0['font'], 'tamano': round(s0['size'], 1),
                'color': s0['color'], 'texto': txt,
            })
    filas.sort(key=lambda f: (round(f['y'] / 2), f['x']))
    return filas


def presentacion(doc):
    piezas = []
    for numero in range(7, 12):
        for f in lineas_pag(doc[numero - 1]):
            if f['tamano'] == 9.5:
                piezas.append(f['texto'])
    return unir(piezas)


def parse(doc):
    apartados, puntos = [], []
    cap_num = 0
    actual = None
    ultimo_y = None

    for numero in range(13, 66):
        filas = lineas_pag(doc[numero - 1])
        # Detectar si empieza un capítulo en esta página (número de 53 pt).
        num_cap = next((int(f['texto']) for f in filas if f['tamano'] == 53.0 and f['texto'].isdigit()), None)
        if num_cap is not None:
            if num_cap == 22:
                break
            cap_num = num_cap
            titulos = [f['texto'] for f in filas if f['fuente'] == 'HelveticaNeue-Medium' and f['tamano'] == 14.0]
            apartados.append({'titulo': ' '.join(titulos), 'pagina': numero})
            actual, ultimo_y = None, None

        if not apartados or cap_num == 0:
            continue

        # Margen izquierdo del cuerpo en páginas impares (119.1) y pares (36.9).
        margen = 119.1 if numero % 2 == 1 else 36.9
        es_prosa = cap_num in CAPS_PROSA

        for f in filas:
            t = f['texto']
            if f['tamano'] in (53.0, 14.0, 18.6):
                continue
            if f['tamano'] == 12.0 or (f['fuente'] == 'HelveticaNeue-Bold' and t.isupper() and len(t) < 40):
                actual, ultimo_y = None, None
                continue

            if not es_prosa:
                if f['fuente'] == 'DIN-Regular' and f['tamano'] == 18.0:
                    limpio = re.sub(r'^[•·]\s*', '', t)
                    if f['x'] > margen + 10 and actual is not None:
                        actual['piezas'].append('— ' + limpio)
                    else:
                        actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [limpio]}
                        puntos.append(actual)
                    ultimo_y = f['y']
                elif f['tamano'] == 9.5 and actual is not None:
                    if f['x'] > margen + 10:
                        if t.startswith(('-', '–', '•')):
                            actual['piezas'].append('— ' + t[1:].strip())
                        else:
                            actual['piezas'].append(t)
                        ultimo_y = f['y']
                    else:
                        actual, ultimo_y = None, None
            else:
                if f['tamano'] == 9.5:
                    # En capítulos de prosa, un salto vertical > 16 pt o inicio de página abre un párrafo nuevo
                    # (salvo si la página anterior acabó cerca del pie sin punto final).
                    nuevo = actual is None or (ultimo_y is not None and f['y'] - ultimo_y > 16)
                    if ultimo_y is None and actual is not None:
                        prev = actual['piezas'][-1] if actual['piezas'] else ''
                        nuevo = bool(re.search(r'[.!?»"]$', prev))
                    if nuevo:
                        actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [t]}
                        puntos.append(actual)
                    else:
                        actual['piezas'].append(t)
                    ultimo_y = f['y']

        # Al cambiar de página, resetear ultimo_y pero conservar actual si continúa el párrafo/viñeta.
        ultimo_y = None

    return apartados, puntos


CFG = {
    'id': 'cc', 'partido': 'Coalición Canaria', 'siglas': 'CC', 'comunidad': 'Canarias',
    'resultados': ['cc'],
    'color': '#f4d03f', 'claro': '#fcf3cf',
    'programa': 'Luchar por ti',
    'subtitulo': 'Programa electoral de Coalición Canaria para las elecciones generales de diciembre de 2015',
    'elecciones': 'Elecciones generales · 20 de diciembre de 2015',
    'pdf': '/programas/cc-luchar-por-ti-20d-2015.pdf', 'paginas': 71, 'fecha': '2015-11-27',
    'fuente': 'https://coalicioncanaria.org/wp-content/uploads/cc-pdf/programas-electorales/'
              '06%20Programa%20Electoral%20Elecciones%20Generales%202015.pdf',
    'total': 232, 'unidad': 'propuesta', 'presentacion': presentacion, 'presentacion_titulo': 'Introducción',
    'retoques_titulos': {
        'canarias': 'Canarias', 'ref': 'REF', '(i+d)': '(I+D)',
        'constitución': 'Constitución', 'senado': 'Senado', 'europa': 'Europa',
    },
    'observaciones': [
        'En los trece capítulos con listas de viñetas se recoge cada viñeta como una propuesta; en los ocho capítulos '
        'redactados en prosa sin viñetas (1, 3, 6, 7, 12, 14, 15 y 20) cada párrafo se recoge como una propuesta por '
        'orden de aparición, incluyendo algún párrafo introductorio para no mutilar el capítulo.',
        'No se recogen la portada, el índice ni el capítulo 22 («Código ético», compromiso interno de los cargos de CC-PNC).',
    ],
    'categorias': {
        1: 'empleo', 2: 'empleo', 3: 'territorio', 4: 'territorio', 5: 'fiscalidad',
        6: 'innovacion', 7: 'innovacion', 8: 'rural', 9: 'infraestructuras', 10: 'educacion',
        11: 'social', 12: 'energia', 13: 'innovacion', 14: 'territorio', 15: 'territorio',
        16: 'exterior', 17: 'exterior', 18: 'inmigracion', 19: 'seguridad', 20: 'identidad',
        21: 'social',
    },
    'excepciones': {
        'social': [20],
        'sanidad': [119],
        'educacion': [120, 227],
        'vivienda': [122, 123, 124, 125, 126, 127, 128, 129, 130, 131, 132],
        'seguridad': [210, 211, 212, 214, 215, 216],
        'empleo': [218, 219, 221, 223, 224, 225],
        'familia': [220, 222, 226, 228],
        'exterior': [232],
    },
    'cifras': [
        {'valor': '100 %', 'unidad': 'en cotizaciones', 'texto': 'bonificación durante dos años para nuevos autónomos y al contratar al primer trabajador',
         'contexto': 'bonificación del 100% de las cotizaciones sociales'},
        {'valor': '1.200 €', 'unidad': 'al mes', 'texto': 'umbral de pensiones que recuperarían el poder adquisitivo perdido',
         'contexto': 'pensiones inferiores a 1.200 euros mensuales'},
        {'valor': '800 M€', 'unidad': 'al año', 'texto': 'déficit anual de financiación autonómica que denuncia para Canarias',
         'contexto': '800 millones de euros menos'},
        {'valor': '75 %', 'unidad': 'del billete', 'texto': 'bonificación al transporte de pasajeros en rutas de débil tráfico',
         'contexto': 'hasta un 75% del precio del billete'},
        {'valor': '100 %', 'unidad': 'del transporte', 'texto': 'bonificación a recuperar para mercancías agrícolas e industriales',
         'contexto': 'hasta el 100% del coste del transporte'},
        {'valor': '60 %', 'unidad': 'en renovables', 'texto': 'objetivo de energías renovables en Canarias en veinte años (100 % en 2050)',
         'contexto': '60% de renovables en veinte años'},
    ],
    'plazos': [
        {'plazo': 'En 20 años', 'texto': 'Alcanzar un 60 % de energías renovables en Canarias',
         'prueba': '60% de renovables en veinte años'},
        {'plazo': 'Para 2050', 'texto': 'Cubrir el 100 % de la demanda de energía final con renovables',
         'prueba': 'alcanzar para 2050 un suministro del 100%'},
    ],
    'orden_plazos': ['En 20 años', 'Para 2050'],
    'deroga': {
        'Derogar las disposiciones del Código Penal y de la Ley de Seguridad Ciudadana':
            'Disposiciones del Código Penal y Ley de Seguridad Ciudadana contra la protesta pacífica',
    },
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
