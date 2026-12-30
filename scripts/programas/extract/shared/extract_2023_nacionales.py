"""Extract and classify the 4 major national 2023 electoral programs: PP, PSOE, VOX, Sumar."""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import json
import os
import re
import sys
import pymupdf

sys.path.insert(0, os.path.dirname(__file__))
from extract_2023_common import (
    build_program_json,
    clean_text,
    extract_measure_fields,
    join_lines,
    make_sentence_case,
    make_short_title,
    validate_program_dict,
)

PDF_DIR = 'public/2023/generales/programas'
OUT_DIR = 'src/data/2023/generales/programas'


def get_page_lines(page):
    """Extract sorted lines as dicts with x, y, size, color, font, text, spans."""
    lines = []
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = l['spans']
            txt = ''.join(s['text'] for s in spans).strip()
            if not txt:
                continue
            s0 = spans[0]
            lines.append({
                'x': round(l['bbox'][0], 1),
                'y': round(l['bbox'][1], 1),
                'y1': round(l['bbox'][3], 1),
                'size': round(s0['size'], 1),
                'color': s0['color'],
                'font': s0['font'],
                'text': txt,
                'spans': spans,
            })
    lines.sort(key=lambda r: (round(r['y'] / 2), r['x']))
    return lines


def load_existing_meta(party_id):
    p = os.path.join(OUT_DIR, f'{party_id}.json')
    with open(p, encoding='utf-8') as f:
        return json.load(f)


