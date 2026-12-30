"""Extrae el programa de ERC para las elecciones al Parlamento Europeo (13J 2004, 54 páginas, en catalán).

Maquetación del PDF:
- Página 1: portada.
- Página 2: sumario.
- Páginas 4 a 6: I. Presentació.
- Páginas 7 a 49: II. Programa marc (10 apartados) y III. Propostes sectorials (13 apartados).
  Las propuestas son viñetas con guion medio «– ».
- Página 50+: IV. Annex (actividad parlamentaria 1999-2004, no se extrae como propuesta).

Uso: python scripts/programas/extract_erc_eu_2004.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

CAB_RE = re.compile(r'^PROGRAMA ELECTORAL\s+ELECCIONS AL PARLAMENT EUROPEU 2004', re.I)

BLOQUE_TITULOS = {
    1: 'Programa marc',
    2: 'Propostes sectorials',
}

CAT_REGLAS = [
    ('inmigracion', ('migrant', 'refugi', 'asil', 'immigra', 'frontex', 'schengen', 'fronter')),
    ('energia', ('canvi climàtic', 'renovabl', 'emissio', 'energia', 'nuclear', 'biodiversitat', 'residu', 'aigua', 'ecològ', 'ambiental', 'clima')),
    ('rural', ('agricult', 'ramader', 'pesca', 'pesquer', 'pac ', 'rural', 'alimentari', 'forest')),
    ('fiscalidad', (r'\bfiscal', r'\bimpost', r'\bparadisos', r'\biva\b', r'\bevasió', r'\btributar')),
    ('empleo', ('ocupació', 'treballador', 'laboral', 'salari', 'atur', 'autònom', 'jornada')),
    ('educacion', ('educaci', 'universit', 'erasmus', 'beca', 'escola', 'estudiant', 'ensenyament')),
    ('sanidad', ('sanit', 'salut', 'medicament', 'malalt')),
    ('identidad', ('llengu', 'català', 'catalana', 'plurilingü', 'cultura', 'esport', 'audiovisual')),
    ('defensa', ('defensa', 'militar', 'otan', 'exèrcit', 'armament', 'pau')),
    ('infraestructuras', ('transport', 'ferroviari', 'corredor', 'port ', 'aeroport', 'infraestructura')),
    ('justicia', ('delinqüència', 'corrupció', 'justícia', 'judicial', 'tribunal')),
    ('seguridad', ('seguretat pública', 'polici', 'terroris')),
    ('territorio', ('autodeterminació', 'estat plurinacional', 'països catalans', 'euroregió', 'regions')),
    ('innovacion', ('societat de la informació', 'innovació', 'recerca', 'tecnologi', 'internet')),
    ('democracia', ('constitució europea', 'parlament europeu', 'democràci', 'transparència', 'ciutadani')),
]


def limpiar_lineas(doc, desde, hasta):
    out = []
    for pnum in range(desde, hasta + 1):
        for raw in doc[pnum - 1].get_text('text').splitlines():
            l = re.sub(r'\s+', ' ', raw.replace('\xad', '')).strip()
            if not l or CAB_RE.match(l) or re.match(r'^\d{1,2}$', l):
                continue
            out.append((pnum, l))
    return out


def presentacion(doc):
    piezas = [l for _, l in limpiar_lineas(doc, 5, 6) if not l.startswith('I. PRESENTACIÓ')]
    return unir(piezas)


def cortar_titulo(texto):
    base = re.split(r'[:.]\s+', texto, maxsplit=1)[0].strip().rstrip('.,;:')
    if len(base) <= 95:
        return base
    return base[:92].rsplit(' ', 1)[0].rstrip(' ,;:') + '…'


def parse(doc):
    lineas = limpiar_lineas(doc, 7, 50)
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
            if len(txt) > 18:
                puntos.append({
                    'apartado': asegurar(cur_item['bid'], cur_item['pagina']),
                    'pagina': cur_item['pagina'],
                    'titulo': cortar_titulo(txt),
                    'texto': txt,
                    '_bid': cur_item['bid'],
                })
            cur_item = None

    for pnum, l in lineas:
        if l.startswith('IV. ANNEX') or l.startswith('IV.Annex'):
            flush()
            break
        if l.startswith('III. PROPOSTES SECTORIALS') or l.startswith('III. Propostes sectorials'):
            flush()
            cur_b = 2
            continue
        if l.startswith('II. PROGRAMA MARC'):
            flush()
            cur_b = 1
            continue

        if re.match(r'^–\s+', l):
            flush()
            resto = re.sub(r'^–\s+', '', l).strip()
            cur_item = {'bid': cur_b, 'pagina': pnum, 'lineas': [resto]}
            continue

        if cur_item is not None:
            if re.match(r'^\d{1,2}\.\s+[A-ZÀÈÉÍÒÓÚÇ]', l) and len(l) < 70:
                flush()
            else:
                cur_item['lineas'].append(l)

    flush()
    return apartados, puntos


def clasificar(puntos):
    exc = {}
    for idx, p in enumerate(puntos, 1):
        tl = (p['titulo'] + ' ' + p['texto']).lower()
        cat = 'exterior'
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
    'programa': 'Eleccions al Parlament Europeu 2004',
    'subtitulo': 'Programa electoral d’ERC per a les eleccions al Parlament Europeu del 13 de juny de 2004',
    'elecciones': 'Elecciones al Parlamento Europeo · 13 de junio de 2004',
    'pdf': '/programas/erc-europeas-2004.pdf',
    'paginas': 54,
    'fecha': '2004-06-13',
    'fuente': 'https://static.esquerra.cat/uploads/20171218/eu2004_programa.pdf',
    'total': None,
    'unidad': 'propuesta',
    'presentacion': presentacion,
    'presentacion_titulo': 'Presentació',
    'retoques_titulos': {},
    'observaciones': [
        'Recoge las propuestas en viñetas del programa marco y las propuestas sectoriales del documento oficial de ERC en catalán (original) para las elecciones europeas del 13J de 2004.',
    ],
    'categorias': {1: 'exterior', 2: 'exterior'},
    'excepciones': {},
    'cifras': [],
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
