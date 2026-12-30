"""Extrae el programa de PACMA para las elecciones al Parlamento Europeo (9J 2024, 87 páginas).

Maquetación (exportado de Word con Acrobat PDFMaker; tipografía Acumin Pro, misma plantilla que PACMA 2023/2024):
- Páginas 2 a 5: índice.
- Páginas 6 a 9: presentación y compromiso Animal Politics EU.
- Páginas 11 a 87: 3 bloques (`1. Animales`, `2. Medio ambiente`, `3. Personas` en `AcuminPro-Black` 14 pt verde),
  apartados de segundo nivel (`AcuminPro-Black` 12 pt verde) y propuestas numeradas (`1.1`, `1.2.1`, …).

Uso: python scripts/programas/extract_pacma_eu_2024.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
from extract_pacma import limpiar, unir as unir_pacma
from prog_lib import ejecutar

VERDE = 0x22D65D
BLOQUES = {1: 'Animales', 2: 'Medio ambiente', 3: 'Personas'}
CODIGO_RE = re.compile(r'^(\d{1,2}(?:\.\d{1,2}){0,3})\.?$')
CODIGO_PREFIJO_RE = re.compile(r'^(\d{1,2}(?:\.\d{1,2}){1,3})\.?\s+(.+)$')
BLOQUE_RE = re.compile(r'^(\d)\.\s*(.*)$')


def filas_de(doc):
    for numero, pagina in enumerate(doc, start=1):
        piezas = []
        for bloque in pagina.get_text('dict')['blocks']:
            for linea in bloque.get('lines', []):
                for span in linea['spans']:
                    if span['text'].strip():
                        piezas.append({'y': round(span['bbox'][1], 1), 'span': span})
        piezas.sort(key=lambda p: (p['y'], p['span']['bbox'][0]))
        filas = []
        for pieza in piezas:
            if filas and abs(filas[-1]['y'] - pieza['y']) < 3:
                filas[-1]['spans'].append(pieza['span'])
            else:
                filas.append({'y': pieza['y'], 'spans': [pieza['span']]})
        for fila in filas:
            if fila['y'] > 800:
                continue
            spans = sorted(fila['spans'], key=lambda s: s['bbox'][0])
            yield {'pagina': numero, 'y': fila['y'], 'spans': spans}


def texto_de(spans):
    texto = ''
    for anterior, span in zip([None] + spans[:-1], spans):
        hueco = anterior is not None and span['bbox'][0] - anterior['bbox'][2] > 1
        if hueco and not texto.endswith(' ') and not span['text'].startswith(' '):
            texto += ' '
        texto += span['text']
    return limpiar(texto)


def presentacion(doc):
    piezas = []
    for f in filas_de(doc):
        if 6 <= f['pagina'] <= 7:
            t = texto_de(f['spans'])
            if t and t != 'PRESENTACIÓN':
                piezas.append(t)
    return unir_pacma(piezas)


def parse(doc):
    apartados = []
    nodos = []
    actual = None
    for f in filas_de(doc):
        if f['pagina'] < 11:
            continue
        spans = f['spans']
        s0 = spans[0]
        sz = round(s0['size'])
        fn = s0['font']
        col = s0['color']
        x0 = s0['bbox'][0]
        t = texto_de(spans)
        if not t:
            continue
        # Bloque 14pt verde
        if 'Black' in fn and sz == 14 and col == VERDE and BLOQUE_RE.match(t):
            m = BLOQUE_RE.match(t)
            bnum = int(m.group(1))
            apartados.append({'titulo': BLOQUES[bnum], 'pagina': f['pagina']})
            actual = None
            continue
        # Nivel 2 (Black 12pt verde)
        if 'Black' in fn and sz == 12 and col == VERDE:
            m = CODIGO_PREFIJO_RE.match(t)
            if m:
                actual = {'codigo': m.group(1), 'nivel': 2, 'apartado': len(apartados), 'pagina': f['pagina'], 'titulo': m.group(2), 'piezas': []}
                nodos.append(actual)
            elif actual is not None and actual['nivel'] == 2 and not actual['piezas']:
                actual['titulo'] = limpiar(actual['titulo'] + ' ' + t)
            continue
        # Nivel 3 o 4 (Light 11pt con código en x < 55 y verde o 4 niveles)
        primero = s0['text'].strip()
        if sz == 11 and x0 < 55 and (
            (col == VERDE and CODIGO_RE.match(primero) and '.' in primero and len(spans) > 1) or
            (col == VERDE and CODIGO_PREFIJO_RE.match(t)) or
            (CODIGO_PREFIJO_RE.match(t) and t.split()[0].count('.') >= 2 and x0 < 53)
        ):
            m = CODIGO_PREFIJO_RE.match(t)
            if m:
                cod, tit = m.group(1), m.group(2)
            else:
                cod, tit = CODIGO_RE.match(primero).group(1), texto_de(spans[1:])
            actual = {'codigo': cod, 'nivel': cod.count('.') + 1, 'apartado': len(apartados), 'pagina': f['pagina'], 'titulo': tit, 'piezas': []}
            nodos.append(actual)
            continue
        # Continuación de título de nivel 3/4 (en x >= 80 justo tras cabecera sin cuerpo)
        if actual is not None and not actual['piezas'] and sz == 11 and x0 >= 80 and actual['nivel'] >= 3:
            actual['titulo'] = limpiar(actual['titulo'] + ' ' + t)
            continue
        if actual is not None and sz == 11:
            actual['piezas'].append(t)

    # Quedarse con las hojas (nodos sin hijos) + nodos de nivel >= 3 con texto sustantivo propio (> 200 chars)
    codigos = [n['codigo'] for n in nodos]
    puntos = []
    for n in nodos:
        tiene_hijos = any(c.startswith(n['codigo'] + '.') for c in codigos)
        texto = unir_pacma(n['piezas'])
        if not texto:
            continue
        if not tiene_hijos or (n['nivel'] >= 3 and len(texto) > 200):
            puntos.append({
                'apartado': n['apartado'], 'pagina': n['pagina'],
                'titulo': n['titulo'], 'texto': texto,
            })
    return apartados, puntos


CFG = {
    'id': 'pacma', 'partido': 'PACMA', 'siglas': 'PACMA',
    'color': '#0BEC52', 'claro': '#91F6B1',
    'programa': 'Programa Electoral Europa 9J 2024',
    'subtitulo': 'Programa electoral del Partido Animalista Con el Medio Ambiente para las elecciones al Parlamento Europeo del 9 de junio de 2024',
    'elecciones': 'Elecciones al Parlamento Europeo · 9 de junio de 2024',
    'pdf': '/programas/pacma-europeas-2024.pdf', 'paginas': 87, 'fecha': '2024-05-15',
    'fuente': 'https://pacma.es/wp-content/uploads/2024/05/PE_EUROPA_9J24.pdf',
    'total': 86, 'unidad': 'propuesta', 'presentacion': presentacion,
    'presentacion_titulo': 'Presentación',
    'retoques_titulos': {},
    'observaciones': [
        'Recoge las propuestas numeradas de los tres compromisos del programa europeo de PACMA para el 9J de 2024 (Animales, Medio ambiente y Personas).',
    ],
    'categorias': {1: 'justicia', 2: 'energia', 3: 'social'},
    'excepciones': {},
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
