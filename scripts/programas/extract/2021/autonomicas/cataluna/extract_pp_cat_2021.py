"""Extrae «101 propostes per una Catalunya millor» del Partit Popular Català (14F de 2021, 16 páginas, catalán).

Copia de la Biblioteca del Parlament de Catalunya en Memòria Digital de Catalunya (id 23708).
El PDF (InDesign CS6, 2021-02-02) tiene:
- Portada (pág. 1), índice (pág. 3), 10 objetivos (págs. 4-5) y 101 propuestas numeradas en 20 áreas (págs. 6-14).
- Tipografía: bloques en NexaBlack 16 pt (#005db9); propuestas en Nexa-Book 11 pt (#000000, «N.\t ...» en x=57).

Uso: python scripts/programas/extract_pp_cat_2021.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from prog_lib import ejecutar  # noqa: E402

CAT_BLOQUE = {
    1: 'sanidad',
    2: 'social',
    3: 'vivienda',
    4: 'educacion',
    5: 'identidad',
    6: 'identidad',
    7: 'energia',
    8: 'empleo',
    9: 'innovacion',
    10: 'empleo',
    11: 'innovacion',
    12: 'innovacion',
    13: 'exterior',
    14: 'fiscalidad',
    15: 'territorio',
    16: 'seguridad',
    17: 'inmigracion',
    18: 'democracia',
    19: 'administracion',
    20: 'justicia',
}


def parse(doc):
    apartados = []
    puntos = []
    actual = None

    for pno in range(6, 15):
        page = doc[pno - 1]
        lines = []
        for b in page.get_text('dict')['blocks']:
            if b.get('type') != 0:
                continue
            for l in b['lines']:
                spans = [s for s in l['spans'] if s['text'].strip()]
                if not spans:
                    continue
                y0 = min(s['bbox'][1] for s in spans)
                x0 = min(s['bbox'][0] for s in spans)
                sz = max(s['size'] for s in spans)
                fn = spans[0]['font']
                if y0 < 50 or y0 > 800:
                    continue
                txt = ''.join(s['text'] for s in spans).replace('\xa0', ' ').strip()
                if not txt:
                    continue
                lines.append((y0, x0, sz, fn, txt))

        lines.sort(key=lambda r: (round(r[0], 1), r[1]))
        for y0, x0, sz, fn, txt in lines:
            if 'NexaBlack' in fn and sz >= 15.0:
                if txt.upper().startswith('INTRODUCCI'):
                    continue
                if actual:
                    puntos.append(actual)
                    actual = None
                tit = txt.replace('INMIGRACIÓ', 'IMMIGRACIÓ')
                apartados.append({'titulo': tit, 'pagina': pno})
                continue
            if not apartados:
                continue
            m = re.match(r'^(\d{1,3})\.\s+(.*)$', txt)
            if m and x0 < 65:
                if actual:
                    puntos.append(actual)
                actual = {'apartado': len(apartados), 'pagina': pno, 'piezas': [m.group(2).strip()]}
            elif actual is not None:
                actual['piezas'].append(txt)

    if actual:
        puntos.append(actual)
    assert len(apartados) == 20, f'Esperados 20 bloques, obtenidos {len(apartados)}'
    assert len(puntos) == 101, f'Esperadas 101 propuestas, obtenidas {len(puntos)}'
    return apartados, puntos


CFG = {
    'id': 'pp',
    'partido': 'Partit Popular Català',
    'siglas': 'PP',
    'resultados': ['PP'],
    'color': '#1d84ce',
    'claro': '#bfddf5',
    'programa': '101 propostes per una Catalunya millor',
    'subtitulo': 'Programa electoral del Partit Popular Català per a les eleccions al Parlament de Catalunya del 14 de febrer de 2021',
    'elecciones': 'Elecciones al Parlament de Catalunya · 14 de febrero de 2021',
    'pdf': '/programas/pp-101-propostes-2021.pdf',
    'fuente': 'https://mdc.csuc.cat/digital/api/collection/eleccionsprog/id/23708/download',
    'paginas': 16,
    'fecha': '2021-02-02',
    'unidad': 'propuesta',
    'total': 101,
    'observaciones': [
        'Copia de la Biblioteca del Parlament de Catalunya en Memòria Digital de Catalunya (id 23708). En catalán, sin traducción al castellano. Recoge las 101 propuestas numeradas en 20 áreas.',
    ],
    'presentacion': (
        'El Partit Popular Català es presenta a les eleccions al Parlament del 14 de febrer de 2021 amb un projecte '
        'sòlid, positiu i integrador que es vertebra en el reforç del sistema sanitari, la recuperació de l’economia '
        'i l’ocupació, i la reconciliació entre catalans després de la fractura provocada per l’independentisme.'
    ),
    'categorias': CAT_BLOQUE,
    'excepciones': {
        'rural': [48],
        'infraestructuras': [55],
        'identidad': [72, 78],
        'seguridad': [71, 74],
        'educacion': [75, 77],
        'vivienda': [82],
    },
    'cifras': [
        {
            'valor': '25 %',
            'unidad': 'mínimo de horas y dos asignaturas troncales por lengua oficial',
            'texto': 'Bilingüismo escolar mínimo',
            'contexto': 'un 25% d’hores i dues assignatures troncals',
        },
        {
            'valor': '160.000',
            'unidad': 'beneficiarios de beca-comedor en verano',
            'texto': 'Beca-comedor en verano',
            'contexto': 'la beca-menjador a 160.000 beneficiaris',
        },
        {
            'valor': '1,4 %',
            'unidad': 'del presupuesto de la Generalitat para Cultura',
            'texto': 'Presupuesto de Cultura',
            'contexto': 'a l’1,4% del pressupost de la Generalitat',
        },
        {
            'valor': '1 %',
            'unidad': 'del presupuesto de la Generalitat para Deportes',
            'texto': 'Presupuesto de Deportes',
            'contexto': 'l’objectiu d’arribar a l’1%',
        },
        {
            'valor': '125 M€',
            'unidad': 'más para la industria de la automoción y movilidad',
            'texto': 'Apoyo a la automoción',
            'contexto': 'incrementant en 125 milions d’euros el pressupost',
        },
        {
            'valor': '100.000 €',
            'unidad': 'préstamos y avales al 0 % para microempresas y autónomos',
            'texto': 'Liquidez para autónomos y micropymes',
            'contexto': 'préstecs i avals de fins a 100.000 euros',
        },
        {
            'valor': '-3,5 pt',
            'unidad': 'rebaja media de IRPF a rentas medias y bajas',
            'texto': 'Rebaja autonómica del IRPF',
            'contexto': 'pagaran 3,5 punts menys de mitjana',
        },
        {
            'valor': '99 %',
            'unidad': 'bonificación en Sucesiones y Donaciones (primer grado)',
            'texto': 'Sucesiones y Donaciones',
            'contexto': 'bonificat al 99% a tots els hereus de primer grau',
        },
        {
            'valor': '-30 %',
            'unidad': 'subvenciones por gastos electorales a partidos',
            'texto': 'Recorte de subvenciones electorales',
            'contexto': 'reduint, al menys en un 30%, les subvencions per a despeses electorals',
        },
        {
            'valor': '-50 %',
            'unidad': 'entes del sector público instrumental',
            'texto': 'Reducción del sector público instrumental',
            'contexto': 'reduir un 50% el nombre total d’ens',
        },
    ],
    'cifras_medida': [],
    'plazos': [
        {
            'plazo': '2021',
            'texto': 'Ampliar durante todo 2021 la moratoria de impuestos propios a sectores afectados por la COVID-19',
            'prueba': 'durant tot l’any 2021, la moratòria',
        },
        {
            'plazo': '31/12/2021',
            'texto': 'Moratoria del impuesto sobre estancias en establecimientos turísticos hasta final de 2021',
            'prueba': 'fins al 31 de desembre de 2021',
        },
    ],
    'orden_plazos': ['2021', '31/12/2021'],
    'deroga': {
        'Derogarem les multes lingüístiques': 'Multas lingüísticas en la rotulación comercial',
    },
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
