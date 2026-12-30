"""Extrae el Programa Marco del BNG para las elecciones municipales de 2015 (38 páginas, en gallego).

Maquetación del PDF:
- Página 1: portada.
- Página 2: índice.
- Páginas 3 a 9: secciones 0 («Cambia de libro») y 1 («Indo á raíz») — presentación.
- Páginas 10 a 38: secciones 2 a 7 con propuestas marcadas con raya larga «—».

Uso: python scripts/programas/extract_bng_mun_2015.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
    2: 'Porque queremos vivir dignamente',
    3: 'Participa connosco',
    4: 'Abrindo camiños',
    5: 'Orgullándonos do noso',
    6: 'Redistribuíndo a riqueza',
    7: 'Por un proxecto colectivo a favor da Galiza',
}

CAT_BLOQUE = {
    2: 'democracia',
    3: 'democracia',
    4: 'social',
    5: 'identidad',
    6: 'administracion',
    7: 'territorio',
}

CAT_REGLAS = [
    ('energia', ('residu', 'enerx', 'renov', 'clima', 'auga', 'saneamento', 'ambiental', 'sustent')),
    ('infraestructuras', ('transporte', 'mobilidade', 'ferrovi', 'estrada', 'urbanis')),
    ('rural', ('rural', 'agrari', 'forest', 'incendio', 'monte', 'pesc')),
    ('vivienda', ('vivenda', 'aluguer', 'alugueiro', 'desafiuz')),
    ('identidad', ('galego', 'lingua', 'cultura', 'patrimonio', 'memoria', 'deporte')),
    ('fiscalidad', ('fiscal', 'imposto', 'taxa', 'ibi', 'tributar')),
    ('sanidad', ('sanit', 'saúde', 'atención primaria')),
    ('educacion', ('educaci', 'escola', 'ensino', 'biblioteca')),
    ('seguridad', ('violencia', 'machista', 'seguridade')),
    ('empleo', ('emprego', 'traball', 'laboral', 'salari')),
]


def limpiar_lineas(doc, desde, hasta):
    out = []
    for pnum in range(desde, hasta + 1):
        for raw in doc[pnum - 1].get_text('text').splitlines():
            l = re.sub(r'\s+', ' ', raw.replace('\xad', '')).strip()
            if not l or l in ('—Programa Marco', 'Criterios nacionais para as eleccións municipais 2015', 'de 36') or re.match(r'^—?\d{2}$', l):
                continue
            out.append((pnum, l))
    return out


def presentacion(doc):
    piezas = [l for _, l in limpiar_lineas(doc, 3, 4) if not l.startswith('0. Cambia de libro')]
    return unir(piezas)


def cortar_titulo(texto):
    base = re.split(r'[:.]\s+', texto, maxsplit=1)[0].strip().rstrip('.,;:')
    if len(base) <= 95:
        return base
    return base[:92].rsplit(' ', 1)[0].rstrip(' ,;:') + '…'


def parse(doc):
    lineas = limpiar_lineas(doc, 10, len(doc))
    apartados, ap_map, puntos = [], {}, []

    def asegurar(bid, pnum):
        if bid not in ap_map:
            apartados.append({'titulo': BLOQUE_TITULOS[bid], 'pagina': pnum})
            ap_map[bid] = len(apartados)
        return ap_map[bid]

    cur_b = 2
    cur_item = None

    def flush():
        nonlocal cur_item
        if cur_item:
            txt = unir(cur_item['lineas']).strip()
            if len(txt) > 20 and not txt.endswith('seguintes principios:'):
                puntos.append({
                    'apartado': asegurar(cur_item['bid'], cur_item['pagina']),
                    'pagina': cur_item['pagina'],
                    'titulo': cortar_titulo(txt),
                    'texto': txt,
                    '_bid': cur_item['bid'],
                })
            cur_item = None

    for pnum, l in lineas:
        m = re.match(r'^([2-7])\.\s+[A-ZÁÉÍÓÚÑ]', l)
        if m:
            flush()
            cur_b = int(m.group(1))
            continue
        if re.match(r'^4\.[1-4]\.\s+', l):
            flush()
            continue
        if l.startswith('—') and len(l) > 2 and not l.startswith('—Programa'):
            flush()
            resto = l[1:].strip()
            if resto:
                cur_item = {'bid': cur_b, 'pagina': pnum, 'lineas': [resto]}
            continue
        if cur_item is not None:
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
    'programa': 'Programa Marco Municipal 2015',
    'subtitulo': 'Criterios nacionais para as eleccións municipais 2015 (BNG–Asembleas Abertas)',
    'elecciones': 'Elecciones municipales · 24 de mayo de 2015',
    'pdf': '/programas/bng-municipales-2015.pdf',
    'paginas': 38,
    'fecha': '2015-05-24',
    'fuente': 'https://www.bng.gal/media/bnggaliza/files/2015/05/29/BNG_Asembleas_Abertas_programa_marco.pdf',
    'total': None,
    'unidad': 'propuesta',
    'presentacion': presentacion,
    'presentacion_titulo': 'Cambia de libro',
    'retoques_titulos': {},
    'observaciones': [
        'Recoge las propuestas de los apartados 2 a 7 del programa marco oficial BNG–Asembleas Abertas en gallego (original) para las elecciones municipales del 24M de 2015.',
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
