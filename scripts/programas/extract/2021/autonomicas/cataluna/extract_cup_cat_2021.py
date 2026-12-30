"""Extrae el Programa Polític de la CUP-NCG para las elecciones al Parlament de Catalunya del 14 de febrero de 2021 (124 páginas, catalán).

Copia de la Biblioteca del Parlament de Catalunya en Memòria Digital de Catalunya (id 25367).
El PDF (InDesign 15.1, 2021-02-01) está maquetado en columnas (~200 pt de ancho) con el título de cada apartado en el
pie de página (TTNorms-Bold 8 pt, y > 785). Cada propuesta empieza con «· » en TTNorms-Bold/Regular de 9 pt; las
sublistas van sangradas ~11 pt en TTNorms-Light de 9 pt, y los párrafos narrativos en TTNorms-Light sin sangrar
cierran la propuesta anterior. Los destacados laterales (cuerpo >= 11 pt) se omiten.

Uso: python scripts/programas/extract_cup_cat_2021.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

CAT_KEYWORDS = [
    ('renda bàsica', 'social'),
    ('atur', 'empleo'),
    ('treballadores', 'empleo'),
    ('habitatge', 'vivienda'),
    ('sanitària', 'sanidad'),
    ('pobresa', 'social'),
    ('banca pública', 'fiscalidad'),
    ('reforma fiscal', 'fiscalidad'),
    ('industrial', 'innovacion'),
    ('economia', 'innovacion'),
    ('ordenació territorial', 'territorio'),
    ('biodiversitat', 'energia'),
    ('aigua', 'infraestructuras'),
    ('residu', 'energia'),
    ('demogràfic', 'territorio'),
    ('universitats', 'educacion'),
    ('alimentària', 'rural'),
    ('energètica', 'energia'),
    ('tecnologia', 'innovacion'),
    ('animals', 'rural'),
    ('feixisme', 'democracia'),
    ('feminisme', 'social'),
    ('democràtica', 'democracia'),
    ('català', 'identidad'),
    ('cultura', 'identidad'),
    ('comunicació', 'identidad'),
    ('repressió', 'justicia'),
    ('europa', 'exterior'),
    ('exterior', 'exterior'),
    ('independència', 'territorio'),
    ('països catalans', 'territorio'),
    ('conflicte', 'territorio'),
    ('serveis públics', 'administracion'),
    ('dret als drets', 'democracia'),
]


def categoria_apartado(tit):
    tl = tit.lower()
    for kw, cat in CAT_KEYWORDS:
        if kw in tl:
            return cat
    return 'social'


def col_of(x0):
    if x0 < 210:
        return 0
    if x0 < 365:
        return 1
    return 2


def parse(doc):
    raw_apartados = []
    ap_index = {}
    puntos = []
    actual = None
    actual_col_x = None
    last_footer = None

    for pno in range(9, len(doc) + 1):
        page = doc[pno - 1]
        footer = None
        cols = {0: [], 1: [], 2: []}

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
                fn = spans[0]['font']
                txt = ''.join(s['text'] for s in spans).replace('\xa0', ' ').strip()
                if not txt:
                    continue
                if y0 > 785:
                    if not txt.isdigit() and len(txt) > 3:
                        footer = txt
                    continue
                if sz >= 11.0 or sz < 7.5:
                    continue
                cols[col_of(x0)].append((y0, x0, fn, txt))

        if footer:
            last_footer = footer
        active_footer = footer or last_footer
        if not active_footer or active_footer.lower() in ('continguts', 'un nou cicle per guanyar'):
            continue

        if active_footer not in ap_index:
            ap_index[active_footer] = len(raw_apartados) + 1
            raw_apartados.append({'titulo': active_footer, 'pagina': pno})
            if actual:
                puntos.append(actual)
                actual = None
                actual_col_x = None
        bid = ap_index[active_footer]

        for c in (0, 1, 2):
            lines = sorted(cols[c], key=lambda r: (round(r[0], 1), r[1]))
            for y0, x0, fn, txt in lines:
                if txt.startswith('· '):
                    if actual:
                        puntos.append(actual)
                    clean = txt[2:].strip()
                    if clean:
                        actual = {'apartado': bid, 'pagina': pno, 'piezas': [clean]}
                        actual_col_x = x0
                    else:
                        actual = None
                        actual_col_x = None
                elif actual is not None:
                    is_light = 'Light' in fn
                    is_indented = actual_col_x is not None and (x0 - actual_col_x) >= 7.0
                    # Continuación en Regular/Bold o sublista sangrada en Light
                    if (not is_light) or is_indented:
                        actual['piezas'].append(txt)
                    else:
                        puntos.append(actual)
                        actual = None
                        actual_col_x = None

    if actual:
        puntos.append(actual)

    # Podar apartados sin propuestas y renumerar correlativamente
    usados = sorted({p['apartado'] for p in puntos})
    remap = {old: new for new, old in enumerate(usados, 1)}
    apartados = [raw_apartados[old - 1] for old in usados]
    for p in puntos:
        p['apartado'] = remap[p['apartado']]

    # Rellenar categorías dinámicamente
    CFG['categorias'] = {i: categoria_apartado(a['titulo']) for i, a in enumerate(apartados, 1)}
    return apartados, puntos


CFG = {
    'id': 'cup',
    'partido': 'Candidatura d’Unitat Popular',
    'siglas': 'CUP',
    'resultados': ['CUP-G', 'CUP'],
    'color': '#ffed00',
    'claro': '#fff7a3',
    'programa': 'Un nou cicle per guanyar',
    'subtitulo': 'Programa polític de la CUP-NCG per a les eleccions al Parlament de Catalunya del 14 de febrer de 2021',
    'elecciones': 'Elecciones al Parlament de Catalunya · 14 de febrero de 2021',
    'pdf': '/programas/cup-programa-14f-2021.pdf',
    'fuente': 'https://mdc.csuc.cat/digital/api/collection/eleccionsprog/id/25367/download',
    'paginas': 124,
    'fecha': '2021-02-01',
    'unidad': 'propuesta',
    'observaciones': [
        'Copia de la Biblioteca del Parlament de Catalunya en Memòria Digital de Catalunya (id 25367). En catalán, sin traducción al castellano. Recoge las propuestas señaladas con punto medio («· ») en los apartados temáticos del programa.',
    ],
    'presentacion': (
        'Hem treballat amb unes propostes que puguin respondre tant a la situació d’emergència sanitària, econòmica '
        'i política com a la situació del moviment independentista i el paper que hem de jugar per fer realitat un '
        'projecte de país emancipador, republicà i transformador.'
    ),
    'categorias': {},
    'excepciones': {},
    'cifras': [
        {
            'valor': '60 %',
            'unidad': 'de la renta media como ingreso mínimo de la Renta Básica Universal',
            'texto': 'Renta Básica Universal',
            'contexto': 'ingrés mínim del 60% de la renda mitjana',
        },
        {
            'valor': '50 %',
            'unidad': 'de viviendas nuevas y grandes rehabilitaciones a alquiler público',
            'texto': 'Reserva de alquiler público',
            'contexto': 'el 50% dels habitatges nous i de grans rehabilitacions es destini al parc públic de lloguer',
        },
        {
            'valor': '6 %',
            'unidad': 'del PIB mínimo en educación pública',
            'texto': 'Inversión en educación',
            'contexto': 'inversió en educació fins, com a mínim, al 6% del PIB',
        },
        {
            'valor': '-50 %',
            'unidad': 'listas de espera en primera visita, pruebas e intervenciones',
            'texto': 'Reducción de listas de espera',
            'contexto': 'Reduir d’un 50% les llistes d’espera en els següents casos',
        },
        {
            'valor': '3 %',
            'unidad': 'impuesto a beneficios empresariales de más de 5 M€',
            'texto': 'Impuesto a grandes beneficios',
            'contexto': 'Impost d’un 3% als beneficis empresarials de +5 milions d’euros',
        },
        {
            'valor': '1–3 %',
            'unidad': 'impuesto progresivo a patrimonios de más de 1 M€',
            'texto': 'Impuesto a grandes patrimonios',
            'contexto': 'Impost de l’1% als patrimonis personals entre 1 i 10 milions d’euros',
        },
    ],
    'cifras_medida': [],
    'plazos': [
        {
            'plazo': 'Inmediato',
            'texto': 'Derogación inmediata de la Ley 10/2015 de formación y cualificaciones profesionales',
            'prueba': 'derogació immediata de la Llei 10/2015',
        },
    ],
    'orden_plazos': ['Inmediato'],
    'deroga': {
        'derogació íntegra de la Llei d’Estrangeria': 'Ley de Extranjería',
        'Derogar el protocol «Proderai»': 'Protocolo Proderai',
        'derogació immediata de la Llei 10/2015': 'Ley 10/2015 de formación y cualificaciones profesionales',
        'Derogarem l’actual Pla de Gestió de Conques Internes': 'Plan de Gestión de Cuencas Internas',
    },
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
