"""Extrae el programa de ERC (coalición Per l'Europa de les Nacions) para las elecciones al Parlamento Europeo (12J 1994, 59 páginas, en catalán OCR).

Maquetación del PDF (doble columna en páginas 10 a 57):
- Páginas 1-2: portada y portadilla.
- Página 3: «Presentació» (Àngel Colom, Max Cahner, Antoni Marí).
- Página 4: balance de la legislatura 1989-1994 (Heribert Barrera).
- Páginas 5-7: «Índex».
- Páginas 8-9: «Per l'Europa de les Nacions», Grup Arc Iris y perspectivas.
- Páginas 10-57: 7 capítulos (`1.` a `7.`), divididos en 72 apartados (`1.1`..`7.5`) y subapartados.
- Páginas 58-59: colofón y contraportada.

Uso: python scripts/programas/extract_erc_eu_1994.py [pdf] [salida.json] [--depurar volcado.txt]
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
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pymupdf
from prog_lib import COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias, frase_con, limpiar

ROOT = Path(__file__).resolve().parents[5]
DEFAULT_PDF = ROOT / 'public/1994/europeas/programas/erc-europeas-1994.pdf'
DEFAULT_OUT = ROOT / 'src/data/1994/europeas/programas/erc.json'

CHAPTER_STARTS = {10, 14, 20, 36, 41, 49, 56}

BLOQUE_DEFS = [
    (1, 10, 'Una Europa federal'),
    (2, 14, 'Reforma institucional'),
    (3, 20, 'Unió social i econòmica'),
    (4, 36, 'Respecte al medi ambient'),
    (5, 41, 'Una Europa de la diversitat cultural'),
    (6, 49, 'Acció per la pau, la democràcia i la solidaritat'),
    (7, 56, "L'actuació del Grup Arc Iris en la construcció europea"),
]

# Títulos limpios verificados contra el índice y los encabezados del PDF
HEADING_TITLES = {
    '1.1': 'Europa de les Nacions',
    '1.2': 'Unió federal',
    '1.3': 'Autodeterminació',
    '1.4': 'El Principi de Subsidiarietat',
    '1.5': 'Una condició necessària per a la Nació Catalana',
    '1.6': "L'ampliació de la Unió Europea",
    '1.7': 'Tendir cap a dos nivells polítics',
    '1.8': 'Lligams amb estats de demografia similar a la nostra nació',
    '1.9': 'Declaració Universal dels Drets dels Pobles',
    '2.1': 'No volem una Europa burocratitzada i centralista',
    '2.2': 'Cal lluitar contra el dèficit democràtic',
    '2.3': 'Més competències per al Parlament Europeu',
    '2.4': 'Un Parlament bicameral',
    '2.5': 'Llei electoral',
    '2.6': 'Presència a les altres institucions',
    '2.7': 'Ciutadania europea',
    '2.8': 'Més transparència',
    '2.9': "No a les normes d'unanimitat i minories de bloqueig",
    '2.10': 'Les mutacions constitucionals degudes a Maastricht',
    '2.11': 'El regionalisme europeu',
    '2.12': 'Els parlaments nacionals',
    '2.13': 'Identitat «nacional» dels estats membres',
    '2.14': 'La presa de decisions',
    '2.15': 'Polítiques transfrontereres',
    '2.16': 'La revisió del Tractat de la Unió (1996)',
    '3.1': "Creació de llocs de treball i lluita contra l'atur",
    '3.2': 'Desenvolupament econòmic sostenible',
    '3.3': "Control sobre l'especulació",
    '3.4': 'Una política pro-PIME',
    '3.5': 'Control de les multinacionals',
    '3.6': 'Per una legislació anti-trust',
    '3.7': 'Estat del Benestar',
    '3.8': 'Potenciació de la varietat econòmica i productiva',
    '3.9': "Defensa de l'economia catalana",
    '3.10': 'Els plans de convergència econòmica',
    '3.11': "Per l'equilibri econòmic, demogràfic i social",
    '3.12': 'Sectors tradicionals, innovació i diversificació',
    '3.13': 'Una política de reconversions respectuosa dels drets dels treballadors',
    '3.14': 'Plans de solidaritat i equilibri territorial',
    '3.15': 'Fons estructurals',
    '3.16': 'Distribució equitativa de la riquesa',
    '3.17': 'Agricultura, ramaderia i pesca',
    '3.17.1': 'Agricultura i ramaderia',
    '3.17.2': 'Pesca',
    '3.18': 'Recerca i desenvolupament',
    '3.19': 'Urbanisme i política territorial',
    '3.19.1': 'Ordenació territorial',
    '3.19.2': "Eixos de l'ordenació territorial europea",
    '3.20': 'Treballadors autònoms del comerç i la indústria',
    '3.21': 'Turisme',
    '3.22': 'Sanitat',
    '3.23': 'Política social',
    '3.23.1': 'Xarxa de serveis socials',
    '3.23.2': 'Infància i família',
    '3.23.3': 'Discapacitats físics-psíquics-sensorials',
    '3.23.4': 'Drogodependències',
    '3.23.5': 'Sida',
    '3.24': "Una política d'igualtat i no discriminació d'àmbit europeu",
    '3.24.1': 'Igualtat home-dona',
    '3.24.2': 'Lliure opció sexual i reconeixement de les parelles de fet',
    '3.24.3': 'El dret a una mort digna',
    '4.1': 'Atmosfera',
    '4.1.1': 'Canvi climàtic, pluja àcida i smog',
    '4.1.2': 'Ozó estratosfèric',
    '4.1.3': 'Irradiació nuclear',
    '4.2': 'Aigua',
    '4.3': 'Energia',
    '4.4': 'Residus',
    '4.4.1': 'Residus industrials',
    '4.4.2': 'Residus sòlids urbans',
    '4.5': 'Espais naturals',
    '4.6': 'Protecció dels animals',
    '5.1': 'Joventut',
    '5.1.1': 'La política juvenil de la Unió Europea',
    '5.1.2': "Els programes d'intercanvi i mobilitat",
    '5.1.3': "Els programes d'intercanvi de la Unió Europea",
    '5.1.3.1': 'El programa Sòcrates',
    '5.1.3.2': 'El programa Leonardo da Vinci',
    '5.1.3.3': 'El programa Comett',
    '5.1.3.4': 'El programa La joventut amb Europa II',
    '5.2': 'Cultura',
    '5.2.1': 'Generals',
    '5.2.2': 'Literatura',
    '5.2.3': 'Biblioteques i Arxius',
    '5.2.3.1': 'Biblioteques',
    '5.2.3.2': 'Arxius',
    '5.2.4': 'Patrimoni Cultural',
    '5.2.5': 'Museus',
    '5.2.6': 'Teatre',
    '5.2.7': 'Dansa',
    '5.2.8': 'Música',
    '5.2.9': 'Cinema i sector àudio-visual',
    '5.2.10': 'Informàtica',
    '5.3': 'Política lingüística',
    '6.1': 'El paper lamentable de la UE davant el conflicte a Bòsnia',
    '6.2': "Política d'ingerència exterior per motius humanitaris",
    '6.3': 'Per un Tribunal Internacional que jutgi els crims contra la Humanitat',
    '6.4': 'Cooperació, solidaritat, reequilibri global. Equilibri Nord-Sud i Tercer Món',
    '6.5': 'Marc mediterrani',
    '6.6': 'Organització de les Nacions Unides',
    '6.7': 'La pau',
    '6.7.1': 'Unió Europea Occidental',
    '6.7.1.1': "Exèrcits estatals i comerç d'armes",
    '6.8': 'Líders en la democratització de tercers països',
    '6.9': 'Immigració',
    '6.9.1': 'Racisme, etnocentrisme i xenofòbia',
    '6.9.2': "Dret d'asil i condició de refugiat",
    '7.1': 'Institucional: participació de les nacions en la construcció europea',
    '7.2': 'Política exterior',
    '7.3': 'Comerç exterior',
    '7.4': 'Educació i Cultura',
    '7.5': 'Política de consumidors',
}

# Categorías editoriales para las 72 secciones (`taxonomia.json`)
CAT_SECCION = {
    '1.1': 'territorio', '1.2': 'democracia', '1.3': 'territorio', '1.4': 'territorio',
    '1.5': 'territorio', '1.6': 'exterior', '1.7': 'territorio', '1.8': 'exterior', '1.9': 'exterior',
    '2.1': 'administracion', '2.2': 'democracia', '2.3': 'democracia', '2.4': 'democracia',
    '2.5': 'democracia', '2.6': 'territorio', '2.7': 'democracia', '2.8': 'democracia',
    '2.9': 'democracia', '2.10': 'territorio', '2.11': 'territorio', '2.12': 'democracia',
    '2.13': 'territorio', '2.14': 'territorio', '2.15': 'territorio', '2.16': 'democracia',
    '3.1': 'empleo', '3.2': 'energia', '3.3': 'fiscalidad', '3.4': 'innovacion',
    '3.5': 'innovacion', '3.6': 'innovacion', '3.7': 'social', '3.8': 'territorio',
    '3.9': 'territorio', '3.10': 'empleo', '3.11': 'exterior', '3.12': 'innovacion',
    '3.13': 'empleo', '3.14': 'territorio', '3.15': 'territorio', '3.16': 'social',
    '3.17': 'rural', '3.18': 'innovacion', '3.19': 'infraestructuras', '3.20': 'empleo',
    '3.21': 'innovacion', '3.22': 'sanidad', '3.23': 'social', '3.24': 'social',
    '4.1': 'energia', '4.2': 'infraestructuras', '4.3': 'energia', '4.4': 'energia',
    '4.5': 'rural', '4.6': 'rural',
    '5.1': 'educacion', '5.2': 'identidad', '5.3': 'identidad',
    '6.1': 'exterior', '6.2': 'exterior', '6.3': 'justicia', '6.4': 'exterior',
    '6.5': 'exterior', '6.6': 'exterior', '6.7': 'defensa', '6.8': 'exterior', '6.9': 'inmigracion',
    '7.1': 'territorio', '7.2': 'exterior', '7.3': 'rural', '7.4': 'educacion', '7.5': 'sanidad',
}

CAT_SUB = {
    '3.23.2': 'familia',
    '3.23.4': 'sanidad',
    '3.23.5': 'sanidad',
    '3.24.3': 'sanidad',
    '5.1.1': 'familia',
    '5.2.10': 'innovacion',
    '6.9.1': 'justicia',
    '6.9.2': 'inmigracion',
}

COLECTIVOS_CAT = {
    'jovenes': r'\bjoves\b|\bjoventut\b|\bjovent\b',
    'mujeres': r'\bdones\b|\bdona\b|\bmaternitat\b',
    'familias': r'\bfamílies\b|\bfamília\b|\bparelles\b',
    'infancia': r'\binfants?\b|\binfància\b|\bescolars\b|\bfracàs escolar\b',
    'empresas': r'\bempreses\b|\bempresa\b|\bmultinacionals\b|\bindustrials?\b',
    'autonomos': r'\bautònoms\b|\bemprenedors\b|\bpetites i mitjanes empreses\b|\bPIME\b',
    'rural': r'\bagràr\w*|\bagricult\w*|\bramader\w*|\bpesquer\w*|\bpesca\b|\bzones rurals\b',
    'funcionarios': r'\bfuncionariat\b',
    'discapacidad': r'\bdiscapacitats?\b|\bdisminució\b',
    'victimas': r'\bvíctimes\b',
    'inmigrantes': r'\bimmigrants?\b|\bestrangers\b|\brefugiats?\b|\basil\b',
    'pacientes': r'\bmalalts\b|\bsanitat\b|\bsida\b|\bdrogodepend',
    'agentes': r'\bcossos de seguretat\b|\bforces armades\b|\bexèrcit',
    'mayores': r'\btercera edat\b|\bpensionistes\b',
}

PALANCAS_CAT = {
    'ley': r'\blegislaci[óo]\b|\bnormativa\b|\bllei\b|\bprohibi\w*|\babolir\b|\bsancion\w*|\btipificació penal\b|\breforma\b',
    'impuestos': r'\bfiscal\w*|\bimpost\w*|\becotaxa\b|\btributar\w*|\btaxes\b',
    'gasto': r'\bfons\b|\bsubvenci\w*|\bajudes\b|\bpressupost\w*|\bdotació\b|\binversió\b|\bbeques\b',
    'organizacion': r'\bcreació\b|\bcrear\b|\borganisme\b|\bòrgan\b|\bsecretaria general\b|\bregistre públic\b|\bcomissió\b|\bsegona cambra\b',
    'plan': r'\bpla\b|\bplans\b|\bestratègia\b|\bprograma\b|\bprogrames\b|\bcampany\w*|\bconveni\b',
}

TERRITORIOS_CAT = {
    'Cataluña': r'\bCatalunya\b|\bNació Catalana\b|\bcatalà\b|\bcatalana\b|\bGeneralitat\b',
    'Països Catalans': r'\bPaïsos Catalans\b|\bPaís Valencià\b|\bIlles Balears\b|\bCatalunya del Nord\b',
    "Val d'Aran": r"\bVal d'Aran\b",
    'Unión Europea': r'\bUnió Europea\b|\bParlament Europeu\b|\bComissió Europea\b|\bUE\b',
}

CIFRAS_CFG = [
    {'valor': '15 %', 'unidad': "de l'estudiantat", 'texto': "Estendre l'acció Erasmus a un mínim del 15 % de l'estudiantat universitari", 'contexto': "mínim d'un 15%"},
    {'valor': '1 %', 'unidad': 'del PIB', 'texto': "Destinar immediatament l'1 % del PIB dels estats i de la UE a cooperació internacional", 'contexto': "1'1% del Pm"},
    {'valor': '1 %', 'unidad': 'del PIB', 'texto': "Destinar l'1 % del PIB a programes de desenvolupament en països d'origen migratori", 'contexto': "1'1% del PIB"},
    {'valor': '< 3 %', 'unidad': 'del PIB en defensa', 'texto': 'Exigir un pressupost militar inferior al 3 % del PIB per accedir al Consell de Seguretat', 'contexto': 'inferior al 3o/o'},
    {'valor': '≤ 3 %', 'unidad': 'del PIB en defensa', 'texto': "Condicionar l'ajuda internacional a un sostre màxim del 3 % del PIB en despesa militar", 'contexto': 'superior a un 3o/o'},
]

PLAZOS_CFG = [
    {'plazo': '1996', 'texto': 'Preparar la revisió dels tractats de la Unió prevista per al 1996', 'prueba': 'el1996 ha de tenir lloc una revisió parcial'},
    {'plazo': '1998', 'texto': "Afegir l'atur com a cinquè criteri de convergència per a la moneda única del 1998", 'prueba': "moneda única l'any 1998"},
    {'plazo': 'Immediatament', 'texto': "Destinar immediatament l'1 % del PIB a cooperació internacional", 'prueba': "Destinar immediatament 1'1% del Pm"},
    {'plazo': 'Abans del 2000', 'texto': 'Abolir el dret de veto al Consell de Seguretat de l’ONU abans de l’any 2000', 'prueba': "vet abans de l'any 2000"},
    {'plazo': 'Abans de 1995', 'texto': 'Aconseguir la desnuclearització completa del mar Mediterrani abans de 1995', 'prueba': 'abans de 1995 la completa desnuclearització'},
]

ORDEN_PLAZOS = ['Immediatament', 'Abans de 1995', '1996', '1998', 'Abans del 2000']


def norm_code(raw_code: str) -> str:
    c = re.sub(r'(\d)\s*O\b', r'\g<1>0', raw_code)
    c = re.sub(r'\s*\.\s*', '.', c).strip().rstrip('.')
    return c


def unir_ocr(piezas):
    res = ''
    for p in piezas:
        p = p.replace('\xad', '').strip()
        if not p:
            continue
        if re.search(r'[a-záéíóúñàèòçïü·]-$', res) and re.match(r'^[a-záéíóúñàèòçïü]', p):
            res = res[:-1] + p
        else:
            res = f'{res} {p}'.strip()
    return limpiar(res)


def extraer_lineas_pagina(page, pno):
    items = []
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = sorted(l['spans'], key=lambda s: s['bbox'][0])
            txt = ''.join(s['text'] for s in spans).strip()
            if not txt or re.fullmatch(r"['\.\•\s,|/]+", txt):
                continue
            x0, y0 = l['bbox'][0], l['bbox'][1]
            if y0 < 50:
                continue
            if pno in CHAPTER_STARTS and y0 < 82:
                continue
            col = 0 if (pno in CHAPTER_STARTS and y0 < 140) else (0 if x0 < 273 else 1)
            sz = round(spans[0]['size'], 1)
            items.append((col, round(y0, 1), round(x0, 1), sz, txt))
    # Agrupar líneas en la misma banda vertical (~5pt) y ordenarlas de izquierda a derecha
    items.sort(key=lambda t: (t[0], t[1], t[2]))
    bands = []
    for it in items:
        if bands and bands[-1][0][0] == it[0] and abs(bands[-1][0][1] - it[1]) <= 5.0:
            bands[-1].append(it)
        else:
            bands.append([it])
    merged = []
    for band in bands:
        band.sort(key=lambda t: t[2])
        merged.append((
            band[0][0],
            band[0][1],
            band[0][2],
            max(t[3] for t in band),
            ' '.join(t[4] for t in band),
        ))
    return merged


def extraer_presentacion(doc):
    lines = []
    for raw in doc[2].get_text('text').splitlines():
        s = raw.strip()
        if not s or s in ('PRESENTACIÓ', 'Presentació'):
            continue
        lines.append(s)
    return unir_ocr(lines)


def extraer_etiquetas(texto):
    cols = list(dict.fromkeys(coincidencias(texto, COLECTIVOS) + coincidencias(texto, COLECTIVOS_CAT)))
    pals = list(dict.fromkeys(coincidencias(texto, PALANCAS) + coincidencias(texto, PALANCAS_CAT)))
    ters = list(dict.fromkeys(['Cataluña'] + coincidencias(texto, TERRITORIOS) + coincidencias(texto, TERRITORIOS_CAT)))
    return cols, pals, ters


def parse(doc):
    events = []  # lista ordenada de ('chap'|'head'|'text', pno, val)
    for pno in range(10, 58):
        lines = extraer_lineas_pagina(doc[pno - 1], pno)
        i = 0
        while i < len(lines):
            col, y, x, sz, txt = lines[i]
            if sz >= 25.0 and re.match(r'^[1-7]\.\s', txt):
                chap_id = int(txt[0])
                events.append(('chap', pno, chap_id))
                while i + 1 < len(lines) and lines[i + 1][3] >= 25.0 and lines[i + 1][0] == col:
                    i += 1
                i += 1
                continue
            txt_norm = re.sub(r'(\d)\s+O\b', r'\g<1>0', txt)
            m_head = re.match(r'^([1-7](?:\s*\.\s*\d+){1,3})(?:\s+(.*))?$', txt_norm)
            if sz >= 12.2 and m_head:
                code = norm_code(m_head.group(1))
                if code in HEADING_TITLES:
                    events.append(('head', pno, code))
                    # Saltar líneas de continuación del título grande (sz >= 12.2 o artefactos sueltos como '. .')
                    while i + 1 < len(lines):
                        nc, ny, nx, nsz, ntxt = lines[i + 1]
                        ntxt_norm = re.sub(r'(\d)\s+O\b', r'\g<1>0', ntxt)
                        if nc == col and (nsz >= 12.2 or re.fullmatch(r'[\.\•\s,]+', ntxt)) and not re.match(r'^[1-7](?:\s*\.\s*\d+){1,3}(?:\s|$)', ntxt_norm):
                            i += 1
                        else:
                            break
                    i += 1
                    continue
            if re.fullmatch(r'[\.\•\|]+', txt):
                i += 1
                continue
            events.append(('text', pno, txt))
            i += 1

    # Construir bloques, secciones y medidas
    bloques = [
        {'id': bid, 'titulo': tit, 'lema': '', 'cita': '', 'intro': '', 'pagina': pno}
        for bid, pno, tit in BLOQUE_DEFS
    ]
    bloque_map = {b['id']: b for b in bloques}

    # Recoger contenido por cada código
    chap_intros = {bid: [] for bid, _, _ in BLOQUE_DEFS}
    node_data = {}  # code -> {'pagina': pno, 'piezas': []}
    order_codes = []
    cur_chap = None
    cur_code = None
    for kind, pno, val in events:
        if kind == 'chap':
            cur_chap = val
            cur_code = None
        elif kind == 'head':
            cur_code = val
            assert cur_code not in node_data, f'Código duplicado: {cur_code}'
            node_data[cur_code] = {'pagina': pno, 'piezas': []}
            order_codes.append(cur_code)
        elif kind == 'text':
            if cur_code is None:
                if cur_chap is not None:
                    chap_intros[cur_chap].append(val)
            else:
                node_data[cur_code]['piezas'].append(val)

    for bid in chap_intros:
        if chap_intros[bid]:
            bloque_map[bid]['intro'] = unir_ocr(chap_intros[bid])

    # Verificar que están todos los códigos del índice
    assert set(order_codes) == set(HEADING_TITLES), f'Diferencia códigos: {set(HEADING_TITLES) ^ set(order_codes)}'

    # Agrupar por sección de nivel 2 (X.Y)
    sec_codes = [c for c in order_codes if c.count('.') == 1]
    children_map = {sc: [] for sc in sec_codes}
    for c in order_codes:
        if c.count('.') >= 2:
            parent = '.'.join(c.split('.')[:2])
            children_map[parent].append(c)

    secciones = []
    medidas = []

    for sc in sec_codes:
        bid = int(sc.split('.')[0])
        sc_info = node_data[sc]
        sc_text = unir_ocr(sc_info['piezas'])
        kids = children_map[sc]

        if not kids:
            secciones.append({
                'id': sc,
                'bloque': bid,
                'titulo': HEADING_TITLES[sc],
                'tituloFrase': HEADING_TITLES[sc],
                'intro': '',
                'pagina': sc_info['pagina'],
                'subapartados': [],
            })
            cols, pals, ters = extraer_etiquetas(sc_text)
            medidas.append({
                'n': len(medidas) + 1,
                'bloque': bid,
                'seccion': sc,
                'subapartado': None,
                'pagina': sc_info['pagina'],
                'titulo': HEADING_TITLES[sc],
                'tituloFrase': HEADING_TITLES[sc],
                'texto': sc_text,
                'oculta': False,
                'categoria': CAT_SECCION[sc],
                'colectivos': cols,
                'palancas': pals,
                'territorios': ters,
                'cifras': [],
                'plazo': None,
                'deroga': None,
            })
        else:
            # Conservar únicamente los nodos hoja (los que tienen contenido real propio)
            leaf_kids = [k for k in kids if node_data[k]['piezas']]
            subs = []
            items_to_emit = []

            if sc == '6.9':
                # 6.9 tiene un extenso bloque de propuestas (a..g) antes de 6.9.1 y 6.9.2
                subs.append({'titulo': "Política d'immigració", 'intro': ''})
                items_to_emit.append((0, sc, sc_info['pagina'], "Política d'immigració", sc_text))
                for k in leaf_kids:
                    idx = len(subs)
                    subs.append({'titulo': HEADING_TITLES[k], 'intro': ''})
                    items_to_emit.append((idx, k, node_data[k]['pagina'], HEADING_TITLES[k], unir_ocr(node_data[k]['piezas'])))
                sec_intro = ''
            else:
                sec_intro = sc_text
                for k in leaf_kids:
                    idx = len(subs)
                    subs.append({'titulo': HEADING_TITLES[k], 'intro': ''})
                    items_to_emit.append((idx, k, node_data[k]['pagina'], HEADING_TITLES[k], unir_ocr(node_data[k]['piezas'])))

            secciones.append({
                'id': sc,
                'bloque': bid,
                'titulo': HEADING_TITLES[sc],
                'tituloFrase': HEADING_TITLES[sc],
                'intro': sec_intro,
                'pagina': sc_info['pagina'],
                'subapartados': subs,
            })
            for sub_idx, code_k, pno_k, tit_k, txt_k in items_to_emit:
                cols, pals, ters = extraer_etiquetas(txt_k)
                medidas.append({
                    'n': len(medidas) + 1,
                    'bloque': bid,
                    'seccion': sc,
                    'subapartado': sub_idx,
                    'pagina': pno_k,
                    'titulo': tit_k,
                    'tituloFrase': tit_k,
                    'texto': txt_k,
                    'oculta': False,
                    'categoria': CAT_SUB.get(code_k, CAT_SECCION[sc]),
                    'colectivos': cols,
                    'palancas': pals,
                    'territorios': ters,
                    'cifras': [],
                    'plazo': None,
                    'deroga': None,
                })

    return bloques, secciones, medidas


def aplicar_cifras_y_plazos(medidas):
    def buscar(prueba):
        halladas = [m for m in medidas if prueba in m['texto']]
        assert len(halladas) == 1, f'«{prueba}» está en {len(halladas)} medidas'
        return halladas[0]

    cifras = []
    for c in CIFRAS_CFG:
        m = buscar(c['contexto'])
        frag = frase_con(m['texto'], c['contexto'])
        if frag not in m['cifras']:
            m['cifras'].append(frag)
        cifras.append({**c, 'medida': m['n']})

    plazos = []
    for p in PLAZOS_CFG:
        m = buscar(p['prueba'])
        assert not m['plazo'], f"La medida {m['n']} ya tiene plazo"
        m['plazo'] = p['plazo']
        plazos.append({'plazo': p['plazo'], 'texto': p['texto'], 'medida': m['n']})

    return cifras, plazos


def main():
    args = sys.argv[1:]
    pdf_path = Path(args[0]) if len(args) >= 1 and not args[0].startswith('--') else DEFAULT_PDF
    out_path = Path(args[1]) if len(args) >= 2 and not args[1].startswith('--') else DEFAULT_OUT

    with pymupdf.open(pdf_path) as doc:
        assert len(doc) == 59, f'Esperadas 59 páginas, hay {len(doc)}'
        presentacion = extraer_presentacion(doc)
        bloques, secciones, medidas = parse(doc)

    cifras, plazos = aplicar_cifras_y_plazos(medidas)

    programa = {
        'id': 'erc',
        'partido': 'Esquerra Republicana de Catalunya',
        'siglas': 'ERC',
        'comunidad': 'Cataluña',
        'color': '#ffb232',
        'colorClaro': '#ffefc7',
        'coalicion': True,
        'vacio': False,
        'programa': "Per l'Europa de les Nacions. Eleccions al Parlament Europeu 1994",
        'subtitulo': "Programa electoral d'Esquerra Republicana de Catalunya (coalició Per l'Europa de les Nacions) per a les eleccions al Parlament Europeu del 12 de juny de 1994",
        'elecciones': 'Elecciones al Parlamento Europeo · 12 de junio de 1994',
        'pdf': '/programas/erc-europeas-1994.pdf',
        'fuentePdf': 'https://wayback.padicat.cat/wayback/20140513180351id_/http://www.esquerra.cat/partit/programes/eu1994_programaLR.pdf',
        'paginas': 59,
        'fechaPdf': '1994-06-01',
        'unidadMedida': 'apartado',
        'unidadMedidas': 'apartados',
        'observaciones': [
            'Folleto escaneado en catalán (59 páginas) con capa de texto OCR de PADICAT: puede contener erratas de reconocimiento óptico; el texto literal completo está en el PDF original.',
            "ERC concurrió a las elecciones europeas del 12J de 1994 dentro de la coalición Per l'Europa de les Nacions (junto a ACC, ENE, EA y TC-PNC).",
            'Se estructuran los 7 capítulos del índice en 7 bloques, 72 secciones y 101 apartados programáticos.',
        ],
        'presentacion': {'titulo': 'Presentació', 'texto': presentacion},
        'cifras': cifras,
        'plazos': plazos,
        'ordenPlazos': [p for p in ORDEN_PLAZOS if any(x['plazo'] == p for x in plazos)],
        'verbos': [],
        'bloques': bloques,
        'secciones': secciones,
        'medidas': medidas,
    }

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(programa, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')

    if '--depurar' in args:
        dep_path = Path(args[args.index('--depurar') + 1])
        with dep_path.open('w', encoding='utf-8') as f:
            f.write(f"PRESENTACIÓ\n{presentacion}\n")
            for b in bloques:
                f.write(f"\n######## BLOQUE {b['id']} {b['titulo']}\n")
                if b['intro']:
                    f.write(f"INTRO BLOQUE: {b['intro']}\n")
                for s in (x for x in secciones if x['bloque'] == b['id']):
                    f.write(f"\n## SECCIÓN {s['id']} {s['titulo']}\n")
                    if s['intro']:
                        f.write(f"INTRO SEC: {s['intro']}\n")
                    for idx, sub in enumerate(s['subapartados']):
                        f.write(f"  SUB [{idx}]: {sub['titulo']}\n")
                    for m in (x for x in medidas if x['seccion'] == s['id']):
                        f.write(f"#{m['n']} p{m['pagina']} sub={m['subapartado']} [{m['categoria']}] {m['titulo']}\n{m['texto']}\n")

    print(f'erc-eu-1994: {len(medidas)} apartados, {len(secciones)} secciones, {len(bloques)} bloques')


if __name__ == '__main__':
    main()
