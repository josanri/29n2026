"""Extrae el programa del Partido Andalucista para las elecciones generales (29O 1989, 64 páginas).

El PDF original de la Universidad de Almería (Archivo Histórico del PA, hdl:10835/9065) es un
escaneo sin capa de texto. El texto procede de Windows OCR (es-ES, 200 dpi) guardado en
`scripts/data/1989/generales/pa-ocr.txt`.

16 capítulos (I a XVI, páginas 4–64); introducción en página 3.

Uso: python scripts/programas/extract_pa_1989.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

OCR_TXT = Path(__file__).resolve().parent.parent / 'data' / '1989' / 'generales' / 'pa-ocr.txt'

BLOQUES = [
    (4, 'Profundización de la democracia'),
    (6, 'La política económica'),
    (15, 'Política laboral y social'),
    (20, 'Política autonómica'),
    (22, 'Política exterior'),
    (28, 'Defensa'),
    (32, 'Seguridad ciudadana'),
    (36, 'Terrorismo'),
    (37, 'Justicia'),
    (44, 'Comunicación de masas'),
    (47, 'Administración pública'),
    (54, 'Política educativa'),
    (57, 'Política sanitaria'),
    (60, 'La emigración'),
    (61, 'La mujer'),
    (63, 'Política juvenil'),
]

VERBOS_PROPUESTA = re.compile(
    r'\b(proponemos|propone|aboga|defiende|defenderá|impulsará|promoverá|exige|reclama|'
    r'establecerá|creará|garantizará|asegurará|reformar|desarrollar|fomentar|lograr|'
    r'suprimir|reducir|incrementar|aumentar|ampliar|reconocer|arbitrar|dotar|construir|'
    r'elaborar|aprobar|implantar|poner en marcha|mejorar|equiparar)\b',
    re.I,
)


def limpiar_ocr(texto):
    texto = re.sub(r'\bEI\b', 'El', texto)
    texto = re.sub(r'\beI\b', 'el', texto)
    texto = re.sub(r'\baI\b', 'al', texto)
    texto = re.sub(r'\bdeI\b', 'del', texto)
    texto = re.sub(r'\b([a-záéíóúñ]+)I\b', r'\1l', texto)
    texto = re.sub(r'1\.(9\d\d)', r'1\1', texto)
    texto = re.sub(r'\s+', ' ', texto).strip()
    return texto


def leer_paginas_ocr():
    raw = OCR_TXT.read_text(encoding='utf-8')
    paginas = {}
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


def es_pie_o_cabecera(linea):
    if re.fullmatch(r'[-–—\s]*\d{1,2}[-–—\s]*', linea):
        return True
    if linea.upper().strip() in ('PARTIDO', 'ANDALUCISTA', 'PARTIDO ANDALUCISTA'):
        return True
    return False


def es_cabecera_capitulo(linea):
    up = linea.upper()
    if re.match(r'^(I|II|III|IV|V|VI|VII|VIII|IX|X|XI|XII|XIII|XIV|XV|XVI|1|11|111)\.?\s+(PROFUNDIZACION|LA POLITICA ECONOMICA|POLITICA LABORAL|POLITICA AUTONOMICA|POLITICA EXTERIOR|DEFENSA|SEGURIDAD CIUDADANA|TERRORISMO|JUSTICIA|COMUNICACION DE MASAS|ADMINISTRACION PUBLICA|POLITICA EDUCATIVA|POLITICA SANITARIA|LA EMIGRACION|LA MUJER|POLITICA JUVENIL)', up):
        return True
    return False


def presentacion(_doc):
    paginas = leer_paginas_ocr()
    lineas = [l for l in paginas.get(3, []) if not es_pie_o_cabecera(l) and l.upper() != 'INTRODUCCION']
    return limpiar_ocr(unir(lineas))


def parse(_doc):
    paginas = leer_paginas_ocr()
    apartados = [{'titulo': tit, 'pagina': pag} for pag, tit in BLOQUES]
    puntos = []
    actual = None
    en_numerados = False

    for numero in range(4, 65):
        b_idx = bloque_de(numero)
        if actual and actual['apartado'] != b_idx:
            actual = None
            en_numerados = False
        for linea in paginas.get(numero, []):
            if es_pie_o_cabecera(linea):
                continue
            if es_cabecera_capitulo(linea):
                actual = None
                en_numerados = False
                continue
            m_num = re.match(r'^(\d{1,2})\s*\.\s*[-–—]\s*(.+)$', linea)
            m_gui = re.match(r'^[-–—•·]\s+(.+)$', linea)
            if m_num:
                en_numerados = True
                actual = {'apartado': b_idx, 'pagina': numero, 'piezas': [limpiar_ocr(m_num.group(2))]}
                puntos.append(actual)
                continue
            if m_gui and len(m_gui.group(1)) > 15:
                actual = {'apartado': b_idx, 'pagina': numero, 'piezas': [limpiar_ocr(m_gui.group(1))]}
                puntos.append(actual)
                continue
            if actual is not None:
                # Si estamos en bloque sin numeración y parece inicio de oración de compromiso larga tras punto
                if len(actual['piezas']) >= 8 and not en_numerados and actual['piezas'][-1].endswith('.'):
                    actual = None
                else:
                    actual['piezas'].append(limpiar_ocr(linea))
                    continue
            if not en_numerados and len(linea) > 35 and VERBOS_PROPUESTA.search(linea):
                actual = {'apartado': b_idx, 'pagina': numero, 'piezas': [limpiar_ocr(linea)]}
                puntos.append(actual)

    # Limpieza de piezas y poda de bloques vacíos si hubiera
    puntos_limpios = []
    for p in puntos:
        txt = limpiar_ocr(unir(p['piezas']))
        if len(txt) < 25:
            continue
        puntos_limpios.append({'apartado': p['apartado'], 'pagina': p['pagina'], 'piezas': [txt]})

    usados = sorted({p['apartado'] for p in puntos_limpios})
    mapa = {viejo: nuevo for nuevo, viejo in enumerate(usados, 1)}
    apartados = [apartados[v - 1] for v in usados]
    for p in puntos_limpios:
        p['apartado'] = mapa[p['apartado']]
    return apartados, puntos_limpios


CFG = {
    'id': 'pa', 'partido': 'Partido Andalucista', 'siglas': 'PA',
    'color': '#008c45', 'claro': '#b2dfc6',
    'programa': 'Programa Electoral 1989',
    'subtitulo': 'Programa electoral del Partido Andalucista para las elecciones generales del 29 de octubre de 1989',
    'elecciones': 'Elecciones generales · 29 de octubre de 1989',
    'pdf': '/programas/pa-programa-29o-1989.pdf', 'paginas': 64, 'fecha': '1989-10-01',
    'fuente': 'https://repositorio.ual.es/server/api/core/bitstreams/d4c90db9-7de5-49e2-9424-2b36cabea2b7/content',
    'unidad': 'propuesta', 'presentacion': presentacion,
    'presentacion_titulo': 'Introducción',
    'observaciones': [
        'El PDF original de la Universidad de Almería (Archivo Histórico del PA, hdl:10835/9065, 21,0 MiB → 7,5 MiB optimizado) es un escaneo sin capa de texto leído mediante Windows OCR (es-ES, 200 dpi). Puede conservar erratas puntuales de OCR; para citar prevalece el PDF.',
        'Estructura en 16 capítulos (I–XVI): recoge los puntos numerados y párrafos programáticos con compromiso explícito en cada capítulo.',
    ],
    'categorias': {
        1: 'democracia', 2: 'innovacion', 3: 'empleo', 4: 'territorio',
        5: 'exterior', 6: 'defensa', 7: 'seguridad', 8: 'seguridad',
        9: 'justicia', 10: 'identidad', 11: 'administracion', 12: 'educacion',
        13: 'sanidad', 14: 'inmigracion', 15: 'social', 16: 'social',
    },
    'excepciones': {},
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
