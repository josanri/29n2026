"""Extrae el programa de ERC para las elecciones al Parlamento Europeo (25M 2014, 79 páginas, en catalán).

Maquetación del PDF:
- Página 1: portada.
- Páginas 2 a 3: índice.
- Páginas 4 a 79: dos bloques principales («BLOC 1: República catalana, República europea» y
  «BLOC 2: La nova Unió Europea que volem»). Las propuestas se listan con viñetas «•».

Uso: python scripts/programas/extract_erc_eu_2014.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

CABECERAS_RE = re.compile(r'^(PROGRAMA ELECTORAL|ELECCIONS AL PARLAMENT EUROPEU 2014)$', re.I)

BLOQUE_TITULOS = {
    1: 'República catalana, República europea',
    2: 'Refundació de la UE: ciutadania, democràcia i governança',
    3: 'Per una Europa social',
    4: 'Una política econòmica al servei de les persones',
    5: 'Per una Europa sostenible',
    6: 'Per una Europa de la diversitat',
    7: 'Per una Europa del coneixement',
}

CAT_BLOQUE = {
    1: 'territorio',
    2: 'democracia',
    3: 'social',
    4: 'administracion',
    5: 'energia',
    6: 'identidad',
    7: 'innovacion',
}

CAT_REGLAS = [
    ('inmigracion', ('migrant', 'refugi', 'asil', 'immigra', 'frontex', 'schengen', 'fronter')),
    ('energia', ('canvi climàtic', 'renovabl', 'emissio', 'energia', 'nuclear', 'biodiversitat', 'residu', 'aigua', 'ecològ', 'clima')),
    ('rural', ('agricult', 'ramader', 'pesca', 'pesquer', 'pac ', 'rural', 'alimentari', 'forest')),
    ('fiscalidad', (r'\bfiscal', r'\bimpost', r'\bparadisos', r'\biva\b', r'\bevasió', r'\btributar')),
    ('empleo', ('ocupació', 'treballador', 'laboral', 'salari', 'atur', 'autònom', 'jornada', 'conciliació')),
    ('educacion', ('educaci', 'universit', 'erasmus', 'beca', 'escola', 'estudiant')),
    ('sanidad', ('sanit', 'salut', 'medicament', 'malalt')),
    ('identidad', ('llengu', 'català', 'catalana', 'plurilingü', 'cultura', 'audiovisual', 'memòria')),
    ('defensa', ('defensa', 'militar', 'otan', 'exèrcit', 'armament', 'pau')),
    ('infraestructuras', ('transport', 'ferroviari', 'corredor', 'port ', 'aeroport', 'infraestructura')),
    ('justicia', ('corrupció', 'justícia', 'judicial', 'tribunal')),
    ('territorio', ('autodeterminació', 'independència', 'referèndum', 'països catalans', 'república catalana')),
    ('vivienda', ('habitatge', 'lloguer')),
    ('familia', ('infància', 'joventut', 'joves', 'famíli')),
]


def limpiar_lineas(doc, desde, hasta):
    out = []
    for pnum in range(desde, hasta + 1):
        for raw in doc[pnum - 1].get_text('text').splitlines():
            l = re.sub(r'\s+', ' ', raw.replace('\xad', '')).strip()
            if not l or CABECERAS_RE.match(l):
                continue
            if re.match(r'^\d{1,2}$', l):
                continue
            out.append((pnum, l))
    return out


def presentacion(doc):
    piezas = []
    for _, l in limpiar_lineas(doc, 4, 4):
        if l.startswith(('BLOC 1', '1. La construcció')):
            continue
        piezas.append(l)
    return unir(piezas)


def cortar_titulo(texto):
    base = re.split(r'[:.]\s+', texto, maxsplit=1)[0].strip().rstrip('.,;:')
    if len(base) <= 95:
        return base
    return base[:92].rsplit(' ', 1)[0].rstrip(' ,;:') + '…'


def parse(doc):
    lineas = limpiar_lineas(doc, 4, len(doc))
    apartados = []
    ap_map = {}
    puntos = []

    def asegurar(bid, pnum):
        if bid not in ap_map:
            apartados.append({'titulo': BLOQUE_TITULOS[bid], 'pagina': pnum})
            ap_map[bid] = len(apartados)
        return ap_map[bid]

    cur_b = 1
    cur_item = None

    def flush():
        nonlocal cur_item
        if cur_item:
            txt = unir(cur_item['lineas']).strip()
            if len(txt) > 20:
                puntos.append({
                    'apartado': asegurar(cur_item['bid'], cur_item['pagina']),
                    'pagina': cur_item['pagina'],
                    'titulo': cortar_titulo(txt),
                    'texto': txt,
                    '_bid': cur_item['bid'],
                })
            cur_item = None

    for pnum, l in lineas:
        if 'REFUNDACIÓ DE LA UE' in l:
            flush()
            cur_b = 2
            continue
        if 'PER UNA EUROPA SOCIAL' in l:
            flush()
            cur_b = 3
            continue
        if 'UNA POLÍTICA ECONÒMICA AL SERVEI' in l:
            flush()
            cur_b = 4
            continue
        if 'PER UNA EUROPA SOSTENIBLE' in l:
            flush()
            cur_b = 5
            continue
        if 'PER UNA EUROPA DE LA DIVERSITAT' in l:
            flush()
            cur_b = 6
            continue
        if 'PER UNA EUROPA DEL CONEIXEMENT' in l:
            flush()
            cur_b = 7
            continue

        if re.match(r'^\d+(\.\d+)*\.?\s+[A-ZÀÈÉÍÒÓÚÇ]', l) and len(l) < 110:
            flush()
            continue

        if l == '•' or l.startswith('• '):
            flush()
            resto = l[1:].strip()
            cur_item = {'bid': cur_b, 'pagina': pnum, 'lineas': [resto] if resto else []}
            continue

        if cur_item is not None:
            cur_item['lineas'].append(l)

    flush()
    return apartados, puntos


def clasificar(puntos):
    exc = {}
    for idx, p in enumerate(puntos, 1):
        tl = (p['titulo'] + ' ' + p['texto']).lower()
        cat = CAT_BLOQUE.get(p['_bid'], 'exterior')
        for cand, kws in CAT_REGLAS:
            if any((re.search(k, tl) if k.startswith(r'\b') else k in tl) for k in kws):
                cat = cand
                break
        exc.setdefault(cat, []).append(idx)
    return exc


CFG = {
    'id': 'erc',
    'partido': 'Esquerra Republicana de Catalunya',
    'siglas': 'ERC',
    'color': '#ffb232',
    'claro': '#ffdfa8',
    'programa': 'Eleccions al Parlament Europeu 2014',
    'subtitulo': 'Programa electoral d’Esquerra Republicana per a les eleccions al Parlament Europeu del 25 de maig de 2014',
    'elecciones': 'Elecciones al Parlamento Europeo · 25 de mayo de 2014',
    'pdf': '/programas/erc-europeas-2014.pdf',
    'paginas': 79,
    'fecha': '2014-05-25',
    'fuente': 'https://static.esquerra.cat/uploads/20171218/eu2014_programa.pdf',
    'total': None,
    'unidad': 'propuesta',
    'presentacion': presentacion,
    'presentacion_titulo': 'La construcció d’un nou estat a Europa',
    'retoques_titulos': {},
    'observaciones': [
        'Recoge las propuestas en viñetas del programa oficial de Esquerra Republicana en catalán (original) para las elecciones europeas del 25M de 2014.',
    ],
    'categorias': CAT_BLOQUE,
    'excepciones': {},
    'cifras': [
        {
            'valor': '103 M€',
            'unidad': 'd’estalvi anual en una seu única',
            'texto': 'Eliminar la triple seu del Parlament Europeu per estalviar 103 milions d’euros anuals',
            'contexto': '103 milions d’euros',
            'medida': 40,
        },
        {
            'valor': '16 anys',
            'unidad': 'edat per al dret de vot',
            'texto': 'Ampliar el dret de vot a partir dels 16 anys',
            'contexto': 'dret de vot a partir dels 16 anys',
            'medida': 153,
        },
    ],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    import sys, fitz
    _doc = fitz.open(sys.argv[1])
    _ap, _pts = parse(_doc)
    CFG['excepciones'] = clasificar(_pts)
    ejecutar(CFG, parse)
