"""Extract historical general election programs of Alianza Popular (1977-1986) and Partido Popular (1989-2011).

Usage:
    python scripts/extract_pp_historicos.py --all
    python scripts/extract_pp_historicos.py --year 2008 <pdf> <salida.json>
    python scripts/extract_pp_historicos.py <pdf> <salida.json>
"""
from __future__ import annotations

# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import argparse
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

import fitz

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clasificacion import coincidencias  # noqa: E402
from extract_2023_common import (  # noqa: E402
    CATEGORY_PATTERNS,
    EXTRA_COLECTIVOS,
    EXTRA_PALANCAS,
    EXTRA_TERRITORIOS,
    clean_text,
    make_sentence_case,
    make_short_title,
)

ROOT = Path(__file__).resolve().parents[4]

ARROW_RE = re.compile(r'[→←↑↓]')

YEARS: dict[str, dict] = {
    '1977': {
        'partido': 'Alianza Popular',
        'siglas': 'AP',
        'coalicion': False,
        'programa': 'Manifiesto de Alianza Popular',
        'subtitulo': 'Programa de gobierno para las elecciones generales del 15 de junio de 1977',
        'elecciones': 'Elecciones generales · 15 de junio de 1977',
        'pdf_name': 'ap-programa-15j-1977.pdf',
        'fuentePdf': 'https://www.pp.es/sites/default/files/documentos/1144-20090908160743.pdf',
        'fechaPdf': '2009-09-08',
        'intro_pages': (2, 6),
        'toc_block_level': 3,
        'toc_section_level': 4,
        'end_page': 18,
        'ocr': True,
    },
    '1979': {
        'partido': 'Coalición Democrática',
        'siglas': 'CD',
        'coalicion': True,
        'programa': 'Programa de Gobierno',
        'subtitulo': 'Coalición Democrática · Elecciones generales del 1 de marzo de 1979',
        'elecciones': 'Elecciones generales · 1 de marzo de 1979',
        'pdf_name': 'cd-programa-1m-1979.pdf',
        'fuentePdf': 'https://www.pp.es/sites/default/files/documentos/1145-20090908160846.pdf',
        'fechaPdf': '2009-09-08',
        'intro_pages': (3, 3),
        'toc_block_level': 2,
        'toc_section_level': 3,
        'end_page': 45,
        'ocr': True,
    },
    '1982': {
        'partido': 'Coalición Popular',
        'siglas': 'AP-PDP',
        'coalicion': True,
        'programa': 'Programa de Gobierno',
        'subtitulo': 'Alianza Popular en coalición con PDP, PAR, UPN y UV · 28 de octubre de 1982',
        'elecciones': 'Elecciones generales · 28 de octubre de 1982',
        'pdf_name': 'ap-programa-28o-1982.pdf',
        'fuentePdf': 'https://www.pp.es/sites/default/files/documentos/1146-20090908160947.pdf',
        'fechaPdf': '2009-09-08',
        'intro_pages': (4, 5),
        'toc_block_level': 3,
        'toc_section_level': 4,
        'end_page': 169,
        'ocr': True,
    },
    '1986': {
        'partido': 'Coalición Popular',
        'siglas': 'CP',
        'coalicion': True,
        'programa': 'Programa de Gobierno',
        'subtitulo': 'Coalición Popular · Elecciones generales del 22 de junio de 1986',
        'elecciones': 'Elecciones generales · 22 de junio de 1986',
        'pdf_name': 'cp-programa-22j-1986.pdf',
        'fuentePdf': 'https://www.pp.es/sites/default/files/documentos/1147-20090908161128.pdf',
        'fechaPdf': '2009-09-08',
        'intro_pages': (5, 6),
        'toc_block_level': 2,
        'toc_section_level': 3,
        'end_page': 64,
        'ocr': True,
    },
    '1989': {
        'partido': 'Partido Popular',
        'siglas': 'PP',
        'coalicion': False,
        'programa': 'Todo lo que va a cambiar',
        'subtitulo': 'El Proyecto Popular · Elecciones generales del 29 de octubre de 1989',
        'elecciones': 'Elecciones generales · 29 de octubre de 1989',
        'pdf_name': 'pp-programa-29o-1989.pdf',
        'fuentePdf': 'https://www.pp.es/sites/default/files/documentos/1148-20090908161332.pdf',
        'fechaPdf': '2009-09-08',
        'intro_pages': (3, 4),
        'toc_block_level': 3,
        'toc_section_level': 4,
        'end_page': 79,
        'ocr': True,
    },
    '1993': {
        'partido': 'Partido Popular',
        'siglas': 'PP',
        'coalicion': False,
        'programa': 'Programa de Gobierno para todos',
        'subtitulo': 'Edición corregida (20 de mayo de 1993) · Elecciones generales del 6 de junio de 1993',
        'elecciones': 'Elecciones generales · 6 de junio de 1993',
        'pdf_name': 'pp-programa-6j-1993.pdf',
        'fuentePdf': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/pp1993.pdf',
        'fechaPdf': '1993-05-20',
        'intro_pages': (3, 3),
        'toc_block_level': 4,
        'toc_section_level': 5,
        'end_page': 125,
        'ocr': True,
    },
    '1996': {
        'partido': 'Partido Popular',
        'siglas': 'PP',
        'coalicion': False,
        'programa': 'Con la nueva mayoría',
        'subtitulo': 'Un cambio razonable y necesario · Elecciones generales del 3 de marzo de 1996',
        'elecciones': 'Elecciones generales · 3 de marzo de 1996',
        'pdf_name': 'pp-programa-3m-1996.pdf',
        'fuentePdf': 'https://www.pp.es/sites/default/files/documentos/1150-20090908161854.pdf',
        'fechaPdf': '2009-09-08',
        'intro_pages': (3, 5),
        'toc_block_level': 3,
        'toc_section_level': 4,
        'end_page': 251,
        'ocr': True,
    },
    '2000': {
        'partido': 'Partido Popular',
        'siglas': 'PP',
        'coalicion': False,
        'programa': 'El compromiso del centro',
        'subtitulo': 'Programa de gobierno para las elecciones generales del 12 de marzo de 2000',
        'elecciones': 'Elecciones generales · 12 de marzo de 2000',
        'pdf_name': 'pp-programa-12m-2000.pdf',
        'fuentePdf': 'https://www.pp.es/sites/default/files/documentos/1151-20090908162133.pdf',
        'fechaPdf': '2009-09-08',
        'intro_pages': (4, 7),
        'toc_block_level': 3,
        'toc_section_level': 5,
        'end_page': 207,
        'ocr': True,
    },
    '2004': {
        'partido': 'Partido Popular',
        'siglas': 'PP',
        'coalicion': False,
        'programa': 'Avanzamos juntos',
        'subtitulo': 'Programa de Gobierno del Partido Popular · Elecciones generales del 14 de marzo de 2004',
        'elecciones': 'Elecciones generales · 14 de marzo de 2004',
        'pdf_name': 'pp-programa-14m-2004.pdf',
        'fuentePdf': 'https://www.pp.es/sites/default/files/documentos/1152-20090908162339.pdf',
        'fechaPdf': '2009-09-08',
        'intro_pages': (5, 6),
        'toc_block_level': 2,
        'toc_section_level': 3,
        'end_page': 363,
        'ocr': True,
    },
    '2008': {
        'partido': 'Partido Popular',
        'siglas': 'PP',
        'coalicion': False,
        'programa': 'Las ideas claras',
        'subtitulo': 'Programa de Gobierno Partido Popular · Elecciones generales del 9 de marzo de 2008',
        'elecciones': 'Elecciones generales · 9 de marzo de 2008',
        'pdf_name': 'pp-programa-9m-2008.pdf',
        'fuentePdf': 'https://www.pp.es/sites/default/files/documentos/1191-20090909122124.pdf',
        'fechaPdf': '2009-09-09',
        'intro_pages': (5, 21),
        'ocr': False,
    },
    '2011': {
        'partido': 'Partido Popular',
        'siglas': 'PP',
        'coalicion': False,
        'programa': 'Lo que España necesita',
        'subtitulo': 'Más sociedad, mejor gobierno · Elecciones generales del 20 de noviembre de 2011',
        'elecciones': 'Elecciones generales · 20 de noviembre de 2011',
        'pdf_name': 'pp-programa-20n-2011.pdf',
        'fuentePdf': 'https://s01.s3c.es/imag3/pdf/elecciones/programa-pp.pdf',
        'fechaPdf': '2011-10-31',
        'intro_pages': (5, 17),
        'ocr': False,
    },
}

