"""Extrae el Programa Marco del BNG para las elecciones municipales de 2019 (27 páginas, en gallego).

Maquetación del PDF:
- Páginas 1 a 3: apartado 1 «Construír unha nova Galiza desde os concellos» (presentación).
- Páginas 3 a 27: bloques numerados 2 a 9 con viñetas «•».

Uso: python scripts/programas/extract_bng_mun_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

CABECERA = 'PROGRAMA MARCO DO BNG: ELECCIÓNS MUNICIPAIS 2019'

BLOQUE_TITULOS = {
    2: 'Principios',
    3: 'Concellos para vivir e para traballar',
    4: 'Democracia, participación, transparencia',
    5: 'Concellos galegos, concellos en galego',
    6: 'Concellos para o benestar e unha vida digna',
    7: 'Concellos pola igualdade e contra o patriarcado',
    8: 'Servizos públicos de calidade',
    9: 'Concellos ben xestionados',
}

CAT_BLOQUE = {
    2: 'democracia',
    3: 'empleo',
    4: 'democracia',
    5: 'identidad',
    6: 'social',
    7: 'social',
    8: 'administracion',
    9: 'administracion',
}

CAT_REGLAS = [
    ('energia', ('residu', 'enerx', 'renov', 'clima', 'auga', 'saneamento', 'ambiental', 'ecolóx')),
    ('infraestructuras', ('transporte', 'mobilidade', 'ferrovi', 'estrada', 'urbanis', 'sinalización')),
    ('rural', ('rural', 'agrari', 'forest', 'incendio', 'monte', 'pesc', 'biomasa')),
    ('vivienda', ('vivenda', 'aluguer', 'alugueiro', 'desafiuz')),
    ('identidad', ('galego', 'lingua', 'cultura', 'patrimonio', 'memoria', 'toponim', 'deporte')),
    ('fiscalidad', ('fiscal', 'imposto', 'tasa', 'ibi', 'tributar')),
    ('sanidad', ('sanit', 'saúde', 'atención primaria')),
    ('educacion', ('educaci', 'escola', 'ensino', 'biblioteca', 'guardería', 'garda')),
    ('seguridad', ('violencia', 'machista', 'seguridade', 'policía local')),
    ('innovacion', ('innovación', 'comercio', 'turismo', 'industria', 'empresa')),
]


def limpiar_lineas(doc, desde, hasta):
    out = []
    for pnum in range(desde, hasta + 1):
        for raw in doc[pnum - 1].get_text('text').splitlines():
            l = re.sub(r'\s+', ' ', raw.replace('\xad', '')).strip()
            if not l or l == CABECERA or re.match(r'^\d{1,2}$', l):
                continue
            out.append((pnum, l))
    return out


def presentacion(doc):
    piezas = []
    for _, l in limpiar_lineas(doc, 1, 3):
        if l.startswith('1.-'):
            continue
        if l.startswith('2.-'):
            break
        piezas.append(l)
    return unir(piezas)


def cortar_titulo(texto):
    base = re.split(r'[:.]\s+', texto, maxsplit=1)[0].strip().rstrip('.,;:')
    if len(base) <= 95:
        return base
    return base[:92].rsplit(' ', 1)[0].rstrip(' ,;:') + '…'


def parse(doc):
    lineas = limpiar_lineas(doc, 3, len(doc))
    apartados, ap_map, puntos = [], {}, []

    def asegurar(bid, pnum):
        if bid not in ap_map:
            apartados.append({'titulo': BLOQUE_TITULOS[bid], 'pagina': pnum})
            ap_map[bid] = len(apartados)
        return ap_map[bid]

    cur_b = None
    cur_item = None

    def flush():
        nonlocal cur_item
        if cur_item:
            txt = unir(cur_item['lineas']).strip()
            if len(txt) > 15:
                puntos.append({
                    'apartado': asegurar(cur_item['bid'], cur_item['pagina']),
                    'pagina': cur_item['pagina'],
                    'titulo': cortar_titulo(txt),
                    'texto': txt,
                    '_bid': cur_item['bid'],
                })
            cur_item = None

    for pnum, l in lineas:
        m = re.match(r'^([2-9])\.-?\s+[A-ZÁÉÍÓÚÑ]', l)
        if m:
            flush()
            cur_b = int(m.group(1))
            continue
        if cur_b is None:
            continue
        if l == '•' or l.startswith('• '):
            flush()
            resto = l[1:].strip()
            cur_item = {'bid': cur_b, 'pagina': pnum, 'lineas': [resto] if resto else []}
            continue
        if cur_item is not None:
            if len(l) < 60 and l[:1].isupper() and not l.endswith(('.', ',', ';', ':')) and cur_item['lineas'] and cur_item['lineas'][-1].endswith('.'):
                flush()
            else:
                cur_item['lineas'].append(l)

    flush()
    return apartados, puntos


def clasificar(puntos):
    exc = {}
    for idx, p in enumerate(puntos, 1):
        tl = (p['titulo'] + ' ' + p['texto']).lower()
        cat = CAT_BLOQUE.get(p['_bid'], 'democracia')
        for cand, kws in CAT_REGLAS:
            if any(k in tl for k in kws):
                cat = cand
                break
        exc.setdefault(cat, []).append(idx)
    return exc


CFG = {
    'id': 'bng',
    'partido': 'Bloque Nacionalista Galego',
    'siglas': 'BNG',
    'color': '#5bb5e6',
    'claro': '#cce8f8',
    'programa': 'Programa Marco Municipal 2019',
    'subtitulo': 'Programa marco do BNG para as eleccións municipais do 26 de maio de 2019',
    'elecciones': 'Elecciones municipales · 26 de mayo de 2019',
    'pdf': '/programas/bng-programa-marco-municipais-2019.pdf',
    'paginas': 27,
    'fecha': '2019-04-10',
    'fuente': 'https://www.bng.gal/media/bnggaliza/files/2019/04/10/Programa-marco-municipais-2019.pdf',
    'total': None,
    'unidad': 'propuesta',
    'presentacion': presentacion,
    'presentacion_titulo': 'Construír unha nova Galiza desde os concellos',
    'retoques_titulos': {},
    'observaciones': [
        'Recoge las propuestas en viñetas del programa marco oficial del BNG en gallego (original) para las elecciones municipales del 26M de 2019.',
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
