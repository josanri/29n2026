"""Extrae las medidas del programa de MÉS per Mallorca para el Parlament y el Consell de Mallorca de 2015 (103 páginas, en catalán).

Maquetación del PDF:
- Las áreas van en Amatic SC Bold 36 («a. EDUCACIÓ», «b. SALUT»…); los capítulos «I. Mallorca Social» van en Amatic 48 y no son bloques.
- Las medidas van numeradas «N.» en Arial 12, con la sangría de la primera línea menor que la de las siguientes. Un título en mayúsculas
  o con la sangría menor que la del número cierra la medida. La prosa de diagnóstico no se cuenta.
- El número de página va al pie (Amatic 25, y ~ 775).

Uso: python scripts/programas/extract_mes_mallorca_2015.py <pdf> <salida.json>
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

MARCA = re.compile(r'^(\d{1,3})\.\s+(\S.*)$')


def lineas(pagina):
    res, pie = [], None
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            sp = l['spans'][0]
            t = re.sub(r'\s+', ' ', ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ')).strip()
            if not t:
                continue
            x, y = l['bbox'][0], l['bbox'][1]
            if 'Amatic' in sp['font'] and y > 760 and re.fullmatch(r'\d{1,3}', t):
                pie = int(t)
                continue
            res.append({'x': x, 'y': y, 'texto': t, 'amatic': 'Amatic' in sp['font'], 'tam': round(sp['size'])})
    return sorted(res, key=lambda r: (r['y'], r['x'])), pie


def trocear(items):
    """Parte una medida que contiene la siguiente numerada («100. Adoptarem…») en la misma línea justificada."""
    res = []
    for it in items:
        texto, num = unir(it['piezas']), it['num']
        while True:
            m = re.search(r'(?<=[.!?:;)]) %d\.\s+(?=[A-ZÀ-Ý])' % (num + 1), texto)
            if not m:
                break
            res.append(dict(it, piezas=[texto[:m.start()]]))
            texto, num = texto[m.end():], num + 1
        res.append(dict(it, piezas=[texto]))
    return res


def parse(doc):
    apartados, items, actual = [], [], None
    for numero in range(3, len(doc) + 1):
        lins, pie = lineas(doc[numero - 1])
        pag = pie or numero - 1
        for r in lins:
            t = r['texto']
            if r['amatic']:
                if r['tam'] == 36:
                    apartados.append({'titulo': re.sub(r'^[a-z]\.\s*', '', t), 'pagina': pag})
                    actual = None
                continue
            if not apartados:
                continue
            m = MARCA.match(t)
            if m and r['tam'] == 12:
                actual = {'apartado': len(apartados), 'pagina': pag, 'piezas': [m.group(2)], 'x': r['x'], 'num': int(m.group(1))}
                items.append(actual)
            elif actual is not None:
                letras = re.sub(r'[^A-Za-zÀ-ÿ]', '', t)
                if (letras.isupper() and len(letras) > 3) or r['x'] < actual['x'] - 5:
                    actual = None
                else:
                    actual['piezas'].append(t)
    usados = sorted({it['apartado'] for it in items})
    nuevo = {v: i for i, v in enumerate(usados, 1)}
    apartados = [apartados[v - 1] for v in usados]
    puntos = []
    for it in trocear(items):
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
    'programa': 'Programa 2015-2025 (Parlament i Consell de Mallorca)',
    'subtitulo': 'Programa de MÉS per Mallorca para el Parlament de les Illes Balears y el Consell de Mallorca, 2015-2025',
    'elecciones': 'Elecciones autonómicas · 24 de mayo de 2015',
    'pdf': '/programas/mes-per-mallorca-programa-2015.pdf', 'paginas': 103,
    'fuente': 'https://media.timtul.com/media/web_mespermallorca/Programa%20Electoral%202015%20Consell%20i%20Parlament%20MEI_S%20per%20Mallorca_20210609101850.pdf',
    'unidad': 'medida', 'presentacion': '', 'presentacion_titulo': 'Programa electoral',
    'observaciones': [
        'El programa está en catalán; falta la traducción al castellano.',
        'Se cuentan como medidas los puntos numerados de cada área; la prosa de diagnóstico no se cuenta.',
    ],
    'categorias': {1: 'educacion', 2: 'sanidad', 3: 'social', 4: 'social', 5: 'social', 6: 'social', 7: 'social', 8: 'social', 9: 'exterior', 10: 'empleo', 11: 'energia', 12: 'rural', 13: 'identidad', 14: 'democracia', 15: 'territorio', 16: 'administracion'},
    'excepciones': {}, 'cifras': [], 'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF del programa de MÉS per Mallorca de 2015 ({pdf}). Cada área es un bloque y cada punto '
        'numerado es una medida ({n} en total); el título es su primera frase. La prosa de diagnóstico no se cuenta. La categoría es la del '
        'área. Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. El número '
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
