"""Extrae el «Plan para Cataluña» del Partido Popular de Cataluña para las elecciones al Parlament del 12 de mayo de 2024 (9 páginas).

Copia de la Biblioteca del Parlament de Catalunya en Memòria Digital de Catalunya (id 24730).
El PDF (Adobe InDesign 19.4, 2024-05-09) tiene:
- Portada (pág. 1), presentación (pág. 2), índice de 10 bloques (pág. 3) y 50 medidas numeradas del 1 al 50 (págs. 4-8).
- Tipografía: Sohne-Dreiviertelfett 12,5 pt (#314785) al inicio de cada medida («N.\t ...») y Sohne-Buch 12,5 pt (#1d1d1b) en continuaciones.

Uso: python scripts/programas/extract_pp_cat_2024.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

BLOQUES = [
    (1, 4, 'Adelgazamiento radical de la estructura política de la Generalitat', 'administracion', (1, 4)),
    (2, 4, 'Autopista fiscal', 'fiscalidad', (5, 9)),
    (3, 5, 'Recuperar los mejores servicios públicos de España', 'sanidad', (10, 17)),
    (4, 5, 'Desregulación y eliminación de barreras a la iniciativa individual', 'administracion', (18, 22)),
    (5, 6, 'Defensa de la libertad y la propiedad privada', 'vivienda', (23, 27)),
    (6, 6, 'Plan de choque contra la inseguridad', 'seguridad', (28, 31)),
    (7, 7, 'Energía y agua baratas y suficientes para todos los catalanes', 'energia', (32, 37)),
    (8, 7, 'Atracción del talento y la inversión', 'empleo', (38, 41)),
    (9, 8, 'Reconocer a nuestras clases medias', 'familia', (42, 47)),
    (10, 8, 'Plan catalán de vivienda', 'vivienda', (48, 50)),
]


def bloque_de(n):
    for bid, _, _, _, (a, b) in BLOQUES:
        if a <= n <= b:
            return bid
    raise ValueError(f'Medida fuera de rango: {n}')


def parse(doc):
    apartados = [{'titulo': tit, 'pagina': pag} for _, pag, tit, _, _ in BLOQUES]
    puntos = []
    actual = None

    for pno in range(4, 9):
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
                if y0 > 800 or sz > 16:
                    continue
                txt = ''.join(s['text'] for s in spans).replace('\xa0', ' ').strip()
                if not txt or txt == 'Cataluña será la Comunidad Autónoma con los impuestos más bajos de España.':
                    continue
                lines.append((y0, x0, txt))

        lines.sort(key=lambda r: (round(r[0], 1), r[1]))
        for y0, x0, txt in lines:
            m = re.match(r'^(\d{1,2})\.\s+(.*)$', txt)
            if m and x0 < 50:
                if actual:
                    puntos.append(actual)
                num = int(m.group(1))
                rest = m.group(2).strip().replace('Plussalarial', 'Plus salarial').replace(' .', '.')
                actual = {'apartado': bloque_de(num), 'pagina': pno, 'piezas': [rest]}
            elif actual is not None:
                actual['piezas'].append(txt.replace('Plussalarial', 'Plus salarial').replace(' .', '.'))

    if actual:
        puntos.append(actual)
    assert len(puntos) == 50, f'Esperadas 50 medidas, obtenidas {len(puntos)}'
    return apartados, puntos


CFG = {
    'id': 'pp',
    'partido': 'Partido Popular de Cataluña',
    'siglas': 'PP',
    'resultados': ['PP'],
    'color': '#1d84ce',
    'claro': '#bfddf5',
    'programa': 'Plan para Cataluña',
    'subtitulo': '50 medidas del Partido Popular de Cataluña para las elecciones al Parlament del 12 de mayo de 2024',
    'elecciones': 'Elecciones al Parlamento de Cataluña · 12 de mayo de 2024',
    'pdf': '/programas/pp-plan-para-cataluna-2024.pdf',
    'fuente': 'https://mdc.csuc.cat/digital/api/collection/eleccionsprog/id/24730/download',
    'paginas': 9,
    'fecha': '2024-05-09',
    'unidad': 'medida',
    'total': 50,
    'observaciones': [
        'Copia de la Biblioteca del Parlament de Catalunya en Memòria Digital de Catalunya (id 24730). Recoge las 50 medidas numeradas en 10 bloques del «Plan para Cataluña» del PP para el 12M de 2024.',
    ],
    'presentacion': (
        'Cataluña puede y debe recuperar su futuro. El «Plan para Cataluña» es una guía para recuperar la '
        'prosperidad y la pujanza perdidas, poner el acento en aquello que nos une y cambiar las prioridades '
        'de la Generalitat en torno a la libertad económica, una educación de calidad, barrios seguros, fin de '
        'las listas de espera sanitarias y vivienda asequible para los jóvenes.'
    ),
    'categorias': {bid: cat for bid, _, _, cat, _ in BLOQUES},
    'excepciones': {
        'educacion': [13, 14, 15],
        'social': [16, 17, 46, 47],
        'innovacion': [22, 25, 26, 27],
        'inmigracion': [29],
        'justicia': [31],
        'infraestructuras': [34, 35],
        'rural': [36, 37],
        'fiscalidad': [39],
        'exterior': [41],
    },
    'cifras': [
        {
            'valor': '21',
            'unidad': 'delegaciones exteriores de la Generalitat cerradas',
            'texto': 'Cierre de «embajadas» catalanas',
            'contexto': 'las 21 Delegaciones del Gobierno de la Generalitat en el exterior',
        },
        {
            'valor': '40 %',
            'unidad': 'tipo máximo conjunto de IRPF',
            'texto': 'Rebaja del tramo autonómico del IRPF',
            'contexto': 'nadie pague más de un 40% en conjunto',
        },
        {
            'valor': '15',
            'unidad': 'impuestos propios eliminados',
            'texto': 'Supresión de tributos propios',
            'contexto': 'Eliminación de todos los impuestos propios (15)',
        },
        {
            'valor': '100 días',
            'unidad': 'plazo máximo de espera quirúrgica (50 en urgentes)',
            'texto': 'Lista de Espera Quirúrgica 0',
            'contexto': 'si en el plazo de 100 días (50 en intervenciones importantes/urgentes)',
        },
        {
            'valor': '3.000 M€',
            'unidad': 'en 5 años para infraestructuras hídricas',
            'texto': 'Plan de infraestructuras hídricas',
            'contexto': '3.000 millones para un Plan de inversión en renovación de infraestructuras hídricas catalanas en 5 años',
        },
        {
            'valor': '80 %',
            'unidad': 'reducción de pérdidas de agua en regadíos',
            'texto': 'Modernización de regadíos',
            'contexto': 'minimizar las pérdidas de agua en la agricultura catalana un 80%',
        },
        {
            'valor': 'Tarifa 0',
            'unidad': 'durante dos años para todos los nuevos autónomos',
            'texto': 'Tarifa 0 para nuevos autónomos',
            'contexto': 'Tarifa 0 durante dos años para TODOS los nuevos autónomos',
        },
        {
            'valor': '100 %',
            'unidad': 'exención de ITP para vivienda de menores de 35 años',
            'texto': 'Exención del ITP a jóvenes',
            'contexto': 'Exención del 100% del ITP para la compra de vivienda de menores de 35 años',
        },
        {
            'valor': '15 %',
            'unidad': 'aval hipotecario para jóvenes catalanes',
            'texto': 'Aval para hipotecas jóvenes',
            'contexto': 'Aval de hasta el 15% del total de la vivienda',
        },
        {
            'valor': '3.000 €',
            'unidad': 'deducción fiscal a arrendadores para jóvenes, mayores o vulnerables',
            'texto': 'Deducción fiscal al alquiler',
            'contexto': 'Deducción fiscal de hasta 3.000 euros a los arrendadores',
        },
    ],
    'cifras_medida': [],
    'plazos': [
        {
            'plazo': 'Minuto cero',
            'texto': 'Decreto de derogación de todas las normas vigentes en desuso',
            'prueba': 'Decreto MINUTO CERO de derogación',
        },
        {
            'plazo': '5 años',
            'texto': 'Plan de inversión de 3.000 millones en infraestructuras hídricas',
            'prueba': 'infraestructuras hídricas catalanas en 5 años',
        },
    ],
    'orden_plazos': ['Minuto cero', '5 años'],
    'deroga': {
        'Decreto MINUTO CERO de derogación': 'Normas vigentes en desuso (Decreto Minuto Cero)',
    },
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
