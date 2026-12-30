"""Extrae el Programa Marco 28M 2023 de Podemos (elecciones autonómicas y municipales, 42 páginas).

Maquetación del PDF (Adobe InDesign, tipografía PP Neue Montreal):
- Páginas 5 y 6: introducción.
- Páginas 7 a 41: 15 bloques temáticos (`PPNeueMontreal-SemiBold` 14 pt morado `0xa787f6`).
- En 13 bloques las propuestas van encabezadas por viñeta `•` (con subpuntos `⮡` anexados a su propuesta principal);
  los bloques 10 («Transporte público gratuito y movilidad sostenible», p. 28) y 13 («España vaciada y España
  superpoblada», pp. 36-37) exponen sus medidas en un único bloque narrativo que se recoge como propuesta propia
  (94 propuestas en total). Cabeceras (`Programa marco 28M`, y < 35) y números de página (y > 545) se omiten.

Uso: python scripts/programas/extract_podemos_municipales_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

TOTAL = 94


def lineas_pag(pagina):
    filas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = sorted(l['spans'], key=lambda x: x['bbox'][0])
            txt = ''.join(x['text'] for x in s).replace('\xad', '').replace('\u2009', ' ').strip()
            if not txt or l['bbox'][1] < 35 or l['bbox'][1] > 545:
                continue
            filas.append({
                'y': l['bbox'][1], 'x': l['bbox'][0],
                'tamano': round(s[0]['size'], 1), 'color': s[0]['color'],
                'fuente': s[0]['font'], 'texto': txt,
            })
    filas.sort(key=lambda f: (round(f['y'] / 2), f['x']))
    return filas


def presentacion(doc):
    piezas = []
    for numero in (5, 6):
        for f in lineas_pag(doc[numero - 1]):
            if f['tamano'] == 10.5:
                piezas.append(f['texto'])
    return unir(piezas)


def parse(doc):
    apartados, puntos, actual = [], [], None
    narrativos = {}  # apartado_idx -> [piezas] para bloques sin viñetas (p.28 y p.36-37)
    for numero in range(7, len(doc) + 1):
        for f in lineas_pag(doc[numero - 1]):
            t = f['texto']
            if f['tamano'] >= 19.0:
                actual = None
                continue
            if f['tamano'] == 14.0 and f['color'] == 0xa787f6:
                if apartados and apartados[-1]['pagina'] == numero and not any(p['apartado'] == len(apartados) for p in puntos) and len(apartados) not in narrativos:
                    apartados[-1]['titulo'] += ' ' + t
                else:
                    apartados.append({'titulo': t, 'pagina': numero})
                actual = None
                continue
            if not apartados:
                continue
            if t.startswith('•'):
                cuerpo = re.sub(r'^•\s*', '', t)
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [cuerpo]}
                puntos.append(actual)
            elif actual is not None and f['tamano'] == 10.5:
                actual['piezas'].append(t.lstrip('\u2ba1').strip())
            elif actual is None and f['tamano'] == 10.5:
                narrativos.setdefault(len(apartados), {'pagina': numero, 'piezas': []})['piezas'].append(t)

    # Para los bloques sin viñetas (10 y 13), insertar su texto narrativo en su posición
    usados = {p['apartado'] for p in puntos}
    final = []
    for idx in range(1, len(apartados) + 1):
        if idx in usados:
            final.extend(p for p in puntos if p['apartado'] == idx)
        elif idx in narrativos:
            final.append({'apartado': idx, 'pagina': narrativos[idx]['pagina'], 'piezas': narrativos[idx]['piezas']})
    return apartados, final


CFG = {
    'id': 'podemos', 'partido': 'Podemos', 'siglas': 'Podemos',
    'color': '#7a2c85', 'claro': '#dec6e1',
    'programa': 'Programa Marco 28M 2023',
    'subtitulo': 'Programa marco de Podemos para las elecciones autonómicas, municipales, insulares y forales del 28 de mayo de 2023',
    'elecciones': 'Elecciones municipales · 28 de mayo de 2023',
    'pdf': '/programas/podemos-programa-marco-28m-2023.pdf', 'paginas': 42, 'fecha': '2023-05-04',
    'fuente': 'https://podemos.info/wp-content/uploads/2023/05/Podemos_programa_marco_28M_interactivo.pdf',
    'total': TOTAL, 'unidad': 'propuesta', 'presentacion': presentacion,
    'presentacion_titulo': 'Introducción',
    'retoques_titulos': {'lgtbi': 'LGTBI', 'españa': 'España'},
    'observaciones': [
        'Programa marco conjunto de Podemos para las elecciones municipales, autonómicas, insulares y forales del 28 de mayo de 2023.',
        'Los bloques de Transporte público gratuito (página 28) y España vaciada (páginas 36-37) no usan viñetas y se incorporan como propuestas completas junto a las 92 viñetas del resto de capítulos.',
    ],
    'categorias': {
        1: 'sanidad', 2: 'educacion', 3: 'social', 4: 'social',
        5: 'vivienda', 6: 'social', 7: 'social', 8: 'seguridad',
        9: 'familia', 10: 'infraestructuras', 11: 'empleo', 12: 'energia',
        13: 'rural', 14: 'administracion', 15: 'fiscalidad',
    },
    'excepciones': {},
    'cifras': [
        {'valor': '25 % / 400 €', 'unidad': 'Atención Primaria',
         'texto': 'destinar el 25 % del gasto sanitario a Atención Primaria con al menos 400 euros por habitante y año',
         'contexto': 'al menos, 400 euros por habitante y por año'},
        {'valor': '700 € / 1.400 €', 'unidad': 'Renta Garantizada',
         'texto': 'renta garantizada de 700 euros mensuales para una persona sola y 1.400 euros para dos adultos y dos menores',
         'contexto': 'Una persona sola recibiría 700 euros'},
        {'valor': '100 €', 'unidad': 'por menor',
         'texto': 'complemento de 100 euros adicionales por cada niño o niña en el hogar desde los 0 hasta los 18 años',
         'contexto': 'se otorgarán 100 euros adicionales'},
    ],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
