"""Extrae el programa de Por un Mundo Más Justo (M+J) para las elecciones asturianas del 28 de mayo de 2023 (21 páginas).

Maquetación del PDF (Arial 13 pt):
- Las páginas 1 a 9 son presentación, diagnóstico y presentación del partido; las medidas empiezan en la página 10.
- Área (bloque): título en 16 pt «Ante …, … sana».
- Medida: número «N.», «N.M» o «N.MM» al margen (x <= 130); el texto sigue en x = 162, a veces en otra línea de la misma fila.
- Cabecera (y < 60) y pie (y > 780) se omiten.

Uso: python scripts/programas/extract_mj_asturias_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

MARCA = re.compile(r'^(\d{1,2}(?:\.\d{1,2})?)\.?(?:\s+(.*))?$')


def lineas(pagina):
    filas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = [s for s in l['spans'] if s['text'].strip()]
            texto = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
            if spans and texto and 60 < l['bbox'][1] < 780:
                filas.append([l['bbox'][1], l['bbox'][0], texto, spans[0]['size']])
    # una marca sola («1.2») se une a la línea de su fila
    for f in [f for f in filas if re.fullmatch(r'\d{1,2}\.\d{1,2}', f[2]) and f[1] < 140]:
        cerca = [g for g in filas if g is not f and abs(g[0] - f[0]) < 6 and g[1] > f[1]]
        if cerca:
            siguiente = min(cerca, key=lambda g: g[1])
            siguiente[2] = f[2] + ' ' + siguiente[2]
            siguiente[1] = f[1]
            filas.remove(f)
    # las palabras sueltas de una misma fila (texto justificado) se juntan
    filas.sort(key=lambda f: (round(f[0] / 4), f[1]))
    unidas = []
    for f in filas:
        if unidas and abs(unidas[-1][0] - f[0]) < 4 and f[1] > unidas[-1][1] and f[3] == unidas[-1][3] and f[1] > 140:
            unidas[-1][2] += ' ' + f[2]
        else:
            unidas.append(f)
    return [tuple(f) for f in sorted(unidas, key=lambda f: (f[0], f[1]))]


def parse(doc):
    apartados, puntos, actual = [], [], None
    for numero in range(10, len(doc) + 1):
        for y, x, texto, tam in lineas(doc[numero - 1]):
            if 15.5 <= tam <= 17 and texto.lower().startswith('ante '):
                apartados.append({'titulo': texto, 'pagina': numero})
                actual = None
                continue
            if tam > 17 or not apartados:
                continue
            m = MARCA.match(texto)
            if m and x <= 130 and (m.group(2) is None or m.group(2)):
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [m.group(2) or '']}
                puntos.append(actual)
            elif actual is not None and x > 100:
                actual['piezas'].append(texto)
    return apartados, [p for p in puntos if unir(p['piezas'])]


CFG = {
    'id': 'mj', 'partido': 'Por un Mundo Más Justo', 'siglas': 'M+J',
    'comunidad': 'Asturias', 'color': '#e8731a', 'claro': '#f9dcc3',
    'programa': 'Programa electoral Principado de Asturias 2023',
    'subtitulo': 'Programa de Por un Mundo Más Justo para las elecciones a la Junta General del Principado de Asturias del 28 de mayo de 2023',
    'elecciones': 'Elecciones a la Junta General del Principado de Asturias · 28 de mayo de 2023',
    'pdf': '/programas/mj-programa-asturias-2023.pdf', 'paginas': 21,
    'fuente': 'https://www.porunmundomasjusto.es/wp-content/uploads/2023/05/Programa-MJ-Asturias-Elecciones-2023.pdf',
    'unidad': 'medida', 'presentacion': '', 'presentacion_titulo': 'Programa electoral',
    'observaciones': [
        'Las páginas 1 a 9 son la presentación, el diagnóstico («cinco grandes heridas») y la presentación del partido; no se cuentan como medidas.',
        'El PDF repite el título del área «Ante el cambio climático, el medio sana» en las páginas 16 y 18; aquí se respetan los dos bloques tal como aparecen.',
    ],
    'categorias': {1: 'sanidad', 2: 'familia', 3: 'energia', 4: 'empleo', 5: 'democracia'},
    'excepciones': {'identidad': [18, 19, 20, 21], 'educacion': [28, 29, 30], 'empleo': [32], 'rural': [39, 58, 59, 60, 61, 62, 63, 64], 'emergencias': list(range(42, 51)), 'inmigracion': [51], 'social': [52], 'innovacion': [65, 66], 'administracion': [67]}, 'cifras': [], 'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF del programa de Por un Mundo Más Justo para Asturias 2023 ({pdf}). Cada área «Ante …» es un '
        'bloque y cada medida numerada es una medida ({n} en total); el título es su primera frase. El diagnóstico y la presentación '
        'del partido no se cuentan. La categoría es la de cada área, con las excepciones que se han leído una a una. Los colectivos, '
        'las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. El número de página es el del PDF.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA.replace('{pdf}', CFG['pdf']).replace('{n}', str(len(datos['medidas'])))
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
