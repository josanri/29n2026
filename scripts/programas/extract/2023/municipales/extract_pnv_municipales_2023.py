"""Extrae el Programa Marco de EAJ-PNV para las Elecciones Municipales y Juntas Generales 2023-2027 (56 páginas).

Maquetación del PDF (Adobe InDesign, tipografía AnguitaSans y BebasNeuePro):
- Páginas 4-5 y 8-9: presentación y visión sobre los municipios y las instituciones forales.
- Páginas 13 a 55: 8 bloques («1. Pueblos, ciudades y territorios...» en `AnguitaSans-Medium` 48 pt + 36 pt verde).
- Cada bloque agrupa compromisos concretos encabezados por título propio en `AnguitaSans-Bold` 14 pt negro
  (48 compromisos en total) seguidos de su desarrollo en `BebasNeuePro-Book` 12 pt. Números de página (y > 540)
  y ligaduras separadas (`ﬁ `, `ﬂ `) se limpian.

Uso: python scripts/programas/extract_pnv_municipales_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

TOTAL = 48


def limpiar_ligaduras(s):
    return s.replace('\ufb01 ', 'fi').replace('\ufb02 ', 'fl').replace('\ufb01', 'fi').replace('\ufb02', 'fl')


def lineas_pag(pagina):
    filas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = sorted(l['spans'], key=lambda x: x['bbox'][0])
            txt = limpiar_ligaduras(''.join(x['text'] for x in s)).replace('\xad', '').strip()
            if not txt or l['bbox'][1] > 540:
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
    for numero in (4, 5, 8, 9):
        for f in lineas_pag(doc[numero - 1]):
            if f['tamano'] == 12.0 and f['color'] == 0x231f20:
                piezas.append(f['texto'])
    return unir(piezas)


def parse(doc):
    apartados, puntos, actual = [], [], None
    for numero in range(13, len(doc) + 1):
        for f in lineas_pag(doc[numero - 1]):
            t = f['texto']
            if f['tamano'] == 48.0 and re.match(r'^\d+\.', t):
                apartados.append({'titulo': re.sub(r'^\d+\.\s*', '', t), 'pagina': numero})
                actual = None
                continue
            if f['tamano'] == 36.0 and apartados and apartados[-1]['pagina'] == numero:
                apartados[-1]['titulo'] += ' ' + t
                continue
            if f['tamano'] == 36.0:
                # Portadilla de cierre («Nuestras candidatas y candidatos»)
                actual = None
                break
            if f['tamano'] == 14.0 and 'Bold' in f['fuente'] and apartados:
                if actual is not None and not actual['piezas']:
                    actual['titulo'] += ' ' + t
                else:
                    actual = {'apartado': len(apartados), 'pagina': numero, 'titulo': t, 'piezas': []}
                    puntos.append(actual)
            elif f['tamano'] == 12.0 and actual is not None:
                actual['piezas'].append(t)

    limpios = []
    for p in puntos:
        limpios.append({
            'apartado': p['apartado'], 'pagina': p['pagina'],
            'titulo': p['titulo'], 'texto': unir(p['piezas']),
        })
    return apartados, limpios


CFG = {
    'id': 'pnv', 'partido': 'EAJ-PNV', 'siglas': 'EAJ-PNV', 'comunidad': 'País Vasco',
    'color': '#2e8b57', 'claro': '#c7e5d4',
    'programa': 'Aurrera, batera! · Programa Marco 2023–2027',
    'subtitulo': 'Programa electoral de EAJ-PNV para las elecciones municipales y a Juntas Generales del 28 de mayo de 2023',
    'elecciones': 'Elecciones municipales · 28 de mayo de 2023',
    'pdf': '/programas/pnv-aurrera-batera-municipales-2023.pdf', 'paginas': 56, 'fecha': '2023-05-10',
    'fuente': 'https://www.eaj-pnv.eus/es/adjuntos-documentos/20796/pdf/programa-electoral-28-m',
    'total': TOTAL, 'unidad': 'compromiso', 'presentacion': presentacion,
    'presentacion_titulo': 'Cuatro años ilusionantes y decisivos',
    'retoques_titulos': {'euskadi': 'Euskadi'},
    'observaciones': [
        'Programa marco conjunto de EAJ-PNV para las elecciones municipales y a Juntas Generales del 28 de mayo de 2023.',
        'Cada compromiso conserva su título propio destacado en los ocho bloques del programa; las introducciones de bloque y el epílogo de candidaturas no se cuentan como medidas.',
    ],
    'categorias': {
        1: 'empleo', 2: 'energia', 3: 'social', 4: 'social',
        5: 'identidad', 6: 'seguridad', 7: 'administracion', 8: 'territorio',
    },
    'excepciones': {},
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
