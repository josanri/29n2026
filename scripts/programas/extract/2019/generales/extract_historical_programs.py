"""Extract the programs of the past general elections that had no analysed program (26J 2016, 28A and 10N 2019).

    python scripts/extract_historical_programs.py [<programa> ...] [--estructura] [--depurar <archivo>]

`<programa>` is a key of `PROGRAMS` (`pp-26j`, `psoe-28a`, `pp-28a`, `cs-28a`, `cs-10n`, `vox-10n`); without one, the
script extracts all. `--estructura` prints the blocks and sections with their number of measures and writes nothing.
`--depurar` writes a readable dump (number, block, section, page, category, title and text) of each measure.

The sources are in `.cache/historicos/fuentes/` (see the README of each program in `PROGRAMS`). Each program is read
from its own layout:

- PP 26J («Seguir avanzando 2016-2020», 223 pages): five parts (25 pt, with «A FAVOR»), 33 chapters (15 pt) and,
  after the heading «MEDIDAS» of each chapter, paragraphs with a number in the margin (9 pt, in the color of the part).
  The numbers start again in each chapter: `n` counts the measures of the whole program.
- PSOE 28A («Programa electoral elecciones generales 28 de abril de 2019», 152 pages of two printed pages): chapters
  (running header, 9 pt), sections (18 pt, «/ TÍTULO») and numbered paragraphs («2.10.») in red. The proposals are
  the items of the lists («-» in red and a tab) that follow «El PSOE se compromete a:»; each item is a measure. The
  paragraphs with a number describe the situation and are not measures. The introduction has no measures.
- PP 28A («Elecciones generales, autonómicas y municipales 2019», 102 pages): ten objectives (62 pt number and 25 pt
  title), sections (36 pt) and 500 numbered measures («1.» in blue); a measure keeps the paragraphs under it.
- Cs 28A: the web page of the program (ciudadanos-cs.org/programa-electoral, April 2019, Internet Archive): 14 parts,
  42 sections (`h3`) and numbered measures (`ol` > `li` > `h4` with the title and `span.p` with the text).
- Cs 10N («Programa electoral Ciudadanos 10 de noviembre de 2019», 49 pages): parts (26 pt), blocks («1.», 20 pt),
  sections («1.1.», 16 pt) and numbered measures (12 pt orange number, bold title, regular text).
- Vox 10N: the same «100 medidas para la España Viva» as 28A (Vox presented them again for 10N): the measures are
  copied from `src/data/2019/generales/programas/vox.json`.

The category of a measure starts from the category of its section (`SECTION_CATEGORIES`) and changes when the words of
the measure point clearly to another one. Groups, levers and territories are regular expressions
(`extract_2023_common.py`). Figures and deadlines are not filled: they need a reading of each measure.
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
import html
import json
import re
import sys
import unicodedata
from collections import Counter, OrderedDict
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

ROOT = Path(__file__).resolve().parents[5]
SOURCES = ROOT / '.cache' / 'historicos' / 'fuentes'
CATEGORY_NOTE = (
    'Las categorías son una clasificación automática por palabras a partir de la sección de cada medida; '
    'puede contener errores.'
)


# ---- Lines of a PDF page ----

def spans_text(spans: list[dict]) -> str:
    """The text of the pieces of a line. A space only where the PDF leaves a gap: a word can be in two pieces
    («i nversiones»), and a comma in a piece of its own."""
    text = ''
    prev = None
    for span in spans:
        piece = span['text']
        gap = span['bbox'][0] - prev['bbox'][2] if prev else 0
        if (text and not text.endswith((' ', '\t')) and not piece.startswith((' ', '\t'))
                and gap > 0.18 * span['size'] and not re.match(r'[,.;:)»”]', piece)):
            text += ' '
        text += piece
        prev = span
    return re.sub(r'\s+([,.;:)])', r'\1', text)


def page_lines(page: fitz.Page, split_x: float | None = None) -> list[dict]:
    """The lines of a page, in reading order: by column (`split_x` divides two columns), then from top to bottom.
    The pieces of a line at the same height are joined in order of `x`."""
    rows: list[dict] = []
    for block in page.get_text('dict')['blocks']:
        for line in block.get('lines', []):
            spans = [s for s in line['spans'] if s['text'].strip()]
            if not spans:
                continue
            x, y = line['bbox'][0], line['bbox'][1]
            rows.append({'x': x, 'y': y, 'spans': spans})
    rows.sort(key=lambda r: (r['y'], r['x']))
    merged: list[dict] = []
    for row in rows:
        col = 0 if split_x is None or row['x'] < split_x else 1
        row['col'] = col
        last = merged[-1] if merged else None
        if last and last['col'] == col and abs(last['y'] - row['y']) < 2.5:
            last['spans'] += row['spans']
            last['spans'].sort(key=lambda s: s['bbox'][0])
            last['x'] = min(last['x'], row['x'])
        else:
            merged.append(row)
    for row in merged:
        first = row['spans'][0]
        row.update(text=spans_text(row['spans']), size=first['size'], font=first['font'], color=first['color'])
    merged.sort(key=lambda r: (r['col'], r['y'], r['x']))
    return merged


def join_paragraph(lines: list[str]) -> str:
    """One paragraph from its lines: a hyphen at the end of a line joins the two pieces of a word."""
    out = ''
    for raw in lines:
        line = unicodedata.normalize('NFC', raw).replace('\xad', '').replace('\t', ' ').strip()
        if not line:
            continue
        if out.endswith('-') and len(out) > 1 and out[-2].isalpha() and line[:1].islower():
            out = out[:-1] + line
        else:
            out = f'{out} {line}' if out else line
    return re.sub(r'\s+', ' ', out).strip()


PROPER_NOUNS = ['España', 'Europa', 'Unión Europea', 'Ceuta', 'Melilla','Constitución', 'Estado', 'Administración',
                'Seguridad Social', 'Cataluña', 'Iberoamérica', 'Gobierno', 'Ley', 'Justicia', 'Agenda 2030']


def title_case_heading(text: str) -> str:
    """A heading in capitals in sentence case, with the names of the country, Europe and the Constitution."""
    out = make_sentence_case(re.sub(r'\s+', ' ', unicodedata.normalize('NFC', text)).strip())
    for noun in PROPER_NOUNS:
        out = re.sub(rf'\b{noun.lower()}\b', noun, out)
    out = re.sub(r'(\.\s+)([a-záéíóúñ])', lambda m: m.group(1) + m.group(2).upper(), out)
    return out[:1].upper() + out[1:]


# ---- Measures, categories and the program file ----

class Collector:
    """Blocks, sections and measures in order. A measure is a list of paragraphs (each a list of lines)."""

    def __init__(self) -> None:
        self.blocks: OrderedDict[str, int] = OrderedDict()
        self.sections: OrderedDict[tuple[int, str], str] = OrderedDict()
        self.measures: list[dict] = []
        self.block: int | None = None
        self.section: str | None = None
        self.current: dict | None = None

    def start_block(self, title: str) -> None:
        title = title.strip()
        if title not in self.blocks:
            self.blocks[title] = len(self.blocks) + 1
        self.block = self.blocks[title]
        self.section = None
        self.current = None

    def start_section(self, title: str) -> None:
        assert self.block is not None, title
        key = (self.block, title.strip())
        if key not in self.sections:
            self.sections[key] = f'{self.block}.{sum(1 for b, _ in self.sections if b == self.block) + 1}'
        self.section = self.sections[key]
        self.current = None

    def start_measure(self, page: int, first_line: str, title: str | None = None, number: int | None = None) -> None:
        assert self.block is not None, first_line
        if self.section is None:
            # A block without sections: its only section has the title of the block.
            block_title = next(t for t, i in self.blocks.items() if i == self.block)
            self.start_section(block_title)
        self.current = {'page': page, 'paragraphs': [[first_line]] if first_line else [], 'title': title,
                        'number': number, 'block': self.block, 'section': self.section}
        self.measures.append(self.current)

    def add_line(self, line: str, new_paragraph: bool = False) -> None:
        if self.current is None:
            return
        if new_paragraph or not self.current['paragraphs']:
            self.current['paragraphs'].append([line])
        else:
            self.current['paragraphs'][-1].append(line)

    def end_measure(self) -> None:
        self.current = None


def category_of(title: str, text: str, base: str | None) -> str:
    """The category of the section, unless the words of the measure point clearly to another one."""
    title_l, body_l = title.lower(), text.lower()
    scores: Counter[str] = Counter()
    for cat, patterns in CATEGORY_PATTERNS.items():
        for pat in patterns:
            scores[cat] += 3 * len(re.findall(pat, title_l, re.IGNORECASE)) + len(re.findall(pat, body_l, re.IGNORECASE))
    if base:
        scores[base] += 4
    scores = Counter({k: v for k, v in scores.items() if v > 0})
    if not scores:
        return base or 'administracion'
    best, value = scores.most_common(1)[0]
    return base if base and scores[base] == value else best


DEROGA_RE = re.compile(r'\bderog(?:ar|aremos|ará|ación de)\s+(?:la\s+|el\s+|las\s+|los\s+)?([^.;:\n]{6,90})', re.IGNORECASE)


def build_measures(col: Collector, section_categories: dict[str, str], explicit_titles: bool = False) -> list[dict]:
    section_titles = {sid: title for (_, title), sid in col.sections.items()}
    out = []
    for n, m in enumerate(col.measures, 1):
        # A point of a list is a paragraph that starts with «– », as in the other programs.
        paragraphs = [re.sub(r'^[•·▪●-]\s*', '– ', join_paragraph(p)) for p in m['paragraphs']]
        paragraphs = [p for p in paragraphs if p]
        texto = clean_text('\n\n'.join(paragraphs))
        titulo = clean_text(m['title']).strip() if m['title'] else ''
        if explicit_titles and titulo and not texto.startswith(titulo[:30]):
            separator = '\n\n' if texto.startswith('– ') else ' '
            texto = f'{titulo}{separator}{texto}'.strip() if texto else titulo
        if not titulo:
            titulo = make_short_title(texto)
        titulo = titulo.rstrip(' .:;,')
        sec_title = section_titles[m['section']]
        base = section_categories.get(sec_title)
        if base is None:
            raise SystemExit(f'Sin categoría para la sección «{sec_title}»')
        full = f'{titulo} {texto}'
        deroga = DEROGA_RE.search(texto)
        entry = {
            'n': n, 'bloque': m['block'], 'seccion': m['section'], 'pagina': m['page'], 'subapartado': None,
            'titulo': titulo, 'tituloFrase': make_sentence_case(titulo), 'texto': texto, 'oculta': False,
            'categoria': category_of(titulo, texto, base),
            'colectivos': coincidencias(full, EXTRA_COLECTIVOS),
            'palancas': coincidencias(full, EXTRA_PALANCAS),
            'territorios': coincidencias(full, EXTRA_TERRITORIOS),
            'cifras': [], 'plazo': None, 'deroga': deroga.group(1).strip() if deroga else None,
        }
        if entry['pagina'] is None:
            del entry['pagina']  # A web program has no pages.
        out.append(entry)
    return out


def light_color(color: str) -> str:
    r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
    return '#' + ''.join(f'{round(c + (255 - c) * 0.75):02x}' for c in (r, g, b))


def write_program(spec: dict, col: Collector, measures: list[dict], presentation: str) -> dict:
    folder = ROOT / 'src' / 'data' / spec['election'] / 'generales' / 'programas'
    path = folder / f"{spec['id']}.json"
    old = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    color = old.get('color') or spec['color']
    doc = {
        'id': spec['id'],
        'partido': spec.get('partido') or old.get('partido'),
        'siglas': spec.get('siglas') or old.get('siglas'),
        'observaciones': spec['observaciones'] + [CATEGORY_NOTE],
        'vacio': False,
        'color': color,
        'colorClaro': old.get('colorClaro') or light_color(color),
        'programa': spec['programa'],
        'subtitulo': spec['subtitulo'],
        'elecciones': spec['elecciones'],
        'pdf': spec['pdf'],
    }
    if spec.get('tipoDocumento'):
        doc['tipoDocumento'] = spec['tipoDocumento']
        doc['origenMedidas'] = spec['tipoDocumento']
    if spec.get('fuentePdf'):
        doc['fuentePdf'] = spec['fuentePdf']
    if spec.get('paginas'):
        doc['paginas'] = spec['paginas']
    if spec.get('fechaPdf'):
        doc['fechaPdf'] = spec['fechaPdf']
    doc.update({
        'unidadMedida': spec.get('unidadMedida', 'medida'), 'unidadMedidas': spec.get('unidadMedidas', 'medidas'),
        'presentacion': {'titulo': spec['programa'], 'texto': presentation},
        'cifras': [], 'plazos': [], 'ordenPlazos': [], 'verbos': [],
        'bloques': [{'id': i, 'titulo': t, 'lema': '', 'cita': '', 'intro': ''} for t, i in col.blocks.items()],
        'secciones': [{'id': sid, 'bloque': b, 'titulo': t, 'tituloFrase': make_sentence_case(t), 'intro': '',
                       'subapartados': []}
                      for (b, t), sid in sorted(col.sections.items(), key=lambda kv: tuple(map(int, kv[1].split('.'))))],
        'medidas': measures,
    })
    if old.get('comunidad'):
        doc['comunidad'] = old['comunidad']
    return doc


# ---- PP 26J ----

def extract_pp_26j(_spec: dict) -> tuple[Collector, str]:
    doc = fitz.open(SOURCES / 'pp-26j-2016.pdf')
    col = Collector()
    in_measures = False
    previous: list[str] | None = None  # The last paragraph without a number, added to the current measure.
    for index, page in enumerate(doc):
        page_no = index + 1
        lines = page_lines(page, split_x=330)
        big = [l['text'].strip() for l in lines if l['size'] > 20]
        if page_no >= 10 and any('A FAVOR' in l['text'] for l in lines if 16 < l['size'] < 18) and big:
            # The cover of a part: its title (25 pt) starts a block.
            col.start_block(title_case_heading(' '.join(big)).rstrip(':'))
            in_measures = False
            continue
        if col.block is None:
            continue
        chapter = [l['text'].strip() for l in lines if 14 < l['size'] < 16]
        if chapter:
            col.start_section(title_case_heading(' '.join(chapter)))
            in_measures = False
        if any(t in ('MEDIDAS', 'NUESTRO PROYECTO') for t in big):
            in_measures = True
        if not in_measures:
            continue
        # The margin numbers (9 pt, in the color of the part). One can be a line of its own or the first piece of a
        # line of text at the same height.
        numbers: list[tuple[float, int]] = []
        body: list[dict] = []
        for line in lines:
            spans = line['spans']
            first = spans[0]
            if (re.fullmatch(r'\s*\d{1,3}\s*', first['text']) and first['color'] != 0x646569 and first['bbox'][0] < 110
                    and 8.5 < first['size'] < 9.5):
                numbers.append((line['y'], int(first['text'])))
                spans = spans[1:]
                if not spans:
                    continue
                line = {**line, 'spans': spans, 'text': spans_text(spans),
                        'x': spans[0]['bbox'][0], 'size': spans[0]['size'], 'font': spans[0]['font'],
                        'color': spans[0]['color']}
            body.append(line)
        # Paragraphs: lines of text with no gap between them. A subheading or a change of column ends one.
        paragraphs: list[dict] = []
        for line in body:
            size, color, font = line['size'], line['color'], line['font']
            if size > 10 or size < 8 or 'Italic' in font:
                continue
            if color != 0x646569:
                if 'Bold' in font:
                    paragraphs.append({'heading': True})
                continue
            last = paragraphs[-1] if paragraphs else None
            if last and not last.get('heading') and last['col'] == line['col'] and line['y'] - last['y1'] < 18:
                last['lines'].append(line['text'])
                last['y1'] = line['y']
            else:
                paragraphs.append({'lines': [line['text']], 'y0': line['y'], 'y1': line['y'], 'col': line['col']})
        # The number of a measure is at the height of its first paragraph, sometimes one line lower: it goes to the
        # last paragraph that starts above it.
        texts = [p for p in paragraphs if not p.get('heading') and p['col'] == 0]
        for y, number in numbers:
            above = [p for p in texts if p['y0'] - 4 <= y]
            if above:
                above[-1].setdefault('numbers', []).append(number)
        for par in paragraphs:
            if par.get('heading'):
                col.end_measure()  # A subheading in the color of the part.
                previous = None
            elif par.get('numbers'):
                start = None
                if par['lines'][0][:1].islower() and col.current is not None and col.current['paragraphs']:
                    # The measure started at the foot of the previous page, without its number: its first lines are
                    # the last ones of the current measure, from the last line that starts a sentence.
                    last = col.current['paragraphs'][-1]
                    if last is previous:
                        start = 0
                    else:
                        starts = [i for i in range(1, len(last)) if last[i - 1].rstrip().endswith('.') and last[i][:1].isupper()]
                        start = starts[-1] if starts else None
                if start is not None:
                    last = col.current['paragraphs'][-1]
                    moved = last[start:]
                    del last[start:]
                    if not last:
                        col.current['paragraphs'].pop()
                    col.start_measure(page_no - 1, moved[0], number=min(par['numbers']))
                    for text in moved[1:] + par['lines']:
                        col.add_line(text)
                else:
                    col.start_measure(page_no, par['lines'][0], number=min(par['numbers']))
                    for text in par['lines'][1:]:
                        col.add_line(text)
                previous = None
            elif col.current is not None:
                col.add_line(par['lines'][0], new_paragraph=True)
                for text in par['lines'][1:]:
                    col.add_line(text)
                previous = col.current['paragraphs'][-1]
    return col, ''


# ---- dispatcher ----

# ---- PP 28A ----

PP_28A_BLOCKS = {
    1: 'Comprometidos con el fortalecimiento de la Nación',
    2: 'Una revolución fiscal para el crecimiento económico y la competitividad',
    3: 'Por una economía moderna y avanzada',
    4: 'Por una educación de calidad y en libertad',
    5: 'Más y mejor sociedad del bienestar',
    6: 'Familia. Políticas sociales para la igualdad de oportunidades',
    7: 'Más oportunidades para las personas',
    8: 'Una España sostenible con futuro',
    9: 'Una mejor democracia',
    10: 'Retos globales de una sociedad abierta',
}
PP_28A_BLUE = 0x355A0


def extract_pp_28a(_spec: dict) -> tuple[Collector, str]:
    doc = fitz.open(SOURCES / 'pp-28a-2019.pdf')
    col = Collector()
    for index, page in enumerate(doc):
        page_no = index + 1
        if page_no < 12:
            continue
        last_y = None
        heading: list[str] = []
        for line in page_lines(page, split_x=420):
            size, text, color = line['size'], line['text'].strip(), line['color']
            if color == 0xFFFFFF and size > 50 and re.fullmatch(r'\d{2}', text):
                title = PP_28A_BLOCKS[int(text)]
                if title not in col.blocks or col.block != col.blocks[title]:
                    col.start_block(title)
                continue
            if color == 0xFFFFFF or size < 8.5 or col.block is None:
                continue
            if size > 30 and color == PP_28A_BLUE:
                # «>>>» marks a page that continues the section. A long heading takes two lines.
                if text != '>>>':
                    heading.append(text)
                last_y = None
                continue
            if heading:
                col.start_section(' '.join(heading))
                heading = []
            # The number of a measure is blue; one of them (361) has no dot.
            match = re.match(r'^(\d{1,3})\.?\s+(.*)', text)
            if color == PP_28A_BLUE and match and 8.5 < size < 9.5:
                col.start_measure(page_no, match.group(2), number=int(match.group(1)))
            elif col.current is not None and 8.5 < size < 9.5:
                col.add_line(text, new_paragraph=last_y is not None and (line['y'] - last_y > 15 or line['y'] < last_y))
            last_y = line['y']
    return col, ''


PSOE_RED = 0xE30613
PSOE_CODE = re.compile(r'^(\d+(?:\.\d+)+)\.?(?:\s+|$)(.*)')
PSOE_ITEM = re.compile(r'^(\d{1,2})\)\s*(.*)')


def extract_psoe_28a(_spec: dict) -> tuple[Collector, str]:
    """PSOE, 28A 2019: each PDF page holds two printed pages (the left column and the right column, split at x=420).

    - Chapter: the running header at y=31 (DINPro-Black 9 pt, red). The Introduction and the Agenda 2030 have no
      numbered points, so they give no proposal.
    - Section: the red DINPro-Black 18 pt heading «/ TITLE», on one or more lines.
    - Proposal: each numbered point («1.14.», «5.6.1.») in red 10 pt, and each red «N)» item of a point. A point that
      is only the heading of its sub-points («5.6. Las universidades que necesitamos: nuestras propuestas») gives no
      proposal. The number can be a line of its own, a little below the first line of its text.
    - Body: DINPro 10 pt, black or red; a gap of more than 24 points starts a paragraph; «-» and «•» start a point of
      a list.
    """
    doc = fitz.open(SOURCES / 'psoe-28a-2019.pdf')
    col = Collector()
    heading: list[str] = []
    parent = ''
    for index, page in enumerate(doc):
        page_no = index + 1
        if page_no < 15 or page_no > 148:
            continue
        last = None
        for line in page_lines(page, split_x=420):
            size, text, color, y = line['size'], line['text'].strip(), line['color'], line['y']
            if y < 40 and size < 9.5:
                chapter = title_case_heading(text)
                if chapter != 'Introducción' and (chapter not in col.blocks or col.block != col.blocks[chapter]):
                    col.start_block(chapter)
                continue
            if y > 555 or not text or col.block is None:
                continue
            if size > 15 and color == PSOE_RED:
                heading.append(text)
                continue
            if heading:
                col.start_section(title_case_heading(' '.join(heading).lstrip('/ ')))
                heading = []
            if abs(size - 10) > 0.6:
                continue
            code, item = PSOE_CODE.match(text), PSOE_ITEM.match(text)
            if color == PSOE_RED and (code or item):
                rest = (code or item).group(2).strip()
                moved = None
                if not rest and last is not None and abs(last['y'] - y) < 3 and last['col'] == line['col']:
                    # The number is a little below the first line of its text: move that line to the new point.
                    moved = last['text'].strip()
                    if col.current and col.current['paragraphs'] and col.current['paragraphs'][-1][-1:] == [moved]:
                        col.current['paragraphs'][-1].pop()
                        if not col.current['paragraphs'][-1]:
                            col.current['paragraphs'].pop()
                if code:
                    parent = label = code.group(1)
                else:
                    label = f'{parent}·{item.group(1)})'
                col.start_measure(page_no, rest or moved or '')
                col.current['code'] = label
                last = line
                continue
            if col.current is not None:
                gap = last is not None and (y - last['y'] > 24 or y < last['y'] or line['col'] != last['col'])
                listed = re.match(r'^[-•]', text) is not None
                col.add_line(text, new_paragraph=listed or gap)
            last = line
    # A point that only heads its sub-points is a heading, not a proposal.
    kept = []
    for m, nxt in zip(col.measures, col.measures[1:] + [None]):
        body = ' '.join(' '.join(p) for p in m['paragraphs']).strip()
        is_parent = nxt is not None and (nxt['code'].startswith(m['code'] + '.') or
                                         nxt['code'].startswith(m['code'] + '·'))
        if is_parent and len(body) < 110 and not re.search(r'\.\s*$', body):
            if m['code'].count('.') == 1 and nxt['code'].startswith(m['code'] + '.'):
                # «5.6. Las universidades que necesitamos» heads a part of the chapter, as a section does.
                block = m['block']
                title = body.rstrip(' :')
                sid = f'{block}.{sum(1 for b, _ in col.sections if b == block) + 1}'
                col.sections[(block, title)] = sid
                for later in col.measures:
                    if later['code'].startswith(m['code'] + '.') or later['code'].startswith(m['code'] + '·'):
                        later['section'] = sid
            continue
        kept.append(m)
    col.measures = kept
    return col, ''


def html_text(fragment: str) -> str:
    import html as htmllib
    return re.sub(r'\s+', ' ', htmllib.unescape(re.sub(r'<[^>]+>', '', fragment))).strip()


def extract_cs_28a(_spec: dict) -> tuple[Collector, str]:
    """Cs, 28A 2019: the web page ciudadanos-cs.org/programa-electoral, in the Internet Archive.

    - Block: each part («I» to «XIV», `div.pre-titulo` and `div.titulo`).
    - Section: each `h3` («1. Defender la unidad de España…»), without its number.
    - Measure: each `ol > li`. Its `h4` holds the title in bold and the explanation in `span.p`.
    - Each `ul > li` after a measure is a point of that measure: a paragraph «– Title explanation».
    """
    page = (SOURCES / 'cs-28a-2019.html').read_text(encoding='utf-8', errors='replace')
    # After the last part, the page links to the easy-read version: it is not part of the program.
    page = page[:page.index('VERSIÓN DE LECTURA FÁCIL')]
    col = Collector()
    chunks = re.split(r'data-propuesta-key="parte-\d+"', page)[1:]
    expected = 0
    for chunk in chunks:
        part = html_text(re.search(r'class="titulo"[^>]*>(.*?)</div>', chunk, re.S).group(1))
        col.start_block(part)
        depth = 0
        for tag in re.finditer(r'<h3>(.*?)</h3>|<ol start="(\d+)">|<(/?)ul>|<li><h4>(.*?)</h4>', chunk, re.S):
            if tag.group(1) is not None:
                col.start_section(re.sub(r'^\d+\.\s*', '', html_text(tag.group(1))))
            elif tag.group(2) is not None:
                if int(tag.group(2)) != expected + 1:
                    raise SystemExit(f'Cs 28A: la lista empieza en {tag.group(2)} y se esperaba {expected + 1}')
            elif tag.group(3) is not None:
                depth += 1 if tag.group(3) == '' else -1
            else:
                inner = tag.group(4)
                split = re.split(r'<span class="p">', inner, maxsplit=1)
                title = html_text(split[0])
                body = html_text(split[1]) if len(split) > 1 else ''
                if depth > 0:
                    joined = title + ('' if re.match(r'^[,.;:)]', body) or not body else ' ') + body
                    col.add_line(f'– {joined}', new_paragraph=True)
                else:
                    m_punct = re.match(r'^([.,;:])\s*(.*)', body)
                    if m_punct:
                        title += m_punct.group(1)
                        body = m_punct.group(2)
                    expected += 1
                    col.start_measure(None, body, title=title, number=expected)
    return col, ''


CS_10N_ORANGE = 0xFA5000
CS_10N_BOLD = {'CIDFont+F1', 'CIDFont+F7'}


def extract_cs_10n(_spec: dict) -> tuple[Collector, str]:
    """Cs, 10N 2019: «Programa electoral Ciudadanos 10 de noviembre de 2019» (49 pages).

    - Block: each 20 pt orange heading («1. …» to «10. …»), without its number.
    - Section: each 16 pt orange heading («1.1. …»), without its number.
    - Measure: each 12 pt orange number («1.» to «250.»). The leading bold spans (`CIDFont+F1` / `CIDFont+F7`) are
      the title, and the regular spans (`CIDFont+F2` / `CIDFont+F6`) are the explanation.
    - Bullet items start with an orange square (`■`) and become paragraphs starting with «– ».
    """
    doc = fitz.open(SOURCES / 'cs-10n-2019.pdf')
    col = Collector()
    block_heading: list[str] = []
    section_heading: list[str] = []
    title_lines: list[str] = []
    in_title = False
    last_y: float | None = None

    def flush_title() -> None:
        if col.current is not None and title_lines:
            title = join_paragraph(title_lines)
            if col.current['paragraphs']:
                first_body = col.current['paragraphs'][0][0]
                m_punct = re.match(r'^([.,;:])\s*(.*)', first_body)
                if m_punct:
                    title += m_punct.group(1)
                    rest = m_punct.group(2)
                    if rest:
                        col.current['paragraphs'][0][0] = rest
                    else:
                        col.current['paragraphs'][0].pop(0)
                        if not col.current['paragraphs'][0]:
                            col.current['paragraphs'].pop(0)
            col.current['title'] = title
            title_lines.clear()

    for index, page in enumerate(doc):
        page_no = index + 1
        if page_no < 5:
            continue
        last_y = None
        for line in page_lines(page):
            y, size, color, text = line['y'], line['size'], line['color'], line['text'].strip()
            if y < 50 or y > 770 or not text or size >= 24:
                continue
            if size >= 19 and color == CS_10N_ORANGE:
                flush_title()
                if section_heading:
                    col.start_section(re.sub(r'^\d+\.\d+\.\s*', '', ' '.join(section_heading)))
                    section_heading = []
                block_heading.append(text)
                in_title = False
                last_y = None
                continue
            if 15 <= size <= 17 and color == CS_10N_ORANGE:
                flush_title()
                if block_heading:
                    col.start_block(re.sub(r'^\d+\.\s*', '', ' '.join(block_heading)))
                    block_heading = []
                section_heading.append(text)
                in_title = False
                last_y = None
                continue
            if block_heading:
                col.start_block(re.sub(r'^\d+\.\s*', '', ' '.join(block_heading)))
                block_heading = []
            if section_heading:
                col.start_section(re.sub(r'^\d+\.\d+\.\s*', '', ' '.join(section_heading)))
                section_heading = []

            first = line['spans'][0]
            m_num = (re.fullmatch(r'(\d{1,3})\.?', first['text'].strip())
                     if first['color'] == CS_10N_ORANGE and abs(first['size'] - 12) < 0.6 else None)
            if m_num:
                flush_title()
                title_spans, body_spans = [], []
                in_title = True
                for span in line['spans'][1:]:
                    if in_title and span['font'] in CS_10N_BOLD and span['color'] == 0:
                        title_spans.append(span)
                    else:
                        in_title = False
                        body_spans.append(span)
                first_body = spans_text(body_spans).strip() if body_spans else ''
                col.start_measure(page_no, first_body, number=int(m_num.group(1)))
                if title_spans:
                    title_lines.append(spans_text(title_spans).strip())
                last_y = y
                continue

            if col.current is None:
                continue

            if first['color'] == CS_10N_ORANGE and first['text'].strip().startswith('■'):
                in_title = False
                rest = spans_text(line['spans'][1:]).strip()
                col.add_line(f'– {rest}', new_paragraph=True)
                last_y = y
                continue

            gap = last_y is not None and (y - last_y > 20)
            if in_title:
                title_spans, body_spans = [], []
                for span in line['spans']:
                    if in_title and span['font'] in CS_10N_BOLD and span['color'] == 0:
                        title_spans.append(span)
                    else:
                        in_title = False
                        body_spans.append(span)
                if title_spans:
                    title_lines.append(spans_text(title_spans).strip())
                if body_spans:
                    col.add_line(spans_text(body_spans).strip(), new_paragraph=True)
            else:
                col.add_line(text, new_paragraph=gap)
            last_y = y

    flush_title()
    return col, ''


def presentation_text(pdf: Path, pages: list[int], limit: int = 900, skip: int = 0) -> str:
    """A literal piece of the introduction of a program: the body text of `pages`, cut at the end of a sentence."""
    doc = fitz.open(pdf)
    # Only the lines of text: a heading in capitals has no lower-case letter.
    text = ' '.join(join_paragraph([l for l in doc[p - 1].get_text().split('\n') if re.search('[a-záéíóúñ]', l)])
                    for p in pages)
    text = re.sub(r'\s+', ' ', text).strip()
    # The number of a paragraph («1. Vivimos…», «2. Las socialistas…») is not part of the text.
    text = re.sub(r'(?:^|(?<=[.:] ))\d{1,2}\.\s+(?=[A-ZÁÉÍÓÚÑ¿«“])', '', text)
    sentences =re.split(r'(?<=[.!?])\s+(?=[A-ZÁÉÍÓÚÑ¿«“])', text)[skip:]
    out = ''
    for sentence in sentences:
        if len(out) + len(sentence) > limit and out:
            break
        out = f'{out} {sentence}'.strip()
    return out


ARCHIVE = 'https://web.archive.org/web/{}/{}'

PROGRAMS: dict[str, dict] = {
    'pp-26j': {
        'extract': extract_pp_26j, 'election': 'repeticiones/2016', 'id': 'pp',
        'source': SOURCES / 'pp-26j-2016.pdf',
        'programa': 'Seguir avanzando 2016-2020',
        'subtitulo': 'Programa electoral para las elecciones generales de 2016',
        'elecciones': 'Elecciones generales · 26 de junio de 2016',
        'pdf': '/repeticiones/2016/generales/programas/pp-seguir-avanzando-2016.pdf',
        'fuentePdf': ARCHIVE.format('2017', 'http://www.pp.es/sites/default/files/documentos/programa-electoral-elecciones-generales-2016.pdf'),
        'paginas': 223, 'fechaPdf': '2016-06-07',
        'presentacion': {'pages': [4, 5], 'skip': 0},
        'observaciones': [
            'El PP publicaba el programa en pp.es, que ya no lo sirve: el enlace va a la copia del Internet Archive. '
            'El PDF de este sitio es la copia del archivo del CIES (ISCTE, Lisboa), con la misma fecha (7 de junio de 2016).',
            'Cada capítulo numera sus medidas desde el 1. Aquí se numeran del 1 al 754 en el orden del documento.',
            'El capítulo «Financiación autonómica» repite el número 3 y el de ETA escribe 17 por 7: son dos medidas distintas.',
        ],
        'categories': {
            'Empleos para el bienestar de los españoles': 'empleo',
            'Reformas para la competitividad y el crecimiento. Emprendedores, PYMES y autónomos, fundamentales para el desarrollo de nuestro bienestar': 'innovacion',
            'Internacionalización y comercio exterior, claves del modelo económico español': 'innovacion',
            'Impulsar la economía y sociedad digital': 'innovacion',
            'Energía accesible y sostenible': 'energia',
            'Financiación para el crecimiento y estabilidad para el ahorro': 'innovacion',
            'Una industria competitiva e innovadora': 'innovacion',
            'Un sector turístico líder en el mundo': 'innovacion',
            'Un sector agroalimentario con futuro y proyección internacional': 'rural',
            'Un sector pesquero sostenible, competitivo, generador de empleo y riqueza': 'rural',
            'Una estrategia para proteger nuestro medio ambiente': 'energia',
            'Infraestructuras, transporte y vivienda al servicio del ciudadano': 'infraestructuras',
            'El euro, catalizador de nuestro proyecto común': 'exterior',
            'Fiscalidad: apoyando a las familias y orientada al crecimiento': 'fiscalidad',
            'Financiación autonómica: garantía de la oferta de servicios para los ciudadanos': 'territorio',
            'La familia, el centro de nuestra sociedad': 'familia',
            'Mejorando nuestro sistema sanitario': 'sanidad',
            'Nuestros mayores: el valor de la experiencia con pensiones garantizadas': 'social',
            'Por la plena igualdad': 'social',
            'Un compromiso con la discapacidad': 'social',
            'Combatir la exclusión social': 'social',
            'Reivindicar la política, combatir la corrupción': 'democracia',
            'Unidad de España y Constitución: la reforma institucional': 'territorio',
            'Los principios de la democracia en el final del terrorismo de ETA': 'identidad',
            'La amenaza del terrorismo yihadista': 'seguridad',
            'Una Administración más eficaz': 'administracion',
            'Justicia ágil y de calidad al servicio de la libertad': 'justicia',
            'Garantizar la seguridad': 'seguridad',
            'Una juventud preparada y con oportunidades': 'educacion',
            'Innovación para una economía competitiva y avanzada': 'innovacion',
            'Cultura de vanguardia': 'identidad',
            'Deporte, el mejor escaparate y motor para una sociedad mejor': 'identidad',
            'España, más fuerte en Europa': 'exterior',
            'Una España moderna y con impacto en un mundo global': 'exterior',
            'Nuevas soluciones para nuevos retos: defensa y seguridad': 'defensa',
        },
    },
    'pp-28a': {
        'extract': extract_pp_28a, 'election': '2019', 'id': 'pp',
        'source': SOURCES / 'pp-28a-2019.pdf',
        'programa': 'Centrados en tu futuro',
        'subtitulo': 'Programa electoral para las elecciones generales, autonómicas y municipales de 2019',
        'elecciones': 'Elecciones generales · 28 de abril de 2019',
        'pdf': '/2019/generales/programas/pp-centrados-en-tu-futuro-2019.pdf',
        'fuentePdf': ARCHIVE.format('20190423134820', 'http://www.pp.es/sites/default/files/documentos/programa-electoral-elecciones-generales-2019.pdf'),
        'paginas': 102, 'fechaPdf': '2019-04-08',
        'presentacion': {'pages': [6, 7], 'skip': 0},
        'observaciones': [
            'Un solo programa para las elecciones generales, autonómicas y municipales de 2019, con 500 medidas '
            'numeradas en diez objetivos. El PP lo publicó en pp.es el 8 de abril de 2019; el enlace va a la copia del '
            'Internet Archive, porque pp.es ya no lo sirve.',
        ],
        'categories': {
            'Comprometidos con el fortalecimiento de la Nación': 'identidad',
            'Una revolución fiscal para el crecimiento económico y la competitividad': 'fiscalidad',
            'Por una economía moderna y avanzada': 'innovacion',
            'I+D+i': 'innovacion',
            'Autónomos': 'empleo',
            'Empleo': 'empleo',
            'Comercio': 'innovacion',
            'Turismo': 'innovacion',
            'Por una educación de calidad y en libertad': 'educacion',
            'Universidades': 'educacion',
            'Deporte': 'educacion',
            'Sanidad': 'sanidad',
            'Consumo': 'social',
            'Dependencia': 'social',
            'Mayores': 'social',
            'Pensiones': 'social',
            'Familia': 'familia',
            'Discapacidad': 'social',
            'Servicios sociales': 'social',
            'Igualdad': 'social',
            'Violencia de género': 'seguridad',
            'Infancia y juventud': 'familia',
            'Animales de compañía': 'social',
            'Movilidad': 'infraestructuras',
            'Infraestructuras': 'infraestructuras',
            'Vivienda y urbanismo': 'vivienda',
            'Cultura': 'identidad',
            'Energía y cambio climático': 'energia',
            'Medio ambiente': 'energia',
            'Agricultura, ganadería y pesca': 'rural',
            'Agua': 'territorio',
            'Medio rural': 'rural',
            'Justicia': 'justicia',
            'Función pública': 'administracion',
            'Transparencia y regeneración': 'democracia',
            'Retos globales de una sociedad abierta': 'seguridad',
            'Terrorismo': 'seguridad',
            'Inmigración': 'inmigracion',
            'Lucha contra la ocupación de viviendas': 'vivienda',
            'Lucha contra el comercio ilegal': 'seguridad',
            'Lucha contra la explotación sexual': 'seguridad',
            'Seguridad vial': 'seguridad',
            'Seguridad y emergencias': 'emergencias',
            'Acción exterior': 'exterior',
            'Unión Europea': 'exterior',
            'Defensa': 'defensa',
            'Cooperación': 'exterior',
            'Emigración': 'exterior',
        },
    },
    'psoe-28a': {
        'extract': extract_psoe_28a, 'election': '2019', 'id': 'psoe',
        'source': SOURCES / 'psoe-28a-2019.pdf',
        'programa': 'Programa electoral 2019',
        'subtitulo': 'Programa electoral para las elecciones generales del 28 de abril de 2019',
        'elecciones': 'Elecciones generales · 28 de abril de 2019',
        'pdf': '/2019/generales/programas/psoe-programa-electoral-2019.pdf',
        'fuentePdf': ARCHIVE.format('20190417002326', 'https://www.psoe.es/media-content/2019/04/PSOE-programa-electoral-elecciones-generales-28-de-abril-de-2019.pdf'),
        'paginas': 152, 'fechaPdf': '2019-04-15',
        'presentacion': {'pages': [8], 'skip': 0},
        'unidadMedida': 'punto', 'unidadMedidas': 'puntos',
        'observaciones': [
            'El PSOE publicó el programa en psoe.es el 15 de abril de 2019; el enlace va a la copia del Internet Archive. '
            'Cada página del PDF tiene dos páginas impresas: el número de página es el del PDF.',
            'El programa no tiene medidas numeradas, sino puntos numerados por capítulo («1.14.», «5.6.1.»). Aquí cada punto '
            'numerado es una unidad, y también cada apartado «1)», «2)»… de un punto. Algunos puntos describen la situación '
            'o lo que hizo el Gobierno de Pedro Sánchez, no una propuesta: el texto es el del programa.',
            'La introducción («Proyectando hacia el futuro nuestro compromiso con España») y la Agenda 2030 no tienen puntos '
            'numerados y no están en la lista. El programa salta los números 2.42, 3.21, 3.56, 3.57, 4.48 y 4.50.',
        ],
        'categories': {
            'Una política económica proactiva y una fiscalidad más justa para reducir las desigualdades': 'fiscalidad',
            'Por un empleo digno': 'empleo',
            'Transición ecológica para garantizar una prosperidad duradera: hacia un nuevo contrato social': 'energia',
            'Una ambición renovada': 'social',
            'La educación: una prioridad inaplazable': 'educacion',
            'Una formación profesional para el futuro: aprender a aprender': 'educacion',
            'Una sanidad a la vanguardia que proteja a la ciudadanía y cuide de sus profesionales': 'sanidad',
            'Abordar preventivamente todo tipo de adicciones': 'sanidad',
            'Reforzar los servicios sociales como cuarto pilar del Estado del bienestar y consolidar la atención a la dependencia': 'social',
            'Garantizando pensiones dignas y mayor protección social': 'social',
            'Una robusta red de protección social, más allá de los cuatro pilares del Estado de bienestar': 'social',
            'Lo urgente: la erradicación de la pobreza': 'social',
            'Necesitamos una legislatura de la infancia': 'familia',
            'Una juventud plena, emancipada e independiente': 'empleo',
            'Aumentar la autonomía y calidad de vida de las personas mayores': 'social',
            'Nuevos modelos de familia, nueva Ley de familias': 'familia',
            'Avanzando en una mayor protección de los consumidores en una sociedad más responsable': 'social',
            'La cultura, una política de Estado': 'identidad',
            'El deporte que queremos': 'educacion',
            'El modelo territorial': 'territorio',
            'La creciente digitalización de nuestra sociedad': 'innovacion',
            'Revertir la despoblación, el envejecimiento y la ausencia de oportunidades en el medio rural': 'rural',
            'La necesaria regeneración de nuestra democracia': 'democracia',
            'Justicia y seguridad para ser más libres': 'justicia',
            'Un país con memoria histórica': 'democracia',
            'El reto de la inmigración': 'inmigracion',
            'Las ciudades autónomas de Ceuta y Melilla': 'territorio',
            'Hacia un nuevo modelo económico': 'innovacion',
            'Apostando por la ciencia': 'innovacion',
            'Las universidades que necesitamos: nuestras propuestas': 'educacion',
            'La innovación y la transferencia de conocimiento a la sociedad': 'innovacion',
            'Hacia una España Emprendedora, digital y conectada': 'innovacion',
            'Avanzando en la igualdad efectiva entre mujeres y hombres': 'social',
            'La España diversa': 'social',
            'España, más activa en el mundo, con Gobierno socialista': 'exterior',
        },
    },
    'cs-28a': {
        'extract': extract_cs_28a, 'election': '2019', 'id': 'cs',
        'source': SOURCES / 'cs-28a-2019.html',
        'programa': 'Programa electoral 2019',
        'subtitulo': 'Programa electoral para las elecciones generales del 28 de abril de 2019',
        'elecciones': 'Elecciones generales · 28 de abril de 2019',
        'tipoDocumento': 'web',
        'pdf': ARCHIVE.format('20190420', 'https://www.ciudadanos-cs.org/programa-electoral'),
        'presentacion': None,
        'explicit_titles': True,
        'observaciones': [
            'Ciudadanos publicó el programa como página web (ciudadanos-cs.org/programa-electoral), sin PDF. El enlace '
            'va a la copia del Internet Archive del 20 de abril de 2019; el partido ya no publica esa página.',
            'El programa tiene 175 medidas numeradas en 14 partes. El título de cada medida es la frase en negrita de la '
            'web, y el texto es su explicación. Los puntos de una lista dentro de una medida son parte de esa medida.',
            'La página no tiene un texto de presentación.',
        ],
        'categories': {
            'Defender la unidad de España y garantizar la igualdad de derechos de todos los ciudadanos': 'identidad',
            'Actualizar la Constitución para garantizar la igualdad': 'democracia',
            'Una Ley Electoral más justa e igualitaria': 'democracia',
            'Una financiación autonómica más justa y transparente': 'territorio',
            'Luchar contra la corrupción, proteger a los denunciantes y acabar con los privilegios políticos': 'democracia',
            'Acabaremos con los enchufes y el ‘capitalismo de amiguetes’ del bipartidismo': 'democracia',
            'Por una Justicia independiente, ágil, moderna y eficaz': 'justicia',
            'Lucharemos contra el fraude y la evasión fiscal': 'fiscalidad',
            'Un alivio fiscal para la clase media trabajadora': 'fiscalidad',
            'Cero papeleo: reduciremos la burocracia y simplificaremos la regulación': 'administracion',
            'Eliminaremos los chiringuitos del bipartidismo': 'administracion',
            'Apostar por la innovación y la investigación para que el próximo gigante tecnológico pueda ser español': 'innovacion',
            'Somos el partido de los autónomos y los emprendedores': 'empleo',
            'Revolucionaremos la formación y acabaremos con los contratos basura': 'empleo',
            'Una educación que promueva el talento y garantice la igualdad de oportunidades': 'educacion',
            'Universidades: excelencia y rendición de cuentas': 'educacion',
            'Un turismo innovador para que España siga siendo referencia mundial': 'innovacion',
            'Cuidar nuestra cultura y proteger a nuestros creadores': 'identidad',
            'Un deporte que inculque valores y una vida sana': 'educacion',
            'Haremos de España el mejor país del mundo para formar una familia': 'familia',
            'Acabar con la discriminación y la violencia para construir una sociedad más justa': 'social',
            'Garantizaremos la igualdad en el acceso a la Sanidad de todos los españoles en todo el territorio nacional': 'sanidad',
            'Más transparencia, innovación y gestión profesional para acabar con las listas de espera': 'sanidad',
            'Reforzaremos la prevención y la salud pública para mejorar la calidad de vida de todos los españoles': 'sanidad',
            'Garantizaremos unas pensiones dignas y unos servicios sociales que no dejen a nadie atrás': 'social',
            'Autonomía personal y accesibilidad universal: atención a la dependencia y la discapacidad': 'social',
            'Una mayor protección y bienestar para los animales como muestra de una sociedad más humana': 'social',
            'Innovación y competitividad para hacer frente al cambio climático': 'energia',
            'Promover un mejor aprovechamiento de los recursos': 'energia',
            'Nuestros compromisos': 'rural',
            'Impulsar un desarrollo rural y pesquero sostenibles': 'rural',
            'Unas infraestructuras dignas y para todos': 'infraestructuras',
            'Facilitaremos el acceso a un alquiler asequible': 'vivienda',
            'Movilidad más sostenible para un aire más limpio': 'infraestructuras',
            'Reconocer el trabajo de quienes se dejan la piel por la seguridad de todos': 'seguridad',
            'Ningún crimen impune': 'justicia',
            'Defender la memoria de las víctimas del terrorismo': 'seguridad',
            'Promover una inmigración regular y ordenada': 'inmigracion',
            'Una política de Defensa y Seguridad Nacional que nos permita hacer frente a las nuevas amenazas globales': 'defensa',
            'Reforzar la posición de España en el mundo': 'exterior',
            'Ampliar el alcance de nuestra acción exterior': 'exterior',
        },
    },
    'cs-10n': {
        'extract': extract_cs_10n, 'election': 'repeticiones/2019', 'id': 'cs',
        'source': SOURCES / 'cs-10n-2019.pdf',
        'programa': 'Un gran acuerdo nacional para poner España en marcha',
        'subtitulo': 'Programa electoral para las elecciones generales del 10 de noviembre de 2019',
        'elecciones': 'Elecciones generales · 10 de noviembre de 2019',
        'pdf': '/repeticiones/2019/generales/programas/cs-programa-10n-2019.pdf',
        'paginas': 49, 'fechaPdf': '2019-10-23',
        'presentacion': None,
        'explicit_titles': True,
        'observaciones': [
            'Programa electoral de Ciudadanos para las elecciones generales del 10 de noviembre de 2019, con 250 '
            'medidas numeradas en diez bloques. El título de cada medida es la frase en negrita del documento, y el '
            'texto es su explicación.',
            'El PDF no tiene un texto de presentación.',
        ],
        'categories': {
            'Un país sin niños es un país sin futuro: aumentar la natalidad y apoyar a las familias': 'familia',
            'Apuesta firme por la conciliación familiar': 'familia',
            'Una sociedad plural, diversa y con igualdad de derechos': 'social',
            'Barrios seguros para que ninguna familia viva con miedo': 'seguridad',
            'Nuestras mascotas: un miembro más de la familia': 'social',
            'Un Sistema Educativo y no 17': 'educacion',
            'Una educación que garantice la igualdad de oportunidades y promueva el talento': 'educacion',
            'Universidades: fomentar la excelencia y acabar con los privilegios de los políticos': 'educacion',
            'Deporte para crecer en valores': 'educacion',
            'Tarjeta Sanitaria Única en toda España y mismos servicios para todos': 'sanidad',
            'Acabar con las listas de espera': 'sanidad',
            'Reforzar la prevención y la salud pública para mejorar la calidad de vida de todos los españoles': 'sanidad',
            'Más autonomía personal y mejor calidad de vida: atención a la dependencia y la discapacidad': 'social',
            'Llenar la ‘España vaciada’ de oportunidades de futuro': 'rural',
            'Promover unos sectores agroalimentario y pesquero cada vez más competitivos y más sostenibles': 'rural',
            'Luchar contra el cambio climático y cuidar nuestros recursos naturales': 'energia',
            'Más infraestructuras para movernos mejor y tener las mismas oportunidades': 'infraestructuras',
            'Luchar contra la corrupción, proteger a los denunciantes y acabar con los privilegios de los políticos': 'democracia',
            'Acabaremos con los enchufes y el ‘capitalismo de amiguetes’ del bipartidismo': 'democracia',
            'Reformas para fortalecer nuestras instituciones contra la amenaza del populismo': 'democracia',
            'Una Justicia independiente, ágil, moderna y eficaz': 'justicia',
            'Un alivio fiscal para las familias': 'fiscalidad',
            'Somos el partido de los autónomos y emprendedores': 'empleo',
            'Mejorar la competitividad de las empresas españolas': 'innovacion',
            'Combatir el fraude y la evasión fiscal': 'fiscalidad',
            'Apostar por la I+D+i para conseguir que el próximo gigante tecnológico sea español': 'innovacion',
            'Un turismo innovador y competitivo para que España siga siendo referencia mundial': 'innovacion',
            'Apostar por nuestra cultura y nuestros creadores': 'identidad',
            'Garantizar unas pensiones dignas ahora y en el futuro': 'social',
            'Una vida más fácil para nuestros mayores': 'social',
            'Acabar con los contratos basura: todos los contratos serán indefinidos': 'empleo',
            'Mejorar el futuro y las oportunidades de los jóvenes': 'empleo',
            'Acceder a una vivienda digna y asequible': 'vivienda',
            'Una Ley Electoral más justa e igualitaria': 'democracia',
            'Un sistema de financiación autonómica sin privilegios': 'territorio',
            'Una Constitución actualizada para el siglo XXI': 'democracia',
            'Defender la unidad de España y garantizar la igualdad de derechos de todos los ciudadanos': 'identidad',
            'Defender la memoria de las víctimas del terrorismo': 'seguridad',
            'Reconocer el trabajo de quienes se dejan la piel por la seguridad de todos': 'seguridad',
            'Una política de Defensa y Seguridad Nacional capaz de hacer frente a las nuevas amenazas globales': 'defensa',
            'Una inmigración regular y ordenada': 'inmigracion',
            'Europa, el mejor lugar para defender los intereses de España en un mundo global': 'exterior',
        },
    },
}


def publish_pdf(spec: dict) -> None:
    """The PDF of the site: the source, optimized when it weighs more than 3 MB."""
    source = spec.get('source')
    if not source or not str(source).endswith('.pdf'):
        return
    target = ROOT / 'public' / spec['pdf'].lstrip('/')
    if target.exists():
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    if source.stat().st_size > 3_000_000:
        import subprocess  # noqa: PLC0415
        subprocess.run([sys.executable, str(ROOT / 'scripts' / 'optimize_pdf.py'), str(source), str(target)], check=True)
    else:
        target.write_bytes(source.read_bytes())
    print(f'   PDF {source.stat().st_size / 1e6:.1f} MB -> {target.stat().st_size / 1e6:.1f} MB')


def debug_dump(path: Path, doc: dict) -> None:
    with path.open('w', encoding='utf-8') as out:
        for m in doc['medidas']:
            out.write(f"#{m['n']} b{m['bloque']} {m['seccion']} p{m.get('pagina', '-')} [{m['categoria']}] {m['titulo']}\n{m['texto']}\n\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('programs', nargs='*')
    parser.add_argument('--estructura', action='store_true')
    parser.add_argument('--depurar')
    args = parser.parse_args()
    keys = args.programs or list(PROGRAMS)
    for key in keys:
        spec = PROGRAMS[key]
        col, presentation = spec['extract'](spec)
        if args.estructura:
            counts = Counter(m['section'] for m in col.measures)
            print(f'== {key}: {len(col.measures)} medidas, {len(col.blocks)} bloques, {len(col.sections)} secciones')
            for (b, t), sid in col.sections.items():
                numbers = [m['number'] for m in col.measures if m['section'] == sid and m['number'] is not None]
                gaps = [n for n in range(1, max(numbers, default=0) + 1) if n not in numbers]
                extra = [n for n, c in Counter(numbers).items() if c > 1]
                print(f'  {sid:6} {counts[sid]:4}  {t[:90]}' + (f'  FALTAN {gaps}' if gaps else '') + (f'  REPETIDOS {extra}' if extra else ''))
            continue
        measures = build_measures(col, spec['categories'], explicit_titles=spec.get('explicit_titles', False))
        if not presentation and spec.get('presentacion'):
            pres = spec['presentacion']
            presentation = presentation_text(spec['source'], pres['pages'], skip=pres.get('skip', 0))
        doc = write_program(spec, col, measures, presentation)
        path = ROOT / 'src' / 'data' / spec['election'] / 'generales' / 'programas' / f"{spec['id']}.json"
        path.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        publish_pdf(spec)
        cats = Counter(m['categoria'] for m in measures)
        print(f'{key}: {len(measures)} medidas, {len(col.blocks)} bloques, {len(col.sections)} secciones -> {path.relative_to(ROOT)}')
        print('   ' + ', '.join(f'{c} {n}' for c, n in cats.most_common()))
        if args.depurar:
            debug_dump(Path(args.depurar.replace('{}', key)), doc)


if __name__ == '__main__':
    main()
