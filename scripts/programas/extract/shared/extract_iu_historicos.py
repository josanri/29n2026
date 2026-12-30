"""Extract historical general election programs of Izquierda Unida (1989-2011).

Usage:
    python scripts/extract_iu_historicos.py --all
    python scripts/extract_iu_historicos.py --year 2008 <pdf> <salida.json>
    python scripts/extract_iu_historicos.py <pdf> <salida.json>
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
    '1989': {
        'programa': 'Somos la alternativa',
        'subtitulo': 'Programa electoral para las elecciones generales del 29 de octubre de 1989',
        'elecciones': 'Elecciones generales · 29 de octubre de 1989',
        'pdf_name': 'iu-programa-29o-1989.pdf',
        'fuentePdf': 'https://izquierdaunida.org/descargar-adjunto/4vlfqDc6QSU98F7NV7ictA,,',
        'fechaPdf': '2001-09-02',
        'intro_pages': (3, 3),
        'body_start': 4,
    },
    '1993': {
        'programa': 'Izquierda Unida, la alternativa necesaria',
        'subtitulo': 'Programa electoral para las elecciones legislativas del 6 de junio de 1993',
        'elecciones': 'Elecciones generales · 6 de junio de 1993',
        'pdf_name': 'iu-programa-6j-1993.pdf',
        'fuentePdf': 'https://izquierdaunida.org/descargar-adjunto/qwszEMMIfbF-ieF0947WkQ,,',
        'fechaPdf': '2001-09-02',
        'intro_pages': (4, 5),
        'body_start': 4,
    },
    '1996': {
        'programa': 'Programa electoral 1996',
        'subtitulo': 'Estado social, federalismo y democracia participativa · 3 de marzo de 1996',
        'elecciones': 'Elecciones generales · 3 de marzo de 1996',
        'pdf_name': 'iu-programa-3m-1996.pdf',
        'fuentePdf': 'https://izquierdaunida.org/descargar-adjunto/88MXOfr9UA9TqMs_Aqg72Q,,',
        'fechaPdf': '2001-09-02',
        'intro_pages': (5, 7),
        'body_start': 5,
    },
    '2000': {
        'programa': 'Programa Elecciones Generales 2000',
        'subtitulo': 'Programa electoral para las elecciones generales del 12 de marzo de 2000',
        'elecciones': 'Elecciones generales · 12 de marzo de 2000',
        'pdf_name': 'iu-programa-12m-2000.pdf',
        'fuentePdf': 'https://izquierdaunida.org/descargar-adjunto/JGRoAPh5DEIga1NbdnUl1Q,,',
        'fechaPdf': '2001-09-02',
        'intro_pages': (5, 8),
        'body_start': 9,
    },
    '2004': {
        'programa': 'Capaces de soñar, capaces de gobernar',
        'subtitulo': 'Programa electoral para las elecciones generales del 14 de marzo de 2004',
        'elecciones': 'Elecciones generales · 14 de marzo de 2004',
        'pdf_name': 'iu-programa-14m-2004.pdf',
        'fuentePdf': 'https://izquierdaunida.org/descargar-adjunto/H-bjRBpYt7CixcIlvIFYvA,,',
        'fechaPdf': '2004-02-01',
        'intro_pages': (5, 11),
        'body_start': 12,
    },
    '2008': {
        'programa': 'Más Izquierda',
        'subtitulo': 'Programa electoral para las elecciones generales del 9 de marzo de 2008',
        'elecciones': 'Elecciones generales · 9 de marzo de 2008',
        'pdf_name': 'iu-programa-9m-2008.pdf',
        'fuentePdf': 'https://izquierdaunida.org/descargar-adjunto/SsLFZdOS3IKLF2x13E6nrw,,',
        'fechaPdf': '2008-02-01',
        'intro_pages': (7, 15),
        'body_start': 16,
    },
    '2011': {
        'programa': 'Propuestas electorales Izquierda Unida 2011',
        'subtitulo': 'Convocatoria Social · Elecciones generales del 20 de noviembre de 2011',
        'elecciones': 'Elecciones generales · 20 de noviembre de 2011',
        'pdf_name': 'iu-programa-20n-2011.pdf',
        'fuentePdf': 'https://izquierdaunida.org/descargar-adjunto/-5uUqaNxQJ8bOsrlvTO8DA,,',
        'fechaPdf': '2011-10-01',
        'intro_pages': (2, 2),
        'body_start': 5,
    },
}

RUNNING_HEADER_RE = re.compile(
    r'^(?:'
    r'\d{1,3}|m[aá]s\s+izquierda|marzo\s+2008|izquierda\s+unida|'
    r'programa\s+electoral.*|elecciones\s+generales.*|[–—\-\.\,\s]{1,8}'
    r')$',
    re.IGNORECASE,
)

FIGURE_RE = re.compile(
    r'\b\d[\d.,]*\s*(?:%|por\s+ciento|millones?|mil(?:es)?|euros?|pesetas?|pts\.?|a[ñn]os?|horas?|d[íi]as?|meses?|plazas?|viviendas?|empleos?|puestos?|hect[aá]reas?|km|kil[oó]metros?|puntos?)\b',
    re.IGNORECASE,
)

DEADLINE_RULES = [
    ('Inmediata', re.compile(r'\b(de\s+forma\s+inmediata|inmediatamente|con\s+car[aá]cter\s+inmediato|primer\s+a[ñn]o)\b', re.IGNORECASE)),
    ('Legislatura (4 años)', re.compile(r'\b(pr[oó]xima\s+legislatura|a\s+lo\s+largo\s+de\s+la\s+legislatura|en\s+cuatro\s+a[ñn]os|en\s+4\s+a[ñn]os|durante\s+la\s+legislatura)\b', re.IGNORECASE)),
    ('Medio plazo', re.compile(r'\b(horizonte\s+20\d{2}|para\s+el\s+a[ñn]o\s+(?:19|20)\d{2}|antes\s+de\s+(?:19|20)\d{2}|en\s+el\s+plazo\s+de)\b', re.IGNORECASE)),
]

REPEAL_RE = re.compile(
    r'\b(?:derogar(?:emos|á|án)?|derogaci[oó]n\s+de|suprimir(?:emos|á|án)?)\s+(?:la\s+|el\s+|las\s+|los\s+)?([A-ZÁÉÍÓÚÑ][^.;,\n]{6,85})',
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
    return scores.most_common(1)[0][0] if scores else default


def extract_figures(text: str) -> list[str]:
    found, seen = [], set()
    for m in FIGURE_RE.finditer(text):
        val = re.sub(r'\s+', ' ', m.group(0).strip())
        if val.lower() not in seen:
            seen.add(val.lower())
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
    blocks = page.get_text('blocks')
    blocks.sort(key=lambda b: (round(b[1] / 12), b[0]))
    paras: list[str] = []
    for b in blocks:
        if b[6] != 0:
            continue
        raw_lines = [ln.strip() for ln in b[4].splitlines() if ln.strip()]
        kept = [ln for ln in raw_lines if not RUNNING_HEADER_RE.match(ln)]
        if not kept:
            continue
        buf: list[str] = []
        for ln in kept:
            if re.match(r'^[-–—•·●▪■o]\s+[A-ZÁÉÍÓÚÑ]', ln) and buf:
                p = join_lines_clean(buf)
                if len(p) >= 25:
                    paras.append(p)
                buf = [re.sub(r'^[-–—•·●▪■o]\s+', '', ln)]
            else:
                buf.append(ln)
        if buf:
            p = join_lines_clean(buf)
            if len(p) >= 25:
                paras.append(p)
    return paras


def build_measure(n: int, bloque: int, seccion: str, pagina: int, text: str, section_title: str) -> dict:
    clean = sanitize(text)
    title = sanitize(make_short_title(clean, 95)) or clean[:85]
    return {
        'n': n,
        'bloque': bloque,
        'seccion': seccion,
        'pagina': pagina,
        'subapartado': None,
        'titulo': title,
        'tituloFrase': make_sentence_case(title),
        'texto': clean,
        'oculta': False,
        'categoria': classify_category(clean, section_title),
        'colectivos': coincidencias(clean, EXTRA_COLECTIVOS),
        'palancas': coincidencias(clean, EXTRA_PALANCAS),
        'territorios': coincidencias(clean, EXTRA_TERRITORIOS),
        'cifras': extract_figures(clean),
        'plazo': extract_deadline(clean),
        'deroga': extract_repeal(clean),
    }


def is_all_caps_heading(line: str) -> bool:
    s = line.strip()
    if len(s) < 6 or len(s) > 95:
        return False
    letters = [ch for ch in s if ch.isalpha()]
    if len(letters) < 5:
        return False
    upper_ratio = sum(ch.isupper() for ch in letters) / len(letters)
    return upper_ratio >= 0.90 and not s.endswith(',')


def extract_generic_iu(doc: fitz.Document, year: str, meta: dict) -> tuple[str, list[dict], list[dict], list[dict]]:
    intro_s, intro_e = meta['intro_pages']
    intro_parts: list[str] = []
    for pno in range(intro_s, min(intro_e, len(doc)) + 1):
        intro_parts.extend(page_paragraphs(doc[pno - 1]))
    intro_text = '\n\n'.join(intro_parts[:18]) if intro_parts else meta['subtitulo']

    # For 2011, use its 9 PDF bookmark axes directly as blocks
    eje_starts: dict[int, str] = {}
    if year == '2011':
        eje_names = {
            5: 'Propuestas económicas para salir de la crisis',
            21: 'Democracia y regeneración institucional',
            29: 'Modelo productivo, energía y medio ambiente',
            34: 'Servicios públicos y Estado del bienestar',
            53: 'Propuestas feministas',
            57: 'Igualdad, derechos y políticas sociales',
            67: 'Agricultura, pesca y medio rural',
            71: 'Cultura, comunicación y deporte',
            78: 'Paz, política exterior y cooperación',
        }
        eje_starts = eje_names

    blocks: list[dict] = []
    sections: list[dict] = []
    medidas: list[dict] = []
    seen_texts: set[str] = set()

    cur_block = 0
    cur_sec_id = ''
    cur_sec_title = meta['programa']
    sec_counts: Counter[int] = Counter()

    def ensure_block(title: str, pg: int) -> None:
        nonlocal cur_block, cur_sec_id, cur_sec_title
        clean_t = make_sentence_case(sanitize(re.sub(r'^[IVXLCDM0-9]+[\.\-\)\s]+', '', title).strip() or title))
        cur_block += 1
        blocks.append({
            'id': cur_block,
            'titulo': clean_t,
            'lema': '',
            'cita': '',
            'intro': '',
            'pagina': pg,
        })
        cur_sec_id = ''
        cur_sec_title = clean_t

    def ensure_section(title: str, pg: int) -> None:
        nonlocal cur_sec_id, cur_sec_title
        if cur_block == 0:
            ensure_block(title, pg)
        clean_t = make_sentence_case(sanitize(re.sub(r'^[IVXLCDM0-9A-Z]+[\.\-\)\s]+', '', title).strip() or title))
        sec_counts[cur_block] += 1
        cur_sec_id = f'{cur_block}.{sec_counts[cur_block]}'
        cur_sec_title = clean_t
        sections.append({
            'id': cur_sec_id,
            'bloque': cur_block,
            'titulo': clean_t,
            'tituloFrase': clean_t,
            'intro': '',
            'pagina': pg,
            'subapartados': [],
        })

    body_start = meta['body_start']
    for pno in range(body_start, len(doc) + 1):
        if pno in eje_starts:
            ensure_block(eje_starts[pno], pno)

        page = doc[pno - 1]
        raw_blocks = page.get_text('blocks')
        raw_blocks.sort(key=lambda b: (round(b[1] / 12), b[0]))

        page_paras: list[str] = []
        for b in raw_blocks:
            if b[6] != 0:
                continue
            lines = [ln.strip() for ln in b[4].splitlines() if ln.strip()]
            lines = [ln for ln in lines if not RUNNING_HEADER_RE.match(ln)]
            if not lines:
                continue
            first = lines[0]
            joined = join_lines_clean(lines)

            # Detect major block headings
            if year in ('1989', '2004') and re.match(r'^[IVX]{1,4}\.\s+[A-ZÁÉÍÓÚÑ]', first) and len(joined) < 105:
                ensure_block(joined, pno)
                continue
            if year == '2008' and re.match(r'^[1-6]\.\s+[A-ZÁÉÍÓÚÑ]', first) and len(joined) < 110 and not re.match(r'^[1-6]\.\d', first):
                ensure_block(joined, pno)
                continue
            if year in ('1993', '1996', '2000') and len(lines) <= 2 and is_all_caps_heading(joined) and len(joined) <= 85:
                if len(blocks) < 14 and not re.match(r'^[A-Z0-9]+[\.\-]', first):
                    ensure_block(joined, pno)
                else:
                    ensure_section(joined, pno)
                continue

            # Detect section headings
            if (
                re.match(r'^(?:[IVX]{1,4}\.\d+|[\d]{1,2}\.[\d]{1,2}\.?|[A-Z]\.\s+[A-ZÁÉÍÓÚÑ]|[1-9]\d?\.\s+[A-ZÁÉÍÓÚÑ])', first)
                and len(joined) < 115
                and len(lines) <= 2
            ):
                ensure_section(joined, pno)
                continue

            # Regular proposal paragraphs (split bullets inside block)
            buf: list[str] = []
            for ln in lines:
                if re.match(r'^[-–—•·●▪■o]\s+[A-ZÁÉÍÓÚÑ]', ln) and buf:
                    p = join_lines_clean(buf)
                    if len(p) >= 60:
                        page_paras.append(p)
                    buf = [re.sub(r'^[-–—•·●▪■o]\s+', '', ln)]
                else:
                    buf.append(ln)
            if buf:
                p = join_lines_clean(buf)
                if len(p) >= 60:
                    page_paras.append(p)

        if not page_paras:
            continue
        if cur_block == 0:
            ensure_block(meta['programa'], pno)
        if not cur_sec_id:
            ensure_section(blocks[-1]['titulo'], pno)

        # Merge short consecutive fragments
        merged: list[str] = []
        for p in page_paras:
            if merged and len(merged[-1]) < 180 and len(merged[-1]) + len(p) < 580:
                merged[-1] = merged[-1] + ' ' + p
            else:
                merged.append(p)

        for txt in merged:
            key = txt.lower()
            if key in seen_texts:
                continue
            seen_texts.add(key)
            medidas.append(build_measure(len(medidas) + 1, cur_block, cur_sec_id, pno, txt, cur_sec_title))

    used_secs = {m['seccion'] for m in medidas}
    sections = [s for s in sections if s['id'] in used_secs]
    used_blocks = {s['bloque'] for s in sections}
    blocks = [b for b in blocks if b['id'] in used_blocks]
    return intro_text, blocks, sections, medidas


def build_header_figures_and_deadlines(medidas: list[dict]) -> tuple[list[dict], list[dict], list[str]]:
    cifras_hdr: list[dict] = []
    seen_vals = set()
    for m in medidas:
        for c in m['cifras']:
            if c.lower() in seen_vals:
                continue
            seen_vals.add(c.lower())
            parts = c.split(' ', 1)
            cifras_hdr.append({
                'valor': parts[0],
                'unidad': parts[1] if len(parts) > 1 else '',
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
    intro_text, blocks, sections, medidas = extract_generic_iu(doc, year, meta)
    paginas = len(doc)
    doc.close()

    cifras_hdr, plazos_hdr, orden_plazos = build_header_figures_and_deadlines(medidas)
    obs = [
        f'El texto se extrae directamente del PDF oficial del archivo histórico de Izquierda Unida ({paginas} páginas, texto seleccionable nativo).',
        f'Se estructuran {len(blocks)} bloques, {len(sections)} secciones y {len(medidas)} propuestas clasificadas automáticamente por palabras clave en la taxonomía común.',
    ]

    data = {
        'id': 'iu',
        'partido': 'Izquierda Unida',
        'siglas': 'IU',
        'color': '#a91e22',
        'colorClaro': '#eac7c8',
        'resultados': ['iu'],
        'vacio': False,
        'coalicion': True,
        'programa': meta['programa'],
        'subtitulo': meta['subtitulo'],
        'elecciones': meta['elecciones'],
        'pdf': f"/programas/{meta['pdf_name']}",
        'fuentePdf': meta['fuentePdf'],
        'paginas': paginas,
        'fechaPdf': meta['fechaPdf'],
        'unidadMedida': 'propuesta',
        'unidadMedidas': 'propuestas',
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
    ap.add_argument('--all', action='store_true', help='Extract all 7 historical IU programs (1989-2011).')
    ap.add_argument('--year', choices=sorted(YEARS.keys()), help='Election year to extract.')
    ap.add_argument('pdf', nargs='?', help='Input PDF path.')
    ap.add_argument('out', nargs='?', help='Output JSON path.')
    args = ap.parse_args()

    if args.all:
        for y, meta in sorted(YEARS.items()):
            pdf_p = ROOT / 'public' / y / 'generales' / 'programas' / meta['pdf_name']
            out_p = ROOT / 'src' / 'data' / y / 'generales' / 'programas' / 'iu.json'
            data = extract_year(y, pdf_p, out_p)
            print(f"{y} (IU): {len(data['bloques']):2d} bloques, {len(data['secciones']):3d} secciones, {len(data['medidas']):4d} propuestas, {len(data['cifras']):2d} cifras -> {out_p.relative_to(ROOT)}")
        return

    if not args.pdf or not args.out:
        ap.error('Provide --all or <pdf> <out>.')
    pdf_p = Path(args.pdf)
    out_p = Path(args.out)
    year = args.year or infer_year(pdf_p, out_p)
    data = extract_year(year, pdf_p, out_p)
    print(f"{year}: {len(data['bloques'])} bloques, {len(data['secciones'])} secciones, {len(data['medidas'])} propuestas -> {out_p}")


if __name__ == '__main__':
    main()
