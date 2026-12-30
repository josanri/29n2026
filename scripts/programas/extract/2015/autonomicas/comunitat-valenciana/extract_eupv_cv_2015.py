"""Extrae las propuestas del programa de Esquerra Unida del País Valencià (EUPV) para las Corts Valencianes de 2015 (161 páginas).

Maquetación del PDF:
- Texto en columna única (x = 62). El pie de cada página (y > 795, a la derecha de x = 200) lleva el nombre del área; hay 14 áreas
  y cada una es un bloque. Las páginas sin pie (portadas de área) no tienen propuestas.
- Prosa de diagnóstico mezclada con propuestas. Una propuesta empieza con una viñeta («-», «–», «•») o con un número «N.» seguido de
  espacio (la numeración se reinicia dentro de cada área). El resto de la prosa no cuenta. Una propuesta termina en el siguiente
  marcador, en un rótulo en mayúsculas o numerado («1.1 FINANCIACIÓN…») o en un hueco mayor que el interlineado.
- Ligaduras rotas: el PDF escribe «fi» y «fl» como el carácter 0x01 (y a veces «ı»); en las líneas justificadas el mismo carácter hace de
  espacio. Se corrige con unas reglas (función arreglar).
- Cabecera (y < 28) y pie no cuentan.

Uso: python scripts/programas/extract_eupv_cv_2015.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

AREAS = {
    'CULTURA, LENGUA Y COMUNICACIÓN': 'Cultura, lengua y comunicación',
    'MEDIOS DE COMUNICACIÓN Y SECTOR AUDIOVISUAL': 'Medios de comunicación y sector audiovisual',
    'MIGRACIONES Y CIUDADANÍA': 'Migraciones y ciudadanía', 'SANIDAD': 'Sanidad', 'BIENESTAR SOCIAL': 'Bienestar social',
    'EDUCACIÓN': 'Educación', 'VIVIENDA': 'Vivienda', 'COOPERACIÓN': 'Cooperación', 'IGUALDAD': 'Igualdad',
    'DEMOCRACIA': 'Democracia', 'DEPORTE': 'Deporte', 'ECONOMÍA Y TRABAJO': 'Economía y trabajo', 'JUSTICIA': 'Justicia',
    'MEDIOAMBIENTE Y MOVILIDAD': 'Medioambiente y movilidad',
}
MARCA = re.compile(r'^(?:[-–•·]\s*|(\d{1,2})\.\s+)(.*)$')
SOLO_MARCA = re.compile(r'^[-–•·]$')
COMPROMISO = re.compile(r'\b(?:\w+(?:aremos|eremos|iremos|ndremos|dremos)|proponemos|propone|exigimos|exigiremos|EUPV \w+(?:á|ará|erá|irá))\b|\b(?:desarrollará|ampliará|impulsará|garantizará|promoverá|establecerá|creará)\b')
SUBAPARTADO = re.compile(r'^\d+(?:\.\d+)+\.?\s+[A-ZÁÉÍÓÚÑ]')
FL = re.compile(r'\x01(?=ej[oa]|ex|uj|uen|ict|ota)')


def arreglar(t):
    t = t.replace('ı', 'fi').replace('o\x01shore', 'offshore')
    palabras = []
    for w in t.split(' '):
        if w.count('\x01') >= 2 and len(w) > 20:
            w = w.replace('\x01', ' ')
        palabras.append(w)
    t = ' '.join(palabras)
    t = FL.sub('fl', t)
    return t.replace('\x01', 'fi')


def pegar(t):
    """Pega las ligaduras que el PDF separa con un espacio («fi nanciación», «sufi - ciencia»)."""
    t = re.sub(r'(?<=[a-záéíóúñ])(fi|fl|ff) ?-? (?=[a-záéíóúñ])', r'\1', t)
    return re.sub(r'\b(fi|fl) (?=[a-záéíóúñ]{3})', r'\1', t)


def lineas(pagina):
    res, pie = [], ''
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            t = arreglar(''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip())
            y, x = l['bbox'][1], l['bbox'][0]
            if y > 795:
                if x > 200 and t:
                    pie = t
                continue
            if t and y > 28:
                res.append({'y': y, 'x': x, 'texto': t})
    res.sort(key=lambda r: (round(r['y']), r['x']))
    unidas = []
    for r in res:
        if unidas and SOLO_MARCA.match(unidas[-1]['texto']) and abs(unidas[-1]['y'] - r['y']) < 6:
            unidas[-1] = {'y': r['y'], 'x': unidas[-1]['x'], 'texto': '- ' + r['texto']}
        else:
            unidas.append(r)
    return pie, unidas


def es_rotulo(t):
    letras = [c for c in t if c.isalpha()]
    return bool(SUBAPARTADO.match(t)) or (len(letras) >= 8 and len(t) < 90 and sum(c.isupper() for c in letras) / len(letras) > 0.85)


def parse(doc):
    apartados, items, actual, parrafo = [], [], None, None
    parrafos = []
    for numero in range(1, len(doc) + 1):
        pie, lins = lineas(doc[numero - 1])
        if pie not in AREAS:
            actual = None
            continue
        if not apartados or apartados[-1]['clave'] != pie:
            apartados.append({'clave': pie, 'titulo': AREAS[pie], 'pagina': numero})
            actual = None
        y_ant = None
        for r in lins:
            t = r['texto']
            m = MARCA.match(t) if r['x'] < 110 else None
            if es_rotulo(t) and not m:
                actual = None
                parrafo = None
                y_ant = r['y']
                continue
            if not m and r['x'] < 110 and (parrafo is None or (y_ant is not None and r['y'] - y_ant > 22)) and actual is None:
                parrafo = {'apartado': len(apartados), 'pagina': numero, 'piezas': [t]}
                parrafos.append(parrafo)
            elif not m and parrafo is not None and actual is None:
                parrafo['piezas'].append(t)
            if m:
                parrafo = None
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [m.group(2)]}
                items.append(actual)
            elif actual is not None:
                if y_ant is not None and r['y'] - y_ant > 22:
                    actual = None
                elif y_ant is None and re.search(r'[.:;]$', actual['piezas'][-1]):
                    actual = None
                else:
                    actual['piezas'].append(t)
            y_ant = r['y']
    por_area = {}
    for it in items:
        por_area[it['apartado']] = por_area.get(it['apartado'], 0) + 1
    for pr in parrafos:
        if por_area.get(pr['apartado'], 0) < 30 and COMPROMISO.search(' '.join(pr['piezas'])) and len(' '.join(pr['piezas'])) > 60:
            pr['prosa'] = True
            items.append(pr)
    items.sort(key=lambda it: (it['apartado'], it['pagina']))
    for a in apartados:
        a.pop('clave')
    puntos = []
    for it in items:
        texto = pegar(unir(it['piezas']))
        if len(texto) < 15:
            continue
        titulo = re.split(r'(?<=[a-záéíóúñ0-9)])[.:]\s', texto, maxsplit=1)[0].rstrip('.:')
        if len(titulo) > 120:
            titulo = titulo[:117].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
        puntos.append({'apartado': it['apartado'], 'pagina': it['pagina'], 'titulo': titulo, 'texto': texto})
    return apartados, puntos


CFG = {
    'id': 'eupv', 'partido': 'Esquerra Unida del País Valencià (EUPV)', 'siglas': 'EUPV',
    'comunidad': 'Comunitat Valenciana', 'color': '#c8102e', 'claro': '#efb3bd',
    'programa': 'Programa para las elecciones autonómicas 2015',
    'subtitulo': 'Programa de Esquerra Unida del País Valencià para las elecciones a las Corts Valencianes del 24 de mayo de 2015',
    'elecciones': 'Elecciones a las Corts Valencianes · 24 de mayo de 2015',
    'pdf': '/programas/eupv-programa-autonomicas-2015.pdf', 'paginas': 161,
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/corts_valencianes/2015/eupv_autonomicas2015.pdf',
    'unidad': 'propuesta', 'presentacion': '', 'presentacion_titulo': 'Programa electoral',
    'observaciones': [
        'El PDF procede de la Biblioteca de la Generalitat Valenciana, no de la web del partido.',
        'El programa mezcla diagnóstico y propuestas. Se cuentan como propuesta las viñetas y los puntos numerados; la prosa que describe la situación no se cuenta. Algunos puntos numerados son epígrafes con viñetas propias, que se cuentan aparte.',
    ],
    'retoques_titulos': {'medioambiente': 'Medio ambiente'},
    'categorias': {1: 'identidad', 2: 'democracia', 3: 'inmigracion', 4: 'sanidad', 5: 'social', 6: 'educacion', 7: 'vivienda', 8: 'exterior', 9: 'social', 10: 'democracia', 11: 'social', 12: 'empleo', 13: 'justicia', 14: 'energia'},
    'excepciones': {}, 'cifras': [], 'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF del programa de EUPV ({pdf}). Cada una de las 14 áreas es un bloque. Las viñetas y los puntos '
        'numerados son propuestas ({n} en total); el título es su primera frase. La prosa de diagnóstico no se cuenta. La categoría es la '
        'del área. Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. El '
        'número de página es el del PDF.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA.replace('{pdf}', CFG['pdf']).replace('{n}', str(len(datos['medidas'])))
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
