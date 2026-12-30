"""Extrae el programa electoral en Lectura Fácil de Nueva Canarias – Bloque Canarista para las elecciones al Parlamento de Canarias del 28 de mayo de 2023 (27 páginas).

Maquetación del PDF (Microsoft Word, Lectura Fácil UNE 153101:2018 EX, 27 páginas):
- Páginas 8-26: 22 áreas numeradas (`1. Educación` a `22. Patrimonio`) en `Calibri,Bold` 19,6-20 pt.
- La columna derecha (x > 330, `Calibri` 12 pt) contiene el glosario de definiciones y se omite.
- En áreas con viñetas («•» en `Symbol` 14 pt verde), cada viñeta cuenta como una propuesta (con subviñetas «o» integradas). En áreas redactadas en prosa breve sin viñetas, el texto principal del área se recoge como una propuesta.

Uso: python scripts/programas/extract_nc_canarias_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

PRIMERA = 8


def parse(doc):
    bloques = []
    actual = None

    for pno in range(PRIMERA, len(doc) + 1):
        page = doc[pno - 1]
        lineas = []
        for b in page.get_text('dict')['blocks']:
            if b['type'] != 0:
                continue
            for l in b['lines']:
                spans = [s for s in l['spans'] if s['text'].strip()]
                if not spans:
                    continue
                x0, y0, x1, y1 = l['bbox']
                # Omitir glosario en margen derecho (x > 330) y números de página (y > 750)
                if x0 > 330 or y0 > 750:
                    continue
                texto = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').replace('\t', ' ').strip()
                if not texto:
                    continue
                fonts = {s['font'] for s in spans}
                sz = max(round(s['size'], 1) for s in spans)
                lineas.append({
                    'x': x0, 'y': y0, 'texto': texto, 'sz': sz,
                    'has_symbol': any('Symbol' in f for f in fonts),
                    'has_courier': any('Courier' in f for f in fonts),
                })

        lineas.sort(key=lambda it: (round(it['y'], 1), it['x']))

        for it in lineas:
            t = it['texto']
            # Nuevo bloque «1. Educación» .. «22. Patrimonio» en 19.6-20 pt
            m_blq = re.match(r'^(\d{1,2})\.\s+(.+)$', t)
            if m_blq and it['sz'] >= 18.0 and it['x'] < 100:
                actual = {'titulo': m_blq.group(2).strip(), 'pagina': pno, 'vinetas': [], 'prosa': []}
                bloques.append(actual)
                continue

            if actual is None:
                continue
            if it['sz'] >= 18.0:
                continue

            if it['has_symbol'] or t.startswith(('•', '')):
                cuerpo = t.lstrip('• ').strip()
                actual['vinetas'].append({'pagina': pno, 'piezas': [cuerpo] if cuerpo else []})
            elif it['has_courier'] and re.match(r'^o\s+', t):
                cuerpo = re.sub(r'^o\s+', '', t).strip()
                if actual['vinetas']:
                    actual['vinetas'][-1]['piezas'].append('— ' + cuerpo)
                else:
                    actual['prosa'].append(cuerpo)
            elif actual['vinetas'] and it['x'] >= 115:
                actual['vinetas'][-1]['piezas'].append(t)
            else:
                # Prosa del área (introducción si luego hay viñetas, o propuesta única si no hay viñetas)
                if not re.match(r'^Para ello,\s+proponemos', t, re.I):
                    actual['prosa'].append(t)

    apartados, puntos = [], []
    for b in bloques:
        if b['vinetas']:
            elementos = [(v['pagina'], unir(v['piezas'])) for v in b['vinetas'] if unir(v['piezas'])]
        else:
            texto_prosa = unir(b['prosa'])
            elementos = [(b['pagina'], texto_prosa)] if texto_prosa else []
        if not elementos:
            continue
        apartados.append({'titulo': b['titulo'], 'pagina': b['pagina']})
        for pag, completo in elementos:
            completo = re.sub(r'\s+([.,;:])', r'\1', completo)
            titulo = frase_titulo(completo)
            puntos.append({
                'apartado': len(apartados),
                'pagina': pag,
                'titulo': titulo,
                'texto': completo,
            })
    return apartados, puntos


CFG = {
    'id': 'nc-bc',
    'partido': 'Nueva Canarias – Bloque Canarista',
    'siglas': 'NC-bc',
    'comunidad': 'Canarias',
    'color': '#008000',
    'claro': '#c5e6c5',
    'programa': 'Un Plan de País para vivir y crecer mejor (Lectura Fácil)',
    'subtitulo': 'Programa electoral en Lectura Fácil de Nueva Canarias – Bloque Canarista para las elecciones al Parlamento de Canarias del 28 de mayo de 2023',
    'elecciones': 'Elecciones al Parlamento de Canarias · 28 de mayo de 2023',
    'pdf': '/programas/nc-lectura-facil-canarias-2023.pdf',
    'paginas': 27,
    'fecha': '2023-05-23',
    'fuente': 'https://www.nuevacanariasbc.org/wp-content/uploads/2023/05/LF_Programa_Electoral_Nueva_Canarias-1.pdf',
    'unidad': 'propuesta',
    'presentacion': '',
    'presentacion_titulo': 'Introducción',
    'observaciones': [
        'Adaptación a Lectura Fácil (Plena inclusión Canarias, mayo de 2023, 27 páginas), no es el programa completo.',
        'Recoge las 22 áreas temáticas como bloques. En las áreas con viñetas cada viñeta cuenta como una propuesta; en las áreas sin viñetas el texto del área se recoge como una propuesta. Las definiciones del glosario lateral se omiten.',
    ],
    'categorias': {
        1: 'educacion',         # Educación
        2: 'sanidad',           # Sanidad
        3: 'sanidad',           # Cuidados
        4: 'vivienda',          # Vivienda
        5: 'social',            # Lucha contra la pobreza
        6: 'identidad',         # Deportes
        7: 'seguridad',         # Seguridad
        8: 'infraestructuras',  # Aeropuertos
        9: 'infraestructuras',  # Transporte ferroviario
        10: 'energia',          # Comercio de emisiones
        11: 'rural',            # Soberanía alimentaria
        12: 'innovacion',       # Turismo sostenible
        13: 'fiscalidad',       # Tasa turística
        14: 'innovacion',       # Producciones canarias
        15: 'identidad',        # Sector audiovisual
        16: 'innovacion',       # I+D+i
        17: 'empleo',           # Empleo
        18: 'energia',          # Crecimiento sostenible
        19: 'energia',          # Lucha contra el cambio climático
        20: 'energia',          # Soberanía energética
        21: 'territorio',       # Planificación del territorio
        22: 'identidad',        # Patrimonio
    },
    'retoques_titulos': {},
    'excepciones': {},
    'cifras': [
        {'valor': '5.000', 'unidad': 'viviendas nuevas',
         'texto': 'crear 5.000 viviendas nuevas',
         'contexto': 'Crear 5.000 viviendas nuevas'},
        {'valor': '300', 'unidad': 'puestos de policía',
         'texto': 'crear 300 puestos de trabajo para ser policía',
         'contexto': 'crear 300 puestos de trabajo para ser policía'},
        {'valor': '1.100.000', 'unidad': 'empleos en 4 años',
         'texto': 'llegar a 1.100.000 empleos antes de cuatro años',
         'contexto': 'Llegar a 1.100.000 empleos antes de que pasen 4 años'},
    ],
    'plazos': [
        {'prueba': 'Conseguir la neutralidad climática en el año 2040',
         'plazo': '2040', 'texto': 'Neutralidad climática en Canarias'},
    ],
    'orden_plazos': ['2040'],
    'deroga': {},
}

NOTA = (
    'El texto se extrae del PDF en Lectura Fácil de Nueva Canarias – Bloque Canarista ({pdf}). '
    'Cada una de las 22 áreas temáticas es un bloque ({n} propuestas en total); en las áreas con viñetas cada viñeta es una propuesta '
    'y en las áreas sin viñetas el texto principal del área forma una propuesta. Las definiciones del glosario lateral no se cuentan. '
    'La categoría es la del área. Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. '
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