RUNNING_HEADERS_RE = re.compile(
    r'^(?:'
    r'las\s+ideas\s+claras|www\.pp\.es|s[úu]mate\s+al\s+cambio|avanzamos\s+juntos|'
    r'programa\s+2004|con\s+la\s+nueva\s+mayor[íi]a|el\s+compromiso\s+del\s+centro|'
    r'programa\s+de\s+gobierno|alianza\s+popular|coalici[oó]n\s+(?:popular|democr[aá]tica)|'
    r'partido\s+popular|\d{1,3}|[–—\-\.\,\s]{1,8}'
    r')$',
    re.IGNORECASE,
)

FIGURE_RE = re.compile(
    r'\b\d[\d.,]*\s*(?:%|por\s+ciento|millones?|mil(?:es)?|euros?|pesetas?|pts\.?|a[ñn]os?|horas?|d[íi]as?|meses?|plazas?|viviendas?|empleos?|puestos?|hect[aá]reas?|km|kil[oó]metros?|puntos?)\b',
    re.IGNORECASE,
)

DEADLINE_RULES = [
    ('Inmediata', re.compile(r'\b(de\s+forma\s+inmediata|inmediatamente|con\s+car[aá]cter\s+inmediato|primeros?\s+100\s+d[íi]as?|primer\s+a[ñn]o)\b', re.IGNORECASE)),
    ('Legislatura (4 años)', re.compile(r'\b(pr[oó]xima\s+legislatura|a\s+lo\s+largo\s+de\s+la\s+legislatura|en\s+cuatro\s+a[ñn]os|en\s+4\s+a[ñn]os|durante\s+la\s+legislatura)\b', re.IGNORECASE)),
    ('Medio plazo', re.compile(r'\b(horizonte\s+20\d{2}|para\s+el\s+a[ñn]o\s+(?:19|20)\d{2}|antes\s+de\s+(?:19|20)\d{2}|en\s+el\s+plazo\s+de)\b', re.IGNORECASE)),
]

