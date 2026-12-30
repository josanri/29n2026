"""Extrae las propuestas del programa electoral de Izquierda-Ezkerra (IUN-NEB) para las elecciones forales de Navarra de 2023 (54 páginas).

Maquetación del PDF:
- Calibri 12. El programa tiene 22 áreas; las cinco primeras se titulan «N) TÍTULO» y el resto «N TÍTULO» o «N. TÍTULO» (negrita). La
  introducción y los seis ejes de las páginas 1 a 4 no son propuestas.
- Dentro de cada área hay prosa introductoria (que no cuenta) y una lista de propuestas: «N.» o «N)» sangrado (x ~ 120 a 156), a veces el
  número va solo en una línea unos puntos por encima del texto; o viñetas «•» (Symbol, \\uf0b7). La numeración se reinicia en cada área
  y a veces dentro de ella; un número cuenta como propuesta nueva si es el siguiente o si es 1.
- Las líneas «a)», «b)» y las continuaciones son parte de la propuesta. Los rótulos en negrita («ENERGIA:», «Medidas generales:») cierran la propuesta.
- Algunas filas llegan partidas en palabras sueltas con la misma y; se unen.
- Pie de página con el número (y > 775).

Uso: python scripts/programas/extract_iun_navarra_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

AREAS = [
    'Autogobierno, convivencia y memoria democrática, democracia, participación y ética política, administración local',
    'Política económica', 'Derechos sociales', 'Salud', 'Igualdad', 'Juventud', 'Deporte', 'Educación', 'Ciencia y tecnología',
    'Política lingüística', 'Seguridad y protección ciudadana', 'Justicia', 'Cultura', 'LGTBIQ+', 'Migración y riqueza cultural',
    'Cultura de la paz y desmilitarización', 'Cooperación internacional', 'Accesibilidad universal',
    'Medio ambiente y políticas energéticas', 'Vivienda y urbanismo', 'Infraestructuras y obras públicas',
    'El mundo rural, el reto de la despoblación, agricultura y ganadería',
]
NUM = re.compile(r'^(\d{1,2})[.)]\s*(.*)$')
AREA = re.compile(r'^(\d{1,2})[.)]?\s+([A-ZÁÉÍÓÚÑ][A-ZÁÉÍÓÚÑÜÒÀ ,.+&/\-]{3,})$')
PRIMERA = 5
LETRA = re.compile(r'^([a-z])\)\s+(.*)$')


def filas(pagina):
    crudas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            texto = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').replace('\t', ' ').strip()
            y = l['bbox'][1]
            if not texto or y > 775 or y < 55:
                continue
            sp = l['spans'][0]
            crudas.append({'y': y, 'x': l['bbox'][0], 'texto': texto, 'negrita': 'Bold' in sp['font'] or sp['font'].endswith(','),
                           'vineta': sp['font'].startswith('Symbol'), 'tam': round(sp['size'])})
    crudas.sort(key=lambda r: (round(r['y']), r['x']))
    unidas = []
    for r in crudas:
        if unidas and abs(unidas[-1]['y'] - r['y']) < 2 and r['x'] > unidas[-1]['x'] and not r['vineta'] and not unidas[-1]['vineta']:
            unidas[-1]['texto'] += ' ' + r['texto']
            continue
        unidas.append(r)
    # un número solo en su línea se une al texto de la fila siguiente
    res, i = [], 0
    while i < len(unidas):
        r = unidas[i]
        if re.fullmatch(r'\d{1,2}[.)]', r['texto']) and i + 1 < len(unidas) and abs(unidas[i + 1]['y'] - r['y']) < 8 \
                and unidas[i + 1]['x'] > r['x']:
            r = {**r, 'texto': r['texto'] + ' ' + unidas[i + 1]['texto']}
            i += 1
        res.append(r)
        i += 1
    return res


def parse(doc):
    apartados, items, actual, ultimo, letra = [], [], None, 0, 'a'
    for numero in range(PRIMERA, len(doc) + 1):
        for r in filas(doc[numero - 1]):
            t = r['texto']
            siguiente = len(apartados) + 1
            m_area = AREA.match(t)
            if siguiente == 1 and numero == 5 and re.match(r'^1\)\s*AUTOGOBIERNO', t):
                apartados.append({'titulo': AREAS[0], 'pagina': numero})
                actual, ultimo = None, 0
                continue
            if siguiente <= len(AREAS) and (r['negrita'] or siguiente in (8,)) and m_area and int(m_area.group(1)) == siguiente and r['x'] < 145:
                apartados.append({'titulo': AREAS[siguiente - 1], 'pagina': numero})
                actual, ultimo = None, 0
                continue
            if not apartados:
                continue
            if r['negrita'] and not NUM.match(t) and len(t) < 45:
                actual = None  # rótulo («ENERGIA:», «Medidas generales:»)
                continue
            m = NUM.match(t)
            if r['vineta']:
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [t.lstrip('\uf0b7 ').strip()]}
                items.append(actual)
            elif m and r['x'] < 200 and (int(m.group(1)) == ultimo + 1 or int(m.group(1)) == 1) and not m.group(2).startswith(('de ', 'del ')):
                ultimo = int(m.group(1))
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [m.group(2)]}
                items.append(actual)
            elif (ml := LETRA.match(t)) and r['x'] < 130 and (ml.group(1) == 'a' or ord(ml.group(1)) == ord(letra) + 1):
                letra = ml.group(1)
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [ml.group(2)]}
                items.append(actual)
            elif actual is not None:
                actual['piezas'].append(t)
    puntos = []
    for it in items:
        texto = unir(it['piezas'])
        if len(texto) < 12:
            continue
        titulo = re.split(r'(?<=[a-záéíóúñ0-9)])[.:]\s', texto, maxsplit=1)[0].rstrip('.:')
        if len(titulo) > 120:
            titulo = titulo[:117].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
        puntos.append({'apartado': it['apartado'], 'pagina': it['pagina'], 'titulo': titulo, 'texto': texto})
    return apartados, puntos


CFG = {
    'id': 'iun-neb', 'partido': 'Izquierda-Ezkerra (IUN-NEB)', 'siglas': 'IUN-NEB',
    'comunidad': 'Navarra', 'color': '#a6192e', 'claro': '#e8b8bf',
    'programa': 'Programa electoral legislatura 2023-2027',
    'subtitulo': 'Programa de Izquierda-Ezkerra para las elecciones al Parlamento de Navarra del 28 de mayo de 2023',
    'elecciones': 'Elecciones al Parlamento de Navarra · 28 de mayo de 2023',
    'pdf': '/programas/iun-programa-navarra-2023.pdf', 'paginas': 54,
    'fuente': 'https://iun-neb.org/wp-content/uploads/2023/02/PROGRAMA-ELECTORAL-LEGISLATURA-2023-IUN.pdf',
    'unidad': 'propuesta', 'presentacion': '', 'presentacion_titulo': 'Programa electoral',
    'observaciones': [
        'Cada punto numerado y cada viñeta de las listas de propuestas se cuenta como una propuesta. La prosa de introducción de cada área y los seis ejes iniciales no se cuentan.',
    ],
    'retoques_titulos': {'lgtbiq+': 'LGTBIQ+'},
    'categorias': {1: 'democracia', 2: 'fiscalidad', 3: 'social', 4: 'sanidad', 5: 'social', 6: 'social', 7: 'social', 8: 'educacion', 9: 'innovacion', 10: 'identidad', 11: 'seguridad', 12: 'justicia', 13: 'identidad', 14: 'social', 15: 'inmigracion', 16: 'exterior', 17: 'exterior', 18: 'social', 19: 'energia', 20: 'vivienda', 21: 'infraestructuras', 22: 'rural'},
    'excepciones': {}, 'cifras': [], 'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF del programa de Izquierda-Ezkerra ({pdf}). Cada una de las 22 áreas es un bloque y cada punto '
        'numerado o viñeta de sus listas es una propuesta ({n} en total); el título es su primera frase. La prosa de introducción de '
        'cada área y los ejes iniciales no se cuentan. La categoría es la del área. Los colectivos, las palancas y los territorios se '
        'detectan con palabras clave, por eso son una aproximación. El número de página es el del PDF.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA.replace('{pdf}', CFG['pdf']).replace('{n}', str(len(datos['medidas'])))
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
