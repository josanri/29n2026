"""Extrae el programa electoral de Ciutadans (C's) para las elecciones al Parlament de Catalunya del 27 de septiembre de 2015 (138 páginas, catalán).

Copia de la Biblioteca del Parlament de Catalunya en Memòria Digital de Catalunya (id 23488, OCR de Acrobat Pro).
Estructura (índice en pág. 2; la página impresa N corresponde a la página N+1 del PDF):
- Cap. I (págs. 3-7): introducción («El projecte de Ciutadans per la convivència i la unió»).
- Caps. II a XII (págs. 8-137): 11 bloques temáticos con propuestas numeradas («1. ...», «2. ...») en una sola columna
  (x ≈ 85-105). Cabecera repetida en y < 68 y pie repetido en y > 775 se descartan.

Uso: python scripts/programas/extract_cs_cat_2015.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
    (1, 8, 'Espanya unida i diversa', 'territorio'),
    (2, 15, 'Una nova forma de fer política: deu en transparència, zero en corrupció, total regeneració', 'democracia'),
    (3, 23, "Dinamització de l'economia i l'ocupació", 'empleo'),
    (4, 50, 'Polítiques socials. Lluita contra la desigualtat', 'social'),
    (5, 71, 'Educació, la millor inversió', 'educacion'),
    (6, 79, 'Sanitat', 'sanidad'),
    (7, 90, "L'energia, font de competitivitat i desenvolupament", 'energia'),
    (8, 100, 'Infraestructures, transports, habitatge i urbanisme', 'infraestructuras'),
    (9, 109, "Modernització de l'Administració", 'administracion'),
    (10, 118, 'Cultura i esports', 'identidad'),
    (11, 127, 'Justícia i seguretat', 'seguridad'),
]


def bloque_de_pag(pno):
    b = 1
    for bid, sp, _, _ in BLOQUES:
        if pno >= sp:
            b = bid
    return b


def parse(doc):
    apartados = [{'titulo': tit, 'pagina': sp} for _, sp, tit, _ in BLOQUES]
    puntos = []
    actual = None
    last_bid = None

    for pno in range(8, len(doc) + 1):
        bid = bloque_de_pag(pno)
        if bid != last_bid:
            if actual:
                puntos.append(actual)
                actual = None
            last_bid = bid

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
                if y0 < 68 or y0 > 770:
                    continue
                txt = ''.join(s['text'] for s in spans).replace('\xa0', ' ').replace('\uf0b7', '').strip()
                if not txt or txt in ('•', '·', ''):
                    continue
                lines.append((y0, x0, txt))

        lines.sort(key=lambda r: (round(r[0], 1), r[1]))
        # Agrupar piezas en la misma línea (número suelto + texto a su derecha)
        merged = []
        for y0, x0, txt in lines:
            if merged and abs(merged[-1][0] - y0) <= 3.5 and x0 > merged[-1][1]:
                merged[-1] = (merged[-1][0], merged[-1][1], merged[-1][2] + ' ' + txt)
            else:
                merged.append((y0, x0, txt))

        for y0, x0, txt in merged:
            # Ignorar títulos de capítulo en números romanos (o OCR «11.» solo)
            if re.match(r'^(?:[IVX]+|11|Ill)\.\s+[A-ZÀ-Ý]', txt) and len(txt) < 100 and pno in {sp for _, sp, _, _ in BLOQUES}:
                if actual:
                    puntos.append(actual)
                    actual = None
                continue
            m = re.match(r'^(\d{1,3})\.\s+(.*)$', txt)
            if m and x0 < 120 and len(m.group(2).strip()) >= 8:
                if actual:
                    puntos.append(actual)
                actual = {'apartado': bid, 'pagina': pno, 'piezas': [m.group(2).strip()]}
            elif actual is not None:
                actual['piezas'].append(txt)

    if actual:
        puntos.append(actual)
    return apartados, puntos


CFG = {
    'id': 'cs',
    'partido': 'Ciutadans',
    'siglas': 'Cs',
    'resultados': ["C's", 'Cs'],
    'color': '#eb6109',
    'claro': '#fad4b8',
    'programa': 'Un projecte per la convivència',
    'subtitulo': 'Programa electoral de Ciutadans per a les eleccions al Parlament de Catalunya del 27 de setembre de 2015',
    'elecciones': 'Elecciones al Parlament de Catalunya · 27 de septiembre de 2015',
    'pdf': '/programas/cs-programa-27s-2015.pdf',
    'fuente': 'https://mdc.csuc.cat/digital/api/collection/eleccionsprog/id/23488/download',
    'paginas': 138,
    'fecha': '2015-09-05',
    'unidad': 'propuesta',
    'observaciones': [
        'Copia de la Biblioteca del Parlament de Catalunya en Memòria Digital de Catalunya (id 23488, con capa de texto OCR de Acrobat). En catalán, sin traducción al castellano. Recoge las propuestas numeradas de los capítulos II a XII (el capítulo I es la introducción política).',
    ],
    'presentacion': (
        'Ciutadans-C’s defensa la convivència, oferint un projecte polític de reformes, canvis econòmics i socials, '
        'tolerància, lleialtat, confiança i respecte mutu amb capacitat integradora per afrontar els reptes del '
        'segle XXI, defensant la unió i la igualtat de drets civils, polítics i econòmics.'
    ),
    'categorias': {bid: cat for bid, _, _, cat in BLOQUES},
    'excepciones': {},
    'cifras': [
        {
            'valor': '25 %',
            'unidad': 'del PIB peso del sector industrial',
            'texto': 'Reindustrialización de Cataluña',
            'contexto': "pes de la indústria assoleixi el 25 per cent",
        },
        {
            'valor': '7,2 %',
            'unidad': 'sobre beneficios a autónomos por debajo del SMI (cuota cero mensual)',
            'texto': 'Cuota de autónomos por ingresos reales',
            'contexto': 'un 7,2 per cent',
        },
        {
            'valor': '3 %',
            'unidad': 'del PIB en I+D+i (objetivo Europa 2020)',
            'texto': 'Inversión en I+D+i',
            'contexto': "consecució de l'objectiu del 3 per cent marcat per Europa 2020",
        },
        {
            'valor': '1 M€',
            'unidad': 'mínimo exento por hijo en el Impuesto de Sucesiones',
            'texto': 'Mínimo exento en Sucesiones',
            'contexto': "herències inferiors a l milió d'euros per fill",
        },
        {
            'valor': '2,2 %',
            'unidad': 'del PIB en políticas de infancia',
            'texto': 'Inversión en infancia',
            'contexto': 'inversió en infància fins aconseguir el 2,2 per cent del PIB',
        },
        {
            'valor': '-50 %',
            'unidad': 'Impuesto de Transmisiones Patrimoniales en primera vivienda',
            'texto': 'Rebaja del ITP en primera vivienda',
            'contexto': "Reduirem en un 50 per cent el gravamen de l'Impost sobre Transmissions Patrimonials",
        },
    ],
    'cifras_medida': [],
    'plazos': [
        {
            'plazo': '2020',
            'texto': 'Alcanzar el objetivo del 3 % del PIB en I+D+i marcado por Europa 2020',
            'prueba': "consecució de l'objectiu del 3 per cent marcat per Europa 2020",
        },
    ],
    'orden_plazos': ['2020'],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
