"""Extrae el Programa Marco Eleccións Municipais 1999 del BNG (13J 1999, 49 páginas, en gallego).

Maquetación del PDF (Helvetica-Condensed 9 pt / 12 pt):
- Páginas 1 a 5: portada e índice.
- Página 6: «Introdución» y comienzo del bloque I.
- Páginas 6 a 48: 14 bloques romanos (`I.` a `XIV.`), secciones numeradas y subapartados (`a)`, `b)`...).
  Las propuestas son las viñetas `- `, puntos numerados dentro de una sección y párrafos de acción
  cuando una sección/subapartado no tiene viñetas.

Uso: python scripts/programas/extract_bng_mun_1999.py <pdf> <salida.json>
"""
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
from pathlib import Path

import pymupdf
from prog_lib import COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias, unir

CATEGORIAS = {
    1: 'democracia',
    2: 'territorio',
    3: 'empleo',
    4: 'fiscalidad',
    5: 'vivienda',
    6: 'energia',
    7: 'identidad',
    8: 'identidad',
    9: 'educacion',
    10: 'sanidad',
    11: 'social',
    12: 'familia',
    13: 'social',
    14: 'identidad',
}

ROMAN_RE = re.compile(r'^([IVX]+)\.\s+(.+)$')
SEC_RE = re.compile(r'^(\d+)\.\s+(.+)$')
SUB_RE = re.compile(r'^([a-z])\)\s+(.+)$')
PAGE_FOOTER_RE = re.compile(r'^Paxina\s+\d+$', re.I)


def title_case_if_caps(text: str) -> str:
    letters = [c for c in text if c.isalpha()]
    if letters and sum(1 for c in letters if c.isupper()) / len(letters) > 0.75:
        out = text.lower()
        return out[0].upper() + out[1:] if out else out
    return text


def shorten(text: str, limit: int = 115) -> str:
    clean = re.sub(r'\s+', ' ', text).strip()
    if len(clean) <= limit:
        return clean
    cut = clean[:limit].rsplit(' ', 1)[0].rstrip(' ,;:.')
    return cut + '…'


def extract_lines(page):
    rows = []
    for block in page.get_text('dict')['blocks']:
        for line in block.get('lines', []):
            spans = sorted(line['spans'], key=lambda s: s['bbox'][0])
            txt = ''.join(s['text'] for s in spans).strip()
            if not txt:
                continue
            y = line['bbox'][1]
            # Filter out running headers / footers
            if y < 60 or y > 685 or PAGE_FOOTER_RE.match(txt):
                continue
            first = spans[0]
            rows.append({
                'x': line['bbox'][0],
                'y': y,
                'size': round(first['size'], 1),
                'bold': 'Bold' in first['font'],
                'text': txt,
            })
    rows.sort(key=lambda r: (round(r['y'] / 2.5), r['x']))
    # Deduplicate shadowed headings (e.g., identical text at almost same y/x)
    dedup = []
    for r in rows:
        if dedup and dedup[-1]['text'] == r['text'] and abs(dedup[-1]['y'] - r['y']) < 12:
            continue
        dedup.append(r)
    return dedup


def clean_joined(pieces):
    joined = unir(pieces)
    # Remove embedded page footer remnants if any
    joined = re.sub(r'\s*Paxina\s+\d+\s*', ' ', joined, flags=re.I)
    # Fix soft-break artifacts like "intra-comarc a i s"
    joined = joined.replace('\xad', '')
    joined = re.sub(r'\s+', ' ', joined).strip()
    return joined


