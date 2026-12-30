"""Extrae el programa del BNG para las elecciones al Parlamento Europeo (13J 1999, 32 páginas, en gallego).

Maquetación del PDF (Helvetica Condensed 8,1 pt):
- Páginas 4 a 5: «I. Galiza ante a Unión Europea» (presentación).
- Páginas 6 a 32: 2 bloques (`II. Propostas institucionais` y `III. Propostas económicas e sociais`, `13,5 pt`
  negrita) divididos en 17 apartados numerados (`9,0 pt` negrita) y subapartados temáticos (`8,1 pt` negrita en
  política agraria y pesquera).

Uso: python scripts/programas/extract_bng_eu_1999.py <pdf> <salida.json> [--depurar <volcado.txt>]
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


def filas_pag(pagina):
    filas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = sorted(l['spans'], key=lambda x: x['bbox'][0])
            txt = ''.join(x['text'] for x in s).strip()
            if not txt or l['bbox'][1] < 48 or l['bbox'][1] > 575:
                continue
            if round(s[0]['size'], 1) < 7.0 or s[0]['color'] != 0x6106a:
                continue
            filas.append((l['bbox'][1], round(s[0]['size'], 1), 'Bold' in s[0]['font'], txt))
    filas.sort()
    return filas


def presentacion(doc):
    piezas = []
    for numero in (4, 5):
        for _, sz, bold, t in filas_pag(doc[numero - 1]):
            if not bold and sz == 8.1:
                piezas.append(t)
    return unir(piezas)


def parse(doc):
    apartados, nodos, actual = [], [], None
    for numero in range(6, len(doc) + 1):
        for _, sz, bold, t in filas_pag(doc[numero - 1]):
            if bold and sz == 13.5:
                titulo = re.sub(r'^[IVX]+\.\s*', '', t).strip()
                apartados.append({'titulo': titulo, 'pagina': numero})
                actual = None
                continue
            if not apartados:
                continue
            if bold and sz == 9.0 and re.match(r'^\d+\.\s+', t):
                tit = re.sub(r'^\d+\.\s+', '', t).strip().rstrip('.')
                actual = {'apartado': len(apartados), 'pagina': numero, 'titulo': tit, 'nivel': 1, 'piezas': []}
                nodos.append(actual)
                continue
            if bold and sz == 8.1 and len(t) < 85:
                tit = t.strip().rstrip('.')
                actual = {'apartado': len(apartados), 'pagina': numero, 'titulo': tit, 'nivel': 2, 'piezas': []}
                nodos.append(actual)
                continue
            if actual is not None and sz == 8.1 and not bold:
                actual['piezas'].append(t)

    puntos = []
    for n in nodos:
        texto = unir(n['piezas'])
        if texto:
            puntos.append({
                'apartado': n['apartado'], 'pagina': n['pagina'],
                'titulo': n['titulo'], 'texto': texto,
            })
    return apartados, puntos


CFG = {
    'id': 'bng', 'partido': 'Bloque Nacionalista Galego', 'siglas': 'BNG',
    'color': '#5bb5e6', 'claro': '#cce8f8',
    'programa': 'Eleccións Europeas 1999',
    'subtitulo': 'Programa electoral do BNG para as eleccións ao Parlamento Europeo do 13 de xuño de 1999',
    'elecciones': 'Elecciones al Parlamento Europeo · 13 de junio de 1999',
    'pdf': '/programas/bng-europeas-1999.pdf', 'paginas': 32, 'fecha': '1999-06-01',
    'fuente': 'https://www.bng.gal/media/bnggaliza/files/2025/02/10/europeas_1999.pdf',
    'total': 28, 'unidad': 'medida', 'presentacion': presentacion,
    'presentacion_titulo': 'Galiza ante a Unión Europea',
    'retoques_titulos': {},
    'observaciones': [
        'Recoge los apartados y subapartados programáticos del documento oficial del BNG en gallego (original) para las elecciones europeas del 13J de 1999.',
    ],
    'categorias': {1: 'territorio', 2: 'empleo'},
    'excepciones': {},
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
