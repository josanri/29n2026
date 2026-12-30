"""Extrae el programa electoral del PSC de Vilassar de Mar para las elecciones municipales de 2023 (28M 2023, 32 páginas,
en catalán).

Maquetación del PDF (InDesign, tipografía Interstate):
- Página 1: portada con el índice. Páginas 4 a 6: introducción y «Punts bàsics del programa electoral» (resumen que repite
  lo que desarrolla el programa detallado; no se cuenta). Página 32: contraportada.
- Páginas 7 a 31, «Programa municipals 2023»: capítulos con encabezado `Interstate-Bold` 14 pt rojo (siete); dentro, apartados
  en `Interstate-Regular` 12 pt negro y listas bajo «PROPOSTES».
- Cada punto de lista (viñeta aparte en x < 40, texto en x = 54) es una medida. Los apartados escritos solo en prosa
  (energía, parque agrario, N-II...) no tienen puntos y no se cuentan.
- La cabecera de página (15 pt, blanco) y el pie (y > 795) se omiten.

Uso: python scripts/programas/extract_psc_vilassar_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

PRIMERA, ULTIMA = 7, 31
CAPITULOS = {}


def filas(pagina):
    res = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = sorted(l['spans'], key=lambda x: x['bbox'][0])
            t = ''.join(x['text'] for x in s).strip()
            if t and l['bbox'][1] < 795:
                res.append({'y': l['bbox'][1], 'x': l['bbox'][0], 'tam': round(s[0]['size']), 'color': s[0]['color'],
                            'fuente': s[0]['font'], 'texto': t})
    return sorted(res, key=lambda f: (round(f['y']), f['x']))


def presentacion(doc):
    piezas = []
    for numero in (4,):
        for f in filas(doc[numero - 1]):
            if f['tam'] == 10:
                piezas.append(f['texto'])
    return unir(piezas)


def parse(doc):
    apartados, puntos, actual = [], [], None
    for numero in range(PRIMERA, ULTIMA + 1):
        for f in filas(doc[numero - 1]):
            t = f['texto']
            if f['tam'] == 15:
                continue
            if f['tam'] == 14 and f['fuente'].endswith('Bold'):
                apartados.append({'titulo': t, 'pagina': numero})
                actual = None
                continue
            if f['tam'] >= 12 or not apartados:
                actual = None
                continue
            if f['x'] < 40 and len(t) <= 2:
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': []}
                puntos.append(actual)
            elif actual is not None and f['x'] >= 50:
                actual['piezas'].append(t)
            else:
                actual = None
    # seis viñetas de la promoción económica son datos del censo comercial (231 establecimientos...), no medidas
    datos = re.compile(r'^(hi ha 231|amb una superfície de venda|una densitat|una superfície mitjana|Xifres que)')
    puntos = [p for p in puntos if p['piezas'] and not datos.match(unir(p['piezas']))]
    # un capítulo sin puntos no puede quedar vacío
    usados = sorted({p['apartado'] for p in puntos})
    nuevo = {a: i for i, a in enumerate(usados, 1)}
    apartados = [apartados[a - 1] for a in usados]
    for p in puntos:
        p['apartado'] = nuevo[p['apartado']]
    return apartados, puntos


CFG = {
    'id': 'psc-vilassar', 'partido': 'PSC Vilassar de Mar', 'siglas': 'PSC', 'comunidad': 'Cataluña',
    'color': '#e30613', 'claro': '#f9c4c8',
    'programa': 'Ara és l’hora, solucions avui',
    'subtitulo': 'Programa electoral municipal del PSC de Vilassar de Mar (Barcelona), mayo de 2023',
    'elecciones': 'Elecciones municipales · 28 de mayo de 2023',
    'pdf': '/programas/psc-vilassar-de-mar-programa-municipals-2023.pdf', 'paginas': 32, 'fecha': '2023-05-04',
    'fuente': 'https://www.socialistes.cat/wp-content/uploads/2023/05/Programa-electoral-PSC-VdM-2023.pdf',
    'total': None, 'unidad': 'medida', 'presentacion': presentacion, 'presentacion_titulo': 'Introducción del programa',
    'observaciones': [
        'Programa del PSC solo para el municipio de Vilassar de Mar (Barcelona); está escrito en catalán y no se ha traducido.',
        'Cada punto de lista bajo «Propostes» cuenta como una medida. Los apartados escritos solo en prosa (transición energética, parque agrario, N-II, parte de la política cultural) no tienen puntos y no se cuentan, ni tampoco el resumen «Punts bàsics» de las páginas 5 y 6, que repite lo que el programa detalla después.',
        'El programa no se compromete con cifras ni plazos concretos en las medidas contadas.',
    ],
    'categorias': {1: 'social', 2: 'seguridad', 3: 'administracion', 4: 'identidad', 5: 'energia', 6: 'empleo', 7: 'infraestructuras'},
    'excepciones': {
        'familia': list(range(32, 42)),
        'identidad': list(range(25, 31)),
        'sanidad': [31, 114, *range(118, 127)],
        'vivienda': [48, *range(127, 131), 162],
        'democracia': list(range(62, 70)),
        'educacion': [108, 109, 110, 111, 112, 113, 115, 116, 117],
        'social': [123],
        'empleo': [95, 97, 98, 99],
        'infraestructuras': [131, 132, 136],
        'seguridad': [138],
        'energia': [167, 168, 171],
    },
    'cifras': [], 'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF del programa municipal del PSC de Vilassar de Mar ({pdf}; la fecha es la de creación del '
        'archivo), en catalán, sin traducir. Cada punto de lista bajo «Propostes» es una de las {n} medidas; los apartados escritos '
        'solo en prosa (transición energética, parque agrario, N-II) y el resumen «Punts bàsics» no se cuentan, y se han dejado '
        'fuera seis viñetas que son datos del censo comercial. Los bloques son los siete capítulos del PDF y la categoría es la de '
        'cada medida, leída una a una (la cultura y el deporte van a «Lengua, cultura y memoria»). Los colectivos, las palancas y '
        'los territorios se detectan con palabras clave, por eso son una aproximación. El número de página es el del PDF.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    with open(sys.argv[2], encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA
    with open(sys.argv[2], 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
