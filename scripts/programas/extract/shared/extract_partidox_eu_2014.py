"""Extrae el programa de Red Ciudadana Partido X para las elecciones al Parlamento Europeo de 2014 (51 páginas).

Maquetación del PDF:
- Páginas 1–9: portada, diagnóstico e índice.
- Páginas 10–17: Introducción, lugar en Europa, calendario legislativo (Esquema 2) y presentación de Democracia y Punto.
- Páginas 18–46: 4 grandes bloques programáticos:
  1. Democracia y Punto en la Unión Europea (pp. 18–21): 4 pilares.
  2. Medidas del Plan de Emergencia que afectan al marco europeo (pp. 22–33): 7 áreas (`#PYMEs`..`#MODELOPRODUCTIVO`).
  3. Principales fondos gestionados por la UE (p. 34): 6 fondos sectoriales.
  4. Emergencias concretas (pp. 35–46): 6 ámbitos (`CIENCIA`, `SOCIEDAD DE LA INFORMACIÓN`, `ENERGÍA`,
     `VIVIENDA`, `SANIDAD`, `EDUCACIÓN`).
- Páginas 47–50: «Aportaciones no incluidas y el porqué» (no son medidas).

Uso: python scripts/programas/extract_partidox_eu_2014.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
from prog_lib import columnas, ejecutar, limpiar, unir

TOTAL = 23

# Definición exacta de apartados por página/cabecera dentro de los bloques 1..4
B1_SUBS = [
    ('Transparencia en la gestión pública', 18),
    ('Poder Legislativo Ciudadano y Gobierno Bajo Control Ciudadano', 19),
    ('Referéndum Vinculante', 20),
    ('Derecho a Voto Real y Permanente', 21),
]
B2_SUBS = [
    ('#PYMEs', 22),
    ('#EMPLEO', 23),
    ('#BANCA', 24),
    ('#CORRUPCIÓNYFRAUDE*', 25),
    ('#DEUDA', 27),
    ('#CONTRIBUCIONES*', 28),
    ('#MODELOPRODUCTIVO', 32),
]
B3_SUBS = [
    ('#PYMEs', 34),
    ('EMPLEO', 34),
    ('BANCA', 34),
    ('I+D', 34),
    ('Agricultura y Pesca', 34),
    ('Infraestructuras, Energía y TICs', 34),
    ('Fondos regionales, FEDER', 34),
]
B4_SUBS = [
    ('CIENCIA', 35),
    ('SOCIEDAD DE LA INFORMACIÓN', 38),
    ('ENERGÍA', 41),
    ('VIVIENDA', 42),
    ('SANIDAD', 43),
    ('EDUCACIÓN', 45),
]


def texto_pagina_ordenado(page):
    filas = []
    for b in page.get_text('dict')['blocks']:
        if b.get('type') != 0:
            continue
        for l in b.get('lines', []):
            sp = sorted(l['spans'], key=lambda s: s['bbox'][0])
            txt = limpiar(''.join(s['text'] for s in sp))
            y = l['bbox'][1]
            if not txt or y <= 72 or txt in ('partidoX.org', 'Europa', 'Hoja de Ruta', 'Aportaciones'):
                continue
            filas.append({'y': y, 'x': l['bbox'][0], 'texto': txt, 'tamano': sp[0]['size']})
    return filas


def limpiar_capitular(texto):
    for mal, bien in (
        ('L a Red', 'La Red'),
        ('D esde la entrada', 'Desde la entrada'),
        ('P orque en Europa', 'Porque en Europa'),
        ('L as características', 'Las características'),
        ('E l presente documento', 'El presente documento'),
        ('E l papel de la Unión', 'El papel de la Unión'),
        ('L a Agenda Digital', 'La Agenda Digital'),
        ('D ebido al valor', 'Debido al valor'),
        ('E n la Red Ciudadana', 'En la Red Ciudadana'),
        ('E n la Unión Europea', 'En la Unión Europea'),
        ('L a educación y la formación', 'La educación y la formación'),
    ):
        texto = texto.replace(mal, bien)
    return texto


def presentacion(doc):
    piezas = []
    for pno in (10, 11, 12, 13, 17):
        for f in texto_pagina_ordenado(doc[pno - 1]):
            t = f['texto']
            if re.fullmatch(r'\d{1,2}', t):
                continue
            piezas.append(t)
    return limpiar_capitular(unir(piezas))


def parse(doc):
    apartados = [
        {'titulo': 'Democracia y Punto en la Unión Europea', 'pagina': 18},
        {'titulo': 'Medidas del Plan de Emergencia para salir de la crisis', 'pagina': 22},
        {'titulo': 'Principales fondos gestionados por la UE', 'pagina': 34},
        {'titulo': 'Emergencias concretas', 'pagina': 35},
    ]
    puntos = []

    # Bloque 1: pp. 18-21
    b1_hits = {t for t, _ in B1_SUBS}
    actual = None
    for pno in range(18, 22):
        for f in texto_pagina_ordenado(doc[pno - 1]):
            t = f['texto']
            if re.fullmatch(r'\d{1,2}', t) or t in ('DEMOCRACIA Y PUNTO', 'EN LA UNIÓN EUROPEA'):
                continue
            if t in b1_hits and round(f['tamano'], 1) >= 18.0:
                actual = {'apartado': 1, 'pagina': pno, 'titulo': t, 'piezas': []}
                puntos.append(actual)
                continue
            if actual is not None:
                actual['piezas'].append(t)

    # Bloque 2: pp. 22-33
    b2_hits = {t for t, _ in B2_SUBS}
    actual = None
    for pno in range(22, 34):
        for f in texto_pagina_ordenado(doc[pno - 1]):
            t = f['texto']
            if re.fullmatch(r'\d{1,2}', t):
                continue
            if t in b2_hits and round(f['tamano'], 1) >= 22.0:
                tit = t.rstrip('*').lstrip('#')
                mapa = {'CORRUPCIÓNYFRAUDE': 'Corrupción y fraude', 'MODELOPRODUCTIVO': 'Modelo productivo y presupuestos',
                        'PYMEs': 'PyMEs', 'EMPLEO': 'Empleo', 'BANCA': 'Banca', 'DEUDA': 'Deuda', 'CONTRIBUCIONES': 'Contribuciones'}
                actual = {'apartado': 2, 'pagina': pno, 'titulo': mapa.get(tit, tit), 'piezas': []}
                puntos.append(actual)
                continue
            if actual is not None:
                actual['piezas'].append(t)

    # Bloque 3: p. 34 (7 fondos)
    b3_hits = {t for t, _ in B3_SUBS}
    actual = None
    p34_filas = texto_pagina_ordenado(doc[33])
    idx = 0
    while idx < len(p34_filas):
        f = p34_filas[idx]
        t = f['texto']
        if re.fullmatch(r'\d{1,2}', t):
            idx += 1
            continue
        if idx + 1 < len(p34_filas) and round(f['tamano'], 1) >= 16.0 and round(p34_filas[idx + 1]['tamano'], 1) >= 16.0:
            comb = f"{t} {p34_filas[idx + 1]['texto']}"
            if comb in b3_hits:
                actual = {'apartado': 3, 'pagina': 34, 'titulo': comb.lstrip('#'), 'piezas': []}
                puntos.append(actual)
                idx += 2
                continue
        if t in b3_hits and round(f['tamano'], 1) >= 16.0:
            actual = {'apartado': 3, 'pagina': 34, 'titulo': t.lstrip('#'), 'piezas': []}
            puntos.append(actual)
            idx += 1
            continue
        if actual is not None:
            actual['piezas'].append(t)
        idx += 1

    # Bloque 4: pp. 35-46
    b4_hits = {t for t, _ in B4_SUBS}
    actual = None
    for pno in range(35, 47):
        for f in texto_pagina_ordenado(doc[pno - 1]):
            t = f['texto']
            if re.fullmatch(r'\d{1,2}', t) or t in ('EMERGENCIAS', 'CONCRETAS'):
                continue
            if t in b4_hits and round(f['tamano'], 1) >= 22.0:
                actual = {'apartado': 4, 'pagina': pno, 'titulo': t.title().replace('De La', 'de la'), 'piezas': []}
                puntos.append(actual)
                continue
            if actual is not None:
                actual['piezas'].append(t)

    for p in puntos:
        p['texto'] = limpiar_capitular(unir(p.pop('piezas')))

    return apartados, puntos


CFG = {
    'id': 'partidox',
    'partido': 'Partido X',
    'siglas': 'Partido X',
    'color': '#111827',
    'claro': '#d1d5db',
    'programa': 'Programa de Acción para el Parlamento Europeo',
    'subtitulo': 'Hoja de Ruta de la Red Ciudadana Partido X adaptada a Europa (25M 2014)',
    'elecciones': 'Elecciones al Parlamento Europeo · 25 de mayo de 2014',
    'pdf': '/programas/partidox-europeas-2014.pdf',
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/parlamento_europeo/2014/partidox_europeas2014.pdf',
    'fuenteNoOficial': True,
    'paginas': 51,
    'fecha': '2014-05-01',
    'total': 24,
    'unidad': 'apartado',
    'presentacion': presentacion,
    'presentacion_titulo': 'Introducción y lugar en Europa',
    'observaciones': [
        'Copia conservada en el archivo electoral de la Generalitat Valenciana (Argos).',
        'Recoge los 24 apartados programáticos de los cuatro bloques de la Hoja de Ruta adaptada a Europa (páginas 18 a 46 del PDF). Las páginas 47 a 50 recogen aportaciones ciudadanas no incluidas y su justificación.',
    ],
    'notaMetodo': (
        'El texto se extrae de la copia conservada en el archivo electoral de la Generalitat Valenciana (Argos, {pdf}): '
        '{n} apartados temáticos distribuidos en los 4 bloques de propuestas de la Hoja de Ruta (páginas 18 a 46). '
        'La categoría principal es una asignación editorial.'
    ),
    'categorias': {
        1: 'democracia',
        2: 'innovacion',
        3: 'innovacion',
        4: 'innovacion',
    },
    'excepciones': {
        'empleo': [6, 13],
        'fiscalidad': [7, 8, 9, 10],
        'rural': [16],
        'infraestructuras': [17],
        'territorio': [18],
        'energia': [21],
        'vivienda': [22],
        'sanidad': [23],
        'educacion': [24],
    },
    'cifras': [
        {
            'valor': '70.000 M€',
            'unidad': 'mínimo anual estimado en cuotas fiscales no ingresadas en España',
            'texto': 'Estimación del fraude fiscal y propuesta de lucha contra el fraude',
            'contexto': 'superan los 70.000 millones de euros',
        },
        {
            'valor': '3 %',
            'unidad': 'del PIB de la UE en I+D como objetivo para 2020',
            'texto': 'Inversión en ciencia e investigación en el horizonte 2020',
            'contexto': 'invertir el 3 % del Producto Interior Bruto',
        },
    ],
    'plazos': [
        {
            'plazo': '2015',
            'texto': 'Reforma normativa de las Iniciativas Ciudadanas Europeas prevista para 2015',
            'prueba': 'prevista para 2015',
        },
        {
            'plazo': '2020',
            'texto': 'Objetivos de Educación Europa 2020 (abandono escolar < 10 %, educación superior >= 40 %)',
            'prueba': 'objetivos marcados para 2020',
        },
    ],
    'orden_plazos': ['2015', '2020'],
    'deroga': {
        'Derogación de la reforma constitucional del Artículo 135': 'Reforma constitucional del artículo 135',
        'derogue toda legislación que suponga una merma de este derecho, como el RD-Ley 16/2012': 'Real Decreto-ley 16/2012',
    },
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
