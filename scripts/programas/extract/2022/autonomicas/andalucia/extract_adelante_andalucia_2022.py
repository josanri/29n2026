"""Extrae el programa electoral de Adelante Andalucía para las elecciones al Parlamento de Andalucía del 19 de junio de 2022 (316 páginas).

Maquetación del PDF (Pages, Objective-Regular 11 pt, 316 páginas):
- Páginas 2-6: índice; páginas 7-9: introducción.
- Páginas 11-316: 11 bloques temáticos (`1.` a `11.`).
- Cada propuesta comienza con la etiqueta `Propuesta N` en `Objective-BoldItalic` 11 pt verde (`#4bb379`) seguida del texto en `Objective-Regular` 11 pt (`#3e4440`).
- Los títulos de subapartado en negrita (`Objective-Bold`) y la prosa introductoria previa a la primera propuesta de cada subapartado se omiten.

Uso: python scripts/programas/extract_adelante_andalucia_2022.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
    (11, 'Una nueva economía para la Andalucía que viene'),
    (63, 'Bienes Comunes: cuidar el patrimonio de las próximas generaciones'),
    (82, 'Unas instituciones limpias, sin privilegios y al servicio de la gente'),
    (94, 'Servicios Públicos: derechos, no privilegios'),
    (192, 'Feminismos y LGTBI'),
    (209, 'Derechos de los animales'),
    (219, 'Memoria histórica y democrática'),
    (282, 'Cultura andaluza e interculturalidad'),
    (290, 'Cohesión territorial'),
    (299, 'Derechos humanos y civiles, solidaridad, cooperación y pueblo gitano'),
    (310, 'Renta Básica y sustento hacia un horizonte ecosocial'),
]


def parse(doc):
    bloques = []
    por_pagina = {p: tit for p, tit in BLOQUES}
    actual = None
    en_propuesta = False

    for pno in range(11, len(doc) + 1):
        # Errata de maquetación del PDF: las páginas 225-281 repiten íntegro el bloque 1 dentro del bloque 7
        if 225 <= pno <= 281:
            en_propuesta = False
            continue
        if pno in por_pagina:
            actual = {'titulo': por_pagina[pno], 'pagina': pno, 'propuestas': []}
            bloques.append(actual)
            en_propuesta = False

        if actual is None:
            continue

        page = doc[pno - 1]
        for b in page.get_text('dict')['blocks']:
            if b['type'] != 0:
                continue
            for l in b['lines']:
                spans = [s for s in l['spans'] if s['text'].strip()]
                if not spans:
                    continue
                x0, y0, x1, y1 = l['bbox']
                if y0 > 790:
                    continue
                texto = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').replace('\t', ' ').strip()
                if not texto:
                    continue
                if texto.isdigit() and (y0 < 60 or y0 > 770):
                    continue

                sz = max(round(s['size'], 1) for s in spans)
                all_bold = all('Bold' in s['font'] for s in spans)

                m_prop = re.match(r'^Propuesta\s+\d+[\.\:\-]?\s*(.*)$', texto, re.I)
                if m_prop:
                    cuerpo = m_prop.group(1).strip()
                    actual['propuestas'].append({'pagina': pno, 'piezas': [cuerpo] if cuerpo else []})
                    en_propuesta = True
                    continue

                # Títulos de bloque o subapartado en negrita cierran la propuesta activa
                if (all_bold and (sz >= 11.5 or re.match(r'^\d+(\.\d+)*[\.\s·]', texto))) or (sz >= 12.0 and all_bold):
                    en_propuesta = False
                    continue

                if en_propuesta and actual['propuestas']:
                    actual['propuestas'][-1]['piezas'].append(texto)

    apartados, puntos = [], []
    for b in bloques:
        elementos = [p for p in b['propuestas'] if unir(p['piezas'])]
        if not elementos:
            continue
        apartados.append({'titulo': b['titulo'], 'pagina': b['pagina']})
        for p in elementos:
            completo = unir(p['piezas'])
            completo = re.sub(r'\s+([.,;:])', r'\1', completo)
            titulo = frase_titulo(completo)
            puntos.append({
                'apartado': len(apartados),
                'pagina': p['pagina'],
                'titulo': titulo,
                'texto': completo,
            })
    return apartados, puntos


CFG = {
    'id': 'adelante-andalucia',
    'partido': 'Adelante Andalucía',
    'siglas': 'Adelante Andalucía',
    'comunidad': 'Andalucía',
    'color': '#20a86b',
    'claro': '#c5eedc',
    'programa': 'Programa Adelante Andalucía 19J (2022)',
    'subtitulo': 'Programa electoral de Adelante Andalucía para las elecciones al Parlamento de Andalucía del 19 de junio de 2022',
    'elecciones': 'Elecciones al Parlamento de Andalucía · 19 de junio de 2022',
    'pdf': '/programas/adelante-andalucia-programa-2022.pdf',
    'paginas': 316,
    'fecha': '2022-06-01',
    'fuente': 'https://estaticos-cdn.prensaiberica.es/epi/public/content/file/original/2022/0602/15/elecciones-andalucia-2022-programa-electoral-de-adelante-andalucia-6da0d9d.pdf',
    'unidad': 'propuesta',
    'presentacion': '',
    'presentacion_titulo': 'Preámbulo',
    'observaciones': [
        'Programa completo de Adelante Andalucía para el 19J de 2022 (316 páginas, 11 bloques temáticos).',
        'Cada bloque temático es un bloque y cada elemento etiquetado «Propuesta N» cuenta como una propuesta. Las introducciones y los diagnósticos previos no se cuentan.',
        'Por un error de maquetación del PDF original, las páginas 225 a 281 repiten íntegramente el bloque 1 después del bloque 7; esas páginas duplicadas se omiten.',
    ],
    'categorias': {
        1: 'empleo',           # Una nueva economía
        2: 'energia',          # Bienes Comunes
        3: 'democracia',       # Instituciones limpias
        4: 'sanidad',          # Servicios Públicos
        5: 'social',           # Feminismos y LGTBI
        6: 'rural',            # Derechos de los animales
        7: 'identidad',        # Memoria histórica y democrática
        8: 'identidad',        # Cultura andaluza e interculturalidad
        9: 'infraestructuras', # Cohesión territorial
        10: 'inmigracion',     # Derechos humanos, solidaridad, pueblo gitano
        11: 'social',          # Renta Básica
    },
    'retoques_titulos': {},
    'excepciones': {},
    'cifras': [
        {'valor': '26.000 millones €', 'unidad': 'suelo de gasto social',
         'texto': 'suelo de inversión de 26.000 millones para educación, sanidad y protección social para converger en 10 años',
         'contexto': '26.000 millones para educación, sanidad y bienestar y protección social'},
        {'valor': '32 horas', 'unidad': 'jornada laboral semanal',
         'texto': 'reducción progresiva de la jornada laboral a 32 horas semanales sin reducción salarial',
         'contexto': 'Reducción progresiva de la jornada laboral a 32 horas semanales'},
        {'valor': '18 meses', 'unidad': 'permisos paternidad/maternidad',
         'texto': 'ampliar los permisos por paternidad y maternidad hasta un total de 18 meses',
         'contexto': 'ampliar las bajas por paternidad/maternidad a un total de 18 meses'},
        {'valor': '+50 %', 'unidad': 'pago complementario PAC jóvenes',
         'texto': 'incrementar el pago básico hasta un 50 % para jóvenes agricultores y mujeres en el medio rural',
         'contexto': 'incrementando el pago básico hasta con un 50% y eliminando la limitación actual del 2%'},
    ],
    'plazos': [
        {'prueba': '26.000 millones para educación, sanidad y bienestar y protección social',
         'plazo': '10 años', 'texto': 'Convergencia en gasto social con la media estatal'},
        {'prueba': 'Sistema de Depósito, Devolución y Retorno para envases de bebidas de aquí a 2025',
         'plazo': '2025', 'texto': 'Implantación del sistema SDDR para envases de bebidas'},
    ],
    'orden_plazos': ['2025', '10 años'],
    'deroga': {
        'derogar o dejar sin efecto el Pacto de Estabilidad y Crecimiento': 'Pacto de Estabilidad y Crecimiento de la UE',
        'derogar la última reforma del artículo 135': 'Reforma del artículo 135 de la Constitución Española',
        'Derogar de forma completa e inmediata el RD 14/2012': 'Real Decreto-ley 14/2012',
        'Derogar inmediatamente “el decretazo” de Educación Infantil': 'Decreto de Educación Infantil de Andalucía',
    },
}

NOTA = (
    'El texto se extrae del PDF del programa electoral de Adelante Andalucía para el 19J ({pdf}). '
    'Cada uno de los 11 bloques temáticos es un bloque y cada «Propuesta N» cuenta como una propuesta ({n} en total); '
    'el título es su primera frase. El preámbulo, el índice y los textos de diagnóstico previos a las propuestas no se cuentan. '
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
