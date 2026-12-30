"""A configurable extractor for programs whose proposals have a visible mark (a number or a bullet).

Each program gives these functions over a row {'x','y','font','size','text','column','page'}:

- `heading(row)` -> ('block' | 'section' | 'more' | 'skip', title) or None. 'more' continues the last title.
  'ignore' (a running header) changes nothing. `follows` can also return None to pass over a row.
  'skip' ends the current proposal and stops the capture until the next heading or `resume`.
- `mark(row)` -> the text after the mark that starts a proposal, or None.
- `follows(row, first)` -> whether the row continues the proposal that started in the row `first`.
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

sys.path.insert(0, __file__.rsplit('scripts', 1)[0] + 'scripts')
from regional_build import build, run, split_title  # noqa: E402
from regional_numbered import open_pdf, page_rows  # noqa: E402
from regional_programs_lib import Text  # noqa: E402


def sentence(title, nouns=()):
    """A title in capitals to sentence case."""
    title = re.sub(r'([^\W\d])- (?=[a-zà-ÿ])', r'\1', title.strip())
    if title != title.upper():
        return title[:1].upper() + title[1:]
    title = title.capitalize()
    for noun in nouns:
        title = re.sub(rf'\b{noun.lower()}\b', noun, title)
    return title


def category_of(title, keywords, default):
    return next((c for k, c in keywords if re.search(k, title, re.I)), default)


def extract(config, path):
    doc = open_pdf(path)
    blocks, sections, measures = [], [], []
    state = {'body': None, 'first': None, 'last': None, 'capture': True}
    first_page, last_page = config.get('pages', (1, len(doc)))
    if 'first_block' in config:
        # The divider of the first block has no text in the PDF.
        blocks.append({'title': config['first_block'], 'page': first_page})
    for index in range(first_page - 1, last_page):
        rows = page_rows(doc[index], config.get('top', 40), config.get('bottom', 800),
                         columns=config.get('columns', 1))
        for row in rows:
            row['page'] = index + 1
            heading = config['heading'](row)
            if heading and heading[0] == 'ignore':
                continue
            if heading:
                kind, title = heading
                state['body'] = None
                if kind == 'block':
                    blocks.append({'title': title, 'page': index + 1})
                    state.update(last=blocks[-1], capture=True)
                elif kind == 'section':
                    if not blocks:
                        blocks.append({'title': title, 'page': index + 1})
                    sections.append({'block': len(blocks) - 1, 'title': title, 'page': index + 1})
                    state.update(last=sections[-1], capture=True)
                elif kind == 'more' and state['last'] is not None:
                    state['last']['title'] += ' ' + title
                elif kind == 'skip':
                    state.update(capture=False, last=None)
                elif kind == 'resume':
                    state.update(capture=True, last=None)
                continue
            state['last'] = None
            if not state['capture']:
                continue
            text = config['mark'](row)
            if text is not None and blocks:
                if not sections or sections[-1]['block'] != len(blocks) - 1:
                    sections.append({'block': len(blocks) - 1, 'title': blocks[-1]['title'], 'page': index + 1})
                state['body'] = Text()
                state['first'] = row
                if text:
                    state['body'].add(text)
                measures.append({'section': len(sections) - 1, 'page': index + 1, 'body': state['body']})
            elif state['body'] is not None:
                follows = config['follows'](row, state['first'])
                if follows is None:
                    continue
                if follows:
                    # A letter «o» is a bullet only before a space and a capital: it is also a word and the start of one.
                    point = re.match(r'^(?:[•·\-–▪◦]\s*|o\s+(?=[A-ZÁÉÍÓÚÑ¿]))(.+)', row['text'])
                    if point:
                        state['body'].cut()
                        state['body'].add('– ' + point.group(1))
                    else:
                        state['body'].add(row['text'])
                else:
                    state['body'] = None
    for item in measures:
        item['title'], item['text'] = split_title(item.pop('body').value())
    measures = [m for m in measures if m['title']]
    return doc, blocks, sections, measures


def main(config):
    doc, blocks, sections, measures = extract(config, sys.argv[1])
    nouns = config.get('nouns', ())
    keywords = config['keywords']
    for block in blocks:
        block['title'] = sentence(block['title'], nouns)
        block['category'] = category_of(block['title'], keywords, config.get('default', 'social'))
    for section in sections:
        section['title'] = sentence(section['title'], nouns)
        section['category'] = (config['category'](section) if 'category' in config
                               else category_of(section['title'], keywords, blocks[section['block']]['category']))
    presentation = Text()
    for number in config.get('presentation', ()):
        for row in page_rows(doc[number - 1], config.get('top', 40), config.get('bottom', 800),
                             columns=config.get('columns', 1)):
            if row['size'] <= config.get('body_size', 12):
                presentation.add(row['text'])
    head = {**config['head'], 'paginas': len(doc)}
    head['presentacion'] = {'titulo': config.get('presentation_title', head['programa']), 'texto': presentation.value()}
    program = build(head, blocks, sections, measures, config['territories'], config.get('figures', ()),
                    config.get('deadlines', ()), config.get('repeals', ()),
                    config['overrides'](measures, sections) if 'overrides' in config else None)
    run(program, sys.argv)
