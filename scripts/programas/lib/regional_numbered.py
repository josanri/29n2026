"""Shared reader of programs with bullets or numbers: lines in reading order, with columns and spreads."""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import fitz

from regional_programs_lib import clean


def page_rows(page, top=40, bottom=780, columns=1, width=None):
    """[{'x','y','font','size','text'}] of a page, column by column. `columns` splits the page in equal parts."""
    width = width or page.rect.width
    pieces = []
    for block in page.get_text('dict')['blocks']:
        for line in block.get('lines', []):
            spans = [s for s in line['spans'] if s['text'].strip()]
            x, y = line['bbox'][0], line['bbox'][1]
            if spans and top < y < bottom:
                column = min(int(x / (width / columns)), columns - 1)
                pieces.append((column, y, x, spans[0]['font'], round(spans[0]['size']), ''.join(s['text'] for s in line['spans'])))
    rows = []
    for column, y, x, font, size, text in sorted(pieces, key=lambda p: (p[0], round(p[1] / 5), p[2])):
        last = rows[-1] if rows else None
        if last and last['column'] == column and abs(last['y'] - y) < 5:
            last['text'] += ' ' + text
        else:
            rows.append({'column': column, 'y': y, 'x': x, 'font': font, 'size': size, 'text': text})
    for row in rows:
        # A soft hyphen at the end marks a cut word: `clean` would drop it before the lines are joined.
        cut = row['text'].rstrip().endswith('­')
        row['text'] = clean(row['text']) + ('­' if cut else '')
    return [r for r in rows if r['text']]


def open_pdf(path):
    return fitz.open(path)
