"""Extrae la edición completa del programa de Geroa Bai para Navarra 2023.

El PDF tiene 324 páginas: las páginas 11-163 corresponden a los 17 capítulos
en castellano y las páginas 173-324 repiten el programa en euskera. Las
viñetas Wingdings «y» y Myriad «»» introducen propuestas; las líneas de texto
aparecen a su derecha. Se conservan las listas subordinadas como propuestas
separadas. Se omiten la introducción y las portadillas.
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import json
import sys

from prog_lib import ejecutar

CAPITULOS = [
    (11, 'Transición ecológica', 'energia'),
    (21, 'Empleo de calidad y desarrollo económico', 'empleo'),
    (33, 'Mundo local, equilibrio territorial y sector primario', 'rural'),
    (43, 'Propuesta político-institucional y autogobierno', 'democracia'),
    (51, 'Política fiscal y financiera', 'fiscalidad'),
    (57, 'Políticas sociales', 'social'),
    (73, 'Salud', 'sanidad'),
    (87, 'Educación', 'educacion'),
    (101, 'Vivienda y urbanismo', 'vivienda'),
    (111, 'Igualdad entre mujeres y hombres', 'social'),
    (119, 'Política lingüística', 'identidad'),
    (129, 'Paz y convivencia', 'democracia'),
    (137, 'Juventud', 'social'),
    (143, 'Cultura', 'identidad'),
    (149, 'Deporte', 'identidad'),
    (155, 'Función pública, interior y justicia', 'administracion'),
    (161, 'Navarra con voz propia en Europa y en el mundo', 'exterior'),
]


def parse(doc):
    apartados = [{'titulo': titulo, 'pagina': p} for p, titulo, _ in CAPITULOS]
    puntos = []
    actual = None
    capitulo = 0
    for pno in range(12, 164):
        while capitulo + 1 < len(CAPITULOS) and pno >= CAPITULOS[capitulo + 1][0]:
            capitulo += 1
            actual = None
        if 120 <= pno <= 123:
            actual = None
            continue  # Análisis y balance de la legislatura, no propuestas nuevas.
        lineas = []
        for b in doc[pno - 1].get_text('dict')['blocks']:
            for linea in b.get('lines', []):
                x, y, _, _ = linea['bbox']
                if not 90 < y < 770:
                    continue
                spans = linea['spans']
                texto = ''.join(s['text'] for s in spans).replace('¬', '').strip()
                if not texto:
                    continue
                marca = any(('Wingdings' in s['font'] and s['text'].strip() == 'y') or
                            ('Myriad' in s['font'] and s['text'].strip() == '»') for s in spans)
                lineas.append((round(y, 1), x, marca, texto, spans[0]['font']))
        lineas.sort(key=lambda v: (v[0], v[1]))
        for y, x, marca, texto, fuente in lineas:
            if marca:
                actual = {'apartado': capitulo + 1, 'pagina': pno, 'piezas': []}
                puntos.append(actual)
            elif actual and ('Raleway' in fuente or 'CorporateA' in fuente):
                actual['piezas'].append(texto)
            elif actual and ('Montserrat' in fuente or 'Heavy' in fuente):
                actual = None
    puntos = [p for p in puntos if p['piezas']]
    return apartados, puntos


CFG = {
    'id': 'geroa-bai', 'partido': 'Geroa Bai', 'siglas': 'Geroa Bai',
    'comunidad': 'Navarra', 'color': '#c8102e', 'claro': '#f2c4cb',
    'programa': 'Programa electoral 2023',
    'subtitulo': 'Programa de Geroa Bai para las elecciones al Parlamento de Navarra del 28 de mayo de 2023',
    'elecciones': 'Elecciones al Parlamento de Navarra · 28 de mayo de 2023',
    'pdf': '/programas/geroa-bai-programa-navarra-2023.pdf', 'paginas': 324,
    'fuente': 'https://geroabai.eus/files/2023/05/programa-parlamento-completo-pag-4.pdf',
    'unidad': 'propuesta', 'presentacion': '', 'fecha': '2023-05-22',
    'observaciones': [
        'El PDF es bilingüe: se ha extraído la versión en castellano, páginas 11 a 163; la versión en euskera comienza en la página 173.',
        'Se cuenta cada viñeta como una propuesta, incluidas las subordinadas; los textos introductorios y el balance de política lingüística no se cuentan.',
        'Las cifras y plazos destacados son una selección, no un inventario exhaustivo de todos los compromisos cuantificados.',
    ],
    'categorias': {i: categoria for i, (_, _, categoria) in enumerate(CAPITULOS, 1)},
    'excepciones': {},
    'cifras': [
        {'valor': '25', 'unidad': '%', 'texto': 'Producción ecológica para 2030', 'contexto': 'un 25% de producción ecológica para 2030'},
        {'valor': '25', 'unidad': '%', 'texto': 'Reducción del consumo energético de pymes y comercios para 2027', 'contexto': 'reducir un 25% el consumo energético de nuestras PYMEs y comercios para 2027'},
        {'valor': '1.000', 'unidad': 'millones de euros', 'texto': 'Plan de transformación ecológica y digital', 'contexto': 'un nivel de inversión de 1.000 millones de euros a lo largo de la legislatura'},
    ],
    'plazos': [
        {'prueba': 'un 25% de producción ecológica para 2030', 'plazo': '2030', 'texto': 'Avanzar hacia un 25% de producción ecológica'},
        {'prueba': 'reducir un 25% el consumo energético de nuestras PYMEs y comercios para 2027', 'plazo': '2027', 'texto': 'Reducir el consumo energético de pymes y comercios'},
    ],
    'orden_plazos': ['2027', '2030'],
    'deroga': {
        'Trabajar para derogar la Ley Foral 11/2022': 'Ley Foral 11/2022 de selección y provisión de puestos docentes',
        'Propondremos derogar la Ley Foral 17/2017': 'Ley Foral 17/2017 de acceso a la función pública docente',
    },
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
    with open(sys.argv[2], encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = ('Se extraen las viñetas de la versión en castellano del programa bilingüe '
                           '({pdf}); cada viñeta cuenta como propuesta y cada capítulo como bloque. '
                           'Las categorías corresponden al capítulo y los colectivos, palancas y '
                           'territorios se detectan por palabras clave. Las páginas son las del PDF.').replace('{pdf}', CFG['pdf'])
    with open(sys.argv[2], 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