# ============================================================================
# 1. PP 2023 (112 pages, 5 blocks, 365 measures)
# ============================================================================
def extract_pp():
    pdf_path = os.path.join(PDF_DIR, 'pp-programa-2023.pdf')
    doc = pymupdf.open(pdf_path)
    meta = load_existing_meta('pp')

    bloques_def = [
        (1, 'Crecer de forma sostenible', '11 objetivos y 119 propuestas', 'Economía, empleo, fiscalidad, desarrollo rural, vivienda, agua y energía.'),
        (2, 'Cuidar y prosperar', '8 objetivos y 93 propuestas', 'Sanidad, educación, conciliación, infancia, mayores, discapacidad e igualdad.'),
        (3, 'Regenerar y Respetar', '8 objetivos y 74 propuestas', 'Calidad institucional, Justicia, financiación territorial, seguridad e inmigración.'),
        (4, 'Servir', '4 objetivos y 26 propuestas', 'Eficiencia administrativa, ventanilla única, digitalización y empleo público.'),
        (5, 'Liderar e Influir', '8 objetivos y 53 propuestas', 'Política exterior, Unión Europea, Iberoamérica, cooperación y Defensa.'),
    ]
    bloques = [
        {'id': bid, 'titulo': tit, 'lema': lema, 'cita': '', 'intro': intro}
        for bid, tit, lema, intro in bloques_def
    ]
    block_keywords = {
        'CRECER': 1,
        'CUIDAR': 2,
        'REGENERAR': 3,
        'SERVIR': 4,
        'LIDERAR': 5,
    }

    # Presentation from pages 6-8
    pres_lines = []
    for pno in range(6, 9):
        for l in get_page_lines(doc[pno - 1]):
            if l['size'] == 11.0 and l['color'] == 0x4d4d4f and l['y'] < 780:
                pres_lines.append(l['text'])
    pres_text = join_lines(pres_lines)[:1500]
    if not pres_text:
        pres_text = meta['presentacion']['texto']

    cur_block = 1
    sec_counters = {i: 0 for i in range(1, 6)}
    secciones = []
    cur_sec = None
    in_sec_title = False
    in_sec_intro = False

    raw_measures = []  # list of dicts {n, bloque, seccion, pagina, title_parts, body_parts}
    cur_m = None

    for pno in range(10, len(doc) + 1):
        page = doc[pno - 1]
        lines = get_page_lines(page)

        # Detect block divider page (large white text >= 35pt)
        big_white = ' '.join(l['text'] for l in lines if l['size'] >= 34 and l['color'] == 0xffffff)
        if big_white:
            for kw, bid in block_keywords.items():
                if kw in big_white.upper():
                    cur_block = bid
                    if 'pagina' not in bloques[bid - 1]:
                        bloques[bid - 1]['pagina'] = pno
                    break

        for l in lines:
            txt = l['text']
            sz = l['size']
            col = l['color']
            y = l['y']
            x = l['x']

            # Skip footers / vertical running headers / big quotes / white divider text
            if y > 790 or sz <= 9.5 or col == 0xffffff:
                continue
            if x > 500:
                continue

            # New Objetivo (section)
            if txt == 'Objetivo' and sz >= 18:
                in_sec_title = True
                in_sec_intro = False
                cur_m = None
                sec_counters[cur_block] += 1
                sid = f'{cur_block}.{sec_counters[cur_block]}'
                cur_sec = {
                    'id': sid,
                    'bloque': cur_block,
                    'titulo_parts': [],
                    'intro_parts': [],
                    'pagina': pno,
                }
                secciones.append(cur_sec)
                continue

            if in_sec_title and sz >= 16 and col == 0x2f518e:
                cur_sec['titulo_parts'].append(txt)
                continue

            if cur_sec and sz >= 13 and 'Kursiv' in l['font']:
                in_sec_title = False
                in_sec_intro = True
                cur_sec['intro_parts'].append(txt)
                continue

            # Measure number (large number ~39pt)
            if sz >= 30 and re.match(r'^\d{1,3}$', txt):
                in_sec_title = False
                in_sec_intro = False
                num = int(txt)
                if cur_sec is None:
                    sec_counters[cur_block] += 1
                    cur_sec = {'id': f'{cur_block}.1', 'bloque': cur_block, 'titulo_parts': [bloques[cur_block - 1]['titulo']], 'intro_parts': [], 'pagina': pno}
                    secciones.append(cur_sec)
                cur_m = {
                    'n': num,
                    'bloque': cur_block,
                    'seccion': cur_sec['id'],
                    'pagina': pno,
                    'title_parts': [],
                    'body_parts': [],
                }
                raw_measures.append(cur_m)
                continue

            # Measure text lines (11pt)
            if cur_m is not None and 9.5 < sz <= 12.5:
                # Separate blue bold title spans from dark body spans
                for sp in l['spans']:
                    st = sp['text'].strip()
                    if not st:
                        continue
                    if sp['color'] in (0x4f6399, 0x2f518e) and ('Fett' in sp['font'] or 'Bold' in sp['font']):
                        if not cur_m['body_parts']:
                            cur_m['title_parts'].append(st)
                        else:
                            cur_m['body_parts'].append(st)
                    else:
                        cur_m['body_parts'].append(st)

    # Finalize sections and measures
    final_secciones = []
    for s in secciones:
        tit = join_lines(s['titulo_parts']) or f"Objetivo {s['id']}"
        final_secciones.append({
            'id': s['id'],
            'bloque': s['bloque'],
            'titulo': tit,
            'tituloFrase': make_sentence_case(tit),
            'intro': join_lines(s['intro_parts']),
            'pagina': s['pagina'],
            'subapartados': [],
        })

    # Re-index cleanly if any duplicate or out-of-order numbers, keeping official n when unique
    medidas = []
    seen_n = set()
    for rm in raw_measures:
        n = rm['n']
        if n in seen_n:
            continue
        seen_n.add(n)
        tit = join_lines(rm['title_parts'])
        body = join_lines(rm['body_parts'])
        if not tit:
            tit = make_short_title(body)
        full_text = f'{tit}. {body}'.strip() if (tit and body and not body.startswith(tit[:20])) else (body or tit)
        medidas.append(extract_measure_fields(
            n=n,
            bloque=rm['bloque'],
            seccion=rm['seccion'],
            titulo=tit,
            texto=full_text,
            pagina=rm['pagina'],
        ))

    medidas.sort(key=lambda m: m['n'])
    data = build_program_json(
        meta=meta,
        programa='Un proyecto al servicio de un gran país',
        subtitulo=f'Programa electoral completo del 23J ({len(medidas)} medidas en {len(bloques)} bloques)',
        pdf='/programas/pp-programa-2023.pdf',
        paginas=len(doc),
        presentacion_titulo='Un proyecto al servicio de un gran país',
        presentacion_texto=pres_text,
        bloques=bloques,
        secciones=final_secciones,
        medidas=medidas,
        fuente_pdf='https://www.pp.es/wp-content/uploads/2023/07/programa_electoral_pp_23j_feijoo_2023.pdf',
        fecha_pdf='2023-07-04',
        observaciones=[
            f'Programa electoral completo del Partido Popular para el 23J ({len(doc)} páginas, {len(medidas)} medidas en 5 bloques).'
        ],
    )
    doc.close()
    return data