REPEAL_RE = re.compile(
    r'\b(?:derogar(?:emos|á|án)?|suprimir(?:emos|á|án)?)\s+(?:la\s+|el\s+|las\s+|los\s+)?([A-ZÁÉÍÓÚÑ][^.;,\n]{6,85})',
    re.IGNORECASE,
)


def sanitize(text: str) -> str:
    text = unicodedata.normalize('NFC', text)
    text = ARROW_RE.sub(' ', text)
    text = text.replace('\xad', '').replace('\u2010', '-').replace('\uf0b7', ' ').replace('\u2022', ' ')
    text = clean_text(text)
    text = re.sub(r'^[\s.,;:·•\-–—]+', '', text)
    return text.strip()


def classify_category(text: str, section_title: str, default: str = 'democracia') -> str:
    scores: Counter[str] = Counter()
    low_sec = section_title.lower()
    low_txt = text.lower()
    for cat, patterns in CATEGORY_PATTERNS.items():
        for pat in patterns:
            sec_hits = len(re.findall(pat, low_sec, re.IGNORECASE))
            txt_hits = len(re.findall(pat, low_txt, re.IGNORECASE))
            if sec_hits:
                scores[cat] += sec_hits * 3
            if txt_hits:
                scores[cat] += txt_hits
    if scores:
        return scores.most_common(1)[0][0]
    return default


def extract_figures(text: str) -> list[str]:
    found = []
    seen = set()
    for m in FIGURE_RE.finditer(text):
        val = re.sub(r'\s+', ' ', m.group(0).strip())
        key = val.lower()
        if key not in seen:
            seen.add(key)
            found.append(val)
        if len(found) >= 4:
            break
    return found


def extract_deadline(text: str) -> str | None:
    for label, pat in DEADLINE_RULES:
        if pat.search(text):
            return label
    return None


def extract_repeal(text: str) -> str | None:
    m = REPEAL_RE.search(text)
    if not m:
        return None
    snippet = sanitize(m.group(1))
    return snippet[:90] if len(snippet) >= 8 else None


def join_lines_clean(lines: list[str]) -> str:
    out = ''
    for raw in lines:
        ln = re.sub(r'[ \t]+', ' ', raw).strip()
        if not ln:
            continue
        if out.endswith('-') and len(out) > 1 and out[-2].isalpha() and ln[:1].islower():
            out = out[:-1] + ln
        else:
            out = (out + ' ' + ln) if out else ln
    return sanitize(out)


