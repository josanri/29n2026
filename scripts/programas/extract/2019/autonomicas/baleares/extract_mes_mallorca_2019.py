"""Extrae las medidas del programa de MÉS per Mallorca para el Parlament y el Consell de Mallorca de 2019 (51 páginas de PDF, en catalán).

Maquetación del PDF:
- Cada página del PDF son dos páginas del programa, una al lado de la otra (ancho 1190). Se parte por la mitad (x = 595).
- El título de cada capítulo va en Fivo Sans Heavy Oblique 36; los subtítulos, en Bold Oblique 14.
- Las medidas van numeradas «N.» (con tabulador), con la numeración continua dentro de cada capítulo. La prosa de diagnóstico no se cuenta.
- Cabecera (y ~ 54) y pie (y ~ 782) se descartan; el número de página del pie da la página del programa.

Uso: python scripts/programas/extract_mes_mallorca_2019.py <pdf> <salida.json>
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

MARCA = re.compile(r'^(\d{1,3})\.\s*(.*)$')


def mitades(pagina):
    res = {0: [], 1: []}
    pie = {0: None, 1: None}
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            sp = l['spans'][0]
            t = re.sub(r'\s+', ' ', ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ')).strip()
            x, y = l['bbox'][0], l['bbox'][1]
            m = 0 if x < 595 else 1
            if not t:
                continue
            if y > 770:
                if re.fullmatch(r'\d{1,3}', t):
                    pie[m] = int(t)
                continue
            if y < 70:
                continue
            res[m].append({'x': x, 'y': y, 'texto': t, 'fuente': sp['font'], 'tam': round(sp['size'])})
    for m in res:
        filas = []
        for r in sorted(res[m], key=lambda r: (r['y'], r['x'])):
            if filas and abs(filas[-1]['y'] - r['y']) < 3 and filas[-1]['tam'] == r['tam']:
                filas[-1]['texto'] += ' ' + r['texto']
            else:
                filas.append(dict(r))
        res[m] = filas
    return res, pie


def parse(doc):
    apartados, items, actual, ultimo_tit = [], [], None, None
    for numero in range(1, len(doc) + 1):
        mit, pie = mitades(doc[numero - 1])
        if pie[0] is None and pie[1] is not None:
            pie[0] = pie[1] - 1
        if pie[1] is None and pie[0] is not None:
            pie[1] = pie[0] + 1
        for m in (0, 1):
            pag = pie[m] or numero
            ultimo_tit = None
            for r in mit[m]:
                t = r['texto']
                if 'Heavy' in r['fuente'] and r['tam'] >= 30:
                    if ultimo_tit is not None and r['y'] - ultimo_tit < 50 and apartados and apartados[-1]['pagina'] == pag:
                        apartados[-1]['titulo'] += ' ' + t
                    else:
                        apartados.append({'titulo': t, 'pagina': pag})
                    ultimo_tit = r['y']
                    actual = None
                    continue
                ultimo_tit = None
                if 'Bold' in r['fuente'] and r['tam'] >= 12:
                    actual = None
                    continue
                if not apartados:
                    continue
                mm = MARCA.match(t)
                if mm and r['x'] < 70 + (595 if m else 0) and r['tam'] == 11:
                    actual = {'apartado': len(apartados), 'pagina': pag, 'piezas': [mm.group(2)] if mm.group(2) else []}
                    items.append(actual)
                elif actual is not None and r['tam'] == 11:
                    actual['piezas'].append(t)
    usados = sorted({it['apartado'] for it in items})
    nuevo = {v: i for i, v in enumerate(usados, 1)}
    apartados = [apartados[v - 1] for v in usados]
    puntos = []
    for it in items:
        texto = unir(it['piezas'])
        if len(texto) < 15:
            continue
        titulo = re.split(r'(?<=[a-zàèéíòóúç0-9)])[.:]\s', texto, maxsplit=1)[0].rstrip('.:')
        if len(titulo) > 120:
            titulo = titulo[:117].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
        puntos.append({'apartado': nuevo[it['apartado']], 'pagina': it['pagina'], 'titulo': titulo, 'texto': texto})
    return apartados, puntos


CFG = {
    'id': 'mes-per-mallorca', 'partido': 'MÉS per Mallorca', 'siglas': 'MÉS',
    'comunidad': 'Illes Balears', 'color': '#b5c800', 'claro': '#e6ee9a',
    'programa': 'Programa electoral 2019-2023 (Parlament i Consell de Mallorca)',
    'subtitulo': 'Programa de MÉS per Mallorca para el Parlament de les Illes Balears y el Consell de Mallorca, 2019-2023',
    'elecciones': 'Elecciones autonómicas · 26 de mayo de 2019',
    'pdf': '/programas/mes-per-mallorca-programa-2019.pdf', 'paginas': 51,
    'fuente': 'https://media.timtul.com/media/web_mespermallorca/Programa%20electoral%202019%20Parlament%20i%20Consell%20MEI\u0301S%20per%20Mallorca_20210609101848.pdf',
    'unidad': 'medida', 'presentacion': '', 'presentacion_titulo': 'Programa electoral',
    'observaciones': [
        'El programa está en catalán; falta la traducción al castellano.',
        'Cada página del PDF reúne dos páginas del programa; el número de página es el impreso en el pie.',
        'Se cuentan como medidas los puntos numerados de cada capítulo; la prosa de diagnóstico no se cuenta.',
    ],
    'categorias': {1: 'vivienda', 2: 'social', 3: 'social', 4: 'educacion', 5: 'sanidad', 6: 'social', 7: 'social', 8: 'social', 9: 'social', 10: 'exterior', 11: 'empleo', 12: 'rural', 13: 'energia', 14: 'energia', 15: 'territorio', 16: 'administracion', 17: 'exterior', 18: 'democracia', 19: 'identidad'},
    'excepciones': {}, 'cifras': [], 'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF del programa de MÉS per Mallorca de 2019 ({pdf}). Cada capítulo es un bloque y cada punto '
        'numerado es una medida ({n} en total); el título es su primera frase. La prosa de diagnóstico no se cuenta. La categoría es la del '
        'capítulo. Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. El número '
        'de página es el impreso en el pie del programa.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA.replace('{pdf}', CFG['pdf']).replace('{n}', str(len(datos['medidas'])))
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
