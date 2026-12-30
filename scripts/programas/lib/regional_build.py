"""Builds the JSON of a regional program from the measures that an extractor reads.

The extractor gives `blocks` ([{'title', 'page', 'category'}]), `sections` ([{'block', 'title', 'page', 'category'}])
and `measures` ([{'section', 'page', 'title', 'text'}]); `block` and `section` are indexes (from 0) of those lists.
The category of a measure is, in this order: `overrides[n]`, the category of its section, the one of its block.
Figures, deadlines and repeals are written by hand after reading: each one is found by a literal quote.
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re

from regional_programs_lib import LEVERS, TARGETS, clean, found, short, write_program


def split_title(text, limit=230):
    """The first sentence of a bullet is its title; the rest is its text."""
    cut = re.search(r'[.;:](?=\s|$)', text)
    if cut and cut.end() < len(text) and 12 <= cut.start() <= limit and not text[:cut.start()].endswith(('art', ' n', 'núm')):
        return text[:cut.start()].strip(), text[cut.end():].strip()
    if len(text) <= limit:
        return text.rstrip('. '), ''
    return short(text, 120), text


def build(head, blocks, sections, measures, territories, figures=(), deadlines=(), repeals=(), overrides=None):
    overrides = overrides or {}
    used_sections = sorted({m['section'] for m in measures})
    used_blocks = sorted({sections[i]['block'] for i in used_sections})
    block_id = {old: new for new, old in enumerate(used_blocks, 1)}
    section_id, count = {}, {}
    for i in used_sections:
        b = block_id[sections[i]['block']]
        count[b] = count.get(b, 0) + 1
        section_id[i] = f'{b}.{count[b]}'
    out_blocks = [{'id': block_id[i], 'titulo': blocks[i]['title'], 'lema': '', 'cita': '',
                   'intro': blocks[i].get('intro', ''), 'pagina': blocks[i]['page']} for i in used_blocks]
    out_sections = [{'id': section_id[i], 'bloque': block_id[sections[i]['block']], 'titulo': sections[i]['title'].rstrip('.'),
                     'tituloFrase': short(sections[i]['title']), 'intro': sections[i].get('intro', ''),
                     'pagina': sections[i]['page'], 'subapartados': []} for i in used_sections]
    out = []
    for n, item in enumerate(measures, 1):
        section = sections[item['section']]
        title, text = clean(item['title']), item.get('text', '').strip()
        title = title[:1].upper() + title[1:]
        full = f'{title} {text}'
        out.append({
            'n': n, 'bloque': block_id[section['block']], 'seccion': section_id[item['section']], 'pagina': item['page'],
            'subapartado': None, 'titulo': title, 'tituloFrase': short(title), 'texto': text, 'oculta': False,
            'categoria': overrides.get(n) or section.get('category') or blocks[section['block']]['category'],
            'colectivos': found(TARGETS, full), 'palancas': found(LEVERS, full),
            'territorios': found(territories, full), 'cifras': [], 'plazo': None, 'deroga': None,
        })
    full = {m['n']: f"{m['titulo']} {m['texto']}" for m in out}

    def number_of(quote):
        hits = [n for n, text in full.items() if quote in text]
        if len(hits) != 1:
            raise ValueError(f'Quote found in {len(hits)} measures {hits}: {quote}')
        return hits[0]

    out_figures, out_deadlines = [], []
    for value, unit, what, quote in figures:
        n = number_of(quote)
        out_figures.append({'valor': value, 'unidad': unit, 'texto': what, 'contexto': quote, 'medida': n})
        sentence = next((x for x in re.split(r'(?<=[.;])\s+|\n+', full[n]) if quote in x), quote)
        if sentence.strip() not in out[n - 1]['cifras']:
            out[n - 1]['cifras'].append(sentence.strip())
    for deadline, what, quote in deadlines:
        n = number_of(quote)
        out_deadlines.append({'plazo': deadline, 'texto': what, 'medida': n})
        out[n - 1]['plazo'] = deadline
    for quote, law in repeals:
        out[number_of(quote) - 1]['deroga'] = law
    return {
        **head, 'unidadMedida': head.get('unidadMedida', 'medida'), 'unidadMedidas': head.get('unidadMedidas', 'medidas'),
        'cifras': out_figures, 'plazos': out_deadlines,
        'ordenPlazos': list(dict.fromkeys(d[0] for d in deadlines)), 'verbos': [],
        'bloques': out_blocks, 'secciones': out_sections, 'medidas': out,
    }


def run(program, argv):
    write_program(program, argv[2], argv[argv.index('--depurar') + 1] if '--depurar' in argv else None)


def expand(table):
    """{'category': '1-4 9'} to {1: 'category', …, 9: 'category'}: the corrections written after reading."""
    out = {}
    for category, ranges in table.items():
        for part in ranges.split():
            first, _, last = part.partition('-')
            for n in range(int(first), int(last or first) + 1):
                out[n] = category
    return out