def page_paragraphs(page: fitz.Page) -> list[str]:
    """Return cleaned paragraphs from a PDF page, filtering running headers and page numbers."""
    blocks = page.get_text('blocks')
    blocks.sort(key=lambda b: (round(b[1] / 12), b[0]))
    paras: list[str] = []
    for b in blocks:
        if b[6] != 0:
            continue
        raw_lines = [ln.strip() for ln in b[4].splitlines() if ln.strip()]
        kept = [ln for ln in raw_lines if not RUNNING_HEADERS_RE.match(ln)]
        if not kept:
            continue
        # Split bullet items inside one text block
        buf: list[str] = []
        for ln in kept:
            if re.match(r'^[-–—•·oO●▪■]\s+[A-ZÁÉÍÓÚÑ]', ln) and buf:
                p = join_lines_clean(buf)
                if len(p) >= 25:
                    paras.append(p)
                buf = [re.sub(r'^[-–—•·oO●▪■]\s+', '', ln)]
            else:
                buf.append(ln)
        if buf:
            p = join_lines_clean(buf)
            if len(p) >= 25:
                paras.append(p)
    return paras


def build_measure(
    n: int,
    bloque: int,
    seccion: str,
    pagina: int,
    text: str,
    section_title: str,
    default_cat: str = 'democracia',
) -> dict:
    clean = sanitize(text)
    title = make_short_title(clean, 95)
    title = sanitize(title) or clean[:85]
    title_phrase = make_sentence_case(title)
    cat = classify_category(clean, section_title, default_cat)
    colectivos = coincidencias(clean, EXTRA_COLECTIVOS)
    palancas = coincidencias(clean, EXTRA_PALANCAS)
    territorios = coincidencias(clean, EXTRA_TERRITORIOS)
    cifras = extract_figures(clean)
    plazo = extract_deadline(clean)
    deroga = extract_repeal(clean)
    return {
        'n': n,
        'bloque': bloque,
        'seccion': seccion,
        'pagina': pagina,
        'subapartado': None,
        'titulo': title,
        'tituloFrase': title_phrase,
        'texto': clean,
        'oculta': False,
        'categoria': cat,
        'colectivos': colectivos,
        'palancas': palancas,
        'territorios': territorios,
        'cifras': cifras,
        'plazo': plazo,
        'deroga': deroga,
    }


