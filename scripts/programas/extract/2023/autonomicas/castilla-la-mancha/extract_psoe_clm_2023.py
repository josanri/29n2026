"""Extrae el Programa de Gobierno 2023-2027 del PSCM-PSOE (Emiliano García-Page) para Castilla-La Mancha (64 pliegos dobles).

Maquetación del PDF (Adobe InDesign, 64 pliegos dobles de 1190,6 × 841,9 pt):
- 7 áreas temáticas (páginas PDF 5, 15, 22, 34, 40, 47 y 53).
- Cada pliego doble contiene una página izquierda (x < 595) y una página derecha (x >= 595).
- Cada compromiso empieza con un número en `MuktaMahee-Bold` 25 pt seguido del texto en `MuktaMahee-Light` 12 pt (`#404041`).
- Cabeceras («PROGRAMA DE GOBIERNO 23 27», y < 100), pies (y > 785) y citas/introducciones previas al primer número del bloque se omiten.

Uso: python scripts/programas/extract_psoe_clm_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

BLOQUES_INICIO = [
    (5, 'Políticas Sociales e Igualdad'),
    (15, 'Sanidad Universal'),
    (22, 'Educación y Cultura'),
    (34, 'Transparencia y Buen Gobierno'),
    (40, 'Economía Productiva'),
    (47, 'Trabajo y Empleo'),
    (53, 'Sostenibilidad'),
]


def parse(doc):
    bloques = []
    por_pagina = {p: tit for p, tit in BLOQUES_INICIO}
    actual = None

    for pno in range(5, len(doc) + 1):
        if pno in por_pagina:
            actual = {'titulo': por_pagina[pno], 'pagina': pno, 'medidas': []}
            bloques.append(actual)
            # La página de portada de bloque solo tiene el título en blanco de 32 pt
            continue

        if actual is None:
            continue

        page = doc[pno - 1]
        mitades = {0: [], 1: []}
        for b in page.get_text('dict')['blocks']:
            if b['type'] != 0:
                continue
            for l in b['lines']:
                spans = [s for s in l['spans'] if s['text'].strip()]
                if not spans:
                    continue
                x0, y0, x1, y1 = l['bbox']
                if y0 < 100 or y0 > 785:
                    continue
                # Omitir títulos de bloque en 30 pt y textos en blanco
                max_sz = max(round(s['size'], 1) for s in spans)
                colors = {s['color'] for s in spans}
                if 0xffffff in colors:
                    continue
                if max_sz >= 28.0:
                    continue
                # Comprobar si empieza por número en MuktaMahee-Bold 25 pt
                primer = spans[0]
                es_num = (
                    'Bold' in primer['font']
                    and 22.0 <= primer['size'] <= 27.0
                    and primer['text'].strip().isdigit()
                )
                if es_num:
                    resto = ''.join(s['text'] for s in spans[1:]).replace('\xa0', ' ').strip()
                    mitad = 0 if x0 < 595 else 1
                    mitades[mitad].append({'y': y0, 'x': x0, 'tipo': 'num', 'num': int(primer['text'].strip()), 'texto': resto})
                else:
                    # Solo texto de cuerpo (#404041 en 12 pt); omitir citas destacadas en color
                    if not any(s['color'] == 0x404041 and 11.0 <= s['size'] <= 13.0 for s in spans):
                        continue
                    texto = ''.join(s['text'] for s in spans).replace('\xa0', ' ').strip()
                    if not texto:
                        continue
                    mitad = 0 if x0 < 595 else 1
                    mitades[mitad].append({'y': y0, 'x': x0, 'tipo': 'texto', 'texto': texto})

        for m in (0, 1):
            for it in sorted(mitades[m], key=lambda k: (round(k['y'], 1), k['x'])):
                if it['tipo'] == 'num':
                    actual['medidas'].append({'pagina': pno, 'piezas': [it['texto']] if it['texto'] else []})
                elif actual['medidas']:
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
    'id': 'psoe',
    'partido': 'PSCM-PSOE (Programa de Gobierno 2023-2027)',
    'siglas': 'PSOE',
    'comunidad': 'Castilla-La Mancha',
    'color': '#e30613',
    'claro': '#f7c0c4',
    'programa': 'Programa de Gobierno 2023-2027',
    'subtitulo': 'Programa de Gobierno 2023-2027 de Emiliano García-Page (PSCM-PSOE) para Castilla-La Mancha',
    'elecciones': 'Elecciones a las Cortes de Castilla-La Mancha · 28 de mayo de 2023',
    'pdf': '/programas/psoe-programa-castilla-la-mancha-2023.pdf',
    'paginas': 64,
    'fecha': '2023-11-20',
    'fuente': 'https://compromisos.castillalamancha.es/estaticos/documentos/programa-gobierno-2023-2027.pdf',
    'unidad': 'medida',
    'presentacion': '',
    'presentacion_titulo': 'Presentación',
    'observaciones': [
        'Programa de Gobierno 2023-2027 publicado en noviembre de 2023 por la Junta de Castilla-La Mancha: recopila las propuestas electorales del 28M del PSCM-PSOE, los compromisos de campaña y la sesión de investidura.',
        'Está organizado en 7 áreas temáticas con compromisos numerados correlativamente en pliegos dobles; las introducciones y citas iniciales de cada área no se cuentan.',
    ],
    'categorias': {
        1: 'social',            # Políticas Sociales e Igualdad
        2: 'sanidad',           # Sanidad Universal
        3: 'educacion',         # Educación y Cultura
        4: 'democracia',        # Transparencia y Buen Gobierno
        5: 'innovacion',        # Economía Productiva
        6: 'empleo',            # Trabajo y Empleo
        7: 'energia',           # Sostenibilidad
    },
    'retoques_titulos': {},
    'excepciones': {},
    'cifras': [
        {'valor': '> 100.000', 'unidad': 'prestaciones de dependencia',
         'texto': 'superar las 100.000 prestaciones en el ámbito de la dependencia a lo largo de la legislatura',
         'contexto': 'Superaremos, en el ámbito de la dependencia a lo largo de la legislatura, las 100.000 prestaciones'},
        {'valor': '95 millones €', 'unidad': 'centros públicos de atención',
         'texto': 'continuar la inversión de 95 millones de euros en adaptación, modernización y reforma de centros públicos',
         'contexto': 'inversión de 95 millones de euros para la adaptación, modernización y reforma'},
        {'valor': '+1.000', 'unidad': 'plazas residenciales mayores',
         'texto': 'facilitar 1.000 plazas residenciales más para personas mayores',
         'contexto': 'facilitar 1.000 plazas residenciales más para personas mayores'},
        {'valor': '60 millones €', 'unidad': 'red de atención a mujeres',
         'texto': 'dedicar 60 millones de euros en cuatro años a la red de centros de atención a las mujeres',
         'contexto': 'dedicar 60 millones de euros en los próximos cuatro años a la red de centros'},
        {'valor': '150.000', 'unidad': 'plazas conciliación y dependencia',
         'texto': 'disponer de 150.000 plazas en recursos de atención a dependencia y menores para conciliación',
         'contexto': 'disponer de 150.000 plazas en recursos para la atención a personas con dependencia y menores'},
        {'valor': '200 millones €', 'unidad': 'política de vivienda',
         'texto': 'invertir 200 millones de euros en política de vivienda',
         'contexto': 'Invertiremos 200 millones de euros en política de viviendas'},
        {'valor': '47 millones €', 'unidad': 'rehabilitación de viviendas',
         'texto': 'dedicar 47 millones de euros en ayudas para rehabilitación de viviendas para 11.500 beneficiarios',
         'contexto': 'dedicar 47 millones de euros en ayudas para la rehabilitación de viviendas'},
        {'valor': '18 horas', 'unidad': 'horario lectivo Secundaria y FP',
         'texto': 'avanzar de forma progresiva hacia el horario lectivo de 18 horas para profesorado de Secundaria y FP',
         'contexto': 'horario lectivo de 18 horas para el profesorado de Educación Secundaria'},
        {'valor': '1.000 millones €', 'unidad': 'investigación hasta 2027',
         'texto': 'dedicar 1.000 millones de euros a investigación hasta el año 2027',
         'contexto': 'Hasta el año 2027 pretendemos dedicar a investigación 1.000 millones de euros'},
    ],
    'plazos': [
        {'prueba': 'En el año 2023 abriremos un nuevo punto de encuentro familiar en Hellín',
         'plazo': '2023', 'texto': 'Apertura de un nuevo punto de encuentro familiar en Hellín'},
        {'prueba': 'En el curso 2024-2025 queremos poner en marcha el banco de libros',
         'plazo': 'Curso 2024-2025', 'texto': 'Puesta en marcha del banco de libros escolares'},
        {'prueba': 'Plan de Salud de Castilla-La Mancha horizonte 2025',
         'plazo': '2025', 'texto': 'Culminar el Plan de Salud de Castilla-La Mancha'},
        {'prueba': 'nuevo plan de atención a la infancia hasta el año 2026',
         'plazo': '2026', 'texto': 'Nuevo plan de atención a la infancia'},
        {'prueba': 'Desarrollaremos el Plan Regional de Vivienda 2023-2026',
         'plazo': '2023-2026', 'texto': 'Desarrollo del Plan Regional de Vivienda'},
        {'prueba': 'Hasta el año 2027 pretendemos dedicar a investigación 1.000 millones de euros',
         'plazo': '2027', 'texto': 'Inversión acumulada de 1.000 millones de euros en investigación'},
        {'prueba': 'Plan de Acción 2025-2030 de la actual Estrategia Regional de Educación Ambiental',
         'plazo': '2025-2030', 'texto': 'Plan de Acción de Educación Ambiental'},
    ],
    'orden_plazos': ['2023', 'Curso 2024-2025', '2025', '2026', '2023-2026', '2027', '2025-2030'],
    'deroga': {},
}

NOTA = (
    'El texto se extrae del PDF del Programa de Gobierno 2023-2027 de Castilla-La Mancha ({pdf}). '
    'Cada una de las 7 áreas temáticas es un bloque y cada compromiso numerado cuenta como una medida ({n} en total); '
    'el título es su primera frase. La presentación, la metodología y las citas introductorias no se cuentan. '
    'La categoría es la del área. Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. '
    'El número de página es el del pliego en el PDF.'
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
