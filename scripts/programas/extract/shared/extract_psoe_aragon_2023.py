"""Extrae el programa en Lectura Fácil del PSOE Aragón para las elecciones a las Cortes de Aragón (28M 2023, 38 páginas).

Maquetación del PDF (Adobe InDesign, tipografía GothamHTF):
- Página 3: carta de presentación de Javier Lambán (`GothamHTF-Book` 10,5 pt con capitular «A»).
- Páginas 7 a 37: 10 capítulos numerados (el capítulo 5 se divide en 4 subapartados temáticos: Servicios Sociales,
  Educación, Sanidad y Deporte, dando 13 bloques en total).
- La columna principal (x < 320, 13,5-14 pt) expone los párrafos de lectura fácil separados por saltos verticales
  (> 35 pt); los recuadros explicativos del margen derecho (x >= 330, 9,4-11 pt) y los pies de página se omiten.

Uso: python scripts/programas/extract_psoe_aragon_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

TOTAL = 99
SUBAPARTADOS_5 = {'Servicios Sociales', 'Educación', 'Sanidad', 'El deporte como derecho de las personas'}


def lineas_pag(pagina):
    filas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = sorted(l['spans'], key=lambda x: x['bbox'][0])
            txt = ''.join(x['text'] for x in s).replace('\xad', '').replace('\uf0b7', '').strip()
            if not txt:
                continue
            filas.append({
                'x': l['bbox'][0], 'y': l['bbox'][1],
                'tamano': round(s[0]['size'], 1), 'color': s[0]['color'],
                'fuente': s[0]['font'], 'texto': txt,
            })
    filas.sort(key=lambda f: (round(f['y'] / 2), f['x']))
    return filas


def presentacion(doc):
    piezas = []
    for f in lineas_pag(doc[2]):
        if f['tamano'] == 10.5 and f['color'] == 0x231f20:
            t = f['texto']
            if not piezas and t.startswith('nte '):
                t = 'A' + t
            piezas.append(t)
    return unir(piezas)


def parse(doc):
    apartados, puntos = [], []
    for numero in range(7, 38):
        col_izq = [
            f for f in lineas_pag(doc[numero - 1])
            if f['x'] < 320 and f['y'] < 760 and f['tamano'] in (13.5, 14.0)
        ]
        prev_y, buf = None, []

        def volcar():
            if buf and apartados:
                texto = unir(buf)
                texto = re.sub(r'\s*·\s*', '; ', texto).lstrip('; ').strip()
                if texto:
                    puntos.append({'apartado': len(apartados), 'pagina': numero, 'piezas': [texto]})
            buf.clear()

        for f in col_izq:
            t = f['texto']
            es_bold = 'Bold' in f['fuente']
            if es_bold and f['tamano'] == 14.0:
                volcar()
                if re.match(r'^\d+\.', t):
                    titulo = re.sub(r'^\d+\.\s*', '', t)
                    if not t.startswith('5.'):
                        apartados.append({'titulo': titulo, 'pagina': numero})
                elif apartados and apartados[-1]['pagina'] == numero and not any(p['apartado'] == len(apartados) for p in puntos):
                    apartados[-1]['titulo'] += ' ' + t
                prev_y = None
                continue
            if es_bold and f['tamano'] == 13.5 and f['color'] == 0xed1c24 and t in SUBAPARTADOS_5:
                volcar()
                apartados.append({'titulo': t, 'pagina': numero})
                prev_y = None
                continue
            if prev_y is not None and f['y'] - prev_y > 35:
                volcar()
            buf.append(t)
            prev_y = f['y']
        volcar()

    return apartados, puntos


CFG = {
    'id': 'psoe', 'partido': 'PSOE Aragón', 'siglas': 'PSOE', 'comunidad': 'Aragón',
    'color': '#e30613', 'claro': '#f7b4b8',
    'programa': 'Programa electoral 2023–2027 (Lectura Fácil)',
    'subtitulo': 'Adaptación a Lectura Fácil del programa electoral del PSOE Aragón para las elecciones a las Cortes de Aragón del 28 de mayo de 2023',
    'elecciones': 'Elecciones autonómicas de Aragón · 28 de mayo de 2023',
    'pdf': '/programas/psoe-lectura-facil-aragon-2023.pdf', 'paginas': 38, 'fecha': '2023-05-25',
    'fuente': 'https://www.aragonpsoe.es/wp-content/uploads/2023/05/PROGRAMA-ELECTORAL-2023-2027-PSOE-ARAGON-LECTURA-FACIL.pdf',
    'total': TOTAL, 'unidad': 'propuesta', 'presentacion': presentacion,
    'presentacion_titulo': 'Carta de Javier Lambán',
    'retoques_titulos': {'aragón': 'Aragón', 'europa': 'Europa', 'españa': 'España'},
    'observaciones': [
        'Edición oficial adaptada a Lectura Fácil del resumen del programa electoral del PSOE Aragón 2023-2027.',
        'El capítulo 5 («La sociedad del bienestar») se desglosa en sus cuatro subapartados temáticos (Servicios Sociales, Educación, Sanidad y Deporte) para facilitar el reparto por áreas.',
        'Se omiten los recuadros de glosario del margen derecho propios del formato de Lectura Fácil.',
    ],
    'categorias': {
        1: 'exterior', 2: 'territorio', 3: 'innovacion', 4: 'empleo',
        5: 'social', 6: 'educacion', 7: 'sanidad', 8: 'identidad',
        9: 'familia', 10: 'social', 11: 'innovacion', 12: 'identidad', 13: 'democracia',
    },
    'excepciones': {
        'vivienda': [24, 25, 26],
        'energia': [27],
        'infraestructuras': [28],
        'rural': [29],
    },
    'cifras': [
        {'valor': '20.000', 'unidad': 'pisos en 20 años',
         'texto': 'usar terreno público para construir más de 20.000 pisos de alquiler social en 20 años',
         'contexto': 'En 20 años se construirán más de 20 mil pisos'},
        {'valor': '0 a 3 años', 'unidad': 'escuelas infantiles',
         'texto': 'ampliar las escuelas infantiles de 0 a 3 años tanto en pueblos como en ciudades',
         'contexto': 'escuelas infantiles para niños de 0 a 3 años'},
        {'valor': '24 horas', 'unidad': 'urgencias',
         'texto': 'garantizar el servicio de urgencias y emergencias durante 24 horas todos los días del año',
         'contexto': 'urgencias y emergencias durante'},
    ],
    'plazos': [
        {'plazo': 'En 20 años', 'texto': 'Construir más de 20.000 pisos de alquiler social en terreno público',
         'prueba': 'En 20 años se construirán más de 20 mil pisos'},
    ],
    'orden_plazos': ['En 20 años'],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
