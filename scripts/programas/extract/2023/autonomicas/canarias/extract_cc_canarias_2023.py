"""Extrae el programa electoral de Coalición Canaria («Canarias por delante») para las elecciones al Parlamento de Canarias del 28 de mayo de 2023 (99 páginas).

Maquetación del PDF (Adobe InDesign cuadrado 595,3 × 595,3 pt, 99 páginas):
- 8 Ejes temáticos (páginas PDF 14, 33, 56, 60, 74, 86, 90 y 97).
- Cada medida comienza con su número (`1.`, `2.`, …) en `ArgentumSans-Bold` 11 pt azul (`#1fabe3`) en x ≈ 71, seguido del texto en `ArgentumSans-Light` 9,5 pt en x ≈ 99.
- Cabeceras (y < 60), pies (y > 545), el icono lateral «i» (x > 540) y las introducciones previas al primer número de cada eje se omiten.

Uso: python scripts/programas/extract_cc_canarias_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import json
import re
import sys
from prog_lib import ejecutar, frase_titulo, unir

EJES = [
    (14, 'Educación, Formación Profesional, economía y empleo'),
    (33, 'Identidad canaria, autogobierno, Estatuto y proyección atlántica'),
    (56, 'Políticas culturales y patrimonio'),
    (60, 'Sanidad, servicios sociales y sistema de bienestar'),
    (74, 'Sostenibilidad, política territorial, energía y cambio climático'),
    (86, 'Igualdad, derechos fundamentales y bienestar animal'),
    (90, 'Administración moderna, simplificada y digital'),
    (97, 'Compromiso ético, transparencia y calidad democrática'),
]


def parse(doc):
    bloques = []
    por_pagina = {p: tit for p, tit in EJES}
    actual = None

    for pno in range(14, len(doc) + 1):
        if pno in por_pagina:
            actual = {'titulo': por_pagina[pno], 'pagina': pno, 'medidas': []}
            bloques.append(actual)

        if actual is None:
            continue

        page = doc[pno - 1]
        raw = []
        for b in page.get_text('dict')['blocks']:
            if b['type'] != 0:
                continue
            for l in b['lines']:
                spans = [s for s in l['spans'] if s['text'].strip()]
                if not spans:
                    continue
                x0, y0, x1, y1 = l['bbox']
                if y0 < 60 or y0 > 545 or x0 > 540:
                    continue
                texto = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').replace('\t', ' ').strip()
                if not texto:
                    continue
                primer = spans[0]
                es_num = (
                    x0 < 90
                    and 'Bold' in primer['font']
                    and 10.0 <= primer['size'] <= 12.0
                    and primer['color'] == 0x1fabe3
                    and bool(re.match(r'^\d{1,3}\.?$', primer['text'].strip()))
                )
                sz = max(round(s['size'], 1) for s in spans)
                raw.append({
                    'x': x0, 'y': y0, 'texto': texto, 'sz': sz,
                    'es_num': es_num,
                    'resto': ''.join(s['text'] for s in spans[1:]).replace('\xa0', ' ').replace('\t', ' ').strip() if es_num else '',
                })

        # Ordenar por y, x y fusionar número + primera línea cuando comparten y
        raw.sort(key=lambda it: (round(it['y'], 1), it['x']))
        lineas = []
        for it in raw:
            if lineas and abs(lineas[-1]['y'] - it['y']) < 4.5 and lineas[-1]['es_num'] and not it['es_num']:
                lineas[-1]['resto'] = (lineas[-1]['resto'] + ' ' + it['texto']).strip()
            else:
                lineas.append(dict(it))

        for it in lineas:
            if it['es_num']:
                actual['medidas'].append({'pagina': pno, 'piezas': [it['resto']] if it['resto'] else []})
            elif actual['medidas']:
                # Omitir grandes títulos de eje o subsección (> 11.5 pt)
                if it['sz'] >= 12.0:
                    continue
                # Solo continuaciones del cuerpo de medida (x >= 90)
                if it['x'] >= 90:
                    actual['medidas'][-1]['piezas'].append(it['texto'])

    apartados, puntos = [], []
    for b in bloques:
        elementos = [m for m in b['medidas'] if unir(m['piezas'])]
        if not elementos:
            continue
        apartados.append({'titulo': b['titulo'], 'pagina': b['pagina']})
        for m in elementos:
            completo = unir(m['piezas'])
            completo = re.sub(r'\s+([.,;:])', r'\1', completo)
            titulo = frase_titulo(completo)
            puntos.append({
                'apartado': len(apartados),
                'pagina': m['pagina'],
                'titulo': titulo,
                'texto': completo,
            })
    return apartados, puntos


CFG = {
    'id': 'cc',
    'partido': 'Coalición Canaria',
    'siglas': 'CC',
    'comunidad': 'Canarias',
    'color': '#ffd200',
    'claro': '#fff4b8',
    'programa': 'Canarias por delante (2023-2027)',
    'subtitulo': 'Programa electoral de Coalición Canaria para las elecciones autonómicas y municipales del 28 de mayo de 2023',
    'elecciones': 'Elecciones al Parlamento de Canarias · 28 de mayo de 2023',
    'pdf': '/programas/cc-programa-canarias-2023.pdf',
    'paginas': 99,
    'fecha': '2023-04-14',
    'fuente': 'https://coalicioncanaria.org/wp-content/uploads/cc-pdf/programas-electorales/00%20Programa%20Electoral%20Elecciones%20auton%C3%B3micas%20y%20municipales%202023.pdf',
    'unidad': 'medida',
    'presentacion': '',
    'presentacion_titulo': 'Introducción',
    'observaciones': [
        'Programa «Canarias por delante» de Coalición Canaria para las elecciones autonómicas y municipales de 2023 (99 páginas, 8 ejes).',
        'Cada eje es un bloque y cada medida numerada cuenta como una medida. La introducción inicial y las entradillas de cada eje no se cuentan.',
    ],
    'categorias': {
        1: 'educacion',         # Eje 1: Educación, FP, economía y empleo
        2: 'territorio',        # Eje 2: Identidad canaria, autogobierno y Estatuto
        3: 'identidad',         # Eje 3: Políticas culturales
        4: 'sanidad',           # Eje 4: Sanidad y servicios sociales
        5: 'energia',           # Eje 5: Sostenibilidad, territorio y energía
        6: 'social',            # Eje 6: Igualdad, derechos y bienestar animal
        7: 'administracion',    # Eje 7: Administración moderna y digital
        8: 'democracia',        # Eje 8: Compromiso ético y transparencia
    },
    'retoques_titulos': {},
    'excepciones': {},
    'cifras': [
        {'valor': '75 %', 'unidad': 'bonificación cuota empresarial jóvenes',
         'texto': 'bonificación y reducción del 75 % de la cuota empresarial por contingencias comunes para contratos indefinidos de jóvenes',
         'contexto': 'reducción del 75% de la cuota empresarial por contingencias comunes'},
        {'valor': '30 €/mes', 'unidad': 'tarifa plana autónomos',
         'texto': 'tarifa plana de 30 euros al mes para autónomos hasta los 36 primeros meses y reducción del 80 % hasta el mes 48',
         'contexto': 'tarifa plana específica de 30 euros/mes de la cuota de autónomos hasta los 36 primeros meses'},
        {'valor': '25 %', 'unidad': 'bonificación menores de 30 años',
         'texto': 'bonificación trimestral del 25 % de la cotización a la Seguridad Social por contratar a menores de 30 años',
         'contexto': 'bonificación del 25% trimestral de la cotización a la Seguridad Social'},
        {'valor': '7.000', 'unidad': 'viviendas Plan 5.0',
         'texto': 'activar un Plan 5.0 con cinco programas para poner 7.000 viviendas en el mercado',
         'contexto': 'Plan 5.0 que mediante cinco programas promueva la puesta en el mercado de 7.000 viviendas'},
    ],
    'plazos': [
        {'prueba': 'culminar en 2030 con una nueva Ley',
         'plazo': '2030', 'texto': 'Alcanzar la media europea en siniestralidad y culminar nueva ley en 2030'},
    ],
    'orden_plazos': ['2030'],
    'deroga': {},
}

NOTA = (
    'El texto se extrae del PDF del programa electoral «Canarias por delante» de Coalición Canaria ({pdf}). '
    'Cada uno de los 8 ejes es un bloque y cada punto numerado cuenta como una medida ({n} en total); '
    'el título es su primera frase. La introducción y las entradillas de los ejes no se cuentan. '
    'La categoría es la del eje. Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. '
    'El número de página es el del PDF.'
)

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA.replace('{pdf}', CFG['pdf']).replace('{n}', str(len(datos['medidas'])))
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
