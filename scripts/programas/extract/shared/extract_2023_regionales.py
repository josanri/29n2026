"""Extract and classify the 8 regional/autonomic 2023 electoral programs:
ERC, EAJ-PNV, EH Bildu, BNG, CC, UPN, Adelante Andalucía, and CUP.
"""
from __future__ import annotations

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
                'size': round(s0['size'], 1),
                'color': s0['color'],
                'font': s0['font'],
                'text': txt,
                'spans': spans,
            })
    lines.sort(key=lambda r: (round(r['y'] / 2), r['x']))
    return lines


def attach_bullet_glyphs(lines):
    """Join each lone bullet glyph to the first text line on its row.

    In some PDFs the glyph (a different font) sits 1-3 points lower than its
    text. The sort by y then puts the first text line before its own bullet,
    and that line joins the previous measure.
    """
    glyphs = [l for l in lines if re.fullmatch(r'[-●•−–]', l['text'])]
    taken = set()
    for g in glyphs:
        row = [
            l for l in lines
            if l is not g and id(l) not in taken
            and 0 < l['x'] - g['x'] <= 40
            and abs(l['y'] - g['y']) <= 4
            and not re.fullmatch(r'[-●•−–]', l['text'])
        ]
        if not row:
            continue
        target = min(row, key=lambda l: abs(l['y'] - g['y']))
        taken.add(id(target))
        g['text'] = g['text'] + ' ' + target['text']
        g['spans'] = g['spans'] + target['spans']
        lines.remove(target)
    return lines


def load_existing_meta(party_id, fallback=None):
    p = os.path.join(OUT_DIR, f'{party_id}.json')
    if os.path.exists(p):
        with open(p, encoding='utf-8') as f:
            return json.load(f)
    return fallback