# ============================================================================
# 2. VOX 2023 (178 pages, 20 chapters, numbered measures per chapter or overall)
# ============================================================================
def extract_vox():
    pdf_path = os.path.join(PDF_DIR, 'vox-programa-2023.pdf')
    doc = pymupdf.open(pdf_path)
    meta = load_existing_meta('vox')

    # Group VOX's 20 chapters into 5 thematic blocks OR keep the 20 chapters as 20 blocks?
    # Keeping the 20 chapters as 20 blocks (each with 1 section) or 5 blocks with 20 sections:
    # Let's check: VOX 2023 has 20 numbered chapters in its official index. Using 20 blocks (1 per chapter)
    # matches the PDF's exact structure cleanly (just like VOX's official index).
    bloques = []
    secciones = []
    raw_measures = []

    cur_block = None
    in_measures = False
    cur_m = None
    pending_num = None
    global_n = 0

    for pno in range(6, len(doc) + 1):
        lines = get_page_lines(doc[pno - 1])
        # Check if chapter opening page: sz >= 20 Anton-Regular with chapter number + title
        anton_lines = [l for l in lines if 'Anton' in l['font'] and l['size'] >= 19]
        if anton_lines:
            # Check if first anton line is a chapter number 1..20
            nums = [l for l in anton_lines if re.match(r'^\d{1,2}$', l['text'])]
            titles = [l for l in anton_lines if not re.match(r'^\d{1,2}$', l['text']) and l['text'] != 'NUESTRAS MEDIDAS']
            if nums and titles:
                bid = int(nums[0]['text'])
                btit = make_sentence_case(' '.join(l['text'] for l in titles))
                cur_block = {
                    'id': bid,
                    'titulo': btit,
                    'lema': '',
                    'cita': '',
                    'intro_parts': [],
                    'pagina': pno,
                }
                bloques.append(cur_block)
                secciones.append({
                    'id': f'{bid}.1',
                    'bloque': bid,
                    'titulo': btit,
                    'tituloFrase': btit,
                    'intro': '',
                    'pagina': pno,
                    'subapartados': [],
                })
                in_measures = False
                cur_m = None
                continue

        if cur_block is None:
            continue

        for l in lines:
            txt = l['text']
            sz = l['size']
            y = l['y']
            x = l['x']

            # Skip page number footer
            if y > 550 or l['color'] == 0xffffff:
                continue
            if txt == 'NUESTRAS MEDIDAS' and 'Anton' in l['font']:
                in_measures = True
                cur_m = None
                continue
            if 'Anton' in l['font']:
                continue

            if not in_measures:
                if sz <= 11:
                    cur_block['intro_parts'].append(txt)
                continue

            # In measures section: measure number at x < 70 like "1." or "12."
            m_num = re.match(r'^(\d{1,3})\.$', txt)
            if m_num and x < 72:
                global_n += 1
                cur_m = {
                    'n': global_n,
                    'bloque': cur_block['id'],
                    'seccion': f'{cur_block["id"]}.1',
                    'pagina': pno,
                    'parts': [],
                }
                raw_measures.append(cur_m)
                continue

            # Sometimes number and text are on the same line: "1. Promoveremos..."
            m_both = re.match(r'^(\d{1,3})\.\s+(.+)$', txt)
            if m_both and x < 72:
                global_n += 1
                cur_m = {
                    'n': global_n,
                    'bloque': cur_block['id'],
                    'seccion': f'{cur_block["id"]}.1',
                    'pagina': pno,
                    'parts': [m_both.group(2)],
                }
                raw_measures.append(cur_m)
                continue

            if cur_m is not None:
                cur_m['parts'].append(txt)

    final_bloques = []
    for b in bloques:
        intro = join_lines(b['intro_parts'])
        final_bloques.append({
            'id': b['id'],
            'titulo': b['titulo'],
            'lema': '',
            'cita': '',
            'intro': intro[:600],
            'pagina': b['pagina'],
        })

    medidas = []
    for rm in raw_measures:
        body = join_lines(rm['parts'])
        if not body:
            continue
        tit = make_short_title(body)
        medidas.append(extract_measure_fields(
            n=rm['n'],
            bloque=rm['bloque'],
            seccion=rm['seccion'],
            titulo=tit,
            texto=body,
            pagina=rm['pagina'],
        ))

    data = build_program_json(
        meta=meta,
        programa='Lo que importa',
        subtitulo=f'Programa electoral para las Elecciones Generales del 23J ({len(medidas)} medidas en {len(final_bloques)} bloques)',
        pdf='/programas/vox-programa-2023.pdf',
        paginas=len(doc),
        presentacion_titulo='Programa electoral para las Elecciones Generales del 23J',
        presentacion_texto=f'Programa electoral completo de VOX para las elecciones generales del 23 de julio de 2023, articulado en {len(final_bloques)} capítulos y {len(medidas)} medidas.',
        bloques=final_bloques,
        secciones=secciones,
        medidas=medidas,
        fecha_pdf='2023-07-07',
        observaciones=[
            f'Programa electoral completo de VOX para el 23J ({len(doc)} páginas, {len(medidas)} medidas en {len(final_bloques)} capítulos).'
        ],
    )
    doc.close()
    return data


