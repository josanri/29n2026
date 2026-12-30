"""Extrae el resumen en lectura fácil del programa de Chunta Aragonesista para las elecciones aragonesas del 26 de mayo de 2019 (21 páginas).

Maquetación del PDF (Arial 14 pt):
- Páginas 1 a 5: portada, créditos, índice e introducción; las medidas empiezan en la página 6 con «Construimos Aragón contigo».
- Área (bloque): `Arial-BoldMT` 14 pt en x = 85. Hay títulos de dos niveles; solo cuenta el que tiene propuestas debajo.
- Propuesta: viñeta «•» (`SymbolMT`) en x = 103, con sus líneas de continuación en x = 121. Si un área no tiene viñetas,
  cada párrafo suyo es una propuesta.
- Pie «Página N de 18» (y > 780) se omite. Los recuadros de glosario (x > 400, 12 pt) tampoco cuentan.

Uso: python scripts/programas/extract_cha_aragon_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

PRIMERA = 6


def lineas(pagina):
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = [s for s in l['spans'] if s['text'].strip()]
            texto = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
            if spans and texto and 60 < l['bbox'][1] < 780 and l['bbox'][0] < 400:
                yield l['bbox'][1], l['bbox'][0], texto, spans[0]['font'], spans[0]['size']


def parse(doc):
    areas = []  # {'titulo','pagina','vinetas':[],'parrafos':[]}
    actual, ultimo = None, None
    for numero in range(PRIMERA, len(doc) + 1):
        previo_y = None
        for y, x, texto, fuente, tam in sorted(lineas(doc[numero - 1])):
            if 'Bold' in fuente and tam >= 13.5:
                if ultimo == 'titulo' and actual is not None and not actual['vinetas'] and not actual['parrafos']:
                    actual['titulo'] = texto  # un título de nivel superior seguido de otro
                    actual['pagina'] = numero
                else:
                    actual = {'titulo': texto, 'pagina': numero, 'vinetas': [], 'parrafos': []}
                    areas.append(actual)
                ultimo, previo_y = 'titulo', y
                continue
            if actual is None:
                continue
            if texto.startswith('•') or 'Symbol' in fuente:
                actual['vinetas'].append({'pagina': numero, 'piezas': [texto.lstrip('• ').strip()]})
                ultimo = 'vineta'
            elif ultimo == 'vineta' and x > 100:
                actual['vinetas'][-1]['piezas'].append(texto)
            else:
                if ultimo != 'parrafo' or previo_y is None or y - previo_y > 30:
                    actual['parrafos'].append({'pagina': numero, 'piezas': [texto]})
                else:
                    actual['parrafos'][-1]['piezas'].append(texto)
                ultimo = 'parrafo'
            previo_y = y
    apartados, puntos = [], []
    for a in areas:
        elementos = a['vinetas'] or a['parrafos']
        if not elementos:
            continue
        apartados.append({'titulo': a['titulo'], 'pagina': a['pagina']})
        for e in elementos:
            completo = unir(e['piezas'])
            titulo = re.split(r'(?<=[a-záéíóúñ)])[.:]\s', completo, maxsplit=1)[0].rstrip('.:')
            if len(titulo) > 120:
                titulo = titulo[:117].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
            puntos.append({'apartado': len(apartados), 'pagina': e['pagina'], 'titulo': titulo, 'texto': completo})
    return apartados, puntos


CFG = {
    'id': 'cha', 'partido': 'Chunta Aragonesista', 'siglas': 'CHA',
    'comunidad': 'Aragón', 'color': '#00923f', 'claro': '#c4e6d0',
    'programa': 'Programa electoral 2019 (lectura fácil)',
    'subtitulo': 'Resumen en lectura fácil del programa de Chunta Aragonesista para las elecciones a las Cortes de Aragón del 26 de mayo de 2019',
    'elecciones': 'Elecciones a las Cortes de Aragón · 26 de mayo de 2019',
    'pdf': '/programas/cha-lectura-facil-aragon-2019.pdf', 'paginas': 21,
    'fuente': 'https://mivotocuenta.es/wp-content/uploads/2019/05/Chunta-Aragonesista.pdf',
    'unidad': 'propuesta', 'presentacion': '', 'presentacion_titulo': 'Programa electoral',
    'observaciones': [
        'Es el resumen en lectura fácil del programa de la candidatura, no el programa completo. El PDF procede de Mi voto cuenta, no de la web del partido.',
        'Cada viñeta cuenta como una propuesta. Las áreas sin viñetas cuentan cada párrafo.',
    ],
    'categorias': {1: 'territorio', 2: 'fiscalidad', 3: 'identidad', 4: 'social', 5: 'social', 6: 'empleo', 7: 'social', 8: 'social', 9: 'social', 10: 'social', 11: 'vivienda', 12: 'sanidad', 13: 'educacion', 14: 'infraestructuras', 15: 'infraestructuras', 16: 'energia', 17: 'fiscalidad', 18: 'rural', 19: 'rural', 20: 'rural', 21: 'democracia'},
    'excepciones': {}, 'cifras': [], 'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF del resumen en lectura fácil del programa de Chunta Aragonesista ({pdf}). Cada área es un '
        'bloque y cada viñeta es una propuesta ({n} en total); el título es su primera frase. La introducción no se cuenta. La '
        'categoría es la de cada área. Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son '
        'una aproximación. El número de página es el del PDF.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA.replace('{pdf}', CFG['pdf']).replace('{n}', str(len(datos['medidas'])))
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