def extract_toc_based(doc: fitz.Document, meta: dict) -> tuple[str, list[dict], list[dict], list[dict]]:
    toc = doc.get_toc()
    b_lvl = meta['toc_block_level']
    s_lvl = meta['toc_section_level']
    end_page = min(meta.get('end_page', len(doc)), len(doc))

    intro_s, intro_e = meta['intro_pages']
    intro_parts = []
    for pno in range(intro_s, min(intro_e, len(doc)) + 1):
        intro_parts.extend(page_paragraphs(doc[pno - 1]))
    intro_text = '\n\n'.join(intro_parts[:18]) if intro_parts else meta['subtitulo']

    # Build blocks and sections from TOC
    blocks: list[dict] = []
    sections: list[dict] = []
    block_idx = 0
    sec_counters: Counter[int] = Counter()

    # Keep only entries pointing to valid content pages
    for lvl, raw_title, pg in toc:
        if pg < 1 or pg > end_page:
            continue
        title = sanitize(re.sub(r'\s+', ' ', raw_title))
        low = title.lower()
        if low in ('índice', 'indice', 'programas electorales', 'carta del presidente', 'principios generales', 'mi compromiso con los españoles'):
            continue
        if 'edición de' in low or 'edicion de' in low:
            continue
        if lvl == b_lvl:
            block_idx += 1
            blocks.append({
                'id': block_idx,
                'titulo': make_sentence_case(re.sub(r'^[IVXLCDM0-9]+[\.\-\s]+', '', title).strip() or title),
                'lema': '',
                'cita': '',
                'intro': '',
                'pagina': pg,
            })
        elif lvl == s_lvl and block_idx > 0:
            sec_counters[block_idx] += 1
            sec_id = f'{block_idx}.{sec_counters[block_idx]}'
            sec_title = make_sentence_case(re.sub(r'^[0-9A-Z]+[\.\-\s]+', '', title).strip() or title)
            sections.append({
                'id': sec_id,
                'bloque': block_idx,
                'titulo': sec_title,
                'tituloFrase': sec_title,
                'intro': '',
                'pagina': pg,
                'subapartados': [],
            })

    # Ensure every block has at least one section
    blocks_with_secs = {s['bloque'] for s in sections}
    for b in blocks:
        if b['id'] not in blocks_with_secs:
            sections.append({
                'id': f"{b['id']}.1",
                'bloque': b['id'],
                'titulo': b['titulo'],
                'tituloFrase': b['titulo'],
                'intro': '',
                'pagina': b['pagina'],
                'subapartados': [],
            })

    sections.sort(key=lambda s: (s['pagina'], s['bloque'], int(s['id'].split('.')[1])))

    # Re-index section IDs cleanly per block
    per_b: Counter[int] = Counter()
    for s in sections:
        per_b[s['bloque']] += 1
        s['id'] = f"{s['bloque']}.{per_b[s['bloque']]}"

    # Extract measures by page spans of sections (each PDF page read once)
    medidas: list[dict] = []
    seen_pages: set[int] = set()
    seen_texts: set[str] = set()
    n = 0
    for idx, sec in enumerate(sections):
        p_start = sec['pagina']
        p_end = sections[idx + 1]['pagina'] if idx + 1 < len(sections) else end_page
        if p_end < p_start:
            p_end = p_start
        page_range = range(p_start, p_end + 1) if p_start == p_end else range(p_start, max(p_start + 1, p_end))
        sec_paras: list[tuple[int, str]] = []
        for pno in page_range:
            if pno < 1 or pno > end_page or pno in seen_pages:
                continue
            seen_pages.add(pno)
            for p in page_paragraphs(doc[pno - 1]):
                # Skip very short OCR noise lines
                alpha_ratio = sum(ch.isalpha() for ch in p) / max(1, len(p))
                if alpha_ratio < 0.62 or len(p) < 55:
                    continue
                sec_paras.append((pno, p))

        # Group short paragraphs or keep substantial proposals
        merged: list[tuple[int, str]] = []
        for pno, p in sec_paras:
            if merged and len(merged[-1][1]) < 150 and len(merged[-1][1]) + len(p) < 520:
                merged[-1] = (merged[-1][0], merged[-1][1] + ' ' + p)
            else:
                merged.append((pno, p))

        for pno, txt in merged:
            key = txt.lower()
            if key in seen_texts:
                continue
            seen_texts.add(key)
            n += 1
            medidas.append(build_measure(n, sec['bloque'], sec['id'], pno, txt, sec['titulo']))

    # Drop sections that got 0 measures
    used_secs = {m['seccion'] for m in medidas}
    sections = [s for s in sections if s['id'] in used_secs]
    used_blocks = {s['bloque'] for s in sections}
    blocks = [b for b in blocks if b['id'] in used_blocks]
    return intro_text, blocks, sections, medidas


