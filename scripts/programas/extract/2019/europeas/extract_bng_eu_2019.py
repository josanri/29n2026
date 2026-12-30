"""Extrae el programa del BNG para las elecciones al Parlamento Europeo (26M 2019, 19 páginas, en gallego).

Maquetación del PDF:
- Páginas 1 a 2: portada y subtítulo.
- Páginas 3 a 12: «Decálogo de principios inspiradores da actuación do BNG no Parlamento Europeo 2019-2024» (01 a 10).
- Páginas 13 a 19: «30 Medidas Urxentes» (1. a 30.).

Uso: python scripts/programas/extract_bng_eu_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
from prog_lib import ejecutar, unir

TITULOS_URXENTES = {
    1: 'Nova Política Agraria e soberanía alimentaria',
    2: 'Novo estatus pesqueiro para Galiza e fin do principio de estabilidade relativa',
    3: 'Defensa da capacidade produtiva do sector naval',
    4: 'Derrogación das condicións abusivas do artigo 135 e defensa dos servizos públicos',
    5: 'Tratados bilaterais xustos fronte ao TTIP, CETA e JAFTA',
    6: 'Creación dunha renda social europea',
    7: 'Taxa ás transaccións especulativas e erradicación dos paraísos fiscais',
    8: 'Factor demográfico nos fondos de cohesión',
    9: 'Xornada laboral de 35 horas e fuso horario de Greenwich',
    10: 'Rexeitamento da Troika e control democrático das institucións',
    11: 'Protección de migrantes e refuxiados e visado humanitario europeo',
    12: 'Alternativas feministas e loita contra a violencia machista',
    13: 'Memoria democrática e ilegalización de fundacións fascistas',
    14: 'Apoio ás linguas minorizadas e oficialidade do galego na UE',
    15: 'Soberanía enerxética, renovábeis e tarifa eléctrica galega',
    16: 'Prevención, reciclaxe e compostaxe fronte á incineración de SOGAMA',
    17: 'Saneamento integral das rías e dos ríos galegos',
    18: 'Protección dos espazos naturais fronte a megaproxectos',
    19: 'Nova política de transporte, Corredor Atlántico e seguridade ferroviaria',
    20: 'Política de paz e desaparición do euroexército',
    21: 'Universidade pública fronte á mercantilización e bolsas Erasmus',
    22: 'Benestar animal e supresión de axudas á tauromaquia',
    23: 'Revisión da política prohibicionista sobre as drogas',
    24: 'Dereitos das persoas LGBTI',
    25: 'Defensa dunha Europa laica',
    26: 'Brexit o menos lesivo posíbel para Galiza',
    27: 'Loita contra a emigración e apoio ás persoas retornadas',
    28: 'Liberdade de expresión e de prensa',
    29: 'Apoio ás persoas con doenzas e dependencias e investigación do cancro',
    30: 'Software libre fronte aos abusos das multinacionais tecnolóxicas',
}

EXCEPCIONES = {
    'territorio': [1, 2, 18],
    'rural': [3, 11, 12, 32],
    'exterior': [4, 15, 36],
    'democracia': [5, 20, 35, 38],
    'social': [6, 16, 34],
    'identidad': [7, 23, 24],
    'defensa': [8, 30],
    'energia': [9, 25, 26, 27, 28],
    'infraestructuras': [10, 29],
    'innovacion': [13, 40],
    'administracion': [14],
    'fiscalidad': [17],
    'empleo': [19, 37],
    'inmigracion': [21],
    'seguridad': [22],
    'educacion': [31],
    'sanidad': [33, 39],
}


def limpiar_pagina(texto):
    lineas = [l.strip() for l in texto.splitlines() if l.strip()]
    if lineas and lineas[0].startswith('Decálogo de principios do BNG. Europeas 2019'):
        lineas = lineas[1:]
    return lineas


def parse(doc):
    apartados = [
        {'titulo': 'Decálogo de principios', 'pagina': 3},
        {'titulo': '30 Medidas Urxentes', 'pagina': 13},
    ]
    puntos = []

    # Bloque 1: principios 01..10 (páginas 3..12)
    for idx, pnum in enumerate(range(3, 13), 1):
        lineas = limpiar_pagina(doc[pnum - 1].get_text('text'))
        if lineas and re.match(r'^0?\d+$', lineas[0]):
            lineas = lineas[1:]
        # El título son las primeras líneas hasta que empieza la primera frase larga del cuerpo.
        corte = 0
        for i, l in enumerate(lineas):
            if len(l) > 40 or (i > 0 and l.endswith('.')):
                corte = i
                break
        if corte == 0:
            corte = 1
        titulo = unir(lineas[:corte]).strip()
        # Capitalizar Galiza si aparece en minúsculas
        titulo = re.sub(r'\bgaliza\b', 'Galiza', titulo)
        titulo = re.sub(r'\beuropa\b', 'Europa', titulo)
        texto = unir(lineas[corte:]).strip()
        puntos.append({
            'apartado': 1,
            'pagina': pnum,
            'titulo': titulo,
            'texto': texto,
        })

    # Bloque 2: 30 medidas urxentes (páginas 13..19)
    bloque_items = {}
    pag_item = {}
    actual_n = None
    for pnum in range(13, len(doc) + 1):
        lineas = limpiar_pagina(doc[pnum - 1].get_text('text'))
        if pnum == 13 and lineas[:3] == ['30', 'Medidas', 'Urxentes']:
            lineas = lineas[3:]
        for l in lineas:
            m = re.match(r'^(\d{1,2})\.\s+(.*)$', l)
            if m and int(m.group(1)) == (actual_n or 0) + 1:
                actual_n = int(m.group(1))
                bloque_items[actual_n] = [m.group(2).strip()]
                pag_item[actual_n] = pnum
            elif actual_n is not None:
                bloque_items[actual_n].append(l)

    for n in range(1, 31):
        texto = unir(bloque_items[n]).strip()
        puntos.append({
            'apartado': 2,
            'pagina': pag_item[n],
            'titulo': TITULOS_URXENTES[n],
            'texto': texto,
        })

    return apartados, puntos


CFG = {
    'id': 'bng',
    'partido': 'Bloque Nacionalista Galego',
    'siglas': 'BNG',
    'color': '#5bb5e6',
    'claro': '#cce8f8',
    'programa': 'Decálogo de principios e 30 medidas urxentes',
    'subtitulo': 'Decálogo de principios inspiradores da actuación do BNG no Parlamento Europeo 2019-2024',
    'elecciones': 'Elecciones al Parlamento Europeo · 26 de mayo de 2019',
    'pdf': '/programas/bng-europeas-2019.pdf',
    'paginas': 19,
    'fecha': '2019-04-26',
    'fuente': 'https://www.bng.gal/media/bnggaliza/files/2019/04/26/bng_europeas_programa.pdf',
    'total': 40,
    'unidad': 'propuesta',
    'presentacion': lambda doc: (
        'Decálogo de principios inspiradores da actuación do BNG no Parlamento Europeo 2019-2024 '
        'e 30 medidas urxentes presentadas ás eleccións europeas do 26 de maio de 2019.'
    ),
    'presentacion_titulo': 'Sobre o documento',
    'retoques_titulos': {},
    'observaciones': [
        'Recoge el decálogo de principios (10 puntos) y las 30 medidas urgentes del documento oficial del BNG en gallego (original) para las elecciones europeas del 26M de 2019.',
    ],
    'categorias': {1: 'exterior', 2: 'exterior'},
    'excepciones': EXCEPCIONES,
    'cifras': [
        {
            'valor': '35 horas',
            'unidad': 'semanais de xornada laboral',
            'texto': 'Implantación dunha xornada laboral de 35 horas semanais',
            'contexto': '35 horas semanais',
            'medida': 19,
        },
    ],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {
        'Política Común de Defensa e Seguranza': 'Política Común de Defensa e Seguranza da UE',
        'Principio de estabilidade Relativa': 'Principio de estabilidade Relativa',
        'artigo 135 dos tratados comunitarios': 'Condicións abusivas do artigo 135 dos tratados comunitarios',
        'directivas sobre o retorno da inmigración': 'Directivas sobre o retorno da inmigración e Acordo UE-Turquía',
        'contraveñen o disposto nesta': 'Normas que contraveñen a Carta Europea de Linguas Rexionais e Minoritarias',
    },
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
