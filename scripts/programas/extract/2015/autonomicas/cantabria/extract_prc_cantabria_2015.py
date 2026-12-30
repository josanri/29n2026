"""Extrae el programa electoral del PRC (Prioridades de Gobierno 2015-2019) para las elecciones al Parlamento de Cantabria del 24 de mayo de 2015 (32 páginas).

Maquetación del PDF (Adobe InDesign apaisado 841,9 × 595,3 pt a dos columnas, 32 páginas):
- Páginas 4-30: 13 bloques temáticos abiertos por titulares en `Helvetica-Bold` 40,7 pt (`#cb123b`).
- Dentro de cada bloque: textos introductorios y epígrafes en 14 pt (se omiten) y propuestas con viñeta «•» en `HelveticaNeue` 11 pt repartidas en dos columnas (x < 420 y x >= 420).

Uso: python scripts/programas/extract_prc_cantabria_2015.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

PRIMERA = 4
ULTIMA = 31


def parse(doc):
    bloques = []
    actual = None

    for pno in range(PRIMERA, min(ULTIMA, len(doc)) + 1):
        page = doc[pno - 1]
        tit_40 = []
        cols = {0: [], 1: []}

        for b in page.get_text('dict')['blocks']:
            if b['type'] != 0:
                continue
            for l in b['lines']:
                spans = [s for s in l['spans'] if s['text'].strip()]
                if not spans:
                    continue
                texto = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').replace('\t', ' ').strip()
                if not texto:
                    continue
                x0, y0, x1, y1 = l['bbox']
                max_sz = max(round(s['size'], 1) for s in spans)
                if max_sz >= 35:
                    tit_40.append((y0, x0, texto))
                    continue
                if max_sz >= 13.0:
                    # Intro o epígrafe de 14 pt: cierra cualquier viñeta abierta en esa columna
                    col = 0 if x0 < 420 else 1
                    cols[col].append({'y': y0, 'x': x0, 'tipo': 'corte', 'texto': texto})
                    continue
                col = 0 if x0 < 420 else 1
                cols[col].append({'y': y0, 'x': x0, 'tipo': 'texto', 'texto': texto})

        if tit_40:
            tit_40.sort()
            titulo = unir([t for _, _, t in tit_40])
            actual = {'titulo': titulo, 'pagina': pno, 'vinetas': []}
            bloques.append(actual)

        if actual is None:
            continue

        for col in (0, 1):
            en_vineta = False
            for it in sorted(cols[col], key=lambda k: (round(k['y'], 1), k['x'])):
                if it['tipo'] == 'corte':
                    en_vineta = False
                    continue
                t = it['texto']
                if t.startswith('•'):
                    cuerpo = t.lstrip('•').strip()
                    actual['vinetas'].append({'pagina': pno, 'piezas': [cuerpo] if cuerpo else []})
                    en_vineta = True
                elif en_vineta and actual['vinetas']:
                    actual['vinetas'][-1]['piezas'].append(t)

    apartados, puntos = [], []
    for b in bloques:
        elementos = [v for v in b['vinetas'] if unir(v['piezas'])]
        if not elementos:
            continue
        apartados.append({'titulo': b['titulo'], 'pagina': b['pagina']})
        for v in elementos:
            completo = unir(v['piezas'])
            completo = re.sub(r'\s+([.,;:])', r'\1', completo)
            titulo = frase_titulo(completo)
            puntos.append({
                'apartado': len(apartados),
                'pagina': v['pagina'],
                'titulo': titulo,
                'texto': completo,
            })
    return apartados, puntos


CFG = {
    'id': 'prc',
    'partido': 'Partido Regionalista de Cantabria',
    'siglas': 'PRC',
    'comunidad': 'Cantabria',
    'color': '#c2ce00',
    'claro': '#eef2b3',
    'programa': 'Prioridades de Gobierno 2015-2019',
    'subtitulo': 'Programa electoral del Partido Regionalista de Cantabria (Miguel Ángel Revilla) para las elecciones al Parlamento de Cantabria del 24 de mayo de 2015',
    'elecciones': 'Elecciones al Parlamento de Cantabria · 24 de mayo de 2015',
    'pdf': '/programas/prc-programa-cantabria-2015.pdf',
    'paginas': 32,
    'fecha': '2015-04-30',
    'fuente': 'https://docs.prc.es/web_prc/docs/58212853987470a450bab8b5161e68d8.pdf',
    'unidad': 'propuesta',
    'presentacion': '',
    'presentacion_titulo': 'Presentación',
    'observaciones': [
        'Folleto apaisado «Prioridades de Gobierno 2015-2019» del PRC (32 páginas) con 13 bloques temáticos.',
        'Cada bloque temático cuenta como bloque y cada viñeta («•») cuenta como una propuesta. Las introducciones y los epígrafes en 14 pt no se cuentan.',
    ],
    'categorias': {
        1: 'empleo',            # Empleo estable y de calidad para todos
        2: 'innovacion',        # Un modelo económico basado en el conocimiento y la innovación
        3: 'fiscalidad',        # Una política económica y fiscal social y orientada a la actividad productiva
        4: 'innovacion',        # Un destino turístico de referencia
        5: 'rural',             # Una región sostenible y equilibrada, en la que todos los municipios cuenten
        6: 'infraestructuras',  # Cantabria cohesionada
        7: 'social',            # Una acción política social y solidaria
        8: 'social',            # Avanzando en igualdad y cooperación al desarrollo
        9: 'sanidad',           # Excelencia sanitaria
        10: 'educacion',        # Educación de calidad
        11: 'identidad',        # Promoción de la cultura y el deporte identitarios
        12: 'administracion',   # Honradez y eficacia en las Administraciones Públicas
        13: 'social',           # Un futuro prometedor para la juventud
    },
    'retoques_titulos': {},
    'excepciones': {},
    'cifras': [
        {'valor': '25.000', 'unidad': 'puestos de trabajo',
         'texto': 'plan transversal para la reactivación del empleo con el objetivo de generar al menos 25.000 puestos de trabajo',
         'contexto': 'El objetivo es generar al menos 25.000 puestos de trabajo'},
        {'valor': '20 millones €', 'unidad': 'Fondo de Cooperación Municipal',
         'texto': 'recuperar el Fondo de Cooperación Municipal con una dotación mínima de 20 millones de euros',
         'contexto': 'dotando el mismo de una cuantía mínima de 20 millones de euros'},
        {'valor': '17 millones €', 'unidad': 'competencias municipales impropias',
         'texto': 'ley para regular la financiación de las competencias municipales impropias dotada con 17 millones de euros',
         'contexto': 'competencias municipales impropias dotada con 17 millones de euros'},
        {'valor': '8 millones €', 'unidad': 'empleo local',
         'texto': 'plan empresarial de empleo local dotado con 8 millones de euros',
         'contexto': 'Plan empresarial de empleo local con 8 millones de euros'},
        {'valor': '25 millones €', 'unidad': 'infraestructura municipal',
         'texto': 'plan de choque de obras de infraestructura municipal dotado con 25 millones de euros',
         'contexto': 'obras de infraestructura municipal dotado con 25 millones de euros'},
        {'valor': '15 millones €', 'unidad': 'Plan Concertado Servicios Sociales',
         'texto': 'recuperar el Plan Concertado de Servicios Sociales hasta al menos 15 millones de euros',
         'contexto': 'hasta devolverla como mínimo a los 15 millones de euros del año 2011'},
        {'valor': '+10 % anual', 'unidad': 'IDIVAL Valdecilla',
         'texto': 'incrementar en un 10 % anual el presupuesto del Instituto de Investigación Marqués de Valdecilla',
         'contexto': 'Incrementaremos en un 10% anual la dotación presupuestaria'},
        {'valor': '4,5 millones €', 'unidad': 'Garantía Juvenil',
         'texto': 'destinar 4,5 millones de euros a la puesta en marcha de la Garantía Juvenil para menores de 30 años',
         'contexto': 'Destinaremos 4.500.000 euros para la puesta en marcha de la Garantía Juvenil'},
        {'valor': '5 millones €', 'unidad': 'capital riesgo joven',
         'texto': 'fondo especial de capital riesgo joven dotado con 5 millones de euros para menores de 35 años',
         'contexto': 'dotado con 5 millones de euros para proyectos y empresas desarrolladas por personas menores de 35 años'},
    ],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

NOTA = (
    'El texto se extrae del PDF «Prioridades de Gobierno 2015-2019» del PRC ({pdf}). '
    'Cada uno de los 13 bloques temáticos es un bloque y cada viñeta («•») es una propuesta ({n} en total); '
    'el título es su primera frase. La introducción y los epígrafes no se cuentan. '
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