def parse(doc):
    intro_pieces = []
    blocks = []
    sections = []
    measures = []

    in_intro = False
    cur_block = None
    cur_sec = None
    cur_sub = None
    cur_item = None
    sec_counter = {}

    def flush_item():
        nonlocal cur_item
        if not cur_item:
            return
        text = clean_joined(cur_item['pieces'])
        cur_item = None
        if len(text) < 20:
            return
        n = len(measures) + 1
        cat = CATEGORIAS.get(cur_block['id'], 'democracia')
        measures.append({
            'n': n,
            'bloque': cur_block['id'],
            'seccion': cur_sec['id'],
            'pagina': cur_item_page,
            'subapartado': cur_sub,
            'titulo': shorten(text),
            'tituloFrase': shorten(text),
            'texto': text,
            'oculta': False,
            'categoria': cat,
            'deroga': None,
            'cifras': [],
            'plazo': None,
            'colectivos': coincidencias(text, COLECTIVOS),
            'palancas': coincidencias(text, PALANCAS),
            'territorios': list(dict.fromkeys(['Galicia'] + coincidencias(text, TERRITORIOS))),
        })

    cur_item_page = 6

    for pno in range(6, len(doc) + 1):
        lines = extract_lines(doc[pno - 1])
        for row in lines:
            t = row['text']
            # Skip repeated running chapter headers at very top (y < 90 and size >= 11)
            if row['y'] < 90 and row['size'] >= 11.5 and blocks:
                if any(b['titulo'].upper()[:20] in t.upper() for b in blocks):
                    continue
                if ROMAN_RE.match(t) and blocks and ROMAN_RE.match(t).group(2).strip()[:20].upper() == blocks[-1]['titulo'][:20].upper():
                    continue

            # Introduction header on page 6
            if pno == 6 and t == 'INTRODUCIÓN':
                in_intro = True
                continue

            # Main Roman block heading (size >= 11.5, bold)
            if row['size'] >= 11.5 and row['bold']:
                m = ROMAN_RE.match(t)
                if m:
                    in_intro = False
                    title = title_case_if_caps(re.sub(r'\s+', ' ', m.group(2).strip()))
                    # Avoid duplicate block heading from drop-shadow or repeated header
                    if blocks and blocks[-1]['titulo'].upper() == title.upper():
                        continue
                    flush_item()
                    bid = len(blocks) + 1
                    cur_block = {
                        'id': bid,
                        'titulo': title,
                        'lema': '',
                        'cita': '',
                        'intro': '',
                        'pagina': pno,
                    }
                    blocks.append(cur_block)
                    sec_counter[bid] = 0
                    cur_sec = None
                    cur_sub = None
                    continue

            if in_intro:
                intro_pieces.append(t)
                continue

            if not cur_block:
                continue

            # Numbered section heading (bold, size ~9)
            if row['bold'] and SEC_RE.match(t):
                m = SEC_RE.match(t)
                flush_item()
                sec_counter[cur_block['id']] += 1
                sid = f"{cur_block['id']}.{sec_counter[cur_block['id']]}"
                stitle = title_case_if_caps(re.sub(r'\s+', ' ', m.group(2).strip()))
                cur_sec = {
                    'id': sid,
                    'bloque': cur_block['id'],
                    'titulo': stitle,
                    'tituloFrase': stitle,
                    'intro': '',
                    'pagina': pno,
                    'subapartados': [],
                }
                sections.append(cur_sec)
                cur_sub = None
                continue

            # Ensure a default section exists if a block starts without numbered section
            if cur_sec is None:
                sec_counter[cur_block['id']] += 1
                sid = f"{cur_block['id']}.{sec_counter[cur_block['id']]}"
                cur_sec = {
                    'id': sid,
                    'bloque': cur_block['id'],
                    'titulo': cur_block['titulo'],
                    'tituloFrase': cur_block['titulo'],
                    'intro': '',
                    'pagina': pno,
                    'subapartados': [],
                }
                sections.append(cur_sec)

            # Bold subsection heading like "a) Obxectivos..."
            if row['bold'] and SUB_RE.match(t):
                m = SUB_RE.match(t)
                flush_item()
                sub_title = re.sub(r'\s+', ' ', m.group(2).strip())
                # If it's a long bold action sentence (e.g. Chapter XIV Deporte), record it as a measure too
                if len(sub_title) > 65:
                    cur_sub = None
                    cur_item_page = pno
                    cur_item = {'pieces': [sub_title]}
                else:
                    cur_sub = len(cur_sec['subapartados'])
                    cur_sec['subapartados'].append({'titulo': sub_title, 'intro': ''})
                continue

            # Continuation of a bold section/subsection heading
            if row['bold']:
                if cur_item is not None:
                    cur_item['pieces'].append(t)
                elif cur_sub is not None and len(cur_sec['subapartados']) > 0:
                    cur_sec['subapartados'][-1]['titulo'] += ' ' + t
                elif cur_sec and len(cur_sec['titulo']) < 120:
                    cur_sec['titulo'] += ' ' + title_case_if_caps(t)
                    cur_sec['tituloFrase'] = cur_sec['titulo']
                continue

            # Bullet item "- ..."
            if t.startswith(('- ', '– ', '• ')):
                flush_item()
                cur_item_page = pno
                cur_item = {'pieces': [t.lstrip('-–• ').strip()]}
                continue

            # Numbered measure inside a section (non-bold "1. ...", "2. ...")
            m_num = SEC_RE.match(t)
            if m_num and row['x'] >= 78:
                flush_item()
                cur_item_page = pno
                cur_item = {'pieces': [m_num.group(2).strip()]}
                continue

            # Continuation of active item
            if cur_item is not None:
                cur_item['pieces'].append(t)
            else:
                # Start a prose paragraph measure if we are in a section without bullet yet
                # only if it's substantial; otherwise skip short fragments
                if len(t) > 10:
                    cur_item_page = pno
                    cur_item = {'pieces': [t]}

    flush_item()
    return clean_joined(intro_pieces), blocks, sections, measures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pdf', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()

    with pymupdf.open(args.pdf) as doc:
        page_count = len(doc)
        intro, blocks, sections, measures = parse(doc)

    program = {
        'id': 'bng',
        'partido': 'Bloque Nacionalista Galego',
        'siglas': 'BNG',
        'color': '#5bb5e6',
        'colorClaro': '#cce8f8',
        'vacio': False,
        'programa': 'Programa Eleccións Municipais 1999',
        'subtitulo': 'Programa marco municipal do BNG para as eleccións locais do 13 de xuño de 1999',
        'elecciones': 'Elecciones municipales · 13 de junio de 1999',
        'pdf': f'/programas/{args.pdf.name}',
        'fuentePdf': 'https://www.bng.gal/media/bnggaliza/files/2025/02/10/municipais_1999.pdf',
        'paginas': page_count,
        'fechaPdf': '1999-06-01',
        'unidadMedida': 'propuesta',
        'unidadMedidas': 'propuestas',
        'observaciones': [
            'Recoge los 14 bloques temáticos (en gallego, original) del Programa Marco de las elecciones municipales del 13 de junio de 1999 del BNG, conservado en su archivo oficial.',
            'Se extraen las viñetas, los puntos numerados y los párrafos expositivos o de propuesta de cada sección.'
        ],
        'presentacion': {
            'titulo': 'Introdución',
            'texto': intro,
        },
        'cifras': [],
        'plazos': [],
        'ordenPlazos': [],
        'verbos': [],
        'bloques': blocks,
        'secciones': sections,
        'medidas': measures,
    }

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(program, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'bng-1999-mun: {len(measures)} propuestas, {len(blocks)} bloques, {len(sections)} secciones, {page_count} páginas')


if __name__ == '__main__':
    main()
