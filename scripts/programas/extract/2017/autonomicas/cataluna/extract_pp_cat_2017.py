"""Extrae «Una porta al futur. Les 150 propostes del Partit Popular Català» (21D de 2017, 18 páginas, catalán).

Copia de la Biblioteca del Parlament de Catalunya en Memòria Digital de Catalunya (id 23052).
El PDF (Adobe Illustrator CC 2015.3, 2017-12-07) tiene:
- Portada (pág. 1), carta de Xavier García Albiol e introducción (págs. 2-5), 150 propuestas numeradas en 3 bloques
  («Què farem?» págs. 6-8, «Com ho farem?» págs. 9-13, «Per què?» págs. 14-17) y contrato final (pág. 18).
- Tipografía: bloques en Gotham-Bold 35,7 pt (#009bde); inicio de cada medida en Gotham-Bold 13 pt (#009bde, «N. ...»)
  y continuación en Gotham-Book 10 pt (#000000).

Uso: python scripts/programas/extract_pp_cat_2017.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
    (1, 6, 'Què farem?', 'territorio'),
    (2, 9, 'Com ho farem?', 'fiscalidad'),
    (3, 14, 'Per què?', 'social'),
]


def limpia_cat(txt):
    txt = txt.replace('ﬁ', 'fi').replace('ﬂ', 'fl').replace('\xa0', ' ')
    txt = re.sub(r'([A-Za-zÀ-ÿ])•([A-Za-zÀ-ÿ])', r'\1·\2', txt)
    return txt.strip()


def parse(doc):
    apartados = [{'titulo': tit, 'pagina': pag} for _, pag, tit, _ in BLOQUES]
    puntos = []
    bloque_actual = 0
    actual = None

    for pno in range(6, 18):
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
                col = spans[0]['color']
                fn = spans[0]['font']
                if y0 > 800 or col == 0xFFFFFF:
                    continue
                if 'Georgia' in fn:
                    continue
                txt = limpia_cat(''.join(s['text'] for s in spans))
                if not txt or txt == '#LaSolucióÉsPP':
                    continue
                lines.append((y0, x0, sz, col, fn, txt))

        lines.sort(key=lambda r: (round(r[0], 1), r[1]))
        for y0, x0, sz, col, fn, txt in lines:
            if sz >= 30.0 and col == 0x009BDE:
                if actual:
                    puntos.append(actual)
                    actual = None
                bloque_actual += 1
                continue
            if bloque_actual == 0:
                continue
            m = re.match(r'^(\d{1,3})\.\s+(.*)$', txt)
            if m and sz >= 12.0 and col == 0x009BDE:
                if actual:
                    puntos.append(actual)
                actual = {'apartado': bloque_actual, 'pagina': pno, 'piezas': [m.group(2).strip()]}
            elif actual is not None:
                actual['piezas'].append(txt)

    if actual:
        puntos.append(actual)
    return apartados, puntos


CFG = {
    'id': 'pp',
    'partido': 'Partit Popular Català',
    'siglas': 'PP',
    'resultados': ['PP'],
    'color': '#1d84ce',
    'claro': '#bfddf5',
    'programa': 'Una porta al futur',
    'subtitulo': 'Les 150 propostes del Partit Popular Català per a les eleccions al Parlament de Catalunya del 21 de desembre de 2017',
    'elecciones': 'Elecciones al Parlament de Catalunya · 21 de diciembre de 2017',
    'pdf': '/programas/pp-una-porta-al-futur-2017.pdf',
    'fuente': 'https://mdc.csuc.cat/digital/api/collection/eleccionsprog/id/23052/download',
    'paginas': 18,
    'fecha': '2017-12-07',
    'unidad': 'propuesta',
    'observaciones': [
        'Copia de la Biblioteca del Parlament de Catalunya en Memòria Digital de Catalunya (id 23052). En catalán, sin traducción al castellano. Recoge las propuestas numeradas en los tres bloques («Què farem?», «Com ho farem?», «Per què?»).',
    ],
    'presentacion': (
        'El programa electoral del Partit Popular és una proposta per tornar a la normalitat i la tranquil·litat, '
        'regenerar la convivència, recuperar el teixit empresarial perdut amb estabilitat política, millorar la '
        'gestió pública i la seguretat jurídica i centrar-se en el creixement econòmic i l’ocupació.'
    ),
    'categorias': {bid: cat for bid, _, _, cat in BLOQUES},
    'excepciones': {},
    'cifras': [
        {
            'valor': '-50 %',
            'unidad': 'gasto en publicidad institucional de la Generalitat',
            'texto': 'Recorte de publicidad institucional',
            'contexto': 'Reduirem en un 50%, com a mínim, la despesa en publicitat institucional',
        },
        {
            'valor': '8 %',
            'unidad': 'límite máximo de temporalidad en los servicios públicos',
            'texto': 'Límite a la temporalidad pública',
            'contexto': 'evitarem que la temporalitat superi el 8% en cada sector',
        },
        {
            'valor': '-17 %',
            'unidad': 'IRPF a rentas menores de 12.500 € (pasan al 10 %)',
            'texto': 'Rebaja del IRPF a rentas bajas',
            'contexto': "Reduirem un 17% l'IRPF de les rendes menors a 12.500 euros",
        },
        {
            'valor': '99 %',
            'unidad': 'bonificación de Donaciones para vivienda habitual o negocio',
            'texto': 'Bonificación del Impuesto de Donaciones',
            'contexto': "Bonificarem al 99% l'Impost de Donacions",
        },
        {
            'valor': '1.882 M€',
            'unidad': 'inversión en la red de Rodalies hasta 2020',
            'texto': 'Inversión en Rodalies',
            'contexto': 'invertirà 1.882 milions a la xarxa de Rodalies',
        },
        {
            'valor': '> 80 %',
            'unidad': 'del gasto no financiero a Educación, Sanidad y Servicios Sociales',
            'texto': 'Prioridad de gasto social',
            'contexto': 'Dedicarem més del 80% de la despesa no financera disponible',
        },
        {
            'valor': '6 %',
            'unidad': 'del PIB destinado a Educación',
            'texto': 'Financiación educativa',
            'contexto': 'Destinarem a Educació el 6% del PIB',
        },
        {
            'valor': '100.000',
            'unidad': 'plazas de 0 a 3 años con cobertura pública',
            'texto': 'Educación infantil 0-3 años',
            'contexto': 'Oferirem 100.000 places de 0 a 3 anys amb cobertura pública',
        },
        {
            'valor': '-30 %',
            'unidad': 'tasas universitarias en primera convocatoria',
            'texto': 'Rebaja de tasas universitarias',
            'contexto': 'Baixarem un 30% les taxes universitàries en primera convocatòria',
        },
        {
            'valor': '60 días',
            'unidad': 'plazo máximo legal para operaciones no urgentes',
            'texto': 'Límite legal de lista de espera',
            'contexto': 'en un temps màxim de 60 dies',
        },
        {
            'valor': '30 €/mes',
            'unidad': 'Abono 30/30 de transporte en toda Cataluña para menores de 30 años',
            'texto': 'Abono joven de transporte',
            'contexto': 'Costarà 30 euros / mes i servirà per a menors de 30 anys',
        },
    ],
    'cifras_medida': [],
    'plazos': [
        {
            'plazo': '2018',
            'texto': 'Finalizar la autovía de conexión entre la ronda litoral y la C-32',
            'prueba': "El 2018 estarà acabada l'autovia de connexió entre la ronda litoral i la C-32",
        },
        {
            'plazo': 'Diciembre 2018',
            'texto': 'Poner en marcha el tren lanzadera a El Prat y la doble vía Tarragona-Vandellòs',
            'prueba': "Al desembre de 2018 estaran en marxa el tren llançadora a l'aeroport del Prat",
        },
        {
            'plazo': '2019',
            'texto': 'Devolver las pagas extraordinarias pendientes a los empleados públicos antes de 2019',
            'prueba': "perquè en cap cas s'estengui més enllà del 2019",
        },
        {
            'plazo': '2019',
            'texto': 'Concluir la variante de Vallirana',
            'prueba': 'El 2019 estarà conclosa la variant de Vallirana',
        },
        {
            'plazo': '2020',
            'texto': 'Invertir 1.882 millones en la red de Rodalies entre 2017 y 2020',
            'prueba': 'invertirà 1.882 milions a la xarxa de Rodalies',
        },
        {
            'plazo': '2018–2021',
            'texto': 'Estabilizar y consolidar las plantillas de la Generalitat',
            'prueba': 'per als anys 2018-2021 aprovant una oferta pública',
        },
    ],
    'orden_plazos': ['2018', 'Diciembre 2018', '2019', '2020', '2018–2021'],
    'deroga': {
        'Derogarem les multes lingüístiques': 'Multas lingüísticas en la rotulación comercial',
        'Derogarem les reformes legals del Govern independentista': 'Reformas legales de la Generalitat sobre ocupaciones ilegales',
    },
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