# ============================================================================
# 1. ERC 2023 (132 pages, Catalan, SymbolMT bullets)
# ============================================================================
def extract_erc():
    pdf_path = os.path.join(PDF_DIR, 'erc-programa-2023.pdf')
    doc = pymupdf.open(pdf_path)
    meta = load_existing_meta('erc')

    # Presentation from page 6
    pres_lines = [l['text'] for l in get_page_lines(doc[5]) if 180 < l['y'] < 750 and l['size'] == 10.0]
    pres_text = join_lines(pres_lines)[:1500]

    bloques = []
    secciones = []
    raw_measures = []
    sec_counters = {}

    cur_block = None
    cur_sec = None
    cur_m = None
    global_n = 0

    for pno in range(7, len(doc) + 1):
        lines = get_page_lines(doc[pno - 1])
        for l in lines:
            txt = l['text']
            sz = l['size']
            y = l['y']
            x = l['x']

            # Skip header/footer
            if y < 80 or y > 780:
                continue

            # Block heading: sz >= 16 Arial-BoldMT
            if sz >= 16 and 'Bold' in l['font']:
                # Skip part I narrative ("I. COMPROMÍS...") only if it has no bullets; we still create block and prune empty later
                clean_b = re.sub(r'^(?:[IVX]+|\d+)\.\s*', '', txt).strip()
                bid = len(bloques) + 1
                cur_block = {
                    'id': bid,
                    'titulo': make_sentence_case(clean_b),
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

            # Section heading: sz >= 13.5 Arial-BoldMT
            if 13.0 <= sz < 16.0 and 'Bold' in l['font']:
                bid = cur_block['id']
                sec_counters[bid] += 1
                sid = f'{bid}.{sec_counters[bid]}'
                cur_sec = {
                    'id': sid,
                    'bloque': bid,
                    'titulo': make_sentence_case(txt),
                    'tituloFrase': make_sentence_case(txt),
                    'intro': '',
                    'pagina': pno,
                    'subapartados': [],
                }
                secciones.append(cur_sec)
                cur_m = None
                continue

            # Subheading a), b), c) at sz == 12 Bold
            if 11.5 <= sz < 13.0 and 'Bold' in l['font']:
                if cur_sec is not None:
                    cur_sec['subapartados'].append({'titulo': clean_text(txt), 'intro': ''})
                cur_m = None
                continue

            # Bullet measure: SymbolMT • or 'o'
            if (l['font'].startswith('Symbol') and txt in ('•', '\uf0b7', '·')) or (x <= 105 and txt.startswith('•')):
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
                rest = txt.lstrip('•\uf0b7· ').strip()
                cur_m = {
                    'n': global_n,
                    'bloque': cur_block['id'],
                    'seccion': cur_sec['id'],
                    'subapartado': sub_idx,
                    'pagina': pno,
                    'parts': [rest] if rest else [],
                }
                raw_measures.append(cur_m)
                continue

            # Continuation of bullet measure (indented x >= 98)
            if cur_m is not None and x >= 98:
                cur_m['parts'].append(txt)
            elif x < 92:
                cur_m = None

    medidas = []
    for rm in raw_measures:
        body = join_lines(rm['parts'])
        if len(body) < 15:
            continue
        medidas.append(extract_measure_fields(
            n=len(medidas) + 1,
            bloque=rm['bloque'],
            seccion=rm['seccion'],
            titulo=make_short_title(body),
            texto=body,
            pagina=rm['pagina'],
            subapartado=rm['subapartado'],
        ))

    # Re-index blocks & sections that actually have measures
    used_secs = {m['seccion'] for m in medidas}
    secciones = [s for s in secciones if s['id'] in used_secs]
    used_blocks = {s['bloque'] for s in secciones}
    old_to_new_b = {}
    final_bloques = []
    for b in bloques:
        if b['id'] in used_blocks:
            new_id = len(final_bloques) + 1
            old_to_new_b[b['id']] = new_id
            b['id'] = new_id
            final_bloques.append(b)
    sec_remap = {}
    new_sec_cnt = {}
    for s in secciones:
        nb = old_to_new_b[s['bloque']]
        new_sec_cnt[nb] = new_sec_cnt.get(nb, 0) + 1
        nsid = f'{nb}.{new_sec_cnt[nb]}'
        sec_remap[s['id']] = (nb, nsid)
        s['bloque'] = nb
        s['id'] = nsid
    for m in medidas:
        nb, nsid = sec_remap[m['seccion']]
        m['bloque'] = nb
        m['seccion'] = nsid

    data = build_program_json(
        meta=meta,
        programa='Defensa Catalunya!',
        subtitulo=f'Programa electoral d’Esquerra Republicana per al 23J ({len(medidas)} mesures en {len(final_bloques)} blocs)',
        pdf='/programas/erc-programa-2023.pdf',
        paginas=len(doc),
        presentacion_titulo='Presentació · Defensa Catalunya!',
        presentacion_texto=pres_text,
        bloques=final_bloques,
        secciones=secciones,
        medidas=medidas,
        fecha_pdf='2023-07-07',
        observaciones=[
            f'Programa electoral complet d’Esquerra Republicana per al 23J en català ({len(doc)} pàgines, {len(medidas)} mesures).'
        ],
    )
    doc.close()
    return data


# ============================================================================
# 2. EAJ-PNV 2023 (52 pages, BebasNeuePro)
# ============================================================================
def extract_pnv():
    pdf_path = os.path.join(PDF_DIR, 'eaj-pnv-programa-2023.pdf')
    doc = pymupdf.open(pdf_path)
    meta = load_existing_meta('eaj-pnv')

    # Presentation from pages 3-4
    pres_lines = []
    for pno in (3, 4):
        for l in get_page_lines(doc[pno - 1]):
            if l['size'] == 12.0 and l['color'] == 0x231f20:
                pres_lines.append(l['text'])
    pres_text = join_lines(pres_lines)[:1500]

    bloques = []
    secciones = []
    raw_measures = []
    cur_block = None
    cur_sec = None
    cur_m = None
    global_n = 0

    for pno in range(5, len(doc) + 1):
        lines = get_page_lines(doc[pno - 1])
        for l in lines:
            txt = l['text']
            sz = l['size']
            col = l['color']
            x = l['x']

            # Ignore white sidebar ("EUSKADIREN AHOTSA / CON VOZ PROPIA") and page numbers
            if col == 0xffffff or re.match(r'^\d{1,2}$', txt):
                continue

            # New chapter / block: sz >= 20 green (0x6cbd66)
            if sz >= 19 and col in (0x6cbd66, 0x185433, 0x00853f):
                clean_b = re.sub(r'^\d{2}\.\s*', '', txt).strip()
                bid = len(bloques) + 1
                cur_block = {
                    'id': bid,
                    'titulo': make_sentence_case(clean_b),
                    'lema': '',
                    'cita': '',
                    'intro': '',
                    'pagina': pno,
                }
                bloques.append(cur_block)
                cur_sec = {
                    'id': f'{bid}.1',
                    'bloque': bid,
                    'titulo': make_sentence_case(clean_b),
                    'tituloFrase': make_sentence_case(clean_b),
                    'intro': '',
                    'pagina': pno,
                    'subapartados': [],
                }
                secciones.append(cur_sec)
                cur_m = None
                continue

            if cur_block is None:
                continue

            # Highlighted green measure heading (col=0x185433, BebasNeuePro-Sm) or dash bullet "- "
            is_green_head = (col == 0x185433 and sz >= 11.5)
            is_dash = txt.startswith('- ') or txt.startswith('• ') or txt.startswith('– ')

            if is_green_head:
                # Merge consecutive green heading lines belonging to the same measure title
                if cur_m and cur_m.get('_green_open') and not cur_m['body_parts']:
                    cur_m['title_parts'].append(txt)
                    continue
                global_n += 1
                cur_m = {
                    'n': global_n,
                    'bloque': cur_block['id'],
                    'seccion': cur_sec['id'],
                    'pagina': pno,
                    'title_parts': [txt],
                    'body_parts': [],
                    '_green_open': True,
                }
                raw_measures.append(cur_m)
                continue

            if is_dash:
                global_n += 1
                clean_d = txt.lstrip('-•– ').strip()
                cur_m = {
                    'n': global_n,
                    'bloque': cur_block['id'],
                    'seccion': cur_sec['id'],
                    'pagina': pno,
                    'title_parts': [],
                    'body_parts': [clean_d],
                    '_green_open': False,
                }
                raw_measures.append(cur_m)
                continue

            # Regular body text attached to current measure
            if cur_m is not None and sz <= 13:
                cur_m['_green_open'] = False
                cur_m['body_parts'].append(txt)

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
        ))

    used_blocks = {m['bloque'] for m in medidas}
    bloques = [b for b in bloques if b['id'] in used_blocks]
    secciones = [s for s in secciones if s['bloque'] in used_blocks]

    data = build_program_json(
        meta=meta,
        programa='Euskadiren ahotsa · Con voz propia',
        subtitulo=f'Programa electoral de EAJ-PNV para el 23J ({len(medidas)} medidas en {len(bloques)} bloques)',
        pdf='/programas/eaj-pnv-programa-2023.pdf',
        paginas=len(doc),
        presentacion_titulo='Análisis y compromiso · Con voz propia',
        presentacion_texto=pres_text,
        bloques=bloques,
        secciones=secciones,
        medidas=medidas,
        fecha_pdf='2023-07-06',
        observaciones=[
            f'Programa electoral completo de EAJ-PNV para el 23J ({len(doc)} páginas, {len(medidas)} medidas en {len(bloques)} bloques).'
        ],
    )
    doc.close()
    return data


