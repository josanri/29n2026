"""Extrae el resumen en lectura fácil del programa de Geroa Bai para las elecciones forales de Navarra del 28 de mayo de 2023 (33 páginas).

Maquetación del PDF (Arial 12 pt):
- Páginas 1 a 11: portada, explicaciones de la lectura fácil, quién es la candidatura y qué dice; no son propuestas.
- Área (bloque): `Arial-BoldMT` 12 pt «¿Qué propuestas tenemos en el tema de …?», a veces en dos líneas (desde la página 12).
- Propuesta: viñeta «» (`SymbolMT`) en x = 103; las líneas siguientes en x = 121 son suyas. Si un área no tiene viñetas, cuentan
  sus párrafos con un verbo de compromiso («queremos», un futuro…). Los demás párrafos son explicaciones.
- Los recuadros de glosario van en el margen derecho (x > 380) y no cuentan. Pie «Página N de 33» (y > 770).

Uso: python scripts/programas/extract_geroa_bai_navarra_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

PRIMERA = 12
COMPROMISO = re.compile(r'\b(\w+remos|\w+ré|queremos|proponemos|será|serán|podrá|podrán|tendrán|habrá)\b', re.I)
INICIO = re.compile(r'^¿Qué propuestas tenemos', re.I)


def lineas(pagina):
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = [s for s in l['spans'] if s['text'].strip()]
            texto = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').replace('\uf0b7', '•').strip()
            if spans and texto and 60 < l['bbox'][1] < 770 and l['bbox'][0] < 380:
                yield l['bbox'][1], l['bbox'][0], texto, spans[0]['font'], spans[0]['size']


def titulo_area(texto):
    texto = re.sub(r'^¿Qué propuestas tenemos\s*(en\s+)?(el\s+)?tema\s*(de\s+(?:las|los|la|el)\b\s*|del\s+|de\s+)?', '', texto, flags=re.I)
    texto = texto.strip(' ?¿')
    return texto[:1].upper() + texto[1:]


def parse(doc):
    areas, actual, previo, ult_titulo = [], None, None, None
    for numero in range(PRIMERA, len(doc) + 1):
        for y, x, texto, fuente, tam in sorted(lineas(doc[numero - 1])):
            if 'Bold' in fuente and INICIO.match(texto):
                actual = {'texto': texto, 'pagina': numero, 'vinetas': [], 'parrafos': []}
                areas.append(actual)
                ult_titulo = (numero, y, texto)
                continue
            if ult_titulo and 'Bold' in fuente and ult_titulo[0] == numero and y - ult_titulo[1] < 25 and not ult_titulo[2].endswith('?'):
                actual['texto'] += ' ' + texto
                ult_titulo = (numero, y, actual['texto'])
                continue
            ult_titulo = None
            if actual is None:
                continue
            if texto.startswith('•'):
                actual['vinetas'].append({'pagina': numero, 'piezas': [texto.lstrip('• ').strip()]})
                previo = 'vineta'
            elif previo == 'vineta' and x > 110:
                actual['vinetas'][-1]['piezas'].append(texto)
            else:
                parrafos = actual['parrafos']
                if previo == 'texto' and parrafos and parrafos[-1]['y'] is not None and 0 < y - parrafos[-1]['y'] <= 30 and parrafos[-1]['pagina'] == numero:
                    parrafos[-1]['piezas'].append(texto)
                else:
                    parrafos.append({'pagina': numero, 'piezas': [texto], 'y': y})
                parrafos[-1]['y'] = y
                previo = 'texto'
    apartados, puntos = [], []
    for a in areas:
        elementos = a['vinetas'] or [p for p in a['parrafos'] if COMPROMISO.search(unir(p['piezas']))]
        if not elementos:
            continue
        apartados.append({'titulo': titulo_area(a['texto']), 'pagina': a['pagina']})
        for v in elementos:
            completo = unir(v['piezas'])
            titulo = re.split(r'(?<=[a-záéíóúñ)])[.:,]\s', completo, maxsplit=1)[0].rstrip('.:,')
            if len(titulo) > 120:
                titulo = titulo[:117].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
            puntos.append({'apartado': len(apartados), 'pagina': v['pagina'], 'titulo': titulo, 'texto': completo})
    return apartados, puntos


CFG = {
    'id': 'geroa-bai', 'partido': 'Geroa Bai', 'siglas': 'Geroa Bai',
    'comunidad': 'Navarra', 'color': '#c8102e', 'claro': '#f2c4cb',
    'programa': 'Programa electoral 2023 (lectura fácil)',
    'subtitulo': 'Resumen en lectura fácil del programa de Geroa Bai para las elecciones al Parlamento de Navarra del 28 de mayo de 2023',
    'elecciones': 'Elecciones al Parlamento de Navarra · 28 de mayo de 2023',
    'pdf': '/programas/geroa-bai-lectura-facil-navarra-2023.pdf', 'paginas': 33,
    'fuente': 'https://geroabai.eus/files/2023/05/programa-lectura-facil.pdf',
    'unidad': 'propuesta', 'presentacion': '', 'presentacion_titulo': 'Programa electoral',
    'observaciones': [
        'Es el resumen en lectura fácil del programa, adaptado por la Oficina de Accesibilidad Cognitiva de Navarra y validado por ANFAS. El programa completo tiene 324 páginas y no se ha incorporado.',
        'Cada viñeta de cada tema cuenta como una propuesta; si un tema no tiene viñetas, cuentan sus párrafos con un compromiso. Los párrafos explicativos y los recuadros de glosario no se cuentan. El tema de política y autogobierno no tiene viñetas ni párrafos con compromiso y no aparece.',
    ],
    'categorias': {1: 'energia', 2: 'empleo', 3: 'empleo', 4: 'rural', 5: 'rural', 6: 'fiscalidad', 7: 'social', 8: 'sanidad', 9: 'educacion', 10: 'vivienda', 11: 'social', 12: 'identidad', 13: 'democracia', 14: 'social', 15: 'identidad', 16: 'social', 17: 'administracion', 18: 'seguridad', 19: 'justicia', 20: 'exterior'},
    'excepciones': {}, 'cifras': [], 'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF del resumen en lectura fácil del programa de Geroa Bai ({pdf}). Cada tema «¿Qué propuestas tenemos '
        'en el tema de…?» es un bloque y cada viñeta es una propuesta ({n} en total); el título es su primera frase. Las explicaciones '
        'y los recuadros de glosario no se cuentan. La categoría es la de cada tema. Los colectivos, las palancas y los territorios '
        'se detectan con palabras clave, por eso son una aproximación. El número de página es el del PDF.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA.replace('{pdf}', CFG['pdf']).replace('{n}', str(len(datos['medidas'])))
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
