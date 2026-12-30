"""Extrae «La democràcia sempre guanya» de Esquerra Republicana de Catalunya - Catalunya Sí (21D de 2017, 63 páginas, catalán).

Copia de la Biblioteca del Parlament de Catalunya en Memòria Digital de Catalunya (id 23116).
El PDF (Microsoft Word, 2017-12-04) tiene:
- Portada (pág. 1), índice (págs. 2-3), introducción y balance (I-III, págs. 4-12).
- Parte IV «Fer República»: 50 mesures republicanes de govern (págs. 14-45) en 3 bloques (1.1 Enfortiment econòmic,
  1.2 Cohesió social, 1.3 Enfortiment democràtic) más «Gran diàleg de país» (pág. 46).
- Parte V «La República que farem» (págs. 47-63): 5 eixos, 33 àmbits y los pilars numerados (1., 2., ...).

Uso: python scripts/programas/extract_erc_cat_2017.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
from prog_lib import ejecutar, unir  # noqa: E402

BLOQUES = [
    (1, 14, '50 mesures: Enfortiment econòmic i productiu', 'innovacion'),
    (2, 26, '50 mesures: Cohesió social, benestar i igualtat', 'social'),
    (3, 37, '50 mesures: Enfortiment democràtic, drets i llibertats', 'democracia'),
    (4, 47, 'Eix 1. Una República emprenedora i amb treball digne', 'empleo'),
    (5, 52, 'Eix 2. Una República de benestar amb drets i oportunitats', 'social'),
    (6, 58, 'Eix 3. Una República educadora que aposti per la cultura', 'identidad'),
    (7, 61, 'Eix 4. Una República sostenible i amb equilibri territorial', 'energia'),
    (8, 63, 'Eix 5. Una República oberta al món i compromesa amb la pau', 'exterior'),
]


def limpia_cat(txt):
    txt = txt.replace('ﬁ', 'fi').replace('ﬂ', 'fl').replace('\xa0', ' ')
    txt = re.sub(r'([A-Za-zÀ-ÿ])•([A-Za-zÀ-ÿ])', r'\1·\2', txt)
    return re.sub(r'\s+', ' ', txt).strip()


def page_lines(page):
    lines = []
    for b in page.get_text('dict')['blocks']:
        if b.get('type') != 0:
            continue
        for l in b['lines']:
            spans = sorted((s for s in l['spans'] if s['text'].strip()), key=lambda s: s['bbox'][0])
            if not spans:
                continue
            y0 = min(s['bbox'][1] for s in spans)
            x0 = min(s['bbox'][0] for s in spans)
            if y0 < 80 or y0 > 780:
                continue
            txt = limpia_cat(''.join(s['text'] for s in spans))
            if not txt:
                continue
            bold = any('Bold' in s['font'] for s in spans)
            sz = max(s['size'] for s in spans)
            lines.append((y0, x0, sz, bold, txt))
    lines.sort(key=lambda r: (round(r[0], 1), r[1]))
    merged = []
    for row in lines:
        if merged and abs(merged[-1][0] - row[0]) < 3.0:
            prev = merged[-1]
            merged[-1] = (prev[0], prev[1], max(prev[2], row[2]), prev[3] or row[3], f'{prev[4]} {row[4]}')
        else:
            merged.append(row)
    return merged


def parse(doc):
    apartados = [{'titulo': tit, 'pagina': pag} for _, pag, tit, _ in BLOQUES]
    puntos = []

    # Part 1: 50 mesures (pages 14-45)
    bloque = 1
    actual = None
    for pno in range(14, 46):
        for y0, x0, sz, bold, txt in page_lines(doc[pno - 1]):
            if re.match(r'^2\.\s*Cohesió\s+social', txt, re.I) or (pno == 26 and 'Cohesió' in txt and 'desigualtats' in txt):
                if actual:
                    puntos.append(actual)
                    actual = None
                bloque = 2
                continue
            if re.match(r'^3\.\s*Enfortiment\s+democràtic', txt, re.I):
                if actual:
                    puntos.append(actual)
                    actual = None
                bloque = 3
                continue
            m = re.match(r'^Mesura\s+(\d+)\s*[\.:]\s*(.*)$', txt, re.I)
            if m:
                if actual:
                    puntos.append(actual)
                actual = {
                    'apartado': bloque,
                    'pagina': pno,
                    'titulo_piezas': [m.group(2).strip()],
                    'body_piezas': [],
                    'in_title': True,
                }
            elif actual is not None:
                if actual['in_title'] and bold and not re.match(r'^\d+\.\s', txt):
                    actual['titulo_piezas'].append(txt)
                else:
                    actual['in_title'] = False
                    if re.match(r'^(\d+\.|•|–|-)\s+', txt):
                        actual['body_piezas'].append('\n\n' + txt)
                    else:
                        actual['body_piezas'].append(txt)
    if actual:
        puntos.append(actual)

    out = []
    for p in puntos:
        tit = unir(p['titulo_piezas']).strip(' .:')
        paras = []
        cur = []
        for piece in p['body_piezas']:
            if piece.startswith('\n\n'):
                if cur:
                    paras.append(unir(cur))
                    cur = []
                cur.append(piece[2:])
            else:
                cur.append(piece)
        if cur:
            paras.append(unir(cur))
        body = '\n\n'.join(x for x in paras if x)
        out.append({'apartado': p['apartado'], 'pagina': p['pagina'], 'titulo': tit, 'texto': body})

    # Part 2: La República que farem (pages 47-63)
    bloque = 4
    actual = None
    eix_map = {1: 4, 2: 5, 3: 6, 4: 7, 5: 8}
    for pno in range(47, 64):
        for y0, x0, sz, bold, txt in page_lines(doc[pno - 1]):
            me = re.match(r'^EIX\s+(\d+)\b', txt)
            if me and bold:
                if actual:
                    out.append(actual)
                    actual = None
                bloque = eix_map[int(me.group(1))]
                apartados[bloque - 1]['pagina'] = pno
                continue
            if bold and sz >= 11.5:
                if actual:
                    out.append(actual)
                    actual = None
                continue
            if bold and re.match(r'^\d+\.\d+\.\s+', txt):
                if actual:
                    out.append(actual)
                    actual = None
                continue
            mp = re.match(r'^(\d{1,2})\.\s+(.*)$', txt)
            if mp:
                if actual:
                    out.append(actual)
                actual = {'apartado': bloque, 'pagina': pno, 'piezas': [mp.group(2).strip()]}
            elif actual is not None:
                actual['piezas'].append(txt)
    if actual:
        out.append(actual)

    return apartados, out


CFG = {
    'id': 'erc',
    'partido': 'Esquerra Republicana de Catalunya - Catalunya Sí',
    'siglas': 'ERC',
    'resultados': ['ERC-Cat Sí', 'ERC'],
    'color': '#f5a300',
    'claro': '#fbdc99',
    'programa': 'La democràcia sempre guanya',
    'subtitulo': 'Programa electoral d’Esquerra Republicana per a les eleccions al Parlament de Catalunya del 21 de desembre de 2017',
    'elecciones': 'Elecciones al Parlament de Catalunya · 21 de diciembre de 2017',
    'pdf': '/programas/erc-la-democracia-sempre-guanya-2017.pdf',
    'fuente': 'https://mdc.csuc.cat/digital/api/collection/eleccionsprog/id/23116/download',
    'paginas': 63,
    'fecha': '2017-12-04',
    'unidad': 'propuesta',
    'observaciones': [
        'Copia de la Biblioteca del Parlament de Catalunya en Memòria Digital de Catalunya (id 23116). En catalán, sin traducción al castellano. Recoge las 50 mesures republicanes de govern (bloques 1-3) y los pilars numerados de «La República que farem» (bloques 4-8).',
    ],
    'presentacion': (
        'Esquerra Republicana acudeix a les eleccions del 21D en coalició amb Avancem, Catalunya Sí, Demòcrates de '
        'Catalunya, Moviment d’Esquerres, Socialisme Catalunya Llibertat i persones independents. El programa combina '
        '50 mesures republicanes de govern immediat per a l’enfortiment econòmic, la cohesió social i els drets civils '
        'amb els cinc eixos de «La República que farem» per al procés constituent.'
    ),
    'categorias': {bid: cat for bid, _, _, cat in BLOQUES},
    'excepciones': {
        'fiscalidad': [6, 7, 8, 11, 38],
        'administracion': [9, 10],
        'infraestructuras': [13],
        'rural': [15],
        'empleo': [17, 18, 40, 42],
        'educacion': [19, 34, 36, 37],
        'familia': [22, 24, 50],
        'energia': [27],
        'sanidad': [29, 30, 31],
        'identidad': [32, 33, 43],
        'vivienda': [35],
        'justicia': [39],
        'inmigracion': [44, 45],
        'social': [46, 47, 48, 49],
    },
    'cifras': [
        {
            'valor': '75 %',
            'unidad': 'ventas internacionales de las empresas catalanas',
            'texto': 'Objetivo de internacionalización empresarial',
            'contexto': 'assolir el 75% de vendes internacionals',
        },
        {
            'valor': '+30 %',
            'unidad': 'superficie hospitalaria en el nuevo Hospital Joan XXIII',
            'texto': 'Ampliación del Hospital Joan XXIII',
            'contexto': 'augmentant la superfície hospitalària en un 30%',
        },
        {
            'valor': '60 €',
            'unidad': 'por habitante y año en financiación cultural (hasta 2021)',
            'texto': 'Financiación pública de la cultura',
            'contexto': 'assolir els 60€/any/habitant de manera progressiva fins el 2021',
        },
        {
            'valor': '100 %',
            'unidad': 'deducción para microdonaciones culturales',
            'texto': 'Deducción en micromecenazgo cultural',
            'contexto': 'modalitat de microdonacions amb un 100% de deducció',
        },
        {
            'valor': '100 %',
            'unidad': 'energías renovables en la estrategia energética',
            'texto': 'Transición hacia renovables',
            'contexto': 'aposta per les energies 100% renovables',
        },
    ],
    'plazos': [
        {
            'plazo': 'Inmediato',
            'texto': 'Desplegar la Ley 10/2015 de formación y cualificación profesionales',
            'prueba': 'Desplegar de manera immediata la Llei 10/2015',
        },
        {
            'plazo': 'Hasta 2021',
            'texto': 'Alcanzar los 60 €/habitante/año en financiación cultural',
            'prueba': 'assolir els 60€/any/habitant de manera progressiva fins el 2021',
        },
        {
            'plazo': 'Horizonte 2025',
            'texto': 'Objetivo 2025 del Pacto Nacional para la Reforma Horaria',
            'prueba': 'L’Objectiu 2025 és el propòsit',
        },
        {
            'plazo': '2020-2030',
            'texto': 'Nuevo Plan Nacional de Juventud de Catalunya',
            'prueba': 'Pla Nacional de Joventut de Catalunya (2020-2030)',
        },
    ],
    'orden_plazos': ['Inmediato', 'Hasta 2021', 'Horizonte 2025', '2020-2030'],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