# ============================================================================
# 3. EH BILDU 2023 (16 pages, numbered measures)
# ============================================================================
def extract_eh_bildu():
    pdf_path = os.path.join(PDF_DIR, 'eh-bildu-programa-2023.pdf')
    doc = pymupdf.open(pdf_path)
    meta = load_existing_meta('eh-bildu')

    # Presentation from page 2
    pres_lines = [l['text'] for l in get_page_lines(doc[1]) if l['x'] >= 140 and l['size'] <= 13]
    pres_text = join_lines(pres_lines)[:1500]

    bloques = []
    secciones = []
    raw_measures = []
    sec_counters = {}
    cur_block = None
    cur_sec = None
    cur_m = None
    global_n = 0
    prev_heading = False

    for pno in range(3, len(doc) + 1):
        lines = get_page_lines(doc[pno - 1])
        # Ignore left sidebar ("Compromiso de Euskal Herria Bildu", x < 140)
        main_lines = [l for l in lines if l['x'] >= 140]

        # Detect giant block title (sz >= 35, AbanteGarde)
        big = [l for l in main_lines if l['size'] >= 35]
        if big:
            btit = join_lines([l['text'] for l in big])
            # Fix stylized uppercase A inside words like "bienestAr"
            btit = re.sub(r'([a-záéíóúñ])A([a-záéíóúñ])', r'\1a\2', btit)
            # Stylized uppercase accented letter inside a word ("democrÁticas")
            btit = re.sub(r'([a-zñ])([ÁÉÍÓÚ])', lambda m: m.group(1) + m.group(2).lower(), btit)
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

        if cur_block is None:
            continue

        for l in main_lines:
            txt = l['text']
            sz = l['size']
            x = l['x']
            if sz >= 35 or re.match(r'^\d{1,2}$', txt):
                continue

            # Section heading: sz >= 14 BilduSans-Bold
            if sz >= 14 and 'Bold' in l['font']:
                if prev_heading and cur_sec is not None and cur_sec['pagina'] == pno:
                    # Heading wrapped on two lines: join it with the previous one
                    cur_sec['titulo'] = clean_text(cur_sec['titulo'] + ' ' + txt)
                    cur_sec['tituloFrase'] = cur_sec['titulo']
                    continue
                prev_heading = True
                bid = cur_block['id']
                sec_counters[bid] += 1
                sid = f'{bid}.{sec_counters[bid]}'
                cur_sec = {
                    'id': sid,
                    'bloque': bid,
                    'titulo': clean_text(txt),
                    'tituloFrase': clean_text(txt),
                    'intro': '',
                    'pagina': pno,
                    'subapartados': [],
                }
                secciones.append(cur_sec)
                cur_m = None
                continue

            if not (sz >= 14 and 'Bold' in l['font']):
                prev_heading = False

            # Numbered subheading (TiemposText-Medium: e.g. "2. Pensiones")
            m_num = re.match(r'^(\d{1,3})\.\s+(.+)$', txt)
            if m_num and x < 168:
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
                if 'Medium' in l['font'] or len(m_num.group(2)) < 55:
                    cur_sec['subapartados'].append({'titulo': clean_text(m_num.group(2)), 'intro': ''})
                    cur_m = None
                else:
                    global_n += 1
                    sub_idx = len(cur_sec['subapartados']) - 1 if cur_sec['subapartados'] else None
                    cur_m = {
                        'n': global_n,
                        'bloque': cur_block['id'],
                        'seccion': cur_sec['id'],
                        'subapartado': sub_idx,
                        'pagina': pno,
                        'parts': [m_num.group(2)],
                    }
                    raw_measures.append(cur_m)
                continue

            # Bullet measure: "•" at x ~ 175
            if txt == '•' or txt == '»»' or (165 <= x <= 185 and txt.startswith('•')):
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
                if cur_m is not None and cur_m.get('para') and ' '.join(cur_m['parts']).rstrip().endswith(':'):
                    # Lead-in sentence of a list ("... lo que debe conllevar:"), not a measure
                    raw_measures.remove(cur_m)
                    global_n -= 1
                global_n += 1
                sub_idx = len(cur_sec['subapartados']) - 1 if cur_sec['subapartados'] else None
                rest = txt.lstrip('•» ').strip()
                cur_m = {
                    'n': global_n,
                    'bloque': cur_block['id'],
                    'seccion': cur_sec['id'],
                    'subapartado': sub_idx,
                    'pagina': pno,
                    'parts': [rest] if rest else [],
                }
                raw_measures.append(cur_m)
                continue

            if (cur_m is None or (not cur_m.get('para') and x < 165)) and cur_sec is not None:
                # Paragraph commitment under a heading, without bullets
                global_n += 1
                sub_idx = len(cur_sec['subapartados']) - 1 if cur_sec['subapartados'] else None
                cur_m = {
                    'n': global_n,
                    'bloque': cur_block['id'],
                    'seccion': cur_sec['id'],
                    'subapartado': sub_idx,
                    'pagina': pno,
                    'parts': [txt],
                    'para': True,
                }
                raw_measures.append(cur_m)
                continue

            if cur_m is not None:
                cur_m['parts'].append(txt)

    medidas = []
    for rm in raw_measures:
        body = join_lines(rm['parts'])
        if len(body) < (15 if rm.get('para') else 3):
            continue
        medidas.append(extract_measure_fields(
            n=len(medidas) + 1,
            bloque=rm['bloque'],
            seccion=rm['seccion'],
            titulo=make_short_title(body),
            texto=body,
            pagina=rm['pagina'],
            subapartado=rm.get('subapartado'),
        ))

    used_secs = {m['seccion'] for m in medidas}
    secciones = [s for s in secciones if s['id'] in used_secs]

    data = build_program_json(
        meta=meta,
        programa='Compromiso de Euskal Herria Bildu · Garantía para más derechos',
        subtitulo=f'Compromiso programático de EH Bildu para el 23J ({len(medidas)} medidas en {len(bloques)} bloques)',
        pdf='/programas/eh-bildu-programa-2023.pdf',
        paginas=len(doc),
        presentacion_titulo='Garantía para más derechos',
        presentacion_texto=pres_text,
        bloques=bloques,
        secciones=secciones,
        medidas=medidas,
        fecha_pdf='2023-07-06',
        observaciones=[
            f'Documento programático de EH Bildu para el 23J ({len(doc)} páginas, {len(medidas)} medidas en {len(bloques)} bloques).'
        ],
    )
    doc.close()
    return data


