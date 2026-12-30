"""Extrae el programa del PSOE de Zamora en lectura fácil para el 28M de 2023 (15 páginas).

Maquetación del PDF (Word, tipografía Arial; lectura fácil, una frase por línea; el mismo diseño que el resumen del PSPV
de València):
- Página 1: portada (imagen). Página 2: explicación de la lectura fácil. Página 15: créditos de la adaptación.
- Páginas 3 a 14: los ocho temas, con título `Arial-BoldMT` de 18 pt rojo (`0xff0000`), «N. Vamos a hacer una ciudad sostenible».
  El tema 5 («Más igualdad e inclusión») tiene subtítulos de 13,9 pt rojo en negrita (Personas LGTBIQ+, Personas mayores,
  Igualdad, Discapacidad, Educación e infancia).
- Cada propuesta empieza con una viñeta (`SymbolMT`, U+F0B7, x = 103) seguida del texto en `ArialMT` 12 pt; sus otras líneas
  van sangradas (x >= 115), también cuando siguen en la página siguiente. Un subpunto con `CourierNewPSMT` («o») se une a
  la propuesta como «– ».
- Los recuadros de vocabulario (11 pt, a la derecha, x > 400) y los números de página (y > 740) se omiten.

Uso: python scripts/programas/extract_psoe_zamora_lf_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

VINETA = '\uf0b7'
TOTAL = 0   # se fija con el recuento real (ver `parse`)


def filas_pag(pagina):
    filas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = sorted(l['spans'], key=lambda x: x['bbox'][0])
            fuente = s[0]['font']
            resto = [x for x in s if x['text'].strip() not in (VINETA, '')]
            txt = ''.join(x['text'] for x in s if x['text'].strip() not in (VINETA, '\u2022')).replace('\xad', '').strip()
            if not txt or l['bbox'][1] > 740:
                continue
            filas.append({'y': l['bbox'][1], 'x': l['bbox'][0], 'tamano': round(s[-1]['size'], 1),
                          'color': s[-1]['color'], 'negrita': 'Bold' in s[-1]['font'], 'texto': txt,
                          'vineta': fuente.startswith('Symbol') and bool(resto) or any(x['text'].strip() in (VINETA, '\u2022') for x in s),
                          'courier': fuente.startswith('Courier')})
    filas.sort(key=lambda f: (round(f['y'] / 2), f['x']))
    return filas


def presentacion(doc):
    piezas = []
    for f in filas_pag(doc[1]):
        if f['tamano'] == 13.9 and f['x'] < 100 and f['negrita'] is False and f['y'] < 700:
            piezas.append(f['texto'])
    return unir(piezas)


def parse(doc):
    apartados, puntos, actual, sub = [], [], None, None
    for numero in range(3, 15):
        for f in filas_pag(doc[numero - 1]):
            t = f['texto']
            if f['tamano'] == 18.0 and f['color'] == 0xff0000:
                if re.match(r'^\d+\.', t):
                    apartados.append({'titulo': re.sub(r'^\d+\.\s*', '', t), 'pagina': numero})
                actual = sub = None
                continue
            if f['x'] > 400 or not apartados:
                continue
            if f['tamano'] == 13.9 and f['negrita'] and f['color'] == 0xff0000:
                sub = t
                actual = None
                continue
            if f['tamano'] != 12.0 or f['color'] == 0xc00000:
                continue
            if f['vineta']:
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [t], 'sub': sub}
                puntos.append(actual)
            elif actual is not None and f['courier']:
                actual['piezas'].append('– ' + re.sub(r'^o\s+', '', t))
            elif actual is not None and f['x'] >= 115:
                actual['piezas'].append(t)
    for p in puntos:
        p.pop('sub')
    CFG['total'] = len(puntos)
    return apartados, puntos


# Categoría de cada propuesta que no es la de su tema (los temas 6 y 7 mezclan asuntos).
EXCEPCIONES = {
    'vivienda': [1, 3, 4, 5, 75, 76],
    'identidad': [2, 62, 63, 64, 56, 67, 68, 71, 72] + list(range(82, 88)),
    'energia': [6, 10, 11],
    'social': [7, 9, 65],
    'educacion': list(range(51, 55)) + [60, 61, 73, 25],
    'familia': [55, 57, 58, 59],
    'empleo': [66, 69, 70, 74],
    'infraestructuras': [17, 18, 77, 78, 80, 81],
    'sanidad': [79],
    'rural': [16],
    'democracia': list(range(91, 95)),
}

CFG = {
    'id': 'psoe-zamora', 'partido': 'PSOE Zamora', 'siglas': 'PSOE Zamora', 'comunidad': 'Castilla y León',
    'color': '#e30613', 'claro': '#f7b4b8',
    'programa': 'Programa en lectura fácil',
    'subtitulo': 'Programa electoral del PSOE para el Ayuntamiento de Zamora en lectura fácil, elecciones municipales del 28 de mayo de 2023',
    'elecciones': 'Elecciones municipales · 28 de mayo de 2023',
    'pdf': '/programas/psoe-zamora-programa-lectura-facil-2023.pdf', 'paginas': 15, 'fecha': '2023-05-21',
    'fuente': 'https://mivotocuenta.es/wp-content/uploads/2023/05/programa_psoe_zamora_lectura_facil.pdf',
    'total': 0, 'unidad': 'propuesta', 'presentacion': presentacion, 'presentacion_titulo': 'Qué es este documento',
    'observaciones': [
        'Es el programa del candidato socialista a la alcaldía de Zamora (David Gago) adaptado a lectura fácil, validado por la Fundación Personas. La fuente es la web de la campaña «Mi voto cuenta», no la del partido.',
        'Cada viñeta de los ocho temas es una propuesta; las categorías se han leído una a una porque los temas 6 y 7 mezclan asuntos. Los temas se dividen en puntos de una frase por línea y los recuadros de vocabulario no se recogen.',
        'La fecha del PDF es la de la última modificación del archivo; el documento no lleva fecha de creación.',
    ],
    'categorias': {1: 'infraestructuras', 2: 'energia', 3: 'energia', 4: 'infraestructuras', 5: 'social', 6: 'identidad',
                   7: 'infraestructuras', 8: 'innovacion'},
    'excepciones': EXCEPCIONES,
    'cifras': [
        {'valor': '11', 'unidad': 'viviendas vacías cedidas', 'texto': 'ceder las 11 casas vacías de la avenida de Galicia a personas sin trabajo',
         'contexto': 'Dejaremos las 11 casas vacías'},
        {'valor': '24 horas', 'unidad': 'apertura de bibliotecas en exámenes', 'texto': 'bibliotecas abiertas 24 horas en época de exámenes',
         'contexto': 'abiertas 24 horas'},
    ],
    'plazos': [{'prueba': 'Estrategia de Adaptación al Cambio Climático 2030', 'plazo': '2030',
                'texto': 'Estrategia de Adaptación al Cambio Climático 2030'}],
    'orden_plazos': ['2030'], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF en lectura fácil que publicó la web «Mi voto cuenta» ({pdf}; la fecha es la de la última '
        'modificación del archivo). Es el programa del PSOE para el Ayuntamiento de Zamora adaptado a lectura fácil. No numera '
        'sus propuestas: cada viñeta de sus ocho temas es una propuesta, numeradas del 1 al {n} por su orden, y el título es su '
        'primera frase. Las frases son cortas y repiten ideas para facilitar la lectura. La categoría sale del tema, con ajustes '
        'propuesta a propuesta. Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una '
        'aproximación. El número de página es el del PDF.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
