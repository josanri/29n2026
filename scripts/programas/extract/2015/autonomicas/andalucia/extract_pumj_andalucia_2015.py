"""Extrae el programa de Por Un Mundo Más Justo (M+J) para las elecciones andaluzas del 22 de marzo de 2015 (15 páginas).

Maquetación del PDF (Word, Calibri):
- Página 1 portada. Las páginas 2 y 3 (hasta el objetivo 1) son las líneas estratégicas, sin medidas.
- Objetivo: número de 43 a 45 pt `Calibri-Bold` en x = 72 y título en `Calibri-Bold` 13 pt, que sigue en las líneas siguientes.
- Propuesta: viñeta Wingdings («») en x = 89 o 90, con el texto en `Calibri` 12 pt; las líneas siguientes que no llevan
  viñeta son suyas. Si un objetivo no tiene viñetas, su texto entero es una propuesta.
- Cabecera de página (y < 100) y pie (y > 735) se omiten.

Uso: python scripts/programas/extract_pumj_andalucia_2015.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

VINETA = '\uf0fc'


def lineas(pagina):
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = [s for s in l['spans'] if s['text'].strip()]
            texto = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ')
            if spans and texto.strip() and 100 < l['bbox'][1] < 735:
                yield l['bbox'][1], l['bbox'][0], texto, spans[0]['font'], spans[0]['size']


def con_vinetas(filas):
    """La viñeta suele ser una línea aparte, unos puntos por debajo del texto: se pasa a la línea de texto de su fila."""
    solas = [f for f in filas if f[2].strip() == VINETA]
    resto = [list(f) for f in filas if f[2].strip() != VINETA]
    for y, x, *_ in solas:
        cercanas = [f for f in resto if abs(f[0] - y) < 7 and f[1] > x]
        if cercanas:
            destino = min(cercanas, key=lambda f: abs(f[0] - y))
            destino[2] = VINETA + destino[2]
    return [tuple(f) for f in resto]


def parse(doc):
    objetivos = []
    actual = None
    for numero in range(2, len(doc) + 1):
        for y, x, texto, fuente, tam in con_vinetas(sorted(lineas(doc[numero - 1]))):
            if tam > 40 and re.fullmatch(r'\s*\d{1,2}\s*', texto):
                actual = {'pagina': numero, 'titulo': '', 'prosa': [], 'items': []}
                objetivos.append(actual)
                continue
            if actual is None:
                continue
            limpio = texto.replace(VINETA, '').strip()
            if tam >= 12.5 and 'Bold' in fuente and not actual['items'] and not actual['prosa']:
                actual['titulo'] = (actual['titulo'] + ' ' + limpio).strip()
            elif VINETA in texto:
                actual['items'].append({'pagina': numero, 'lineas': [limpio]})
            elif actual['items']:
                actual['items'][-1]['lineas'].append(limpio)
            else:
                actual['prosa'].append(limpio)
    apartados, puntos = [], []
    for o in objetivos:
        titulo = unir([o['titulo']]).rstrip('.')
        apartados.append({'titulo': titulo, 'pagina': o['pagina']})
        elementos = o['items'] or ([{'pagina': o['pagina'], 'lineas': o['prosa']}] if o['prosa'] else [])
        for e in elementos:
            completo = unir(e['lineas'])
            primera = re.split(r'(?<=[a-záéíóúñ)])\.\s', completo, maxsplit=1)
            cabeza = primera[0].rstrip('.')
            if len(cabeza) > 120:
                cabeza = cabeza[:117].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
            puntos.append({'apartado': len(apartados), 'pagina': e['pagina'], 'titulo': cabeza, 'texto': completo})
    return apartados, puntos


CFG = {
    'id': 'pumj', 'partido': 'Por Un Mundo Más Justo', 'siglas': 'M+J',
    'comunidad': 'Andalucía', 'color': '#e8731a', 'claro': '#f9dcc3',
    'programa': 'Programa electoral Andalucía 2015',
    'subtitulo': 'Programa de Por Un Mundo Más Justo para las elecciones al Parlamento de Andalucía del 22 de marzo de 2015',
    'elecciones': 'Elecciones al Parlamento de Andalucía · 22 de marzo de 2015',
    'pdf': '/programas/pumj-programa-andalucia-2015.pdf', 'paginas': 15,
    'fuente': 'https://www.porunmundomasjusto.es/wp-content/uploads/2018/08/P13.pdf',
    'unidad': 'propuesta', 'presentacion': '', 'presentacion_titulo': 'Programa electoral',
    'observaciones': [
        'El programa se organiza en catorce objetivos estratégicos. Cada propuesta es una viñeta de un objetivo; si un objetivo no tiene viñetas, su texto entero cuenta como una propuesta.',
        'Las páginas 2 y 3 presentan las tres líneas estratégicas del partido y no se cuentan como propuestas.',
    ],
    'categorias': {1: 'social', 2: 'democracia', 3: 'democracia', 4: 'fiscalidad', 5: 'social', 6: 'social', 7: 'empleo', 8: 'inmigracion', 9: 'social', 10: 'social', 11: 'energia', 12: 'rural', 13: 'exterior', 14: 'familia'},
    'excepciones': {}, 'cifras': [], 'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF del programa de Por Un Mundo Más Justo para Andalucía 2015 ({pdf}). Los catorce objetivos '
        'estratégicos son los bloques ({n} propuestas en total). Cada viñeta es una propuesta; el título es su primera frase y el texto '
        'es la viñeta entera. Las líneas estratégicas de las páginas 2 y 3 no se cuentan. La categoría es la de cada objetivo, leída '
        'uno a uno. Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. '
        'El número de página es el del PDF.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA.replace('{pdf}', CFG['pdf']).replace('{n}', str(len(datos['medidas'])))
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
