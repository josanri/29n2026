"""Extrae el Programa Electoral de Junts per Catalunya (21D de 2017, 94 páginas, catalán).

Copia de la Biblioteca del Parlament de Catalunya en Memòria Digital de Catalunya (id 23825).
El PDF (2017-12-05) tiene:
- Portada (pág. 1), índice (pág. 2), presentación «Puigdemont, el nostre president» (págs. 3-5).
- 34 bloques temáticos repartidos en 3 grandes apartados (Junts per la Democràcia, Junts per la Prosperitat,
  Junts per la Cohesió Social), encabezados en BebasNeueBold 58-60 pt (#e5074a).
- Cada propuesta empieza con viñeta «•» en HelveticaNeueLTPro-Bd (#e5074a) o número «N.» en bloques con listas.

Uso: python scripts/programas/extract_junts_cat_2017.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
    (1, 7, 'Internacional', 'exterior'),
    (2, 10, 'Justícia', 'justicia'),
    (3, 12, 'Igualtat', 'social'),
    (4, 16, 'Participació', 'democracia'),
    (5, 19, 'Seguretat', 'seguridad'),
    (6, 23, 'Administració pública', 'administracion'),
    (7, 28, 'E-stat', 'administracion'),
    (8, 31, 'Indústria', 'innovacion'),
    (9, 34, 'Turisme', 'innovacion'),
    (10, 36, 'Comerç', 'innovacion'),
    (11, 38, 'Primer sector', 'rural'),
    (12, 40, 'Administració tributària', 'fiscalidad'),
    (13, 44, 'Ocupació', 'empleo'),
    (14, 47, 'Economia responsable', 'innovacion'),
    (15, 48, 'Reforma horària', 'familia'),
    (16, 49, 'Cohesió territorial', 'territorio'),
    (17, 51, 'Medi natural', 'energia'),
    (18, 53, 'Economia verda', 'energia'),
    (19, 54, 'Recursos hídrics', 'infraestructuras'),
    (20, 55, 'Qualitat de l’aire', 'energia'),
    (21, 56, 'Economia circular i residus', 'energia'),
    (22, 57, 'Gestió d’infraestructures', 'infraestructuras'),
    (23, 60, 'Mobilitat i transport públic', 'infraestructuras'),
    (24, 63, 'Polítiques socials', 'social'),
    (25, 67, 'Migracions', 'inmigracion'),
    (26, 69, 'Habitatge i hàbitat', 'vivienda'),
    (27, 71, 'Cultura', 'identidad'),
    (28, 74, 'Espai català de comunicació', 'identidad'),
    (29, 76, 'Llengua', 'identidad'),
    (30, 78, 'Escola catalana', 'educacion'),
    (31, 82, 'Universitats', 'educacion'),
    (32, 84, 'Recerca i coneixement', 'innovacion'),
    (33, 87, 'Salut', 'sanidad'),
    (34, 92, 'Esports', 'identidad'),
]

PAGE_TO_BLOQUE = {pag: bid for bid, pag, _, _ in BLOQUES}
DIVIDER_PAGES = {3, 6, 30, 62}


def limpia_cat(txt):
    txt = txt.replace('ﬁ', 'fi').replace('ﬂ', 'fl').replace('\xa0', ' ').replace('\t', ' ')
    txt = re.sub(r'([A-Za-zÀ-ÿ])•([A-Za-zÀ-ÿ])', r'\1·\2', txt)
    return re.sub(r'\s+', ' ', txt).strip()


def parse(doc):
    apartados = [{'titulo': tit, 'pagina': pag} for _, pag, tit, _ in BLOQUES]
    puntos = []
    bloque = 0
    actual = None

    for pno in range(7, len(doc) + 1):
        if pno in DIVIDER_PAGES:
            if actual:
                puntos.append(actual)
                actual = None
            continue
        if pno in PAGE_TO_BLOQUE:
            if actual:
                puntos.append(actual)
                actual = None
            bloque = PAGE_TO_BLOQUE[pno]

        page = doc[pno - 1]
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
                if y0 > 780:
                    continue
                sz = max(s['size'] for s in spans)
                col = spans[0]['color']
                fn = spans[0]['font']
                if 'Bebas' in fn and sz >= 35:
                    continue
                txt = limpia_cat(''.join(s['text'] for s in spans))
                if not txt or txt == 'juntspercatalunya.cat' or re.fullmatch(r'\d{1,3}', txt):
                    continue
                lines.append((y0, x0, sz, col, fn, txt))
        lines.sort(key=lambda r: (round(r[0], 1), r[1]))

        prev_y = None
        for y0, x0, sz, col, fn, txt in lines:
            is_bullet = txt.startswith(('•', '▪', '– ', '- '))
            is_subhead = (sz >= 13.5 and col == 0xE5074A) or ('Bebas' in fn and sz >= 16)
            if is_subhead:
                if actual:
                    puntos.append(actual)
                    actual = None
                prev_y = y0
                continue
            if is_bullet:
                if actual:
                    puntos.append(actual)
                body = re.sub(r'^[•▪–-]\s*', '', txt).strip()
                if body:
                    actual = {'apartado': bloque, 'pagina': pno, 'piezas': [body]}
                else:
                    actual = None
            elif actual is not None:
                # Close if big vertical gap and line starts at left margin (new intro paragraph)
                if prev_y is not None and (y0 - prev_y) > 22 and x0 < 62:
                    puntos.append(actual)
                    actual = None
                else:
                    actual['piezas'].append(txt)
            prev_y = y0

    if actual:
        puntos.append(actual)

    # Prose-only blocks without bullets (4 Participació, 6 Administració pública, 15 Reforma horària)
    used_blocks = {p['apartado'] for p in puntos}
    prose_blocks = {bid for bid, _, _, _ in BLOQUES if bid not in used_blocks}
    if prose_blocks:
        # Map page ranges for each block
        starts = [(pag, bid) for bid, pag, _, _ in BLOQUES]
        block_pages = {}
        for idx, (pag, bid) in enumerate(starts):
            end_pag = starts[idx + 1][0] - 1 if idx + 1 < len(starts) else len(doc)
            if bid in prose_blocks:
                block_pages[bid] = [p for p in range(pag, end_pag + 1) if p not in DIVIDER_PAGES]
        for bid, pages in sorted(block_pages.items()):
            cur_sub = None
            cur_paras = []
            cur_pag = pages[0]
            sub_items = []
            for pno in pages:
                page = doc[pno - 1]
                for b in page.get_text('dict')['blocks']:
                    if b.get('type') != 0:
                        continue
                    lines_b = []
                    for l in b['lines']:
                        spans = sorted((s for s in l['spans'] if s['text'].strip()), key=lambda s: s['bbox'][0])
                        if not spans:
                            continue
                        y0 = min(s['bbox'][1] for s in spans)
                        if y0 > 780:
                            continue
                        sz = max(s['size'] for s in spans)
                        fn = spans[0]['font']
                        col = spans[0]['color']
                        if 'Bebas' in fn and sz >= 35:
                            continue
                        t = limpia_cat(''.join(s['text'] for s in spans))
                        if not t or t == 'juntspercatalunya.cat' or re.fullmatch(r'\d{1,3}', t):
                            continue
                        lines_b.append((sz, col, fn, t))
                    if not lines_b:
                        continue
                    sz0, col0, fn0, t0 = lines_b[0]
                    is_hd = (col0 == 0xE5074A and 'Bd' in fn0) or (sz0 >= 13.5 and col0 == 0xE5074A)
                    if is_hd and len(lines_b) <= 2:
                        if cur_sub and cur_paras:
                            sub_items.append({'apartado': bid, 'pagina': cur_pag, 'titulo': cur_sub, 'texto': '\n\n'.join(cur_paras)})
                        cur_sub = ' '.join(x[3] for x in lines_b).strip(' .:')
                        cur_paras = []
                        cur_pag = pno
                    else:
                        para = ' '.join(x[3] for x in lines_b).strip()
                        if para:
                            if cur_sub is None:
                                sub_items.append({'apartado': bid, 'pagina': pno, 'piezas': [para]})
                            else:
                                cur_paras.append(para)
            if cur_sub and cur_paras:
                sub_items.append({'apartado': bid, 'pagina': cur_pag, 'titulo': cur_sub, 'texto': '\n\n'.join(cur_paras)})
            puntos.extend(sub_items)
        puntos.sort(key=lambda p: (p['apartado'], p['pagina']))

    return apartados, puntos


CFG = {
    'id': 'junts',
    'partido': 'Junts per Catalunya',
    'siglas': 'JxCat',
    'resultados': ['JUNTSxCAT', 'JxCat'],
    'color': '#ED5975',
    'claro': '#f9ccd5',
    'programa': 'Programa electoral 21D',
    'subtitulo': 'Programa electoral de Junts per Catalunya per a les eleccions al Parlament de Catalunya del 21 de desembre de 2017',
    'elecciones': 'Elecciones al Parlament de Catalunya · 21 de diciembre de 2017',
    'pdf': '/programas/junts-programa-cataluna-2017.pdf',
    'fuente': 'https://mdc.csuc.cat/digital/api/collection/eleccionsprog/id/23825/download',
    'paginas': 94,
    'fecha': '2017-12-05',
    'unidad': 'propuesta',
    'observaciones': [
        'Copia de la Biblioteca del Parlament de Catalunya en Memòria Digital de Catalunya (id 23825). En catalán, sin traducción al castellano. Recoge las propuestas con viñeta de los 34 bloques temáticos.',
    ],
    'presentacion': (
        'Junts per Catalunya es presenta a les eleccions del 21 de desembre de 2017 amb Carles Puigdemont al capdavant '
        'per restituir les institucions catalanes i articular el país entorn de tres grans blocs: Junts per la Democràcia, '
        'Junts per la Prosperitat i Junts per la Cohesió Social.'
    ),
    'categorias': {bid: cat for bid, _, _, cat in BLOQUES},
    'excepciones': {},
    'cifras': [
        {
            'valor': '1.100 €',
            'unidad': 'salario mínimo bruto mensual',
            'texto': 'Salario mínimo al nivel europeo',
            'contexto': '1.100€ bruts mensuals',
        },
        {
            'valor': '30 %',
            'unidad': 'del PIB en inversión en políticas sociales',
            'texto': 'Objetivo de gasto social',
            'contexto': 'assolir el nivell del 30% del PIB',
        },
        {
            'valor': '2 %',
            'unidad': 'del PIB en presupuesto de cultura',
            'texto': 'Presupuesto de cultura',
            'contexto': 'pressupost de cultura fins al 2% del PIB',
        },
        {
            'valor': '2 %',
            'unidad': 'del PIB en gasto mínimo de I+D+i',
            'texto': 'Financiación de la I+D+i',
            'contexto': 'despesa mínima del 2% del PIB',
        },
    ],
    'plazos': [
        {
            'plazo': 'Durante la legislatura',
            'texto': 'Aumentar el presupuesto de cultura hasta el 2 % del PIB',
            'prueba': 'Augmentar durant la legislatura el pressupost de cultura fins al 2% del PIB',
        },
        {
            'plazo': '2018-2025',
            'texto': 'Elaborar el Plan Nacional para la Vivienda 2018-2025',
            'prueba': 'Pla Nacional per a l’Habitatge 2018-2025',
        },
        {
            'plazo': 'Horizonte 2025',
            'texto': 'Cumplir la carta de compromisos de la Reforma Horaria',
            'prueba': 'treballarem per complir la carta de compromisos cap a l’Objectiu 2025',
        },
    ],
    'orden_plazos': ['Durante la legislatura', '2018-2025', 'Horizonte 2025'],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
