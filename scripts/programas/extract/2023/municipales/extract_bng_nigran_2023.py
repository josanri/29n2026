"""Extrae el programa electoral del BNG de Nigrán para las elecciones municipales de 2023 (28M 2023, 9 páginas, en gallego).

Maquetación del PDF (RobotoSlab 12 pt, sin tipografías distintas para títulos):
- Página 1: portada. Página 2: texto de presentación «NIGRÁN MERECE MÁIS».
- Diez capítulos con encabezado `N. TÍTULO EN MAYÚSCULAS` (a veces sin espacio tras el punto: `8.XESTIÓN`).
- Cada párrafo de un capítulo es un compromiso y cuenta como una medida; un párrafo se separa del anterior por un hueco
  vertical mayor que el interlineado. Un párrafo que cruza de página se une si el anterior no termina en punto.
- Los números de página (y > 740) se omiten.

Uso: python scripts/programas/extract_bng_nigran_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
import unicodedata
from prog_lib import ejecutar, unir

PIE = 740
OMITIR = {'Apoio á dependencia e persoas maiores.', 'Nigrán, maio de 2023', 'Bloque Nacionalista Galego de Nigrán'}


def filas(pagina):
    res = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = sorted(l['spans'], key=lambda x: x['bbox'][0])
            t = ''.join(x['text'] for x in s).strip()
            if t and l['bbox'][1] < PIE:
                res.append({'y': l['bbox'][1], 'x': l['bbox'][0], 'x1': l['bbox'][2], 'texto': re.sub(r'\s+', ' ', unicodedata.normalize('NFC', t))})
    return sorted(res, key=lambda f: f['y'])


def presentacion(doc):
    piezas = [f['texto'] for f in filas(doc[1])]
    cuerpo = []
    for t in piezas[1:]:
        if re.match(r'^1\.\s*FUNCIONAMENTO', t):
            break
        cuerpo.append(t)
    return unir(cuerpo)


def parse(doc):
    apartados, puntos, actual, previo_y = [], [], None, None
    for numero in range(2, len(doc) + 1):
        previo_y, previo = None, None
        lineas = filas(doc[numero - 1])
        ancho = max(f['x1'] for f in lineas)
        for f in lineas:
            t = f['texto']
            m = re.match(r'^(\d+)\.\s*([A-ZÁÉÍÓÚÑ][A-ZÁÉÍÓÚÑ ,]+)$', t)
            if m and int(m.group(1)) == len(apartados) + 1:
                apartados.append({'titulo': m.group(2).strip(), 'pagina': numero})
                actual, previo_y, previo = None, f['y'], f
                continue
            if not apartados or t in OMITIR or t.startswith('Nigrán, maio'):
                previo_y, previo = f['y'], f
                continue
            hueco = previo_y is not None and (f['y'] - previo_y > 24 or (
                previo is not None and re.search(r'[.:]\s*$', previo['texto']) and previo['x1'] < ancho - 40))
            cruza = previo_y is None and actual is not None and not re.search(r'[.:;]$', actual['piezas'][-1])
            if actual is None or (hueco or (previo_y is None and not cruza)):
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [t]}
                puntos.append(actual)
            else:
                actual['piezas'].append(t)
            previo_y, previo = f['y'], f
    return apartados, puntos


CFG = {
    'id': 'bng', 'partido': 'Bloque Nacionalista Galego (Nigrán)', 'siglas': 'BNG', 'comunidad': 'Galicia',
    'color': '#5bb5e6', 'claro': '#d6ecf9',
    'programa': 'Nigrán merece máis',
    'subtitulo': 'Programa electoral municipal del BNG de Nigrán (Pontevedra), mayo de 2023',
    'elecciones': 'Elecciones municipales · 28 de mayo de 2023',
    'pdf': '/programas/bng-nigran-programa-municipais-2023.pdf', 'paginas': 9, 'fecha': '2023-05-22',
    'fuente': 'https://nigran.bng.gal/media/bngnigran/files/2023/05/23/PROGRAMA%20BNG%20MUNICIPAIS%202023.pdf',
    'total': None, 'unidad': 'medida', 'presentacion': presentacion, 'presentacion_titulo': 'Nigrán merece máis',
    'observaciones': [
        'Programa del BNG solo para el municipio de Nigrán (Pontevedra); está escrito en gallego y no se ha traducido.',
        'El PDF no numera las propuestas: cada párrafo de un capítulo cuenta como una medida.',
    ],
    'categorias': {1: 'administracion', 2: 'empleo', 3: 'educacion', 4: 'social', 5: 'familia', 6: 'social',
                   7: 'energia', 8: 'vivienda', 9: 'infraestructuras', 10: 'territorio'},
    'excepciones': {'identidad': [26, 27, 28], 'rural': [60]},
    'cifras': [], 'plazos': [], 'orden_plazos': [], 'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