def extract_2008(doc: fitz.Document, meta: dict) -> tuple[str, list[dict], list[dict], list[dict]]:
    """Native PDF extractor for PP 2008 («Las ideas claras», numbered paragraphs)."""
    intro_parts = []
    for pno in range(5, 22):
        intro_parts.extend(page_paragraphs(doc[pno - 1]))
    intro_text = '\n\n'.join(intro_parts[:20])

    blocks = [
        {'id': 1, 'titulo': 'Un nuevo consenso', 'lema': '', 'cita': '', 'intro': '', 'pagina': 22},
        {'id': 2, 'titulo': 'Proteger nuestro modelo social', 'lema': '', 'cita': '', 'intro': '', 'pagina': 98},
    ]

    # Chapter boundaries from printed index (PDF page ≈ printed page - 2, verified by heading search)
    chapter_defs = [
        (1, '1.1', 'Derrotar al terrorismo', 'DERROTAR AL TERRORISMO'),
        (1, '1.2', 'Construir España entre todos', 'CONSTRUIR ESPAÑA ENTRE TODOS'),
        (1, '1.3', 'Mejorar la calidad de nuestra Democracia', 'MEJORAR LA CALIDAD DE NUESTRA DEMOCRACIA'),
        (1, '1.4', 'Hacer de España un país más seguro', 'HACER DE ESPAÑA UN PAÍS MÁS SEGURO'),
        (1, '1.5', 'Recuperar nuestra voz en el mundo', 'RECUPERAR NUESTRA VOZ EN EL MUNDO'),
        (2, '2.1', 'Hacer de España una de las cinco economías más avanzadas del mundo', 'ECONOMÍAS MÁS AVANZADAS'),
        (2, '2.2', 'Alcanzar el pleno empleo', 'ALCANZAR EL PLENO EMPLEO'),
        (2, '2.3', 'Conseguir uno de los mejores sistemas educativos', 'MEJORES SISTEMAS EDUCATIVOS'),
        (2, '2.4', 'Una sociedad con mayor igualdad', 'SOCIEDAD CON MAYOR IGUALDAD'),
        (2, '2.5', 'Proteger el medio ambiente', 'PROTEGER EL MEDIO AMBIENTE'),
        (2, '2.6', 'Conseguir la plena integración de los inmigrantes', 'INTEGRACIÓN DE LOS INMIGRANTES'),
        (2, '2.7', 'Aumentar el bienestar social', 'AUMENTAR EL BIENESTAR SOCIAL'),
        (2, '2.8', 'Más propuestas económicas', 'MÁS PROPUESTAS ECONÓMICAS'),
        (2, '2.9', 'Más propuestas sociales', 'MÁS PROPUESTAS SOCIALES'),
        (2, '2.10', 'Conclusiones', 'UNA ESPAÑA EN POSITIVO'),
    ]

    # Locate starting PDF page for each chapter
    chap_pages: list[tuple[int, int, str, str]] = []
    search_from = 20
    for b_id, s_id, title, marker in chapter_defs:
        found_pg = None
        for pno in range(search_from, len(doc) + 1):
            txt = doc[pno - 1].get_text().upper()
            if marker in txt:
                found_pg = pno
                search_from = pno + 1
                break
        if found_pg is not None:
            chap_pages.append((found_pg, b_id, s_id, title))

    sections = [
        {
            'id': s_id,
            'bloque': b_id,
            'titulo': title,
            'tituloFrase': title,
            'intro': '',
            'pagina': pg,
            'subapartados': [],
        }
        for pg, b_id, s_id, title in chap_pages
    ]

    # Parse numbered items ("123. ...") inside each chapter
    medidas: list[dict] = []
    n = 0
    num_start_re = re.compile(r'^(\d{1,4})\.\s+(.+)$')
    for idx, (p_start, b_id, s_id, title) in enumerate(chap_pages):
        p_end = chap_pages[idx + 1][0] - 1 if idx + 1 < len(chap_pages) else len(doc)
        current_lines: list[str] = []
        current_pg = p_start

        def flush():
            nonlocal n, current_lines
            if not current_lines:
                return
            txt = join_lines_clean(current_lines)
            current_lines = []
            if len(txt) >= 45:
                n += 1
                medidas.append(build_measure(n, b_id, s_id, current_pg, txt, title))

        for pno in range(p_start, p_end + 1):
            for raw in doc[pno - 1].get_text().splitlines():
                ln = raw.strip()
                if not ln or RUNNING_HEADERS_RE.match(ln):
                    continue
                if ln.upper() == ln and len(ln) < 75 and not re.match(r'^\d+\.', ln):
                    continue
                m = num_start_re.match(ln)
                if m:
                    flush()
                    current_pg = pno
                    current_lines = [m.group(2)]
                elif current_lines:
                    current_lines.append(ln)
        flush()

    used_secs = {m['seccion'] for m in medidas}
    sections = [s for s in sections if s['id'] in used_secs]
    return intro_text, blocks, sections, medidas


