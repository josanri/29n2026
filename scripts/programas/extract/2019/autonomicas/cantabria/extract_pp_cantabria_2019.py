"""Extrae las medidas del programa electoral del PP de Cantabria 2019-2023 (114 páginas).

Maquetación del PDF:
- Dos columnas (izquierda x ~ 43, derecha x ~ 309); se lee la izquierda y luego la derecha. Cabecera «#PresidentaBuruaga» (y < 60)
  y pie (y > 800) no cuentan.
- Cada capítulo empieza en una página con el número en tamaño 60 y el título en NexaBold de 30 pt.
- Los subapartados («1.3. …», NexaBold 12) cierran la medida anterior.
- Cada medida empieza con «/ Medida N:» en NexaBold. Las líneas «/ …» en negrita sin «Medida» y las viñetas «•» son parte de la medida.
- Palabras partidas con guion al final de línea.

Uso: python scripts/programas/extract_pp_cantabria_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

MEDIDA = re.compile(r'^/\s*Medida\s+(\d+)\s*[:.\-–]?\s*(.*)$', re.I)
SUBAPARTADO = re.compile(r'^\d{1,2}\.\d{1,2}\.?\s')


def columnas(pagina):
    izq, der = [], []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            texto = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
            sp = l['spans'][0]
            y, x = l['bbox'][1], l['bbox'][0]
            if not texto or y < 60 or y > 800 or sp['size'] > 20:
                continue
            fila = (y, x, texto, 'Bold' in sp['font'] and 'Black' not in sp['font'])
            (izq if x < 300 else der).append(fila)
    return sorted(izq) + sorted(der)


def capitulo(pagina):
    num, piezas = None, []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            sp = l['spans'][0]
            t = ''.join(s['text'] for s in l['spans']).strip()
            if round(sp['size']) == 60 and re.fullmatch(r'\d{1,2}', t) and 'Book' in sp['font']:
                num = int(t)
            elif round(sp['size']) == 30 and 'NexaBold' in sp['font']:
                piezas.append((l['bbox'][1], t))
    if num is None or not piezas:
        return None
    return num, unir([t for _, t in sorted(piezas)])


def parse(doc):
    apartados, medidas, actual = [], [], None
    for numero in range(1, len(doc) + 1):
        cap = capitulo(doc[numero - 1])
        if cap and cap[0] == len(apartados) + 1:
            apartados.append({'titulo': cap[1], 'pagina': numero})
            actual = None
        if not apartados:
            continue
        for y, x, texto, negrita in columnas(doc[numero - 1]):
            if negrita and SUBAPARTADO.match(texto):
                actual = None
                continue
            m = MEDIDA.match(texto) if negrita else None
            if m:
                actual = {'apartado': len(apartados), 'pagina': numero, 'n': int(m.group(1)), 'piezas': [m.group(2)]}
                medidas.append(actual)
            elif actual is not None:
                actual['piezas'].append(texto)
    puntos = []
    for med in medidas:
        texto = unir(med['piezas'])
        titulo = re.split(r'(?<=[a-záéíóúñ0-9)])[.:]\s', texto, maxsplit=1)[0].rstrip('.:')
        if len(titulo) > 120:
            titulo = titulo[:117].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
        puntos.append({'apartado': med['apartado'], 'pagina': med['pagina'], 'titulo': titulo, 'texto': texto})
    return apartados, puntos


CFG = {
    'id': 'pp', 'partido': 'Partido Popular de Cantabria', 'siglas': 'PP',
    'comunidad': 'Cantabria', 'color': '#0056a7', 'claro': '#b7d4ee',
    'programa': 'Programa electoral 2019-2023',
    'subtitulo': 'Programa del PP de Cantabria para las elecciones al Parlamento de Cantabria del 26 de mayo de 2019',
    'elecciones': 'Elecciones al Parlamento de Cantabria · 26 de mayo de 2019',
    'pdf': '/programas/pp-programa-cantabria-2019.pdf', 'paginas': 114,
    'fuente': 'https://ppcantabria.org/wp-content/uploads/2019/05/BB0F44DA-E1BE-0DF0-CC48-549BC6267190.pdf',
    'unidad': 'medida', 'presentacion': '', 'presentacion_titulo': 'Programa electoral',
    'observaciones': [
        'Las medidas son las numeradas «Medida N» del programa. Algunas son listas con apartados propios; se cuentan como una sola medida.',
    ],
    'retoques_titulos': {'xxi': 'XXI', 'cantabria': 'Cantabria', 'cantabro': 'cántabro'},
    'categorias': {1: 'empleo', 2: 'fiscalidad', 3: 'innovacion', 4: 'energia', 5: 'empleo', 6: 'rural', 7: 'infraestructuras', 8: 'identidad', 9: 'administracion', 10: 'justicia', 11: 'social', 12: 'energia', 13: 'vivienda', 14: 'educacion', 15: 'educacion', 16: 'sanidad', 17: 'social', 18: 'territorio', 19: 'social', 20: 'social', 21: 'social', 22: 'social'},
    'excepciones': {}, 'cifras': [], 'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF del programa del PP de Cantabria ({pdf}). Cada capítulo es un bloque y cada «Medida N» es una '
        'medida ({n} en total); el título es su primera frase. La prosa que introduce cada subapartado no se cuenta. La categoría es '
        'la del capítulo. Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una '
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
