"""Extrae el programa de ERC para las elecciones al Parlamento Europeo (7J 2009, 36 páginas, en catalán).

Maquetación del PDF:
- Páginas 1 a 4: portada y páginas preliminares.
- Página 5: sumario (4 bloques).
- Páginas 7 a 8: introducción (presentación).
- Páginas 9 a 36: 4 bloques temáticos; bajo cada subtítulo «Propostes», las propuestas
  comienzan con raya larga «—».

Uso: python scripts/programas/extract_erc_eu_2009.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

BLOQUE_TITULOS = {
    1: 'Una Europa plural',
    2: 'Una Europa més social, sostenible i competitiva',
    3: "Defensa d'una Europa transparent i democràtica",
    4: "Defensa d'una Europa forta i solidària al món",
}

CAT_BLOQUE = {
    1: 'identidad',
    2: 'social',
    3: 'democracia',
    4: 'exterior',
}

CAT_REGLAS = [
    ('inmigracion', ('migrant', 'refugi', 'asil', 'immigra', 'frontex', 'schengen', 'fronter', 'nouvingud')),
    ('energia', ('canvi climàtic', 'renovabl', 'emissio', 'energia', 'nuclear', 'biodiversitat', 'residu', 'aigua', 'ecològ', 'clima', 'sostenib')),
    ('rural', ('agricult', 'ramader', 'pesca', 'pesquer', 'pac ', 'rural', 'alimentari', 'forest')),
    ('fiscalidad', (r'\bfiscal', r'\bimpost', r'\bparadisos', r'\biva\b', r'\bevasió', r'\btributar')),
    ('empleo', ('ocupació', 'treballador', 'laboral', 'salari', 'atur', 'autònom', 'jornada', 'conciliació')),
    ('educacion', ('educaci', 'universit', 'erasmus', 'beca', 'escola', 'estudiant')),
    ('sanidad', ('sanit', 'salut', 'medicament', 'malalt')),
    ('identidad', ('llengu', 'català', 'catalana', 'plurilingü', 'cultura', 'audiovisual')),
    ('defensa', ('defensa', 'militar', 'otan', 'exèrcit', 'armament', 'pau')),
    ('infraestructuras', ('transport', 'ferroviari', 'corredor', 'port ', 'aeroport', 'infraestructura')),
    ('justicia', ('corrupció', 'justícia', 'judicial', 'tribunal')),
    ('territorio', ('autodeterminació', 'independència', 'països catalans', 'euroregió')),
    ('vivienda', ('habitatge', 'lloguer')),
    ('familia', ('infància', 'joventut', 'joves', 'famíli')),
    ('innovacion', ('innovació', 'recerca', 'i+d', 'tecnologi', 'competitiv')),
]


def limpiar_lineas(doc, desde, hasta):
    out = []
    for pnum in range(desde, hasta + 1):
        for raw in doc[pnum - 1].get_text('text').splitlines():
            l = re.sub(r'\s+', ' ', raw.replace('\xad', '')).strip()
            if not l or l == 'ELECCIONS AL PARLAMENT EUROPEU 2009':
                continue
            if re.match(r'^\d{1,2}$', l):
                continue
            out.append((pnum, l))
    return out


def presentacion(doc):
    piezas = [l for _, l in limpiar_lineas(doc, 7, 8) if l != 'Introducció']
    return unir(piezas)


def cortar_titulo(texto):
    base = re.split(r'[:.]\s+', texto, maxsplit=1)[0].strip().rstrip('.,;:')
    if len(base) <= 95:
        return base
    return base[:92].rsplit(' ', 1)[0].rstrip(' ,;:') + '…'


def parse(doc):
    lineas = limpiar_lineas(doc, 9, len(doc))
    apartados = []
    ap_map = {}
    puntos = []

    def asegurar(bid, pnum):
        if bid not in ap_map:
            apartados.append({'titulo': BLOQUE_TITULOS[bid], 'pagina': pnum})
            ap_map[bid] = len(apartados)
        return ap_map[bid]

    cur_b = 1
    en_propostes = False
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
        if l == 'Una Europa plural' and pnum == 9:
            flush(); cur_b = 1; en_propostes = False; continue
        if l == 'Una Europa més social,' and pnum == 15:
            flush(); cur_b = 2; en_propostes = False; continue
        if l == 'transparent i democràtica' and pnum == 29:
            flush(); cur_b = 3; en_propostes = False; continue
        if l == 'forta i solidària al món' and pnum == 33:
            flush(); cur_b = 4; en_propostes = False; continue

        if l == 'Propostes':
            flush()
            en_propostes = True
            continue

        if en_propostes and (l == '—' or l.startswith('— ')):
            flush()
            resto = l[1:].strip()
            cur_item = {'bid': cur_b, 'pagina': pnum, 'lineas': [resto] if resto else []}
            continue

        if cur_item is not None:
            # Si una línea corta sin punto final aparece en medio tras salto de sección, cortar.
            if l.startswith(('Esquerra ', 'A Esquerra ', 'La ')) and len(cur_item['lineas']) > 0 and cur_item['lineas'][-1].endswith('.') and len(l) < 60:
                flush()
                en_propostes = False
            else:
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
    'programa': 'Eleccions al Parlament Europeu 2009',
    'subtitulo': 'Programa electoral d’Esquerra per a les eleccions al Parlament Europeu del 7 de juny de 2009',
    'elecciones': 'Elecciones al Parlamento Europeo · 7 de junio de 2009',
    'pdf': '/programas/erc-europeas-2009.pdf',
    'paginas': 36,
    'fecha': '2009-06-07',
    'fuente': 'https://static.esquerra.cat/uploads/20171218/eu2009_programa.pdf',
    'total': None,
    'unidad': 'propuesta',
    'presentacion': presentacion,
    'presentacion_titulo': 'Introducció',
    'retoques_titulos': {},
    'observaciones': [
        'Recoge las propuestas de los 4 bloques del programa oficial de Esquerra Republicana en catalán (original) para las elecciones europeas del 7J de 2009.',
    ],
    'categorias': CAT_BLOQUE,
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
