"""Extrae el programa electoral completo de Más Madrid – Equo para las elecciones a la Asamblea de Madrid del 4 de mayo de 2021 (191 páginas).

Maquetación del PDF (Adobe InDesign, 191 páginas):
- Páginas 2-4: índice; páginas 5-6: introducción.
- Páginas 7-182: 7 grandes bloques («Una Comunidad más saludable», «más feminista y diversa», «más verde», «más innovadora», «más libre», «de derechos, más justa» y «más democrática»).
- Cada medida comienza con su número (`1.`, `2.`, …) en `InterUI-Medium` 9 pt verde (`#044c3b`, x ≈ 93) seguido del texto en `InterUI` 9,5 pt (`#231f20`, x ≈ 116).
- Los párrafos introductorios (10,5 pt en x = 71), citas laterales (x > 400), cabeceras (y < 70), pies (y > 780) y el anexo financiero (páginas 183-191) no se cuentan como medidas.

Uso: python scripts/programas/extract_mas_madrid_2021.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

BLOQUES = [
    (7, 'Una Comunidad más saludable'),
    (49, 'Una Comunidad más feminista y diversa'),
    (62, 'Una Comunidad más verde'),
    (89, 'Una Comunidad más innovadora'),
    (107, 'Una Comunidad más libre'),
    (134, 'Una Comunidad de derechos, más justa'),
    (170, 'Una Comunidad más democrática'),
]


def parse(doc):
    bloques = []
    por_pagina = {p: tit for p, tit in BLOQUES}
    actual = None
    en_medida = False

    for pno in range(7, min(182, len(doc)) + 1):
        if pno in por_pagina:
            actual = {'titulo': por_pagina[pno], 'pagina': pno, 'medidas': []}
            bloques.append(actual)
            en_medida = False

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
                if y0 < 70 or y0 > 780 or x0 > 400:
                    continue
                texto = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').replace('\t', ' ').strip()
                if not texto:
                    continue
                first = spans[0]
                sz = max(round(s['size'], 1) for s in spans)
                es_num = (
                    80 <= x0 <= 112
                    and 8.5 <= round(first['size'], 1) <= 9.8
                    and first['color'] == 0x044c3b
                    and bool(re.match(r'^\d{1,4}\.$', first['text'].strip()))
                )
                raw.append({
                    'x': x0, 'y': y0, 'texto': texto, 'sz': sz,
                    'es_num': es_num,
                    'es_recoleta': any('Recoleta' in s['font'] for s in spans),
                    'resto': ''.join(s['text'] for s in spans[1:]).replace('\xa0', ' ').strip() if es_num else '',
                })

        # Emparejar cada número (x ~ 93) con su primera línea de texto (abs(dy) < 4.5) antes de ordenar
        nums = [it for it in raw if it['es_num']]
        texts = [it for it in raw if not it['es_num']]
        usados = set()
        for nm in nums:
            for idx, tx in enumerate(texts):
                if idx not in usados and abs(tx['y'] - nm['y']) < 4.5 and tx['x'] > nm['x']:
                    nm['resto'] = (nm['resto'] + ' ' + tx['texto']).strip()
                    nm['y'] = min(nm['y'], tx['y'])
                    usados.add(idx)
                    break
        lineas = nums + [tx for idx, tx in enumerate(texts) if idx not in usados]
        lineas.sort(key=lambda it: (round(it['y'], 1), it['x']))

        for it in lineas:
            if it['es_recoleta'] or it['sz'] >= 10.2:
                en_medida = False
                continue
            if it['es_num']:
                actual['medidas'].append({'pagina': pno, 'piezas': [it['resto']] if it['resto'] else []})
                en_medida = True
                continue
            if en_medida and actual['medidas'] and it['x'] >= 105:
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
    'id': 'mas-madrid',
    'partido': 'Más Madrid – Equo',
    'siglas': 'Más Madrid',
    'comunidad': 'Comunidad de Madrid',
    'color': '#00b489',
    'claro': '#c2f0e4',
    'programa': 'Programa electoral Más Madrid – Equo 4M (2021)',
    'subtitulo': 'Programa electoral completo de Más Madrid – Equo para las elecciones a la Asamblea de Madrid del 4 de mayo de 2021',
    'elecciones': 'Elecciones a la Asamblea de Madrid · 4 de mayo de 2021',
    'pdf': '/programas/mas-madrid-equo-programa-2021.pdf',
    'paginas': 191,
    'fecha': '2021-04-17',
    'fuente': 'https://masmadrid.org/wp-content/uploads/2021/04/Programa-Ma%CC%81s-Madrid-Equo.pdf',
    'unidad': 'medida',
    'presentacion': '',
    'presentacion_titulo': 'Introducción',
    'observaciones': [
        'Programa completo de Más Madrid – Equo para el 4M de 2021 (191 páginas, 7 grandes bloques temáticos).',
        'Cada bloque temático es un bloque y cada punto numerado cuenta como una medida. Las introducciones, citas laterales y el anexo financiero (páginas 183-191) no se cuentan.',
    ],
    'categorias': {
        1: 'sanidad',     # Una Comunidad más saludable
        2: 'social',      # Una Comunidad más feminista y diversa
        3: 'energia',     # Una Comunidad más verde
        4: 'innovacion',  # Una Comunidad más innovadora
        5: 'identidad',   # Una Comunidad más libre (juventud, cultura, convivencia)
        6: 'vivienda',    # Una Comunidad de derechos, más justa (servicios sociales, vivienda, educación)
        7: 'democracia',  # Una Comunidad más democrática
    },
    'retoques_titulos': {},
    'excepciones': {},
    'cifras': [
        {'valor': '18.000 €', 'unidad': 'reembolso de copagos',
         'texto': 'reembolsar los copagos farmacéuticos y no farmacéuticos para rentas inferiores a 18.000 euros brutos anuales',
         'contexto': 'rentas inferiores a 18.000 euros brutos anuales'},
        {'valor': '35 horas', 'unidad': 'jornada sanitaria',
         'texto': 'retorno de la jornada a las 35 horas semanales en el Plan de Recursos Humanos sanitario',
         'contexto': 'retorno de la jornada a las 35 horas semanales'},
        {'valor': '1.200 €/año', 'unidad': 'prestación por hijo a cargo',
         'texto': 'prestación universal por hijo o hija a cargo de 1.200 euros anuales hasta los 16 años',
         'contexto': 'prestación por hija o hijo a cargo de 1200 euros anuales hasta los 16 años'},
        {'valor': '4 %', 'unidad': 'presupuesto para vivienda',
         'texto': 'incrementar gradualmente el presupuesto regional de vivienda hasta el 4 %',
         'contexto': 'objetivo de alcanzar el 4% del presupue'},
        {'valor': '40 millones €', 'unidad': 'investigación biomédica anual',
         'texto': 'elevar la inversión directa de Sanidad hasta 40 millones anuales para investigación biomédica',
         'contexto': 'hasta los 40 millones anuales para la investigación biomédica'},
        {'valor': '3 % PIB', 'unidad': 'I+D en 2030',
         'texto': 'alcanzar el 2 % del PIB en I+D en 2023 y el 3 % en 2030',
         'contexto': 'llegar al 2% del PIB en 2023 y al 3% en'},
        {'valor': '-55 %', 'unidad': 'emisiones en 2030',
         'texto': 'Ley de Cambio Climático con reducción de emisiones del 55 % en 2030 respecto a 1990',
         'contexto': 'reducción de emisiones del 55% para 2030 comparado con 1990'},
        {'valor': '18 horas', 'unidad': 'horario lectivo docente',
         'texto': 'volver a la jornada de docencia directa máxima de 18 horas semanales',
         'contexto': 'jornada de docencia directa máxima de 18 horas'},
        {'valor': '32 horas', 'unidad': 'jornada laboral semanal',
         'texto': 'negociar la reducción progresiva de la jornada laboral hacia las 32 horas',
         'contexto': 'progresiva reducción de la jornada laboral hacia las 32 horas'},
    ],
    'plazos': [
        {'prueba': 'Plan de Emergencia en los primeros 100 días del nuevo gobierno regional',
         'plazo': 'Primeros 100 días', 'texto': 'Plan de Emergencia para rescatar a trabajadores, familias y empresas'},
        {'prueba': 'reducción de la incineración en Valdemingómez en un 50% para 2022',
         'plazo': '2022 / 2025', 'texto': 'Reducir un 50 % la incineración en Valdemingómez en 2022 y eliminarla en 2025'},
        {'prueba': 'con el fin de que en 2027 todas las masas de agua',
         'plazo': '2027', 'texto': 'Buen estado de todas las masas de agua de la región'},
        {'prueba': 'reducción de emisiones del 55% para 2030 comparado con 1990',
         'plazo': '2030', 'texto': 'Reducción del 55 % de emisiones respecto a 1990'},
    ],
    'orden_plazos': ['Primeros 100 días', '2022 / 2025', '2027', '2030'],
    'deroga': {
        'Se derogará la ley que incluye la creación del Área Única': 'Ley de Área Única sanitaria',
        'Derogaremos el artículo 21 de la Ley 3/2008': 'Artículo 21 de la Ley 3/2008 (modificación Ley del Suelo)',
        'Derogaremos la declaración de Bien de Interés Cultural, en la categoría de Hecho Cultural, de la Fiesta de los Toros': 'Declaración BIC de la Fiesta de los Toros en Madrid',
    },
}

NOTA = (
    'El texto se extrae del PDF del programa completo de Más Madrid – Equo para el 4M de 2021 ({pdf}). '
    'Cada uno de los 7 bloques es un bloque y cada punto numerado cuenta como una medida ({n} en total); '
    'el título es su primera frase. La introducción, las citas laterales y el anexo económico final no se cuentan. '
    'La categoría es la del bloque. Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. '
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