def extract_2011(doc: fitz.Document, meta: dict) -> tuple[str, list[dict], list[dict], list[dict]]:
    """Native PDF extractor for PP 2011 («Lo que España necesita · Más sociedad, mejor gobierno»)."""
    intro_parts = []
    for pno in range(5, 18):
        if pno in (7, 8, 9, 10, 11, 12):
            continue
        intro_parts.extend(page_paragraphs(doc[pno - 1]))
    intro_text = '\n\n'.join(intro_parts[:20])

    blocks = [
        {'id': 1, 'titulo': 'Estabilidad y reformas para el empleo', 'lema': '', 'cita': '', 'intro': '', 'pagina': 18},
        {'id': 2, 'titulo': 'Educación, camino de oportunidades', 'lema': '', 'cita': '', 'intro': '', 'pagina': 74},
        {'id': 3, 'titulo': 'Comprometidos con el bienestar', 'lema': '', 'cita': '', 'intro': '', 'pagina': 98},
        {'id': 4, 'titulo': 'La administración, motor del cambio', 'lema': '', 'cita': '', 'intro': '', 'pagina': 136},
        {'id': 5, 'titulo': 'Una democracia ejemplar', 'lema': '', 'cita': '', 'intro': '', 'pagina': 164},
        {'id': 6, 'titulo': 'Política europea y proyección exterior', 'lema': '', 'cita': '', 'intro': '', 'pagina': 188},
    ]

    # Read exact section table from printed index (pp. 7-8)
    idx_text = doc[6].get_text() + '\n' + doc[7].get_text()
    sec_entries: list[tuple[int, str, str, int]] = []
    lines = [ln.strip() for ln in idx_text.splitlines() if ln.strip()]
    i = 0
    while i < len(lines):
        m = re.match(r'^(\d)\.(\d{1,2})\.\s*(.*)$', lines[i])
        if m:
            b_id = int(m.group(1))
            s_id = f'{b_id}.{m.group(2)}'
            rest = m.group(3).strip()
            # Title and page number may be on the same or following lines
            parts = [rest] if rest else []
            pg = None
            j = i + 1
            while j < len(lines) and pg is None:
                if re.fullmatch(r'\d{2,3}', lines[j]):
                    pg = int(lines[j])
                    break
                if re.match(r'^\d\.\d{1,2}\.', lines[j]):
                    break
                parts.append(lines[j])
                j += 1
            title = sanitize(' '.join(parts))
            if pg and title:
                sec_entries.append((b_id, s_id, title, pg))
            i = j + 1
        else:
            i += 1

    sections = [
        {
            'id': s_id,
            'bloque': b_id,
            'titulo': title,
            'tituloFrase': title,
            'intro': '',
            'pagina': pg,
            'subapartados': [],
        }
        for b_id, s_id, title, pg in sec_entries
    ]

    medidas: list[dict] = []
    n = 0
    for idx, (b_id, s_id, title, p_start) in enumerate(sec_entries):
        p_end = sec_entries[idx + 1][3] - 1 if idx + 1 < len(sec_entries) else len(doc)
        for pno in range(p_start, min(p_end, len(doc)) + 1):
            for p in page_paragraphs(doc[pno - 1]):
                if len(p) < 60:
                    continue
                if re.match(r'^(DIAGN[OÓ]STICO|OBJETIVOS|MEDIDAS|PROPUESTAS)\b', p):
                    p = re.sub(r'^(DIAGN[OÓ]STICO|OBJETIVOS|MEDIDAS|PROPUESTAS)\s*[:.]?\s*', '', p)
                if len(p) < 60:
                    continue
                n += 1
                medidas.append(build_measure(n, b_id, s_id, pno, p, title))

    used_secs = {m['seccion'] for m in medidas}
    sections = [s for s in sections if s['id'] in used_secs]
    return intro_text, blocks, sections, medidas


def build_header_figures_and_deadlines(medidas: list[dict]) -> tuple[list[dict], list[dict], list[str]]:
    cifras_hdr: list[dict] = []
    seen_vals = set()
    for m in medidas:
        for c in m['cifras']:
            key = c.lower()
            if key in seen_vals:
                continue
            seen_vals.add(key)
            parts = c.split(' ', 1)
            valor = parts[0]
            unidad = parts[1] if len(parts) > 1 else ''
            cifras_hdr.append({
                'valor': valor,
                'unidad': unidad,
                'texto': m['titulo'],
                'contexto': c,
                'medida': m['n'],
            })
            if len(cifras_hdr) >= 12:
                break
        if len(cifras_hdr) >= 12:
            break

    plazos_hdr: list[dict] = []
    orden_plazos: list[str] = []
    for m in medidas:
        if m['plazo']:
            if m['plazo'] not in orden_plazos:
                orden_plazos.append(m['plazo'])
            if len(plazos_hdr) < 25:
                plazos_hdr.append({
                    'plazo': m['plazo'],
                    'texto': m['titulo'],
                    'medida': m['n'],
                })
    return cifras_hdr, plazos_hdr, orden_plazos


