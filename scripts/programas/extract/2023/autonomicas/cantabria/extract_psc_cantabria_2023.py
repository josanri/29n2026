"""Extrae las propuestas del programa electoral del PSOE de Cantabria (PSC-PSOE) para las elecciones del 28 de mayo de 2023 (65 páginas).

Maquetación del PDF:
- Prosa en CenturyGothic 11. Cada capítulo empieza con un título en negrita de 16 pt numerado «N.» (a veces el número va
  en una línea y el título en otra, a x = 157; el título puede seguir en varias líneas a x = 122).
- Cada párrafo va separado del anterior por un hueco mayor que el interlineado (15 pt). Una viñeta («•» en SymbolMT, x = 104)
  es una propuesta aparte.
- El capítulo 1 (páginas 4 a 6) es la introducción y no cuenta. Se recogen los párrafos que formulan un compromiso
  (verbo en futuro de primera persona del plural) y las viñetas; los párrafos que solo describen la situación se descartan.
- Cabecera y pie en Calibri (y < 60 o y > 780). Desde el «Anexo leyes» (página 63, tras el capítulo 25) no hay propuestas.

Uso: python scripts/programas/extract_psc_cantabria_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

PRIMERA = 7
HUECO = 22
COMPROMISO = re.compile(
    r'\b(?:\w+(?:aremos|eremos|iremos|dremos|ndremos|remos)|Creamos|Crearemos|Haremos|Daremos|Pondremos|Seremos|Veremos)\b'
    r'|\b(?:nos comprometemos|se impulsar[áa]|se crear[áa]|se pondr[áa]|se elaborar[áa]|se desarrollar[áa]|se aprobar[áa])\b',
    re.I)
INICIO = re.compile(r'^(?:[A-ZÁÉÍÓÚ][a-záéíóúñ]+(?:ar|er|ir)\b|(?:Creación|Elaboración|Desarrollo|Puesta|Aprobación|Implantación|'
                    r'Ampliación|Refuerzo|Impulso|Mejora|Establecimiento|Incremento|Fomento|Promoción|Apoyo|Aumento|Actualización)\b)')


def filas(pagina):
    """Líneas del cuerpo, con la viñeta y el texto de la misma fila unidos."""
    crudas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            texto = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
            fuente, tam = l['spans'][0]['font'], round(l['spans'][0]['size'])
            y = l['bbox'][1]
            if 60 < y < 780:
                crudas.append({'y': y, 'x': l['bbox'][0], 'texto': texto, 'fuente': fuente, 'tam': tam})
    crudas.sort(key=lambda r: (round(r['y']), r['x']))
    # une los trozos de una misma fila (el PDF parte algunas líneas en palabras sueltas)
    filas_ = []
    for r in crudas:
        if not r['texto']:
            continue
        if filas_ and abs(filas_[-1]['y'] - r['y']) < 2 and r['x'] > filas_[-1]['x'] and not r['fuente'].startswith('SymbolMT') and r['texto'] not in ('-', '•', '–') \
                and not filas_[-1]['fuente'].startswith('SymbolMT') and filas_[-1]['texto'] not in ('-', '•', '–') and r['tam'] == filas_[-1]['tam'] and r['tam'] != 16:
            filas_[-1]['texto'] += ' ' + r['texto']
            continue
        filas_.append(r)
    marcas = [r for r in filas_ if r['fuente'].startswith('SymbolMT') or r['texto'] in ('-', '•', '–')]
    cuerpo = [r for r in filas_ if r not in marcas]
    for m in marcas:
        cerca = [r for r in cuerpo if abs(r['y'] - m['y']) < 8 and r['x'] > m['x'] and r['tam'] != 16]
        if cerca:
            min(cerca, key=lambda r: abs(r['y'] - m['y']))['vineta'] = True
    res = cuerpo
    return res


def titulo_corto(texto):
    t = re.split(r'(?<=[a-záéíóúñ0-9)])[.:]\s', texto, maxsplit=1)[0].rstrip('.:')
    if len(t) > 120:
        t = t[:117].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
    return t


def parse(doc):
    apartados, parrafos = [], []
    cap_piezas, actual, y_ant, bloque = None, None, None, 0
    for numero in range(PRIMERA - 1, 64):
        y_ant = None
        for r in filas(doc[numero - 1]):
            if r['texto'].startswith('Anexo leyes'):
                break
            if r['tam'] == 16:
                t = r['texto']
                if re.fullmatch(r'\d{1,2}\.?', t):
                    cap_piezas = [t.rstrip('.') + '.']
                    apartados.append({'piezas': cap_piezas, 'pagina': numero})
                elif re.match(r'^\d{1,2}\.\s+\S', t):
                    cap_piezas = [t]
                    apartados.append({'piezas': cap_piezas, 'pagina': numero})
                elif cap_piezas is not None:
                    cap_piezas.append(t)
                actual = None
                continue
            cap_piezas = None
            if not apartados:
                continue
            nuevo = r.get('vineta') or actual is None or (y_ant is not None and r['y'] - y_ant > HUECO)
            if y_ant is None and actual is not None and not r.get('vineta'):
                nuevo = bool(re.search(r'[.:;]$', actual['piezas'][-1])) and r['x'] <= 90
            if nuevo:
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [r['texto']], 'vineta': bool(r.get('vineta'))}
                parrafos.append(actual)
            else:
                actual['piezas'].append(r['texto'])
            y_ant = r['y']
    for a in apartados:
        a['titulo'] = unir(a.pop('piezas'))
    puntos = []
    for p in parrafos:
        texto = unir(p['piezas'])
        if len(texto) < 35:
            continue  # frase de enlace («Nos comprometemos a:»)
        if not p['vineta'] and not COMPROMISO.search(texto) and not INICIO.match(texto):
            continue
        puntos.append({'apartado': p['apartado'], 'pagina': p['pagina'], 'titulo': titulo_corto(texto), 'texto': texto})
    # el capítulo 1 es la introducción: se numera aparte
    return apartados, puntos


CFG = {
    'id': 'psoe', 'partido': 'PSOE de Cantabria (PSC-PSOE)', 'siglas': 'PSC-PSOE',
    'comunidad': 'Cantabria', 'color': '#e30613', 'claro': '#f7c0c4',
    'programa': 'Programa electoral 2023',
    'subtitulo': 'Programa del PSC-PSOE para las elecciones al Parlamento de Cantabria del 28 de mayo de 2023',
    'elecciones': 'Elecciones al Parlamento de Cantabria · 28 de mayo de 2023',
    'pdf': '/programas/psoe-programa-cantabria-2023.pdf', 'paginas': 65,
    'fuente': 'https://www.psc-psoe.es/wp-content/uploads/2026/05/PROGRAMA-ELECTORAL-2023.pdf',
    'unidad': 'propuesta', 'presentacion': '', 'presentacion_titulo': 'Programa electoral',
    'observaciones': [
        'El programa es prosa sin medidas numeradas. Cada párrafo que formula un compromiso, y cada viñeta, se cuenta como una propuesta; los párrafos que solo describen la situación no se cuentan.',
        'La introducción (capítulo 1) y el anexo de leyes no se cuentan. Algunos párrafos de enlace, como «nos comprometemos a», pueden figurar como propuesta aparte.',
    ],
    'categorias': {1: 'empleo', 2: 'innovacion', 3: 'educacion', 4: 'innovacion', 5: 'educacion', 6: 'educacion', 7: 'fiscalidad', 8: 'administracion', 9: 'vivienda', 10: 'identidad', 11: 'empleo', 12: 'sanidad', 13: 'social', 14: 'energia', 15: 'energia', 16: 'infraestructuras', 17: 'social', 18: 'democracia', 19: 'rural', 20: 'administracion', 21: 'democracia', 22: 'exterior', 23: 'social', 24: 'social'},
    'excepciones': {}, 'cifras': [], 'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF del programa del PSC-PSOE ({pdf}). Cada capítulo numerado es un bloque. El programa es prosa: '
        'cada párrafo que formula un compromiso (con verbo en futuro) y cada viñeta es una propuesta ({n} en total); el título es su '
        'primera frase. Los párrafos que solo describen la situación, la introducción y el anexo de leyes no se cuentan. La '
        'categoría es la del capítulo. Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son '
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
