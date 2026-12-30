"""Extrae el Programa Marco de Izquierda Unida para municipios y entidades locales menores, elecciones de mayo de 2023
(28M 2023, 21 páginas).

Maquetación del PDF (Word, tipografía IBM Plex Sans / Tiempos / Courier):
- Página 1: portada. Página 2: índice. Páginas 3 y 4: presentación.
- Cinco bloques con portadilla (`IBMPlexSans` 40,1 pt: «Bloque 1.» a «Bloque 5.», este último en Calibri 11 pt; el título sigue
  en las líneas siguientes).
  El bloque 3 se divide en seis apartados (`IBMPlexSans` 19,9 pt: «1. Sanidad» ...), que aquí no son secciones aparte.
- Las propuestas son los puntos encabezados por raya («—», x < 100) bajo «PROPONEMOS:». Las subviñetas («o», Courier)
  que desarrollan una medida se conservan dentro de su propuesta, como lista con «– ».
- El pie de página (y > 770) se omite.

Uso: python scripts/programas/extract_iu_pequenos_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
from prog_lib import ejecutar, unir, limpiar, titulo_y_texto

TOTAL = None


def lineas_pag(pagina):
    filas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = sorted(l['spans'], key=lambda x: x['bbox'][0])
            txt = ''.join(x['text'] for x in s).replace('\xad', '').strip()
            if not txt or l['bbox'][1] > 770:
                continue
            y = l['bbox'][1] - (4 if txt == 'o' else 0)
            filas.append({'y': y, 'x': l['bbox'][0], 'tamano': round(s[0]['size'], 1), 'texto': txt})
    filas.sort(key=lambda f: (f['y'], f['x']))
    return filas


def presentacion(doc):
    piezas = []
    for numero in (3, 4):
        for f in lineas_pag(doc[numero - 1]):
            if f['tamano'] == 11.0 and f['y'] < 740 and not f['texto'].startswith('Presentaci'):
                piezas.append(f['texto'])
    return unir(piezas)


def cerrar(p):
    if p is None:
        return
    partes = [unir(x) for x in p.pop('parrafos') if x]
    p['titulo'], resto = titulo_y_texto(partes[0])
    p['titulo'] = p['titulo'].rstrip(' .:;')
    if len(p['titulo']) > 125:
        p['titulo'] = p['titulo'][:122].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
        resto = partes[0]
    p['texto'] = '\n\n'.join([x for x in [resto] + partes[1:] if x])


def parse(doc):
    apartados, puntos, actual = [], [], None
    for numero in range(5, len(doc) + 1):
        for f in lineas_pag(doc[numero - 1]):
            t = f['texto']
            if f['tamano'] == 40.1 or re.match(r'Bloque \d+\.', t):
                if t.startswith('Bloque '):
                    apartados.append({'titulo': re.sub(r'^Bloque\s+\d+\.\s*', '', t), 'pagina': numero})
                elif apartados and apartados[-1]['pagina'] == numero:
                    apartados[-1]['titulo'] = (apartados[-1]['titulo'] + ' ' + t).strip()
                cerrar(actual); actual = None
                continue
            if not apartados:
                continue
            if t.upper().rstrip(':') == 'PROPONEMOS' or f['tamano'] == 19.9:
                cerrar(actual); actual = None
                continue
            if t.startswith('—') and f['x'] < 100:
                cerrar(actual)
                actual = {'apartado': len(apartados), 'pagina': numero, 'parrafos': [[re.sub(r'^—\s*', '', t)]]}
                puntos.append(actual)
            elif actual is not None and t == 'o' and f['x'] > 120:
                actual['parrafos'].append(['– '])
            elif actual is not None and f['x'] >= 98:
                actual['parrafos'][-1].append(t)
            elif actual is not None and f['x'] < 95:
                cerrar(actual); actual = None
    cerrar(actual)
    for p in puntos:
        p['texto'] = re.sub(r'– (?=\S)', '– ', p['texto'])
    return apartados, puntos


CFG = {
    'id': 'iu-municipios-pequenos', 'partido': 'Izquierda Unida (municipios pequeños)', 'siglas': 'IU',
    'color': '#a91e22', 'claro': '#e8c4c5',
    'programa': 'Programa marco para municipios y entidades locales menores',
    'subtitulo': 'Programa marco de Izquierda Unida para municipios y entidades locales menores, mayo de 2023',
    'elecciones': 'Elecciones municipales · 28 de mayo de 2023',
    'pdf': '/programas/iu-programa-marco-municipios-pequenos-2023.pdf', 'paginas': 21, 'fecha': '2022-12-09',
    'fuente': 'https://izquierdaunida.org/wp-content/uploads/2022/12/Programa-IU-Municipios-Pequenos-2023.pdf',
    'total': TOTAL, 'unidad': 'medida', 'presentacion': presentacion, 'presentacion_titulo': 'Presentación',
    'observaciones': [
        'Programa marco de Izquierda Unida para municipios de reducida dimensión y entidades locales menores, distinto del programa marco municipal general de la misma convocatoria.',
        'Cada punto encabezado por raya («—») bajo «PROPONEMOS:» cuenta como una medida; las subviñetas se conservan dentro de su propuesta principal.',
        'El bloque 3 se divide en seis apartados (sanidad, empleo, fiscalidad, vivienda, cuidados y ocio) que aquí quedan dentro del mismo bloque.',
    ],
    'categorias': {1: 'administracion', 2: 'territorio', 3: 'rural', 4: 'infraestructuras', 5: 'identidad'},
    'excepciones': {
        'sanidad': [12, 13, 14, 15],
        'empleo': [16, 17, 18, 19, 20],
        'fiscalidad': [22, 23],
        'vivienda': list(range(24, 34)),
        'educacion': [34],
        'social': [7, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45],
        'democracia': [8, 9],
        'inmigracion': [6],
        'rural': [54, 55, 56, 57],
    },
    'cifras': [
        {'valor': '1 % del PIB', 'unidad': 'lucha contra la despoblación',
         'texto': 'dedicar al menos un 1 % del PIB anual a la lucha contra la despoblación',
         'contexto': 'al menos un 1% del PIB anual'},
        {'valor': '30 %', 'unidad': 'tope del alquiler público',
         'texto': 'alquiler público que en ningún caso supere el 30 % de los ingresos del arrendatario',
         'contexto': 'supere el 30% de sus ingresos'},
        {'valor': '30 minutos', 'unidad': 'acceso a servicios',
         'texto': 'acceso a los servicios básicos en un desplazamiento de 30 minutos como máximo',
         'contexto': 'igual o inferior a 30 minutos'},
        {'valor': '100 megabytes', 'unidad': 'conexión a internet',
         'texto': 'al menos 100 megabytes de conexión a internet en el 100 % de las zonas rurales y urbanas',
         'contexto': 'un mínimo de 100 megabytes de conexión a internet'},
    ],
    'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF del programa marco de Izquierda Unida para municipios y entidades locales menores ({pdf}; '
        'la fecha es la de creación del archivo). Cada punto con raya bajo «PROPONEMOS:» es una de las {n} medidas, y las '
        'subviñetas se conservan dentro de su medida. Los cinco bloques son los del PDF; el bloque 3 agrupa sus seis apartados '
        '(sanidad, empleo, fiscalidad, vivienda, cuidados y ocio). Varias medidas son solo un título, sin explicación. La '
        'categoría es la de cada medida, leída una a una; los colectivos, las palancas y los territorios se detectan con palabras '
        'clave, por eso son una aproximación. El número de página es el del PDF.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    with open(sys.argv[2], encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA
    with open(sys.argv[2], 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