# ============================================================================
# 3. SUMAR 2023 (182 pages, Roobert font)
# ============================================================================
def extract_sumar():
    pdf_path = os.path.join(PDF_DIR, 'sumar-programa-2023.pdf')
    doc = pymupdf.open(pdf_path)
    meta = load_existing_meta('sumar')

    bloques = []
    secciones = []
    raw_measures = []

    cur_block = None
    cur_sec = None
    sec_counters = {}
    cur_m = None
    global_n = 0

    for pno in range(6, len(doc) + 1):
        lines = get_page_lines(doc[pno - 1])

        # Detect major part divider page (sz >= 36 Roobert-Bold)
        big_lines = [l for l in lines if l['size'] >= 36 and 'Bold' in l['font']]
        if big_lines:
            btit = join_lines([l['text'] for l in big_lines])
            bid = len(bloques) + 1
            cur_block = {
                'id': bid,
                'titulo': btit,
                'lema': '',
                'cita': '',
                'intro': '',
                'pagina': pno,
            }
            bloques.append(cur_block)
            sec_counters[bid] = 0
            cur_sec = None
            cur_m = None
            continue

        if cur_block is None:
            continue

        for l in lines:
            txt = l['text']
            sz = l['size']
            y = l['y']
            col = l['color']

            # Skip footers / running headers at bottom (y > 785)
            if y > 785 or sz <= 8.5:
                continue

            # Pink chapter heading (sz >= 17, col ec2d60 or similar pink/magenta)
            if sz >= 17 and col != 0x231f20:
                bid = cur_block['id']
                sec_counters[bid] += 1
                sid = f'{bid}.{sec_counters[bid]}'
                clean_tit = re.sub(r'^\d+\.\s*', '', txt).strip()
                cur_sec = {
                    'id': sid,
                    'bloque': bid,
                    'titulo': clean_tit,
                    'tituloFrase': make_sentence_case(clean_tit),
                    'intro': '',
                    'pagina': pno,
                    'subapartados': [],
                }
                secciones.append(cur_sec)
                cur_m = None
                continue

            # Subsection headings (sz 13.5..16.5 Bold)
            if sz >= 13.5 and 'Bold' in l['font']:
                if cur_sec is None:
                    bid = cur_block['id']
                    sec_counters[bid] += 1
                    sid = f'{bid}.{sec_counters[bid]}'
                    cur_sec = {
                        'id': sid,
                        'bloque': bid,
                        'titulo': cur_block['titulo'],
                        'tituloFrase': cur_block['titulo'],
                        'intro': '',
                        'pagina': pno,
                        'subapartados': [],
                    }
                    secciones.append(cur_sec)
                # Append as subapartado if Roman numeral or numbered subheading
                if re.match(r'^(?:[IVX]+\.|[0-9]+\.[0-9]+)', txt):
                    cur_sec['subapartados'].append({'titulo': make_sentence_case(txt), 'intro': ''})
                cur_m = None
                continue

            # Measure start: bold line starting with "N. " (11pt)
            m_start = re.match(r'^(\d{1,3})\.\s+(.+)$', txt)
            if m_start and 'Bold' in l['font'] and 9.5 <= sz <= 12.5:
                if cur_sec is None:
                    bid = cur_block['id']
                    sec_counters[bid] += 1
                    sid = f'{bid}.{sec_counters[bid]}'
                    cur_sec = {
                        'id': sid,
                        'bloque': bid,
                        'titulo': cur_block['titulo'],
                        'tituloFrase': cur_block['titulo'],
                        'intro': '',
                        'pagina': pno,
                        'subapartados': [],
                    }
                    secciones.append(cur_sec)
                global_n += 1
                sub_idx = len(cur_sec['subapartados']) - 1 if cur_sec['subapartados'] else None
                # Split bold vs regular spans on the first line
                t_parts, b_parts = [], []
                for idx_s, sp in enumerate(l['spans']):
                    st = sp['text']
                    if idx_s == 0:
                        st = re.sub(r'^\d{1,3}\.\s*', '', st)
                    st = st.strip()
                    if not st:
                        continue
                    if 'Bold' in sp['font']:
                        t_parts.append(st)
                    else:
                        b_parts.append(st)
                cur_m = {
                    'n': global_n,
                    'bloque': cur_block['id'],
                    'seccion': cur_sec['id'],
                    'subapartado': sub_idx,
                    'pagina': pno,
                    'title_parts': t_parts,
                    'body_parts': b_parts,
                }
                raw_measures.append(cur_m)
                continue

            # Measure continuation
            if cur_m is not None and 9.5 <= sz <= 12.5:
                for sp in l['spans']:
                    st = sp['text'].strip()
                    if not st:
                        continue
                    if 'Bold' in sp['font'] and not cur_m['body_parts']:
                        cur_m['title_parts'].append(st)
                    else:
                        cur_m['body_parts'].append(st)

    medidas = []
    for rm in raw_measures:
        tit = join_lines(rm['title_parts'])
        body = join_lines(rm['body_parts'])
        if not tit and not body:
            continue
        full_text = f'{tit} {body}'.strip() if (tit and body) else (tit or body)
        short_tit = make_short_title(tit or body)
        medidas.append(extract_measure_fields(
            n=rm['n'],
            bloque=rm['bloque'],
            seccion=rm['seccion'],
            titulo=short_tit,
            texto=full_text,
            pagina=rm['pagina'],
            subapartado=rm['subapartado'],
        ))

    # Filter out empty sections if any
    used_secs = {m['seccion'] for m in medidas}
    secciones = [s for s in secciones if s['id'] in used_secs]

    data = build_program_json(
        meta=meta,
        programa='Un programa para ti',
        subtitulo=f'Programa electoral completo de Sumar para el 23J ({len(medidas)} medidas en {len(bloques)} bloques)',
        pdf='/programas/sumar-programa-2023.pdf',
        paginas=len(doc),
        presentacion_titulo='Un programa para ti',
        presentacion_texto=f'Programa electoral completo de Sumar para las elecciones generales del 23 de julio de 2023, organizado en {len(bloques)} grandes bloques y {len(medidas)} medidas.',
        bloques=bloques,
        secciones=secciones,
        medidas=medidas,
        fecha_pdf='2023-07-06',
        observaciones=[
            f'Programa electoral completo de Sumar para el 23J ({len(doc)} páginas, {len(medidas)} medidas en {len(bloques)} bloques).'
        ],
    )
    doc.close()
    return data


