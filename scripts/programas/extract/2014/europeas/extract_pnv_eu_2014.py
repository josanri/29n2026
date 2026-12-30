"""Extrae «Más Euskadi, otra Europa», el programa de EAJ-PNV para las europeas (25M 2014, 46 páginas).

Maquetación del PDF (Minion Pro / Frutiger Condensed):
- Páginas 5 a 12: Introducción y consideraciones generales.
- Páginas 14 a 40: 16 capítulos sectoriales (`Frutiger-BlackCn` 18 pt coral `0xf69679`: `1.- ECONOMÍA` a
  `16.- DIMENSIÓN EXTERIOR Y LIBERTADES PÚBLICAS`), cada uno con sus compromisos numerados (`1.` / `1.-` a `x~70.9`)
  o con viñeta (`•` en el capítulo 15, Arco Atlántico).

Uso: python scripts/programas/extract_pnv_eu_2014.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
            txt = ''.join(x['text'] for x in s).replace('\x07', '').strip()
            if not txt or l['bbox'][1] < 70 or l['bbox'][1] > 815:
                continue
            filas.append((l['bbox'][1], l['bbox'][0], round(s[0]['size'], 1), s[0]['color'], s[0]['font'], txt))
    filas.sort(key=lambda r: (r[0], r[1]))
    return filas


def presentacion(doc):
    piezas = []
    for numero in range(6, 12):
        for _, _, sz, col, fn, t in filas_pag(doc[numero - 1]):
            if sz == 12.0 and col == 0x231f20 and 'Minion' in fn:
                piezas.append(t)
    return unir(piezas)


def parse(doc):
    apartados, puntos, actual = [], [], None
    en_compromisos = False
    for numero in range(14, 41):
        for y, x, sz, col, fn, t in filas_pag(doc[numero - 1]):
            if sz == 18.0 and 'Black' in fn:
                m = re.match(r'^(\d+)\.?\-?\s*(.*)', t)
                if m and (not apartados or int(m.group(1)) == len(apartados) + 1):
                    apartados.append({'titulo': m.group(2).strip(), 'pagina': numero})
                elif apartados and apartados[-1]['pagina'] == numero:
                    apartados[-1]['titulo'] = (apartados[-1]['titulo'] + ' ' + t).strip()
                actual = None
                en_compromisos = False
                continue
            if not apartados:
                continue
            # Línea verde «EAJ-PNV... se compromete a:» o «propone» abre la lista de compromisos
            if col == 0xa650 and sz == 12.0:
                en_compromisos = True
                actual = None
                continue
            # Capítulo 15 (Arco Atlántico) usa viñetas `•` directamente
            if t.startswith('•') and x >= 68 and (en_compromisos or len(apartados) == 15):
                cuerpo = t.lstrip('• \t').strip()
                if cuerpo:
                    cuerpo = cuerpo[0].upper() + cuerpo[1:]
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [cuerpo]}
                puntos.append(actual)
                continue
            m = re.match(r'^(\d+)\.-?\s+(.*)', t)
            if sz == 12.0 and x >= 68 and m:
                en_compromisos = True
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [m.group(2).strip()]}
                puntos.append(actual)
                continue
            if actual is not None and sz == 12.0 and col == 0x231f20:
                if x < 68:
                    actual = None
                else:
                    actual['piezas'].append(t)

    return apartados, puntos


CFG = {
    'id': 'pnv', 'partido': 'EAJ-PNV', 'siglas': 'EAJ-PNV',
    'resultados': ['CEU'],
    'color': '#00833e', 'claro': '#a6dfc0',
    'programa': 'Más Euskadi, otra Europa',
    'subtitulo': 'Programa electoral de EAJ-PNV para las elecciones al Parlamento Europeo del 25 de mayo de 2014 (Coalición por Europa)',
    'elecciones': 'Elecciones al Parlamento Europeo · 25 de mayo de 2014',
    'pdf': '/programas/pnv-mas-euskadi-otra-europa-2014.pdf', 'paginas': 46, 'fecha': '2014-05-01',
    'fuente': 'https://www.eaj-pnv.eus/es/adjuntos-documentos/16333/pdf/mas-euskadi-otra-europa',
    'total': 136, 'unidad': 'compromiso', 'presentacion': presentacion,
    'presentacion_titulo': 'Introducción: consideraciones generales',
    'retoques_titulos': {'Multiligüismo': 'Multilingüismo', 'multiligüismo': 'multilingüismo'},
    'observaciones': [
        'Recoge los compromisos sectoriales de los 16 capítulos de «Más Euskadi, otra Europa» de EAJ-PNV para el 25M de 2014 (concurrió en Coalición por Europa, CEU).',
    ],
    'categorias': {
        1: 'fiscalidad', 2: 'empleo', 3: 'empleo', 4: 'social', 5: 'empleo',
        6: 'empleo', 7: 'innovacion', 8: 'infraestructuras', 9: 'educacion', 10: 'energia',
        11: 'rural', 12: 'identidad', 13: 'identidad', 14: 'social', 15: 'infraestructuras',
        16: 'exterior',
    },
    'excepciones': {},
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