# ============================================================================
# 4. BNG 2023 (68 pages, Galician, • bullets at x ~ 189)
# ============================================================================
def extract_bng():
    pdf_path = os.path.join(PDF_DIR, 'bng-programa-2023.pdf')
    doc = pymupdf.open(pdf_path)
    meta = load_existing_meta('bng')

    # Presentation from pages 3-5 (x >= 170)
    pres_lines = []
    for pno in range(3, 6):
        for l in get_page_lines(doc[pno - 1]):
            if l['x'] >= 170 and l['y'] < 770 and l['size'] <= 13:
                pres_lines.append(l['text'])
    pres_text = join_lines(pres_lines)[:1500]

    bloques = []
    secciones = []
    raw_measures = []
    sec_counters = {}
    cur_block = None
    cur_sec = None
    cur_m = None
    global_n = 0

    for pno in range(9, len(doc) + 1):
        lines = get_page_lines(doc[pno - 1])
        main_lines = [l for l in lines if l['x'] >= 170 and l['y'] < 780]

        for l in main_lines:
            txt = l['text']
            sz = l['size']
            x = l['x']

            # Skip running footer like "Introdución ― 03" or page numbers
            if '―' in txt and sz <= 10.5:
                continue

            # Chapter heading (sz >= 18)
            if sz >= 18:
                # Merge multi-line chapter title on same page
                if cur_block and cur_block['pagina'] == pno and not sec_counters.get(cur_block['id']):
                    cur_block['titulo'] = (cur_block['titulo'] + ' ' + txt).strip()
                    continue
                clean_b = re.sub(r'^\d+\.\s*', '', txt).strip()
                bid = len(bloques) + 1
                cur_block = {
                    'id': bid,
                    'titulo': make_sentence_case(clean_b),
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

            # Section heading (sz 13.5..17.9 or Bold numbered "1.1 ...")
            if (13.5 <= sz < 18.0) or (x < 195 and 'Bold' in l['font'] and re.match(r'^\d+\.\d+\.?\s+', txt)):
                bid = cur_block['id']
                clean_s = re.sub(r'^\d+(?:\.\d+)*\.?\s*', '', txt).strip()
                sec_counters[bid] += 1
                sid = f'{bid}.{sec_counters[bid]}'
                cur_sec = {
                    'id': sid,
                    'bloque': bid,
                    'titulo': make_sentence_case(clean_s),
                    'tituloFrase': make_sentence_case(clean_s),
                    'intro': '',
                    'pagina': pno,
                    'subapartados': [],
                }
                secciones.append(cur_sec)
                cur_m = None
                continue

            # Bullet measure: • at x ~ 189
            if txt == '•' or (x < 198 and txt.startswith('•')):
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
                rest = txt.lstrip('• ').strip()
                cur_m = {
                    'n': global_n,
                    'bloque': cur_block['id'],
                    'seccion': cur_sec['id'],
                    'pagina': pno,
                    'parts': [rest] if rest else [],
                }
                raw_measures.append(cur_m)
                continue

            if cur_m is not None and x >= 198:
                cur_m['parts'].append(txt)
            elif x < 195:
                cur_m = None

    medidas = []
    for rm in raw_measures:
        body = join_lines(rm['parts'])
        if len(body) < 15:
            continue
        medidas.append(extract_measure_fields(
            n=len(medidas) + 1,
            bloque=rm['bloque'],
            seccion=rm['seccion'],
            titulo=make_short_title(body),
            texto=body,
            pagina=rm['pagina'],
        ))

    used_secs = {m['seccion'] for m in medidas}
    secciones = [s for s in secciones if s['id'] in used_secs]
    used_blocks = {s['bloque'] for s in secciones}
    bloques = [b for b in bloques if b['id'] in used_blocks]

    data = build_program_json(
        meta=meta,
        programa='Que Galiza Conte! Con Máis Forza!',
        subtitulo=f'Programa electoral do BNG para as Xerais 2023 ({len(medidas)} medidas en {len(bloques)} bloques)',
        pdf='/programas/bng-programa-2023.pdf',
        paginas=len(doc),
        presentacion_titulo='Introdución · Que Galiza Conte!',
        presentacion_texto=pres_text,
        bloques=bloques,
        secciones=secciones,
        medidas=medidas,
        fecha_pdf='2023-07-06',
        observaciones=[
            f'Programa electoral completo do BNG para o 23J en galego ({len(doc)} páxinas, {len(medidas)} medidas).'
        ],
    )
    doc.close()
    return data


# ============================================================================
# 5. COALICIÓN CANARIA 2023 (14 pages, numbered commitments 1)..N))
# ============================================================================
def extract_cc():
    pdf_path = os.path.join(PDF_DIR, 'cc-programa-2023.pdf')
    doc = pymupdf.open(pdf_path)
    meta = load_existing_meta('cc')

    pres_lines = []
    for pno in (1, 2, 3):
        for l in get_page_lines(doc[pno - 1]):
            if l['y'] > 60 and not re.match(r'^\d{1,2}$', l['text']):
                if re.match(r'^1\)', l['text']):
                    break
                pres_lines.append(l['text'])
    pres_text = join_lines(pres_lines)[:1500]

    bloques = [{
        'id': 1,
        'titulo': 'Agenda Canaria · Compromisos para el 23J',
        'lema': 'Un objetivo común, la defensa de Canarias',
        'cita': '',
        'intro': 'Compromisos de Coalición Canaria para defender los derechos, el Estatuto y el REF de Canarias en las Cortes Generales.',
        'pagina': 3,
    }]
    secciones = [{
        'id': '1.1',
        'bloque': 1,
        'titulo': 'Compromisos de la Agenda Canaria',
        'tituloFrase': 'Compromisos de la Agenda Canaria',
        'intro': '',
        'pagina': 3,
        'subapartados': [],
    }]

    raw_measures = []
    cur_m = None

    for pno in range(3, len(doc) + 1):
        lines = get_page_lines(doc[pno - 1])
        for l in lines:
            txt = l['text']
            y = l['y']
            x = l['x']
            # Skip page number at top/bottom
            if re.match(r'^\d{1,2}$', txt) and (y < 60 or y > 770):
                continue

            m_num = re.match(r'^(\d{1,2})\)\s*(.*)$', txt)
            if m_num and x < 105:
                rest = m_num.group(2).strip()
                cur_m = {
                    'n': int(m_num.group(1)),
                    'pagina': pno,
                    'parts': [rest] if rest else [],
                }
                raw_measures.append(cur_m)
                continue

            if cur_m is not None:
                cur_m['parts'].append(txt)

    medidas = []
    for rm in raw_measures:
        body = join_lines(rm['parts'])
        if len(body) < 15:
            continue
        medidas.append(extract_measure_fields(
            n=len(medidas) + 1,
            bloque=1,
            seccion='1.1',
            titulo=make_short_title(body),
            texto=body,
            pagina=rm['pagina'],
        ))

    data = build_program_json(
        meta=meta,
        programa='Manifiesto · Un objetivo común, la defensa de Canarias',
        subtitulo=f'Agenda Canaria y compromisos de Coalición Canaria para el 23J ({len(medidas)} medidas)',
        pdf='/programas/cc-programa-2023.pdf',
        paginas=len(doc),
        presentacion_titulo='Un objetivo común, la defensa de Canarias',
        presentacion_texto=pres_text,
        bloques=bloques,
        secciones=secciones,
        medidas=medidas,
        fecha_pdf='2023-06-26',
        observaciones=[
            f'Manifiesto y programa de compromisos de Coalición Canaria para el 23J ({len(doc)} páginas, {len(medidas)} compromisos numerados).'
        ],
    )
    doc.close()
    return data


# ============================================================================
# 6. UPN 2023 (6 pages, general priorities + thematic bullet sections)
# ============================================================================
def extract_upn():
    pdf_path = os.path.join(PDF_DIR, 'upn-programa-2023.pdf')
    doc = pymupdf.open(pdf_path)
    meta = load_existing_meta('upn')

    bloques = [
        {'id': 1, 'titulo': 'Objetivos generales en las Cortes Generales', 'lema': '', 'cita': '', 'intro': 'Prioridades generales de Unión del Pueblo Navarro para la defensa del régimen foral y los intereses de Navarra.', 'pagina': 2},
        {'id': 2, 'titulo': 'Objetivos específicos por áreas', 'lema': '', 'cita': '', 'intro': 'Propuestas sectoriales de UPN en educación, sanidad, infraestructuras, economía, agricultura y derechos.', 'pagina': 3},
    ]
    secciones = [
        {'id': '1.1', 'bloque': 1, 'titulo': 'Prioridades generales', 'tituloFrase': 'Prioridades generales', 'intro': '', 'pagina': 2, 'subapartados': []},
    ]
    raw_measures = []
    cur_block_id = 1
    cur_sec = secciones[0]
    sec_counter_b2 = 0
    cur_m = None

    for pno in range(2, len(doc) + 1):
        lines = get_page_lines(doc[pno - 1])
        for l in lines:
            txt = l['text']
            sz = l['size']
            y = l['y']
            x = l['x']

            if y < 65 or re.match(r'^\d{1,2}$', txt):
                continue
            if 'Programa Electoral Elecciones Generales' in txt:
                continue

            if 'objetivos más específicos' in txt.lower():
                cur_block_id = 2
                cur_sec = None
                cur_m = None
                continue

            # Section heading in Block 2 (sz >= 13 Inter-ExtraBold)
            if cur_block_id == 2 and sz >= 13 and 'Bold' in l['font']:
                sec_counter_b2 += 1
                sid = f'2.{sec_counter_b2}'
                cur_sec = {
                    'id': sid,
                    'bloque': 2,
                    'titulo': clean_text(txt),
                    'tituloFrase': clean_text(txt),
                    'intro': '',
                    'pagina': pno,
                    'subapartados': [],
                }
                secciones.append(cur_sec)
                cur_m = None
                continue

            # Block 1: numbered items "1. ...", "2. ..." OR indented priority paragraphs on page 2
            if cur_block_id == 1:
                m_num = re.match(r'^(\d{1,2})\.\s+(.+)$', txt)
                if m_num:
                    cur_m = {'bloque': 1, 'seccion': '1.1', 'pagina': pno, 'parts': [m_num.group(2)]}
                    raw_measures.append(cur_m)
                    continue
                # On page 2, UPN prints bold/regular priority items starting at x~87 with gap > 20pt
                if x >= 82 and x <= 88.5 and re.match(r'^[A-ZÁÉÍÓÚÑ]', txt) and (cur_m is None or abs(y - cur_m.get('_y', 0)) > 18):
                    cur_m = {'bloque': 1, 'seccion': '1.1', 'pagina': pno, 'parts': [txt], '_y': y}
                    raw_measures.append(cur_m)
                    continue
                if cur_m is not None:
                    cur_m['parts'].append(txt)
                    cur_m['_y'] = y
                continue

            # Block 2: bullet measures "• ..."
            if cur_block_id == 2:
                if txt.startswith('•') or txt == '•':
                    if cur_sec is None:
                        sec_counter_b2 += 1
                        cur_sec = {'id': f'2.{sec_counter_b2}', 'bloque': 2, 'titulo': 'Medidas específicas', 'tituloFrase': 'Medidas específicas', 'intro': '', 'pagina': pno, 'subapartados': []}
                        secciones.append(cur_sec)
                    rest = txt.lstrip('•\t ').strip()
                    cur_m = {'bloque': 2, 'seccion': cur_sec['id'], 'pagina': pno, 'parts': [rest] if rest else []}
                    raw_measures.append(cur_m)
                    continue
                if cur_m is not None:
                    cur_m['parts'].append(txt)

    medidas = []
    for rm in raw_measures:
        body = join_lines(rm['parts'])
        if len(body) < 15:
            continue
        medidas.append(extract_measure_fields(
            n=len(medidas) + 1,
            bloque=rm['bloque'],
            seccion=rm['seccion'],
            titulo=make_short_title(body),
            texto=body,
            pagina=rm['pagina'],
        ))

    used_secs = {m['seccion'] for m in medidas}
    secciones = [s for s in secciones if s['id'] in used_secs]

    data = build_program_json(
        meta=meta,
        programa='Programa Electoral · Elecciones Generales 23J',
        subtitulo=f'Programa electoral de UPN para el 23J ({len(medidas)} medidas en {len(bloques)} bloques)',
        pdf='/programas/upn-programa-2023.pdf',
        paginas=len(doc),
        presentacion_titulo='Programa Electoral de Unión del Pueblo Navarro',
        presentacion_texto='Los diputados y senadores de UPN llevarán a cabo en las Cortes Generales, desde una posición y voz propias que garantice la defensa de los intereses de Navarra, los objetivos generales y sectoriales recogidos en este programa.',
        bloques=bloques,
        secciones=secciones,
        medidas=medidas,
        fecha_pdf='2023-07-07',
        observaciones=[
            f'Programa electoral completo de UPN para el 23J ({len(doc)} páginas, {len(medidas)} medidas).'
        ],
    )
    doc.close()
    return data


# ============================================================================
# 7. ADELANTE ANDALUCÍA 2023 (85 pages, WorkSans, "- " / "•" / "●" bullets)
# ============================================================================
def extract_adelante():
    pdf_path = os.path.join(PDF_DIR, 'adelante-programa-2023.pdf')
    doc = pymupdf.open(pdf_path)
    meta = load_existing_meta('adelante')

    # Presentation from pages 4-5
    pres_lines = []
    for pno in (4, 5):
        for l in get_page_lines(doc[pno - 1]):
            if l['size'] == 12.0 and l['y'] < 760:
                pres_lines.append(l['text'])
    pres_text = join_lines(pres_lines)[:1500]

    # Parse block titles from index page 2
    bloques_map = {
        1: 'Andalucismo: El soberanismo popular andaluz',
        2: 'Garantizar el cumplimiento de los derechos de todas las personas',
        3: 'Cambiar el modelo productivo para transformar Andalucía',
        4: 'Democracia, servicios públicos y derechos sociales',
    }
    # Check page 2-3 for exact axis titles
    idx_txt = doc[1].get_text('text') + '\n' + doc[2].get_text('text')
    for m in re.finditer(r'^(\d)\.\s+([^\n]+)', idx_txt, re.M):
        num = int(m.group(1))
        if 1 <= num <= 6:
            bloques_map[num] = clean_text(m.group(2))

    bloques = []
    bloque_seen = {}
    secciones = []
    sec_counters = {}
    raw_measures = []

    cur_block_id = 1
    cur_sec = None
    cur_m = None

    def ensure_block(bid, pno):
        if bid not in bloque_seen:
            b = {
                'id': bid,
                'titulo': bloques_map.get(bid, f'Eje {bid}'),
                'lema': '',
                'cita': '',
                'intro': '',
                'pagina': pno,
            }
            bloques.append(b)
            bloque_seen[bid] = b
            sec_counters[bid] = 0

    for pno in range(6, len(doc) + 1):
        lines = attach_bullet_glyphs(get_page_lines(doc[pno - 1]))
        for l in lines:
            txt = l['text']
            sz = l['size']
            y = l['y']
            x = l['x']
            col = l['color']

            # Skip page numbers at bottom
            if y > 770 or re.match(r'^\d{1,2}$', txt):
                continue

            # Section heading: green WorkSans-Bold sz >= 13.5 like "2.1. Educación Pública"
            m_sec = re.match(r'^(\d)\.(\d+)\.?\s+(.+)$', txt)
            if m_sec and 'Bold' in l['font'] and sz >= 13.0:
                bid = int(m_sec.group(1))
                cur_block_id = bid
                ensure_block(bid, pno)
                sec_counters[bid] += 1
                sid = f'{bid}.{sec_counters[bid]}'
                cur_sec = {
                    'id': sid,
                    'bloque': bid,
                    'titulo': clean_text(m_sec.group(3)),
                    'tituloFrase': clean_text(m_sec.group(3)),
                    'intro': '',
                    'pagina': pno,
                    'subapartados': [],
                }
                secciones.append(cur_sec)
                cur_m = None
                continue

            # Major axis heading: "1. Andalucismo..." or "PUNTO 3..." or green >= 16pt
            m_ax = re.match(r'^(\d)\.\s+([A-ZÁÉÍÓÚÑ].+)$', txt)
            if m_ax and sz >= 14.5 and 'Bold' in l['font']:
                bid = int(m_ax.group(1))
                if 1 <= bid <= 8:
                    cur_block_id = bid
                    bloques_map[bid] = clean_text(m_ax.group(2))
                    ensure_block(bid, pno)
                    cur_sec = None
                    cur_m = None
                    continue

            # Subapartado: "2.1.1. Financiación" (WorkSans-Italic 13pt)
            if re.match(r'^\d+\.\d+\.\d+\.?\s+', txt) and (sz >= 12.5 or ('Bold' in l['font'] and 'Italic' in l['font'])):
                if cur_sec is not None:
                    cur_sec['subapartados'].append({'titulo': clean_text(re.sub(r'^\d+\.\d+\.\d+\.?\s*', '', txt)), 'intro': ''})
                cur_m = None
                continue

            # Bullet measure: "- ", "●", "•", "−"
            if re.match(r'^[-●•−–]\s*', txt) and (x >= 62 or txt[0] in '●•−'):
                ensure_block(cur_block_id, pno)
                if cur_sec is None:
                    sec_counters[cur_block_id] += 1
                    cur_sec = {
                        'id': f'{cur_block_id}.{sec_counters[cur_block_id]}',
                        'bloque': cur_block_id,
                        'titulo': 'Propuestas principales' if pno < 10 else bloque_seen[cur_block_id]['titulo'],
                        'tituloFrase': 'Propuestas principales' if pno < 10 else bloque_seen[cur_block_id]['titulo'],
                        'intro': '',
                        'pagina': pno,
                        'subapartados': [],
                    }
                    secciones.append(cur_sec)
                rest = re.sub(r'^[-●•−–]\s*', '', txt).strip()
                sub_idx = len(cur_sec['subapartados']) - 1 if cur_sec['subapartados'] else None
                cur_m = {
                    'bloque': cur_block_id,
                    'seccion': cur_sec['id'],
                    'subapartado': sub_idx,
                    'pagina': pno,
                    'parts': [rest] if rest else [],
                }
                raw_measures.append(cur_m)
                continue

            if cur_m is not None and x >= 72:
                cur_m['parts'].append(txt)
            elif x < 65:
                cur_m = None

    medidas = []
    for rm in raw_measures:
        body = join_lines(rm['parts'])
        # Editorial marker of the PDF (a change of the third edition), not program text.
        body = re.sub(r'\s*Ampliaci[oó]n de la propuesta en azul\.?', '', body).strip()
        if len(body) < 20:
            continue
        medidas.append(extract_measure_fields(
            n=len(medidas) + 1,
            bloque=rm['bloque'],
            seccion=rm['seccion'],
            titulo=make_short_title(body),
            texto=body,
            pagina=rm['pagina'],
            subapartado=rm['subapartado'],
        ))

    used_secs = {m['seccion'] for m in medidas}
    secciones = [s for s in secciones if s['id'] in used_secs]
    used_blocks = {s['bloque'] for s in secciones}
    bloques = [b for b in bloques if b['id'] in used_blocks]
    bloques.sort(key=lambda b: b['id'])

    data = build_program_json(
        meta=meta,
        programa='Programa electoral 23J · Andalucía en el centro',
        subtitulo=f'Programa electoral de Adelante Andalucía para el 23J ({len(medidas)} medidas en {len(bloques)} bloques)',
        pdf='/programas/adelante-programa-2023.pdf',
        paginas=len(doc),
        presentacion_titulo='Introducción · Adelante Andalucía 23J',
        presentacion_texto=pres_text,
        bloques=bloques,
        secciones=secciones,
        medidas=medidas,
        fuente_pdf='https://adelanteandalucia.org/wp-content/uploads/2023/07/programa-23J-3ed-comprimido.pdf',
        fecha_pdf='2023-07-06',
        observaciones=[
            f'Programa electoral completo de Adelante Andalucía para el 23J ({len(doc)} páginas, {len(medidas)} medidas en {len(bloques)} bloques).'
        ],
    )
    doc.close()
    return data


# ============================================================================
# 8. CUP 2023 (12 pages, Catalan, HelveticaNeueLTStd)
# ============================================================================
def extract_cup():
    pdf_path = os.path.join(PDF_DIR, 'cup-programa-2023.pdf')
    doc = pymupdf.open(pdf_path)
    meta = load_existing_meta('cup', fallback={
        'id': 'cup',
        'partido': "Candidatura d'Unitat Popular - Per la Ruptura",
        'siglas': 'CUP-PR',
        'comunidad': 'Cataluña',
        'color': '#ffed00',
        'colorClaro': '#fff799',
    })

    pres_lines = [l['text'] for l in get_page_lines(doc[3]) if l['size'] == 10.0]
    pres_text = join_lines(pres_lines)[:1500]

    bloques = []
    secciones = []
    raw_measures = []
    cur_block = None
    cur_sec = None
    cur_m = None

    for pno in range(6, len(doc) + 1):
        lines = get_page_lines(doc[pno - 1])
        prev_y = None
        for l in lines:
            txt = l['text']
            sz = l['size']
            x = l['x']
            y = l['y']
            col = l['color']

            if re.match(r'^\d{1,2}$', txt):
                continue

            # Section/Block heading: pink/red sz >= 12.5 ("1. ...", "2. Pel socialisme...")
            if sz >= 12.5 and col == 0xe34257:
                clean_b = re.sub(r'^\d+\.\s*', '', txt).strip()
                bid = len(bloques) + 1
                cur_block = {
                    'id': bid,
                    'titulo': clean_text(clean_b),
                    'lema': '',
                    'cita': '',
                    'intro': '',
                    'pagina': pno,
                }
                bloques.append(cur_block)
                cur_sec = {
                    'id': f'{bid}.1',
                    'bloque': bid,
                    'titulo': clean_text(clean_b),
                    'tituloFrase': clean_text(clean_b),
                    'intro': '',
                    'pagina': pno,
                    'subapartados': [],
                }
                secciones.append(cur_sec)
                cur_m = None
                prev_y = y
                continue

            if cur_block is None:
                prev_y = y
                continue

            # Indented measure paragraphs at x >= 95 (separated by vertical gap > 16pt or new Bold lead)
            is_bold = ('Bd' in l['font'] or 'Bold' in l['font'])
            is_new_para = (prev_y is None or abs(y - prev_y) > 16)
            if x >= 95 and (cur_m is None or (is_new_para and is_bold)):
                t_parts, b_parts = [], []
                for sp in l['spans']:
                    st = sp['text'].strip()
                    if not st:
                        continue
                    if 'Bd' in sp['font'] or 'Bold' in sp['font']:
                        t_parts.append(st)
                    else:
                        b_parts.append(st)
                cur_m = {
                    'bloque': cur_block['id'],
                    'seccion': cur_sec['id'],
                    'pagina': pno,
                    'title_parts': t_parts,
                    'body_parts': b_parts,
                }
                raw_measures.append(cur_m)
                prev_y = y
                continue

            if cur_m is not None and x >= 95:
                for sp in l['spans']:
                    st = sp['text'].strip()
                    if not st:
                        continue
                    if ('Bd' in sp['font'] or 'Bold' in sp['font']) and not cur_m['body_parts']:
                        cur_m['title_parts'].append(st)
                    else:
                        cur_m['body_parts'].append(st)
            elif x < 90:
                cur_m = None
            prev_y = y

    medidas = []
    for rm in raw_measures:
        tit = join_lines(rm['title_parts']).rstrip(':')
        body = join_lines(rm['body_parts'])
        full_text = f'{tit}: {body}'.strip() if (tit and body) else (tit or body)
        if len(full_text) < 20:
            continue
        medidas.append(extract_measure_fields(
            n=len(medidas) + 1,
            bloque=rm['bloque'],
            seccion=rm['seccion'],
            titulo=make_short_title(tit or body),
            texto=full_text,
            pagina=rm['pagina'],
        ))

    used_blocks = {m['bloque'] for m in medidas}
    bloques = [b for b in bloques if b['id'] in used_blocks]
    secciones = [s for s in secciones if s['bloque'] in used_blocks]

    data = build_program_json(
        meta=meta,
        programa='El 23-J plantem cara',
        subtitulo=f'Programa electoral de la CUP per al 23J ({len(medidas)} mesures en {len(bloques)} blocs)',
        pdf='/programas/cup-programa-2023.pdf',
        paginas=len(doc),
        presentacion_titulo='El 23-J plantem cara',
        presentacion_texto=pres_text,
        bloques=bloques,
        secciones=secciones,
        medidas=medidas,
        fuente_pdf='https://cup.cat/wp-content/uploads/2023/07/AF_Programa-electoral_Congres-2023.pdf',
        fecha_pdf='2023-07-06',
        observaciones=[
            f'Programa electoral complet de la CUP per al 23J en català ({len(doc)} pàgines, {len(medidas)} mesures).'
        ],
    )
    doc.close()
    return data


def main():
    extractors = [
        ('erc', extract_erc),
        ('eaj-pnv', extract_pnv),
        ('eh-bildu', extract_eh_bildu),
        ('bng', extract_bng),
        ('cc', extract_cc),
        ('upn', extract_upn),
        ('adelante', extract_adelante),
        ('cup', extract_cup),
    ]
    for pid, fn in extractors:
        data = fn()
        errs = validate_program_dict(data)
        out_path = os.path.join(OUT_DIR, f'{pid}.json')
        with open(out_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
        print(f'{pid:10} | bloques={len(data["bloques"]):2d} | secciones={len(data["secciones"]):3d} | medidas={len(data["medidas"]):4d} | errs={len(errs)}')
        if errs:
            for e in errs[:5]:
                print('  ERR:', e)


if __name__ == '__main__':
    main()
