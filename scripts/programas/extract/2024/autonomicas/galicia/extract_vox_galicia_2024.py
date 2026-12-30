"""Extrae «Con VOX, Galicia a mejor», programa de VOX para las autonómicas de Galicia (18F 2024, 33 páginas).

Maquetación (InDesign, tipografía Fira Sans, edición bilingüe castellano/gallego):
- Página 1: portada; página 2: retrato de Álvaro Díaz-Mella; páginas 3-4: carta de presentación (p. 3 castellano,
  p. 4 gallego); páginas 5-6: índice (p. 5 castellano, p. 6 gallego).
- Páginas 7 a 30: 12 bloques temáticos emparejados. Las páginas impares (7, 9, ..., 29) contienen la versión en
  castellano y las pares (8, 10, ..., 30) la versión en gallego.
  - Título de bloque: `FiraSans-Black` 17 pt (`1. IMPUESTOS E INFLACIÓN`, ...; puede ocupar 2 líneas en p. 23 y 25).
  - Subtítulo en cursiva 11 pt, introducción en 9 pt, cabecera `MEDIDAS URGENTES:` en 12 pt.
  - 5 medidas por bloque (60 en total), cada una marcada con `•` (x ≈ 56.7, 10 pt) y cuerpo en 9 pt (x ≈ 74.7).
- Páginas 31-33: cierre y contraportada.

Se extrae únicamente la versión en castellano (página 3 y páginas impares 7 a 29).

Uso: python scripts/programas/extract_vox_galicia_2024.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
from prog_lib import ejecutar, unir

TOTAL = 60
PAGINAS_CASTELLANO = range(7, 30, 2)


def lineas_pag(pagina):
    filas = []
    for b in pagina.get_text('dict')['blocks']:
        if b.get('type') != 0:
            continue
        for l in b.get('lines', []):
            spans = sorted(l['spans'], key=lambda s: s['bbox'][0])
            texto = ''.join(s['text'] for s in spans)
            if not texto.strip():
                continue
            x, y = l['bbox'][0], l['bbox'][1]
            if y < 50 or y > 540:  # cabecera «galicia» y número de página
                continue
            filas.append({
                'x': x, 'y': y,
                'tamano': round(spans[0]['size'], 1),
                'fuente': spans[0]['font'],
                'texto': texto.strip(),
            })
    filas.sort(key=lambda f: (round(f['y'], 1), f['x']))
    return filas


def presentacion(doc):
    filas = [f for f in lineas_pag(doc[2]) if f['tamano'] == 9.0 and f['y'] < 440]
    parrafos, actual, previa_y = [], [], None
    for f in filas:
        if previa_y is not None and f['y'] - previa_y > 20:
            parrafos.append(unir(actual))
            actual = []
        actual.append(f['texto'])
        previa_y = f['y']
    if actual:
        parrafos.append(unir(actual))
    return '\n\n'.join(parrafos)


def parse(doc):
    apartados, puntos = [], []
    for numero in PAGINAS_CASTELLANO:
        filas = lineas_pag(doc[numero - 1])
        titulo_piezas = [f['texto'] for f in filas if f['tamano'] == 17.0]
        titulo = re.sub(r'^\d+\.\s*', '', unir(titulo_piezas))
        apartados.append({'titulo': titulo, 'pagina': numero})
        apartado_id = len(apartados)

        en_medidas = False
        actual = None
        for f in filas:
            if f['tamano'] == 12.0 and 'MEDIDAS' in f['texto'].upper():
                en_medidas = True
                continue
            if not en_medidas:
                continue
            if f['texto'].startswith('•') and f['x'] < 65:
                actual = {'apartado': apartado_id, 'pagina': numero, 'piezas': []}
                puntos.append(actual)
                resto = f['texto'].lstrip('•').strip()
                if resto:
                    actual['piezas'].append(resto)
            elif actual is not None and f['x'] > 65:
                actual['piezas'].append(f['texto'])

    return apartados, puntos


CFG = {
    'id': 'vox',
    'partido': 'VOX Galicia',
    'siglas': 'VOX',
    'comunidad': 'Galicia',
    'color': '#63be21',
    'claro': '#c5eaa9',
    'programa': 'Con VOX, Galicia a mejor',
    'subtitulo': 'Programa electoral para las elecciones al Parlamento de Galicia del 18 de febrero de 2024',
    'elecciones': 'Elecciones al Parlamento de Galicia · 18 de febrero de 2024',
    'pdf': '/programas/vox-galicia-a-mejor-2024.pdf',
    'fuente': 'https://ourensenarede.com/wp-content/uploads/2024/02/Programa-18F-VOX.pdf',
    'paginas': 33,
    'fecha': '2024-01-29',
    'total': TOTAL,
    'unidad': 'medida',
    'presentacion': presentacion,
    'presentacion_titulo': 'Presentación · Álvaro Díaz-Mella',
    'observaciones': [
        'El PDF es bilingüe: las páginas impares (3, 5 y 7 a 29) están en castellano y las pares (4, 6 y 8 a 30) '
        'reproducen el mismo programa en gallego. Aquí se extrae únicamente la versión en castellano (60 medidas en '
        '12 bloques).',
        'La fuente es una copia publicada por Ourense na Rede, no la web del partido.',
    ],
    'categorias': {
        1: 'fiscalidad',
        2: 'rural',
        3: 'empleo',
        4: 'sanidad',
        5: 'educacion',
        6: 'democracia',
        7: 'identidad',
        8: 'vivienda',
        9: 'infraestructuras',
        10: 'rural',
        11: 'seguridad',
        12: 'identidad',
    },
    'excepciones': {
        'innovacion': [3, 14, 56],
        'administracion': [4, 27],
        'democracia': [5],
        'fiscalidad': [11],
        'energia': [15, 48],
        'territorio': [29],
        'identidad': [30],
        'familia': [39, 40],
        'rural': [44, 45],
        'emergencias': [49],
        'inmigracion': [54, 55],
    },
    'cifras': [],
    'plazos': [
        {'plazo': 'Inmediato', 'texto': 'Bajada de impuestos para mejorar las condiciones de los trabajadores y frenar la huida de empresas',
         'prueba': 'Bajar inmediatamente impuestos'},
        {'plazo': 'Inmediato', 'texto': 'Asegurar el derecho a ser educado en español en Galicia',
         'prueba': 'Asegurar de forma inmediata el derecho a ser educado en español'},
        {'plazo': 'Inmediato', 'texto': 'Desalojo de okupas de cada domicilio',
         'prueba': 'sacando a los okupas de cada domicilio inmediatamente'},
        {'plazo': 'Inmediato', 'texto': 'Expulsión de inmigrantes en situación irregular y delincuentes reincidentes',
         'prueba': 'inmediata expulsión de los inmigrantes ilegales'},
        {'plazo': 'Inmediato', 'texto': 'Devolución de menores extranjeros no acompañados con sus familias',
         'prueba': 'devolución inmediata de MENAs'},
    ],
    'orden_plazos': ['Inmediato'],
    'deroga': {
        'legislación que margina el español': 'Legislación que margina el español en las aulas',
        'Ley de igualdad, ley LGTBI': 'Ley de igualdad y ley LGTBI de Galicia',
        'derogar todas las leyes lingüísticas aprobadas por el PP': 'Leyes lingüísticas aprobadas por el PP',
        'como la de Bienestar Animal': 'Ley de Bienestar Animal y leyes que criminalizan al sector primario',
    },
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
