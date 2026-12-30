"""Extrae el Programa Polític de la CUP - Crida Constituent (27S de 2015, 78 páginas, catalán).

Copia de la Biblioteca del Parlament de Catalunya en Memòria Digital de Catalunya (id 22763).
El PDF (aprobado en la Assemblea Oberta de Ripollet el 5 de septiembre de 2015) tiene:
- Portada y créditos (págs. 1-2), introducción «Un programa per la plena sobirania» (págs. 3-6).
- 18 bloques temáticos (págs. 7-78) con encabezados en HelveticaNeueLTStd-Cn 18 pt y propuestas en
  QuadraatOT-Regular 12 pt (listas numeradas y párrafos diferenciados con sangría de primera línea).

Uso: python scripts/programas/extract_cup_cat_2015.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
    (1, 7, 'Independència nacional per als Països Catalans', 'territorio'),
    (2, 9, 'República dels Països Catalans, procés constituent i democràcia directa', 'democracia'),
    (3, 13, 'Ruptura amb la Troica i societat desmilitaritzada', 'exterior'),
    (4, 17, 'Pel català com a llengua comuna i preferent', 'identidad'),
    (5, 19, 'Una economia al servei del poble', 'administracion'),
    (6, 23, 'Nacionalització de la banca i banca pública', 'fiscalidad'),
    (7, 25, 'Sobirania econòmica i no pagament del deute', 'fiscalidad'),
    (8, 29, 'Nacionalització i autogestió dels sectors estratègics', 'energia'),
    (9, 33, 'La cultura com a eina de transformació social', 'identidad'),
    (10, 37, 'Espai comunicatiu dels Països Catalans', 'identidad'),
    (11, 39, 'Repartiment dels treballs i jornada de 30 hores', 'empleo'),
    (12, 43, 'Pels drets i les llibertats', 'democracia'),
    (13, 49, 'Serveis públics 100 % públics: salut, educació, cures i pensions', 'sanidad'),
    (14, 55, 'Garantir el dret a l’habitatge i a la terra', 'vivienda'),
    (15, 57, 'Cap a una societat feminista i d’alliberament LGTBI', 'social'),
    (16, 59, 'Per un nou model territorial al servei de les persones', 'infraestructuras'),
    (17, 69, 'Per un nou model energètic sobirà i sense nuclears', 'energia'),
    (18, 73, 'Activitat pagesa agroecològica i sobirania alimentària', 'rural'),
]

PAGE_TO_BLOQUE = {pag: bid for bid, pag, _, _ in BLOQUES}


def limpia_cat(txt):
    txt = re.sub(r'ﬁ\s*', 'fi', txt)
    txt = re.sub(r'ﬂ\s*', 'fl', txt)
    txt = txt.replace('\xa0', ' ').replace('\t', ' ')
    txt = re.sub(r'([A-Za-zÀ-ÿ])•([A-Za-zÀ-ÿ])', r'\1·\2', txt)
    return re.sub(r'\s+', ' ', txt).strip()


def parse(doc):
    apartados = [{'titulo': tit, 'pagina': pag} for _, pag, tit, _ in BLOQUES]
    # Collect paragraphs per block
    block_paras = {bid: [] for bid, _, _, _ in BLOQUES}
    bloque = 0
    cur = None

    for pno in range(7, len(doc) + 1):
        if pno in PAGE_TO_BLOQUE:
            if cur:
                block_paras[bloque].append(cur)
                cur = None
            bloque = PAGE_TO_BLOQUE[pno]

        margin = 36.0 if pno % 2 == 1 else 85.0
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
                fn = spans[0]['font']
                if 'Quadraat' not in fn:
                    continue
                txt = limpia_cat(''.join(s['text'] for s in spans))
                if not txt:
                    continue
                lines.append((y0, x0, txt))
        lines.sort(key=lambda r: (round(r[0], 1), r[1]))

        prev_y = None
        for y0, x0, txt in lines:
            is_numbered = bool(re.match(r'^(\d{1,2}\.|[•▪–-])\s+', txt))
            is_indented = (x0 >= margin + 6.0 and x0 <= margin + 14.0)
            is_gap = prev_y is not None and (y0 - prev_y) > 15.5
            starts_new = is_numbered or (is_indented and (cur is None or is_gap or prev_y is None))
            if starts_new:
                if cur:
                    block_paras[bloque].append(cur)
                clean = re.sub(r'^(\d{1,2}\.|[•▪–-])\s+', '', txt).strip()
                cur = {'apartado': bloque, 'pagina': pno, 'piezas': [clean], 'numbered': is_numbered}
            elif cur is not None:
                cur['piezas'].append(txt)
            else:
                cur = {'apartado': bloque, 'pagina': pno, 'piezas': [txt], 'numbered': False}
            prev_y = y0

    if cur:
        block_paras[bloque].append(cur)

    # Filter out pure lead-in / short intro paragraphs ending with ':'
    puntos = []
    for bid, _, _, _ in BLOQUES:
        paras = block_paras[bid]
        # If the block has numbered items, keep numbered items (plus any non-lead-in proposals after last intro)
        numbered = [p for p in paras if p['numbered']]
        if len(numbered) >= 3:
            chosen = numbered
        else:
            # Find first paragraph ending in ':' as lead-in separator if present
            colon_idx = next((i for i, p in enumerate(paras) if unir(p['piezas']).endswith(':')), -1)
            cand = paras[colon_idx + 1:] if 0 <= colon_idx < len(paras) - 1 else paras
            chosen = [p for p in cand if not unir(p['piezas']).endswith(':') and len(unir(p['piezas'])) >= 35]
            if not chosen:
                chosen = [p for p in paras if len(unir(p['piezas'])) >= 35]
        for p in chosen:
            puntos.append({'apartado': p['apartado'], 'pagina': p['pagina'], 'piezas': p['piezas']})

    return apartados, puntos


CFG = {
    'id': 'cup',
    'partido': 'Candidatura d’Unitat Popular - Crida Constituent',
    'siglas': 'CUP',
    'resultados': ['CUP'],
    'color': '#ffed00',
    'claro': '#fff7a3',
    'programa': 'Programa polític 27S',
    'subtitulo': 'Programa polític de la CUP - Crida Constituent per a les eleccions al Parlament de Catalunya del 27 de setembre de 2015',
    'elecciones': 'Elecciones al Parlament de Catalunya · 27 de septiembre de 2015',
    'pdf': '/programas/cup-programa-cataluna-2015.pdf',
    'fuente': 'https://mdc.csuc.cat/digital/api/collection/eleccionsprog/id/22763/download',
    'paginas': 78,
    'fecha': '2015-09-15',
    'unidad': 'propuesta',
    'observaciones': [
        'Copia de la Biblioteca del Parlament de Catalunya en Memòria Digital de Catalunya (id 22763). En catalán, sin traducción al castellano. Aprobado en la Assemblea Oberta de Ripollet el 5 de septiembre de 2015. Recoge las propuestas numeradas y párrafos programáticos de los 18 bloques.',
    ],
    'presentacion': (
        'Programa polític de la CUP - Crida Constituent per al 27S de 2015, aprovat a l’Assemblea Oberta de Ripollet '
        'el 5 de setembre de 2015. Articula la ruptura amb l’Estat espanyol i la Troica, l’inici d’un procés '
        'constituent popular i un pla d’emergència social amb serveis 100 % públics, banca pública i jornada de 30 hores.'
    ),
    'categorias': {bid: cat for bid, _, _, cat in BLOQUES},
    'excepciones': {},
    'cifras': [
        {
            'valor': '30 h',
            'unidad': 'jornada laboral semanal objetivo (transición inmediata a 35 h)',
            'texto': 'Reducción de la jornada laboral',
            'contexto': 'fita les 30 hores setmanals',
        },
        {
            'valor': '-50 %',
            'unidad': 'reducción de las listas de espera sanitarias',
            'texto': 'Plan de choque en listas de espera',
            'contexto': 'Pla de xoc per reduir-les en un 50%',
        },
        {
            'valor': '100 %',
            'unidad': 'gestión pública y gratuidad de la enseñanza',
            'texto': 'Sistema educativo 100 % público',
            'contexto': 'model de gestió 100% pública',
        },
    ],
    'plazos': [
        {
            'plazo': 'Inmediato',
            'texto': 'Declaración Unilateral de Independencia y ruptura con el marco estatal',
            'prueba': 'ruptura immediata amb el marc jurídic',
        },
        {
            'plazo': 'Inmediato',
            'texto': 'Suspender el pago de la deuda',
            'prueba': 'Suspendrem immediatament el pagament del deute',
        },
        {
            'plazo': 'Inmediato',
            'texto': 'Cierre de los Centros de Internamiento de Extranjeros (CIE)',
            'prueba': 'Tancament immediat dels CIEs',
        },
        {
            'plazo': 'Inmediato',
            'texto': 'Prohibición de todos los desahucios',
            'prueba': 'prohibició immediata de tots els desnonaments',
        },
    ],
    'orden_plazos': ['Inmediato'],
    'deroga': {
        'Exigirem la derogació de la Llei d’amnistia franquista de 1977': 'Ley de Amnistía de 1977',
    },
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
