"""Extrae el resumen en lectura fácil del programa del PSPV-PSOE de València para el 28M de 2023 (20 páginas).

Maquetación del PDF (Word, tipografía Arial; lectura fácil, una frase por línea):
- Páginas 1 a 8: portada, explicación de la lectura fácil, carta de la candidata y presentación. Página 9: índice de los
  siete temas. Página 19: cierre. Página 20: aviso del logo europeo de lectura fácil.
- Páginas 10 a 18: los siete temas, con título `Arial-BoldMT` de 18 pt rojo (`0xff0000`), «N. El futuro es...», que puede
  seguir en una segunda línea del mismo tamaño.
- Cada propuesta empieza con una viñeta (`SymbolMT`, U+F0B7, x = 103) seguida del texto en `ArialMT` 13 pt; sus otras
  líneas van sangradas (x >= 118), también cuando una propuesta sigue en la página siguiente.
- Los recuadros de vocabulario («Tasa turística: es un pequeño...») están en 11 pt, a la derecha (x > 370): se omiten.
- Los pies («Página N de 20», y > 770) se omiten.
- La viñeta de la página 16 sobre los libros de texto gratuitos y el bono cultural cuenta lo que ya ha hecho el gobierno
  socialista y no propone nada nuevo: no se cuenta como propuesta.

Uso: python scripts/programas/extract_pspv_valencia_lf_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

TOTAL = 28
VINETA = '\uf0b7'
NO_PROPUESTA = 'Los libros de texto son gratuitos'
RETROSPECTIVAS = ('Desde el año 2015 hay 90 mil personas más en Valencia que tienen trabajo',
                  'El gobierno socialista ha aumentado las pensiones')


def lineas_pag(pagina):
    filas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = sorted(l['spans'], key=lambda x: x['bbox'][0])
            vineta = s[0]['text'].strip() == VINETA
            txt = ''.join(x['text'] for x in s if x['text'].strip() != VINETA).replace('\xad', '').strip()
            if not txt or l['bbox'][1] > 770:
                continue
            filas.append({'y': l['bbox'][1], 'x': l['bbox'][0], 'tamano': round(s[-1]['size'], 1),
                          'color': s[-1]['color'], 'vineta': vineta, 'texto': txt})
    filas.sort(key=lambda f: (round(f['y'] / 2), f['x']))
    return filas


def presentacion(doc):
    piezas = []
    for numero in (3,):
        for f in lineas_pag(doc[numero - 1]):
            if f['tamano'] == 13.0 and f['x'] < 100 and f['y'] < 770:
                piezas.append(f['texto'])
    return unir(piezas)


def parse(doc):
    apartados, puntos, actual = [], [], None
    for numero in range(10, 19):
        for f in lineas_pag(doc[numero - 1]):
            t = f['texto']
            if f['tamano'] == 18.0 and f['color'] == 0xff0000:
                if re.match(r'^\d+\.', t):
                    apartados.append({'titulo': re.sub(r'^\d+\.\s*', '', t), 'pagina': numero})
                elif apartados:
                    apartados[-1]['titulo'] = (apartados[-1]['titulo'] + ' ' + t).strip()
                actual = None
                continue
            if f['tamano'] != 13.0 or f['x'] > 370 or not apartados:
                continue
            if f['vineta']:
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [t]}
                puntos.append(actual)
            elif actual is not None and f['x'] >= 115:
                actual['piezas'].append(t)
    puntos = [p for p in puntos if not unir(p['piezas']).startswith(NO_PROPUESTA)]
    # Dos viñetas empiezan con un dato del pasado; su título es la primera frase que propone algo.
    for p in puntos:
        completo = unir(p['piezas'])
        for dato in RETROSPECTIVAS:
            if completo.startswith(dato):
                resto = completo[len(dato):].lstrip('. ').strip()
                p.pop('piezas')
                p['titulo'], p['texto'] = re.split(r'(?<=[.])\s+', resto, 1)[0].rstrip('.'), completo

    return apartados, puntos


CFG = {
    'id': 'pspv-valencia', 'partido': 'PSPV-PSOE València', 'siglas': 'PSPV-PSOE València',
    'comunidad': 'Comunidad Valenciana', 'color': '#e30613', 'claro': '#f7b4b8',
    'programa': 'Resumen en lectura fácil',
    'subtitulo': 'Resumen en lectura fácil del programa del Partido Socialista de la ciudad de València para las elecciones municipales de 2023',
    'elecciones': 'Elecciones municipales · 28 de mayo de 2023',
    'pdf': '/programas/pspv-valencia-programa-lectura-facil-2023.pdf', 'paginas': 20, 'fecha': '2023-05-16',
    'fuente': 'https://mivotocuenta.es/wp-content/uploads/2023/05/LF_Final_PSPV_Programa_Electoral.pdf',
    'total': TOTAL, 'unidad': 'propuesta', 'presentacion': presentacion, 'presentacion_titulo': 'Qué es este documento',
    'observaciones': [
        'Es el resumen en lectura fácil del programa del candidato socialista a la alcaldía de València (no el programa completo), validado por personas con discapacidad intelectual. La fuente es la web de la campaña «Mi voto cuenta», no la del partido.',
        'Cada viñeta de los siete temas es una propuesta. No se cuenta la viñeta de la página 16 sobre los libros de texto gratuitos y el bono cultural, porque solo cuenta lo que ya se ha hecho.',
        'No se recogen la carta de la candidata, el índice, los recuadros de vocabulario ni el cierre.',
    ],
    'categorias': {1: 'empleo', 2: 'infraestructuras', 3: 'infraestructuras', 4: 'vivienda', 5: 'sanidad', 6: 'social',
                   7: 'social'},
    'excepciones': {'educacion': [19, 20], 'identidad': [21], 'fiscalidad': [5, 27], 'familia': [28],
                    'social': [8]},
    'cifras': [
        {'valor': '2.500', 'unidad': 'viviendas de alquiler accesible',
         'texto': 'poner 2.500 nuevas viviendas con un precio de alquiler accesible',
         'contexto': 'Pondremos 2 mil 500 nuevas viviendas'},
        {'valor': '20 %', 'unidad': 'viviendas para jóvenes',
         'texto': 'reservar 20 de cada 100 viviendas para los jóvenes',
         'contexto': 'reservaremos 20 de cada 100 viviendas para los jóvenes'},
        {'valor': '20:00', 'unidad': 'cierre de grandes centros comerciales',
         'texto': 'que los grandes centros comerciales cierren a las 8 de la tarde',
         'contexto': 'cierren a las 8 de la tarde'},
        {'valor': '4 días', 'unidad': 'jornada laboral',
         'texto': 'poner la jornada laboral de 4 días',
         'contexto': 'la jornada laboral de 4 días'},
        {'valor': '1 por 50.000', 'unidad': 'habitantes por centro de servicios sociales',
         'texto': 'un Centro municipal de servicios sociales por cada 50.000 habitantes',
         'contexto': 'por cada 50 mil habitantes'},
    ],
    'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF en lectura fácil que publicó la web «Mi voto cuenta» ({pdf}; la fecha es la de creación del '
        'archivo). Es un resumen del programa del PSPV-PSOE de la ciudad de València, no el programa completo. No numera sus '
        'propuestas: cada viñeta de sus siete temas es una propuesta, numeradas del 1 al {n} por su orden, y el título es su primera '
        'frase. Las frases son cortas y repiten ideas para facilitar la lectura. La categoría sale del tema, con ajustes propuesta a '
        'propuesta. Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. '
        'El número de página es el del PDF.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
