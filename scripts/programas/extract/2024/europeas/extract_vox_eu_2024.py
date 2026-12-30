"""Extrae el programa de VOX para las elecciones al Parlamento Europeo (9J 2024, 4 páginas).

Maquetación del PDF (Adobe InDesign, tipografía Interstate Condensed):
- Página 1: portada («Programa Electoral Europeas 2024»).
- Páginas 2 y 3: 10 compromisos numerados («1.» a «10.» en `InterstateCondensed-Bold` 12 pt verde `0x80b463`)
  con su texto íntegro en `InterstateCondensed-Ligh/Bold` 10 pt.

Uso: python scripts/programas/extract_vox_eu_2024.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

TOTAL = 10


def parse(doc):
    apartados = [{'titulo': 'Diez compromisos para Europa', 'pagina': 2}]
    puntos, actual = [], None
    for numero in (2, 3):
        filas = []
        for b in doc[numero - 1].get_text('dict')['blocks']:
            for l in b.get('lines', []):
                s = sorted(l['spans'], key=lambda x: x['bbox'][0])
                txt = ''.join(x['text'] for x in s).strip()
                if not txt or l['bbox'][0] < 65:
                    continue
                filas.append((l['bbox'][1], round(s[0]['size'], 1), s[0]['color'], txt))
        filas.sort()
        for y, sz, col, t in filas:
            if sz == 12.0 and col == 0x80b463:
                m = re.match(r'^(\d+)\.\s*(.*)', t)
                if m:
                    actual = {'apartado': 1, 'pagina': numero, 'titulo': m.group(2), 'piezas': []}
                    puntos.append(actual)
                elif actual is not None and not actual['piezas']:
                    actual['titulo'] += ' ' + t
            elif sz == 10.0 and actual is not None:
                actual['piezas'].append(t)

    limpios = [{'apartado': p['apartado'], 'pagina': p['pagina'], 'titulo': p['titulo'], 'texto': unir(p['piezas'])}
               for p in puntos]
    return apartados, limpios


CFG = {
    'id': 'vox', 'partido': 'VOX', 'siglas': 'VOX',
    'color': '#63be21', 'claro': '#c5eaa9',
    'programa': 'Programa Electoral Europeas 2024',
    'subtitulo': 'Diez compromisos de VOX para las elecciones al Parlamento Europeo del 9 de junio de 2024',
    'elecciones': 'Elecciones al Parlamento Europeo · 9 de junio de 2024',
    'pdf': '/programas/vox-europeas-2024.pdf', 'paginas': 4, 'fecha': '2024-05-22',
    'fuente': 'https://www.voxespana.es/wp-content/uploads/2024/05/Programa_EUROPEAS-3.pdf',
    'total': TOTAL, 'unidad': 'medida', 'presentacion': lambda _d: '',
    'presentacion_titulo': 'Programa Electoral Europeas 2024',
    'observaciones': [
        'Folleto programático oficial de 4 páginas con los diez ejes de VOX para el 9J de 2024.',
    ],
    'categorias': {1: 'exterior'},
    'excepciones': {
        'energia': [2, 5],
        'inmigracion': [3],
        'rural': [4, 8],
        'familia': [6],
    },
    'cifras': [],
    'plazos': [
        {'plazo': 'De inmediato', 'texto': 'Expulsión inmediata de los inmigrantes ilegales y despliegue de Frontex en la frontera sur',
         'prueba': 'la expulsión inmediata de los inmigrantes'},
    ],
    'orden_plazos': ['De inmediato'],
    'deroga': {
        'Derogaremos el Pacto Verde Europeo': 'Pacto Verde Europeo y normas de la Agenda 2030',
    },
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
