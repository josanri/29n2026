"""Extrae el programa de Alternativa Republicana (ALTER) para las elecciones andaluzas del 2 de diciembre de 2018 (7 páginas).

Maquetación del PDF:
- Página 1 portada; la página 2 empieza con la presentación y sigue con las áreas.
- Área (bloque): `Helvetica-Bold` 14 pt. Propuesta: viñeta «•» en `Symbol` en x = 75; las líneas siguientes en x = 93 son suyas.
- Pie de página (y > 745) y el número de página al margen (x > 500) se omiten.

Uso: python scripts/programas/extract_alter_andalucia_2018.py <pdf> <salida.json> [--depurar <volcado.txt>]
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


def lineas(pagina):
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = [s for s in l['spans'] if s['text'].strip()]
            texto = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
            if spans and texto and l['bbox'][1] < 745 and l['bbox'][0] < 500:
                yield l['bbox'][1], l['bbox'][0], texto, spans[0]['font'], spans[0]['size']


def parse(doc):
    apartados, puntos, actual = [], [], None
    for numero in range(2, len(doc) + 1):
        for y, x, texto, fuente, tam in sorted(lineas(doc[numero - 1])):
            if 'Bold' in fuente and tam >= 13.5:
                apartados.append({'titulo': texto.rstrip(':'), 'pagina': numero})
                actual = None
            elif texto.startswith('•') or 'Symbol' in fuente:
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [texto.lstrip('• ').strip()]}
                puntos.append(actual)
            elif actual is not None and apartados:
                actual['piezas'].append(texto)
    return apartados, [p for p in puntos if p['apartado'] > 0]


CFG = {
    'id': 'alter', 'partido': 'Alternativa Republicana', 'siglas': 'ALTER',
    'comunidad': 'Andalucía', 'color': '#7b1e7a', 'claro': '#e6cbe5',
    'programa': 'Programa electoral Andalucía 2018',
    'subtitulo': 'Programa de Alternativa Republicana para las elecciones al Parlamento de Andalucía del 2 de diciembre de 2018',
    'elecciones': 'Elecciones al Parlamento de Andalucía · 2 de diciembre de 2018',
    'pdf': '/programas/alter-programa-andalucia-2018.pdf', 'paginas': 7,
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/Andalucia/2018/ALTER.pdf',
    'unidad': 'propuesta', 'presentacion': '', 'presentacion_titulo': 'Programa electoral',
    'observaciones': [
        'El PDF procede de la Biblioteca de Programas Electorales de la Generalitat Valenciana, no de la web del partido.',
        'Cada propuesta es una viñeta de un área. La presentación de la página 2 no se cuenta.',
    ],
    'categorias': {1: 'educacion', 2: 'sanidad', 3: 'empleo', 4: 'vivienda', 5: 'social', 6: 'energia', 7: 'energia', 8: 'democracia', 9: 'democracia'},
    'excepciones': {'energia': [20], 'fiscalidad': [21, 22, 23], 'rural': [24], 'social': [25, 26], 'innovacion': [27], 'defensa': [67], 'justicia': [69, 70, 71, 72], 'identidad': [73, 74, 75]}, 'cifras': [], 'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF del programa de Alternativa Republicana para Andalucía 2018 ({pdf}). Cada área es un bloque y '
        'cada viñeta es una propuesta ({n} en total); el título es su primera frase. La presentación no se cuenta. La categoría es '
        'la de cada área. Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una '
        'aproximación. El número de página es el del PDF.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA.replace('{pdf}', CFG['pdf']).replace('{n}', str(len(datos['medidas'])))
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