# ============================================================================
# 4. PSOE 2023 (272 pages, 7 blocks, SymbolMT bullet measures)
# ============================================================================
def extract_psoe():
    pdf_path = os.path.join(PDF_DIR, 'psoe-programa-2023.pdf')
    doc = pymupdf.open(pdf_path)
    meta = load_existing_meta('psoe')

    # Parse block names from index pages 2-10
    roman_to_int = {'I': 1, 'II': 2, 'III': 3, 'IV': 4, 'V': 5, 'VI': 6, 'VII': 7}
    bloques_titles = {
        1: 'Una política económica al servicio de la ciudadanía y de un crecimiento económico justo y sostenible',
        2: 'Una agenda verde para garantizar el bienestar de hoy y el del mañana',
        3: 'Un ascensor social que garantice el bienestar y la igualdad de oportunidades para los jóvenes',
        4: 'La mejor España, la España feminista',
        5: 'La España de la cohesión y del bienestar',
        6: 'La España de las libertades y la convivencia',
        7: 'La España europea abierta al mundo',
    }

    # Presentation from pages 12-16
    pres_lines = []
    for pno in range(12, 16):
        for l in get_page_lines(doc[pno - 1]):
            if l['size'] == 11.0 and 100 < l['y'] < 730 and l['color'] == 0x000000:
                pres_lines.append(l['text'])
    pres_text = join_lines(pres_lines)[:1500] or meta['presentacion']['texto']

    bloques = []
    bloque_map = {}
    secciones = []
    sec_counters = {}
    raw_measures = []

    cur_block_id = None
    cur_sec = None
    cur_m = None
    global_n = 0

    for pno in range(17, len(doc) + 1):
        lines = get_page_lines(doc[pno - 1])

        # Detect current block from top-right white GarageGothic header (y < 60) or divider page
        for l in lines:
            if 'GarageGothic' in l['font'] and l['size'] >= 35:
                bm = re.search(r'BLOQUE\s+(I{1,3}|IV|VI{0,2}|V)\b', l['text'])
                if bm:
                    bid = roman_to_int[bm.group(1)]
                    if bid != cur_block_id:
                        cur_block_id = bid
                        if bid not in bloque_map:
                            bobj = {
                                'id': bid,
                                'titulo': bloques_titles.get(bid, f'Bloque {bm.group(1)}'),
                                'lema': '',
                                'cita': '',
                                'intro': '',
                                'pagina': pno,
                            }
                            bloques.append(bobj)
                            bloque_map[bid] = bobj
                            sec_counters[bid] = 0
                        cur_sec = None
                        cur_m = None

        if cur_block_id is None:
            continue

        for l in lines:
            txt = l['text']
            sz = l['size']
            y = l['y']
            x = l['x']

            # Skip headers and footers
            if y < 90 or y > 730 or sz <= 9.0 or l['color'] in (0xffffff, 0xff0000, 0xb2b3b2):
                continue

            # Section heading: Calibri-Bold >= 13pt
            if 'Calibri' in l['font'] and sz >= 13:
                # Merge multi-line section titles
                if cur_sec and cur_sec.get('_last_y') and abs(y - cur_sec['_last_y']) < 24 and cur_sec['pagina'] == pno and not cur_sec.get('_has_body'):
                    cur_sec['titulo'] = (cur_sec['titulo'] + ' ' + txt).strip()
                    cur_sec['tituloFrase'] = make_sentence_case(cur_sec['titulo'])
                    cur_sec['_last_y'] = y
                    continue
                sec_counters[cur_block_id] += 1
                sid = f'{cur_block_id}.{sec_counters[cur_block_id]}'
                cur_sec = {
                    'id': sid,
                    'bloque': cur_block_id,
                    'titulo': txt,
                    'tituloFrase': make_sentence_case(txt),
                    'intro': '',
                    'pagina': pno,
                    'subapartados': [],
                    '_last_y': y,
                    '_has_body': False,
                }
                secciones.append(cur_sec)
                cur_m = None
                continue

            # Subheading: Arial,Bold 12pt grey
            if sz >= 11.8 and 'Bold' in l['font'] and x < 95:
                if cur_sec:
                    cur_sec['subapartados'].append({'titulo': clean_text(txt), 'intro': ''})
                    cur_sec['_has_body'] = True
                cur_m = None
                continue

            # Main bullet measure: SymbolMT '•' at x around 95..115
            if (l['font'].startswith('Symbol') and txt in ('•', '\uf0b7', '·')) or (x < 115 and txt.startswith('•')):
                if cur_sec is None:
                    sec_counters[cur_block_id] += 1
                    sid = f'{cur_block_id}.{sec_counters[cur_block_id]}'
                    cur_sec = {
                        'id': sid,
                        'bloque': cur_block_id,
                        'titulo': bloque_map[cur_block_id]['titulo'],
                        'tituloFrase': bloque_map[cur_block_id]['titulo'],
                        'intro': '',
                        'pagina': pno,
                        'subapartados': [],
                        '_has_body': True,
                    }
                    secciones.append(cur_sec)
                cur_sec['_has_body'] = True
                global_n += 1
                sub_idx = len(cur_sec['subapartados']) - 1 if cur_sec['subapartados'] else None
                rest = txt.lstrip('•\uf0b7· ').strip()
                cur_m = {
                    'n': global_n,
                    'bloque': cur_block_id,
                    'seccion': cur_sec['id'],
                    'subapartado': sub_idx,
                    'pagina': pno,
                    'title_parts': [rest] if rest else [],
                    'body_parts': [],
                }
                raw_measures.append(cur_m)
                continue

            # Bullet text (indented x >= 112)
            if cur_m is not None and x >= 112:
                for sp in l['spans']:
                    st = sp['text'].strip()
                    if not st:
                        continue
                    if 'Bold' in sp['font'] and not cur_m['body_parts']:
                        cur_m['title_parts'].append(st)
                    else:
                        cur_m['body_parts'].append(st)
            elif x < 100:
                # Non-bullet paragraph ends current bullet measure
                if cur_sec:
                    cur_sec['_has_body'] = True
                cur_m = None

    medidas = []
    for rm in raw_measures:
        tit = join_lines(rm['title_parts'])
        body = join_lines(rm['body_parts'])
        full_text = f'{tit} {body}'.strip() if (tit and body) else (tit or body)
        if len(full_text) < 20:
            continue
        short_tit = make_short_title(tit or body)
        medidas.append(extract_measure_fields(
            n=len(medidas) + 1,
            bloque=rm['bloque'],
            seccion=rm['seccion'],
            titulo=short_tit,
            texto=full_text,
            pagina=rm['pagina'],
            subapartado=rm['subapartado'],
        ))

    # Clean internal helper keys and drop empty sections
    used_secs = {m['seccion'] for m in medidas}
    final_secciones = []
    for s in secciones:
        if s['id'] not in used_secs:
            continue
        s.pop('_last_y', None)
        s.pop('_has_body', None)
        final_secciones.append(s)

    bloques.sort(key=lambda b: b['id'])
    data = build_program_json(
        meta=meta,
        programa='Adelante. Un programa para la mejor España',
        subtitulo=f'Programa electoral completo del PSOE para el 23J ({len(medidas)} medidas en {len(bloques)} bloques)',
        pdf='/programas/psoe-programa-2023.pdf',
        paginas=len(doc),
        presentacion_titulo='Un programa para la mejor España',
        presentacion_texto=pres_text,
        bloques=bloques,
        secciones=final_secciones,
        medidas=medidas,
        fecha_pdf='2023-07-07',
        observaciones=[
            f'Programa electoral completo del PSOE para el 23J ({len(doc)} páginas, {len(medidas)} compromisos en {len(bloques)} bloques).'
        ],
    )
    doc.close()
    return data


def main():
    extractors = [
        ('pp', extract_pp),
        ('psoe', extract_psoe),
        ('vox', extract_vox),
        ('sumar', extract_sumar),
    ]
    for pid, fn in extractors:
        data = fn()
        errs = validate_program_dict(data)
        out_path = os.path.join(OUT_DIR, f'{pid}.json')
        with open(out_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
        print(f'{pid:8} | bloques={len(data["bloques"]):2d} | secciones={len(data["secciones"]):3d} | medidas={len(data["medidas"]):4d} | errs={len(errs)}')
        if errs:
            for e in errs[:5]:
                print('  ERR:', e)


if __name__ == '__main__':
    main()
