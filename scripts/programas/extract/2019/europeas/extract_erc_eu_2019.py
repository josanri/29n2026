"""Extrae el programa de ERC para las elecciones al Parlamento Europeo (26M 2019, 59 páginas, en catalán).

Maquetación del PDF («A Europa, drets i llibertats»):
- Página 1: portada.
- Página 2: índice.
- Páginas 3 a 59: 6 bloques numerados (1. a 6.).
  El bloque 1 contiene «Quinze prioritats per a una altra Europa» (presentación).
  Las propuestas son viñetas «•» dentro de los bloques 2 a 6.

Uso: python scripts/programas/extract_erc_eu_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

CABECERAS = {
    'programa eleccions Europees 2019',
    'Esquerra Republicana',
}

BLOQUE_TITULOS = {
    1: 'Una Europa social, ecològica i de les llibertats',
    2: 'Una Europa amb drets socials',
    3: 'Una Europa referent de sostenibilitat i de qualitat de vida',
    4: 'Una Europa dinàmica al servei del progrés i del benestar',
    5: 'Europa, un actor global rellevant, coherent i solidari',
    6: "Una Europa democràtica i diversa que protegeixi els drets fonamentals i l'autodeterminació",
}

CAT_BLOQUE = {
    1: 'exterior',
    2: 'social',
    3: 'energia',
    4: 'innovacion',
    5: 'exterior',
    6: 'democracia',
}

CAT_REGLAS = [
    ('inmigracion', ('migrant', 'refugi', 'asil', 'immigra', 'frontex', 'schengen', 'fronter')),
    ('energia', ('canvi climàtic', 'renovabl', 'emissio', 'energia', 'nuclear', 'biodiversitat', 'residu', 'aigua', 'ecològ', 'clima')),
    ('rural', ('agricult', 'ramader', 'pesca', 'pesquer', 'pac ', 'rural', 'alimentari', 'forest')),
    ('fiscalidad', (r'\bfiscal', r'\bimpost', r'\bparadisos', r'\biva\b', r'\bevasió', r'\bel·lusió', r'\btributar')),
    ('empleo', ('ocupació', 'treballador', 'laboral', 'salari', 'atur', 'autònom', 'jornada', 'conciliació')),
    ('educacion', ('educaci', 'universit', 'erasmus', 'beca', 'escola', 'estudiant')),
    ('sanidad', ('sanit', 'salut', 'medicament', 'malalt')),
    ('identidad', ('llengu', 'català', 'catalana', 'plurilingü', 'cultura', 'creativa', 'audiovisual', 'memòria')),
    ('defensa', ('defensa', 'militar', 'otan', 'exèrcit', 'armament', 'pau')),
    ('infraestructuras', ('transport', 'ferroviari', 'corredor', 'port ', 'aeroport', 'infraestructura')),
    ('justicia', ('corrupció', 'justícia', 'judicial', 'tribunal', 'presos')),
    ('territorio', ('autodeterminació', 'independència', 'ampliació interna', 'referèndum', 'països catalans')),
    ('vivienda', ('habitatge', 'lloguer')),
    ('familia', ('infància', 'joventut', 'joves', 'famíli', 'natalitat')),
    ('administracion', ('governança econòmica', 'bce', 'eurozona', 'dèficit', 'deute', 'banc central', 'monetària')),
]


def limpiar_lineas(doc, desde, hasta):
    out = []
    for pnum in range(desde, hasta + 1):
        for raw in doc[pnum - 1].get_text('text').splitlines():
            l = re.sub(r'\s+', ' ', raw.replace('\xad', '')).strip()
            if not l or l in CABECERAS:
                continue
            if re.match(r'^\d{1,2}$', l):
                continue
            out.append((pnum, l))
    return out


def presentacion(doc):
    piezas = []
    for _, l in limpiar_lineas(doc, 3, 4):
        if l.startswith('1. UNA EUROPA'):
            continue
        if l.startswith('Quinze prioritats'):
            break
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
        mb = re.match(r'^([1-6])\.\s+([A-ZÀÈÉÍÒÓÚÇ][A-ZÀÈÉÍÒÓÚÇ ,.\-\'’]+)$', l)
        if mb and len(l) > 15:
            flush()
            cur_b = int(mb.group(1))
            continue

        if re.match(r'^\d+\.\d+\.\s+', l):
            flush()
            continue

        if l == '•' or l.startswith('• '):
            flush()
            resto = l[1:].strip()
            cur_item = {'bid': cur_b, 'pagina': pnum, 'lineas': [resto] if resto else []}
            continue

        if cur_item is not None:
            if len(l) > 10 and l.endswith(':') and l.startswith(('Propostes', 'Per ', 'En ', 'Des d’')):
                flush()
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
    'programa': 'A Europa, drets i llibertats',
    'subtitulo': 'Programa electoral d’Esquerra Republicana per a les eleccions al Parlament Europeu del 26 de maig de 2019',
    'elecciones': 'Elecciones al Parlamento Europeo · 26 de mayo de 2019',
    'pdf': '/programas/erc-europeas-2019.pdf',
    'paginas': 59,
    'fecha': '2019-05-26',
    'fuente': 'https://static.esquerra.cat/arxius/programes/eu2019-programa.pdf',
    'total': None,
    'unidad': 'propuesta',
    'presentacion': presentacion,
    'presentacion_titulo': 'Una Europa social, ecològica i de les llibertats',
    'retoques_titulos': {},
    'observaciones': [
        'Recoge las propuestas en viñetas del programa oficial de Esquerra Republicana en catalán (original) para las elecciones europeas del 26M de 2019.',
    ],
    'categorias': CAT_BLOQUE,
    'excepciones': {},
    'cifras': [
        {
            'valor': '1:12',
            'unidad': 'ràtio salarial màxima',
            'texto': 'Limitar els salaris públics i privats establint màxims a raó d’1:12',
            'contexto': 'màxims a raó d’1:12',
            'medida': 3,
        },
        {
            'valor': '193 M€',
            'unidad': 'per al programa Daphne (2021-2027)',
            'texto': 'Dedicar 193 milions d’euros del marc financer 2021-2027 a la lluita contra la violència de gènere',
            'contexto': '193 milions d’euros',
            'medida': 40,
        },
    ],
    'plazos': [
        {
            'plazo': '2021–2027',
            'texto': 'Finançament del programa Daphne dins el nou marc financer plurianual',
            'prueba': '193 milions d’euros',
        },
    ],
    'orden_plazos': ['2021–2027'],
    'deroga': {},
}

if __name__ == '__main__':
    import sys, fitz
    _doc = fitz.open(sys.argv[1])
    _ap, _pts = parse(_doc)
    CFG['excepciones'] = clasificar(_pts)
    ejecutar(CFG, parse)
