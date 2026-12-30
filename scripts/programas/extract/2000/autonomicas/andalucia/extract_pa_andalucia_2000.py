"""Extrae el Programa de Gobierno 2000–2004 del Partido Andalucista (Andaluzas 12M 2000, 177 páginas).

El PDF original de la Universidad de Almería (Archivo Histórico del PA, hdl:10835/9953, 17,38 MiB)
es un escaneo sin capa de texto. El texto procede de Windows OCR (es-ES, 180 dpi) guardado en
`scripts/data/2000/autonomicas/andalucia/pa-ocr.txt`.

8 grandes bloques (A–H, páginas 5–177 del PDF). Se extrae la lista de propuestas con guion/viñeta
o numeración de cada bloque.

Uso: python scripts/programas/extract_pa_andalucia_2000.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
from pathlib import Path
from prog_lib import ejecutar, unir

OCR_TXT = Path(__file__).resolve().parent.parent / 'data' / '2000' / 'autonomicas' / 'andalucia' / 'pa-ocr.txt'

BLOQUES = [
    (5, 'Apostando por una mayor autonomía'),
    (23, 'Apostando por el empleo'),
    (34, 'Apostando por la educación y la cultura andaluza'),
    (53, 'Apostando por la salud de nuestra gente'),
    (63, 'Apostando por la construcción de Andalucía'),
    (85, 'Apostando por nuestra gente'),
    (148, 'Apostando por los sectores productivos'),
    (171, 'Apostando por un futuro solidario'),
]


def limpiar_ocr(texto):
    texto = re.sub(r'\bEI\b', 'El', texto)
    texto = re.sub(r'\beI\b', 'el', texto)
    texto = re.sub(r'\baI\b', 'al', texto)
    texto = re.sub(r'\bdeI\b', 'del', texto)
    texto = re.sub(r'\s+', ' ', texto).strip()
    return texto


def leer_paginas_ocr():
    raw = OCR_TXT.read_text(encoding='utf-8')
    paginas = {}
    cur = 0
    for parte in re.split(r'=== PAG (\d+) ===\n', raw):
        if not parte.strip():
            continue
        if parte.isdigit():
            cur = int(parte)
            continue
        paginas[cur] = [l.strip() for l in parte.splitlines() if l.strip()]
    return paginas


def bloque_de(pagina):
    b_idx = 1
    for i, (pag_ini, _) in enumerate(BLOQUES, 1):
        if pagina >= pag_ini:
            b_idx = i
    return b_idx


def es_ruido(linea):
    if re.fullmatch(r'[-–—\s]*\d{1,3}[-–—\s]*', linea):
        return True
    if 'ELECCIONES ANDALUZAS 2000' in linea.upper():
        return True
    return False


def presentacion(_doc):
    paginas = leer_paginas_ocr()
    lineas = [l for l in paginas.get(5, []) if not es_ruido(l) and len(l) > 20]
    return limpiar_ocr(unir(lineas[:14]))


def parse(_doc):
    paginas = leer_paginas_ocr()
    apartados = [{'titulo': tit, 'pagina': pag} for pag, tit in BLOQUES]
    puntos = []
    actual = None

    for numero in range(5, 178):
        b_idx = bloque_de(numero)
        if actual and actual['apartado'] != b_idx:
            actual = None
        for linea in paginas.get(numero, []):
            if es_ruido(linea):
                continue
            if re.match(r'^[A-H]\.\d', linea):
                actual = None
                continue
            m_bul = re.match(r'^[-–—•·*o■]\s+(.+)$', linea)
            m_num = re.match(r'^(\d{1,2})\s*[.\-)\]]+\s+([A-ZÁÉÍÓÚÑ].+)$', linea)
            if m_bul and len(m_bul.group(1)) >= 12:
                actual = {'apartado': b_idx, 'pagina': numero, 'piezas': [limpiar_ocr(m_bul.group(1))]}
                puntos.append(actual)
                continue
            if m_num and len(m_num.group(2)) >= 18:
                actual = {'apartado': b_idx, 'pagina': numero, 'piezas': [limpiar_ocr(m_num.group(2))]}
                puntos.append(actual)
                continue
            if actual is not None:
                if len(actual['piezas']) >= 10:
                    actual = None
                else:
                    actual['piezas'].append(limpiar_ocr(linea))

    limpios = []
    for p in puntos:
        txt = limpiar_ocr(unir(p['piezas']))
        if len(txt) < 25:
            continue
        limpios.append({'apartado': p['apartado'], 'pagina': p['pagina'], 'piezas': [txt]})

    usados = sorted({p['apartado'] for p in limpios})
    mapa = {viejo: nuevo for nuevo, viejo in enumerate(usados, 1)}
    apartados = [apartados[v - 1] for v in usados]
    for p in limpios:
        p['apartado'] = mapa[p['apartado']]
    return apartados, limpios


CFG = {
    'id': 'pa', 'partido': 'Partido Andalucista', 'siglas': 'PA',
    'comunidad': 'Andalucía',
    'color': '#008c45', 'claro': '#b2dfc6',
    'programa': 'Programa de Gobierno 2000–2004',
    'subtitulo': 'Programa electoral del Partido Andalucista para las elecciones al Parlamento de Andalucía del 12 de marzo de 2000',
    'elecciones': 'Elecciones al Parlamento de Andalucía · 12 de marzo de 2000',
    'pdf': '/programas/pa-andaluzas-2000.pdf', 'paginas': 177, 'fecha': '2000-02-04',
    'fuente': 'https://hdl.handle.net/10835/9953',
    'unidad': 'propuesta', 'presentacion': presentacion,
    'presentacion_titulo': 'Presentación',
    'observaciones': [
        'Documento aprobado por la Comisión Ejecutiva Nacional del PA el 4 de febrero de 2000 (Universidad de Almería, Archivo Histórico del PA, hdl:10835/9953, 17,38 MiB).',
        'El PDF original es un escaneo sin capa de texto leído mediante Windows OCR (es-ES, 180 dpi). Puede conservar erratas puntuales de OCR; para citar prevalece el PDF.',
        'Recoge las propuestas encabezadas por viñeta, guion o numeración en los 8 grandes bloques (A–H).',
    ],
    'categorias': {
        1: 'territorio', 2: 'empleo', 3: 'educacion', 4: 'sanidad',
        5: 'infraestructuras', 6: 'social', 7: 'innovacion', 8: 'exterior',
    },
    'excepciones': {},
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