def extract_year(year: str, pdf_path: Path, out_path: Path) -> dict:
    meta = YEARS[year]
    doc = fitz.open(pdf_path)
    if year == '2008':
        intro_text, blocks, sections, medidas = extract_2008(doc, meta)
    elif year == '2011':
        intro_text, blocks, sections, medidas = extract_2011(doc, meta)
    else:
        intro_text, blocks, sections, medidas = extract_toc_based(doc, meta)

    # Deduplicate exact measure texts across the whole program and renumber 1..N
    deduped: list[dict] = []
    seen_all: set[str] = set()
    for m in medidas:
        key = m['texto'].lower()
        if key in seen_all:
            continue
        seen_all.add(key)
        m['n'] = len(deduped) + 1
        deduped.append(m)
    medidas = deduped

    paginas = len(doc)
    doc.close()

    cifras_hdr, plazos_hdr, orden_plazos = build_header_figures_and_deadlines(medidas)

    obs = [
        (
            f'El texto procede de la capa OCR del PDF histórico oficial ({paginas} páginas); '
            'puede contener erratas de digitalización.'
            if meta['ocr']
            else f'El texto se extrae directamente del PDF oficial ({paginas} páginas, texto seleccionable nativo).'
        ),
        (
            f'Se estructuran {len(blocks)} bloques, {len(sections)} secciones y {len(medidas)} medidas '
            'clasificadas automáticamente por palabras clave en la taxonomía común.'
        ),
    ]

    data = {
        'id': 'pp',
        'partido': meta['partido'],
        'siglas': meta['siglas'],
        'color': '#1d84ce',
        'colorClaro': '#bfddf5',
        'resultados': ['pp'],
        'vacio': False,
        'coalicion': meta['coalicion'],
        'programa': meta['programa'],
        'subtitulo': meta['subtitulo'],
        'elecciones': meta['elecciones'],
        'pdf': f"/programas/{meta['pdf_name']}",
        'fuentePdf': meta['fuentePdf'],
        'paginas': paginas,
        'fechaPdf': meta['fechaPdf'],
        'unidadMedida': 'medida',
        'unidadMedidas': 'medidas',
        'observaciones': obs,
        'presentacion': {
            'titulo': 'Presentación',
            'texto': intro_text,
        },
        'cifras': cifras_hdr,
        'plazos': plazos_hdr,
        'ordenPlazos': orden_plazos,
        'verbos': [],
        'bloques': blocks,
        'secciones': sections,
        'medidas': medidas,
    }

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    return data


def infer_year(pdf_path: Path, out_path: Path) -> str:
    combined = f'{pdf_path} {out_path}'
    for y in YEARS:
        if y in combined:
            return y
    raise SystemExit(f'Cannot infer election year from {pdf_path} / {out_path}. Pass --year.')


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--all', action='store_true', help='Extract all 11 historical AP/PP programs (1977-2011).')
    ap.add_argument('--year', choices=sorted(YEARS.keys()), help='Election year to extract.')
    ap.add_argument('pdf', nargs='?', help='Input PDF path.')
    ap.add_argument('out', nargs='?', help='Output JSON path.')
    args = ap.parse_args()

    if args.all:
        for y, meta in sorted(YEARS.items()):
            pdf_p = ROOT / 'public' / y / 'generales' / 'programas' / meta['pdf_name']
            out_p = ROOT / 'src' / 'data' / y / 'generales' / 'programas' / 'pp.json'
            data = extract_year(y, pdf_p, out_p)
            print(f"{y} ({meta['siglas']:6s}): {len(data['bloques']):2d} bloques, {len(data['secciones']):2d} secciones, {len(data['medidas']):4d} medidas, {len(data['cifras']):2d} cifras -> {out_p.relative_to(ROOT)}")
        return

    if not args.pdf or not args.out:
        ap.error('Provide --all or <pdf> <out>.')
    pdf_p = Path(args.pdf)
    out_p = Path(args.out)
    year = args.year or infer_year(pdf_p, out_p)
    data = extract_year(year, pdf_p, out_p)
    print(f"{year}: {len(data['bloques'])} bloques, {len(data['secciones'])} secciones, {len(data['medidas'])} medidas -> {out_p}")


if __name__ == '__main__':
    main()
