"""Ciudadanos, generales of 20 December 2015: from the OCR of the official PDF to the program JSON.

The PDF draws the text as images (338 pages), so there is no text to extract. The steps:

    python scripts/extract_cs_2015.py PDF --render            # pages in gray at 200, 300 and 400 dpi
    powershell -File scripts/ocr_pages.ps1 .cache/2015/cs-ocr/d200   # and d300, d400
    python scripts/extract_cs_2015.py PDF [--depurar FILE]    # writes the program JSON

The three readings vote word by word. The OCR often reads «a» as «o» («poro» for «para»): the shape of
each letter in the image corrects it (`ocr_glyphs.py`), and the words of the other programs correct the rest. A measure is a «Propuesta N.», a point of a list, or a part with no list
that says what the party will do. The colour of the ink (orange) marks the headings.
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import collections
import difflib
import json
import re
import sys
from pathlib import Path

import fitz

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_pacma import COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias, frase, frase_con  # noqa: E402
from ocr_glyphs import Glyphs  # noqa: E402

ROOT = Path(__file__).resolve().parents[5]
CACHE = ROOT / '.cache' / '2015' / 'cs-ocr'
OUT = ROOT / 'src' / 'data' / '2015' / 'generales' / 'programas' / 'cs.json'
DPIS = (300, 200, 400)
SOURCE = ('https://web.archive.org/web/20151202151928id_/https://www.ciudadanos-cs.org/var/public/sections/'
          'page-programa-electoral-20d/programa-electoral.pdf?__v=147_0')

# (first PDF page, title, category of the chapter)
CHAPTERS = [
    (4, 'Regeneración democrática e institucional', 'democracia'),
    (22, 'Economía y empleo para devolver a España su futuro', 'empleo'),
    (113, 'Un pacto nacional por la educación', 'educacion'),
    (148, 'Política científica', 'innovacion'),
    (162, 'Nuestro sistema sanitario', 'sanidad'),
    (177, 'Políticas sociales. Dignidad sin exclusión', 'social'),
    (197, 'Políticas de igualdad y de conciliación entre vida personal y laboral', 'social'),
    (210, 'La Administración al servicio del buen gobierno', 'democracia'),
    (233, 'Justicia', 'justicia'),
    (244, 'La cultura, columna vertebral de un país', 'identidad'),
    (255, 'Política deportiva', 'identidad'),
    (259, 'El cambio en política internacional', 'exterior'),
    (281, 'Infraestructuras, transporte, vivienda y urbanismo', 'infraestructuras'),
    (300, 'La energía, fuente de competitividad y desarrollo', 'energia'),
    (311, 'Medio ambiente: un capital y un legado', 'energia'),
    (324, 'Programa de Interior', 'seguridad'),
    (331, 'Una nueva política de seguridad y defensa para España', 'defensa'),
]

# Parts of a chapter with another category: (first page, last page, category).
PAGE_CATEGORIES = [
    (12, 15, 'territorio'), (8, 9, 'justicia'), (16, 17, 'territorio'), (15, 15, 'exterior'),
    (41, 52, 'innovacion'), (59, 63, 'innovacion'), (64, 80, 'rural'), (81, 81, 'infraestructuras'),
    (82, 83, 'energia'), (84, 88, 'rural'), (89, 103, 'fiscalidad'), (104, 105, 'administracion'),
    (106, 112, 'fiscalidad'), (177, 178, 'familia'), (180, 180, 'familia'), (193, 196, 'inmigracion'),
    (204, 206, 'seguridad'), (207, 209, 'familia'), (220, 224, 'administracion'), (225, 232, 'innovacion'),
    (293, 299, 'vivienda'), (318, 318, 'infraestructuras'), (320, 322, 'rural'),
]

# Headings under which the lists describe a problem and do not propose anything.
DIAGNOSIS = re.compile(r'^¿Por qué|fracaso de un modelo|necesidad de un Pacto|^Nuestra visión$|ineficiente', re.I)
COMMITMENT = re.compile(r'\b\w{3,}(?:aremos|eremos|iremos)\b|\b(?:haremos|propon\w+|proponemos|apostamos|queremos|defendemos|descartamos|rechazamos)\b'
                        r'|\b(?:somos partidarios|pensamos que|creemos que|ha de ser)\b'
                        r'|\bse (?:creará|reformará|establecerá|suprimirá|modificará|regulará|impulsará)n?\b', re.I)
WISH = re.compile(r'\b(?:hay que|debe\w*|sería deseable|es necesario|se \w+(?:ará|erá|irá)n?)\b', re.I)
NUMBER_TOKEN = re.compile(r'^(?:\d{1,2}(?:\.\d){0,3}\.?-?|[ivxl]{1,5}[.)]|[a-zA-Z][.)]|[IVXL]{1,5}\.?|[|>•▪·o]\.?)$', re.I)
PROPOSAL = re.compile(r'^Propuest[ao]\s*(\d{1,3})\s*[.:\-]?\s*(.*)$')
BULLET_TEXT = re.compile(r'^\s*[>»•▪·➢]\s*')

FIXED = [
    (r'\bEI\b', 'El'), (r'\beI\b', 'el'), (r'\bAI\b', 'Al'), (r'\baI\b', 'al'), (r'\bdeI\b', 'del'),
    (r'\bDeI\b', 'Del'), (r'\bI\+D\+1\b', 'I+D+i'), (r'\bporo\b', 'para'), (r'\bPoro\b', 'Para'),
    (r'\b10 (?=(?:que|cual|previsto|Mercantil|sea|posible|largo)\b)', 'lo '), (r'(?<=\d)C(?![\w\'])', ' €'),
    (r'\bo y 3 años', '0 y 3 años'), (r'\blas lo restantes', 'las 10 restantes'),
    (r'D[ao]remos o la etapa de [Oo] ', 'Daremos a la etapa de 0 '),
    (r'(?<=[a-z] )0(?= (?!a \d)[a-z])', 'o'),(r'\bmox\b', 'máx'), (r'\bhios\b', 'hijos'), (r'I ?\+ ?D ?\+ ?1\b', 'I+D+i'), (r'\s+([,.;:])', r'\1'), (r' {2,}', ' '),
]


# Key figures, chosen by reading the program and checked on the page image: (value, unit, text, literal proof).
FIGURES = [
    ('250.000', 'firmas', 'para una iniciativa legislativa popular, la mitad de las 500.000 de hoy', 'reducción a 250.000'),
    ('3 %', 'del PIB', 'objetivo de inversión pública y privada en I+D', 'hasta el 3% del PIB'),
    ('26', 'semanas', 'de baja por maternidad y paternidad, con 8 reservadas para cada progenitor', 'baja de 26 semanas'),
    ('18 y 7 %', 'de IVA', 'los dos tipos del impuesto que quedan en la reforma', '18% y 7%'),
    ('1 %', 'del salario', 'aportación de la empresa a una cuenta del trabajador como seguro contra el despido', 'de un 1% de su salario'),
    ('1', 'millón de euros', 'por hijo, exento en el impuesto de sucesiones en toda España', '1 millón de euros por hijo'),
]

NOTES = [
    'El PDF oficial dibuja todo el texto como imágenes. El texto de esta ficha sale de un reconocimiento óptico '
    'de caracteres (OCR) con corrección automática, y puede tener erratas: la cita vale tal como está en el PDF.',
    'El programa no numera sus medidas salvo en dos partes («Propuesta N.»). Aquí es una medida cada propuesta '
    'numerada y cada punto de una lista; en las partes sin listas, cada párrafo o apartado que pide una actuación. '
    'El título es la primera frase.',
    'El enlace va a la copia que el Internet Archive guardó el 2 de diciembre de 2015 del PDF de la web del partido, '
    'que ya no lo publica. El PDF ocupa 82 MB.',
    'Las categorías son una clasificación automática según la parte del programa en la que está cada medida; '
    'puede contener errores.',
]


def add_figures(measures):
    figures = []
    for value, unit, what, proof in FIGURES:
        measure = next((m for m in measures if proof in m['texto'] or proof in m['titulo']), None)
        if not measure:
            raise SystemExit(f'La cifra «{value}» no aparece: {proof}')
        quote = frase_con(measure['texto'], proof)
        measure['cifras'].append(quote)
        figures.append({'valor': value, 'unidad': unit, 'texto': what, 'contexto': proof, 'medida': measure['n']})
    return figures


def render(pdf):
    document = fitz.open(pdf)
    for dpi in DPIS:
        folder = CACHE / f'd{dpi}'
        folder.mkdir(parents=True, exist_ok=True)
        for number, page in enumerate(document, 1):
            page.get_pixmap(dpi=dpi, colorspace=fitz.csGRAY).save(folder / f'p{number:03d}.png')
        print(dpi, flush=True)


def read_ocr(dpi, page):
    return json.loads((CACHE / f'd{dpi}' / f'p{page:03d}.json').read_text(encoding='utf-8-sig'))


def rows(lines):
    """Joins the pieces that the OCR reads apart on one line."""
    out = []
    for line in sorted(lines, key=lambda a: (a['y0'] + a['y1'], a['x0'])):
        middle = (line['y0'] + line['y1']) / 2
        if out and abs(middle - out[-1]['middle']) < 20:
            out[-1]['pieces'].append(line)
        else:
            out.append({'middle': middle, 'pieces': [line]})
    for row in out:
        row['pieces'].sort(key=lambda a: a['x0'])
    return out


class Vocabulary:
    def __init__(self):
        self.words = collections.Counter()
        for path in ROOT.glob('src/data/**/generales/programas/*.json'):
            if path == OUT or path.name == 'cs.json' and '2015' in path.parts:
                continue
            for measure in json.loads(path.read_text(encoding='utf-8')).get('medidas', []):
                tokens = re.findall(r'[^\W\d_]+', f"{measure.get('titulo', '')}. {measure.get('texto', '')}".lower())
                self.words.update(tokens)

    def variants(self, word):
        """The words that differ by the confusions «o»/«a» and «o»/«ó»."""
        places = [i for i, c in enumerate(word) if c in 'oó'][:6]
        found = {word}
        for i in places:
            found |= {v[:i] + c + v[i + 1:] for v in list(found) for c in 'aá'}
        return found - {word}

    def correct(self, word):
        """Only a word that no other program has, when a variant of it is common."""
        low = word.lower()
        if ('o' not in low and 'ó' not in low) or self.words[low]:
            return word
        best = max(self.variants(low), key=lambda v: self.words[v], default=None)
        if not best or self.words[best] < 10:
            return word
        if word.isupper() and len(word) > 1:
            return best.upper()
        return best[:1].upper() + best[1:] if word[:1].isupper() else best

    def text(self, text):
        for pattern, replacement in FIXED:
            text = re.sub(pattern, replacement, text)
        return re.sub(r'[^\W\d_]+', lambda m: self.correct(m.group()), text)

    def pick(self, options):
        """The best of the readings of one word: the majority, then the known word."""
        count = collections.Counter(options)
        return max(count, key=lambda w: (count[w] >= 2, sum(self.words[t] for t in re.findall(r'[^\W\d_]+', w.lower())) > 2,
                                         count[w], -options.index(w)))


def vote(vocabulary, base, others):
    words = base.split()
    options = [[w] for w in words]
    for other in others:
        theirs = other.split()
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=words, b=theirs, autojunk=False).get_opcodes():
            if tag in ('equal', 'replace') and i2 - i1 == j2 - j1:
                for i, j in zip(range(i1, i2), range(j1, j2)):
                    options[i].append(theirs[j])
    return ' '.join(vocabulary.pick(o) for o in options)


def page_lines(vocabulary, glyphs, page):
    """The lines of one page at 300 dpi, with the voted text, the ink and the marker."""
    pixels = fitz.Pixmap(str(CACHE / 'd300' / f'p{page:03d}.png'))
    samples, width = pixels.samples, pixels.width

    def ink(x0, x1, y0, y1):
        values = []
        for y in range(max(y0, 0), min(y1, pixels.height), 2):
            values.extend(v for v in samples[y * width + max(x0, 0):y * width + min(x1, width)] if v < 210)
        return sorted(values)

    others = {dpi: rows([{**l, **{k: round(l[k] * 300 / dpi) for k in ('x0', 'x1', 'y0', 'y1')}} for l in read_ocr(dpi, page)])
              for dpi in DPIS[1:]}
    out, bottom = [], None
    for row in rows(read_ocr(300, page)):
        pieces = row['pieces']
        if pieces[0]['y0'] < 320 or pieces[0]['y0'] >= 3185:
            continue
        text_pieces = [p for p in pieces if not NUMBER_TOKEN.match(p['t'].strip())]
        marked = len(text_pieces) < len(pieces)
        if not text_pieces:
            out.append({'orphan': True, 'y': pieces[0]['y0']})
            continue
        base = ' '.join(p['t'] for p in text_pieces)
        alternatives = []
        for found in others.values():
            near = [r for r in found if abs(r['middle'] - row['middle']) < 18]
            if near:
                alternatives.append(' '.join(p['t'] for p in near[0]['pieces'] if not NUMBER_TOKEN.match(p['t'].strip())))
        main = max(text_pieces, key=lambda p: p['x1'] - p['x0'])
        values = ink(main['x0'], main['x1'], main['y0'], main['y1'])
        tone = values[len(values) // 4] if values else 0
        x = text_pieces[0]['x0']
        y0, y1 = min(p['y0'] for p in pieces), max(p['y1'] for p in pieces)
        marked = marked or len(ink(x - 105, x - 12, y0 - 4, y1 + 4)) >= 12
        text = vote(vocabulary, base, alternatives)
        if BULLET_TEXT.match(text):
            text, marked = BULLET_TEXT.sub('', text), True
        letters = glyphs.find(page, [p['y0'] for p in text_pieces], y0, y1, x, max(p['x1'] for p in pieces), text)
        out.append({'letters': letters, 'page': page, 'x': x, 'x1': max(p['x1'] for p in pieces), 'h': main['y1'] - main['y0'],
                    'orange': 120 <= tone <= 185, 'marked': marked, 'text': text,
                    'gap': None if bottom is None else y0 - bottom})
        bottom = y1
    return [l for l in out if not l.get('orphan')]


def join(lines):
    text = ''
    for line in lines:
        if text.endswith('-') and line[:1].islower():
            text = text[:-1] + line
        else:
            text = f'{text} {line}' if text else line
    return text.strip()


def parse(vocabulary):
    glyphs = Glyphs(CACHE / 'd400', 400 / 300)
    pages = {page: page_lines(vocabulary, glyphs, page) for page in range(CHAPTERS[0][0], 338)}
    glyphs.learn()
    print(glyphs.apply(line for lines in pages.values() for line in lines), 'letras corregidas por su forma')
    sections, current, item, before = [], None, None, None

    def close():
        nonlocal item
        if item and current is not None:
            current['items'].append(item)
        item = None

    def open_section(chapter, title, page):
        nonlocal current
        close()
        current = {'chapter': chapter, 'titles': [title], 'page': page, 'items': [], 'prose': [], 'last': True}
        sections.append(current)

    for page in range(CHAPTERS[0][0], 338):
        chapter = max(i for i, c in enumerate(CHAPTERS) if c[0] <= page)
        new_chapter = page == CHAPTERS[chapter][0]
        if new_chapter:
            open_section(chapter, CHAPTERS[chapter][1], page)
        for line in pages[page]:
            text = line['text'].strip()
            if not text or (new_chapter and line['h'] >= 55 and line['orange']):
                continue
            proposal = PROPOSAL.match(text) if line['x'] <= 440 else None
            # An orange line inside a paragraph is only emphasis, not a heading.
            inline = line['orange'] and not proposal and before is not None and not before.get('heading') and (
                line['gap'] is not None and line['gap'] < 35 or text[:1].islower()
                or line['gap'] is None and before['x1'] > 2000 and not before['text'].rstrip().endswith(('.', ':')))
            before = line
            if inline:
                line['orange'] = False
            heading = line['orange'] and not proposal and not (line['marked'] and line['x'] >= 430 and len(text) > 70)
            line['heading'] = heading
            if heading and len(re.sub(r'\W', '', text)) < 4:
                continue
            if heading:
                if item and item.get('proposal') and not item['title'] and not item['parts']:
                    item['title'] = [text]
                elif current['last'] == 'heading' and ((line['gap'] or 99) < 40 or text[:1].islower()):
                    current['titles'].append(text)
                elif item and item.get('proposal') and current['last'] == 'title' and (line['gap'] or 99) < 40:
                    item['title'].append(text)
                    continue
                else:
                    open_section(chapter, text, page)
                current['last'] = 'heading'
                continue
            if proposal:
                close()
                orange = line['orange']
                item = {'proposal': int(proposal.group(1)), 'page': page, 'x': line['x'], 'parts': [],
                        'title': [proposal.group(2)] if orange and proposal.group(2) else []}
                if not orange and proposal.group(2):
                    item['parts'].append([proposal.group(2)])
                current['last'] = 'title' if orange else 'text'
                continue
            gap = line['gap']
            if item and item.get('proposal'):
                if line['marked']:
                    item['parts'].append(['– ' + text])
                elif not item['parts'] or (gap is not None and gap >= 40):
                    item['parts'].append([text])
                else:
                    item['parts'][-1].append(text)
            elif line['marked']:
                if item and line['x'] > item['x'] + 45:
                    item['parts'].append(['– ' + text])
                else:
                    close()
                    item = {'page': page, 'x': line['x'], 'parts': [[text]]}
            elif item and (gap is None and abs(line['x'] - item['x']) <= 40 or gap is not None and gap < 40):
                item['parts'][-1].append(text)
            elif item and gap is not None and line['x'] > 430 and abs(line['x'] - item['x']) <= 20:
                item['parts'].append([text])
            else:
                close()
                if gap is None or gap >= 40 or not current['prose']:
                    current['prose'].append({'page': page, 'lines': [text]})
                else:
                    current['prose'][-1]['lines'].append(text)
            current['last'] = 'text'
    close()
    return sections


def category(page, chapter):
    for first, last, key in PAGE_CATEGORIES:
        if first <= page <= last:
            return key
    return CHAPTERS[chapter][2]


def clean_title(vocabulary, pieces):
    title = vocabulary.text(join(pieces))
    title = re.sub(r'^(?:\|\s*)?(?:\d{1,2}(?:\.\d)*\.?-?|[A-Za-z][.)]|[IVXl]{1,4}\.-?)\s+', '', title)
    title = re.sub(r'\s*\|\s*(?:\d{1,2}(?:\.\d)*\.?|[IVXl]{1,4}\.?)?\s*$', '', title).replace('|', '').strip(' .:')
    if sum(c.isupper() for c in title) > 0.8 * sum(c.isalpha() for c in title) > 3:
        title = title.capitalize()
        for a, b in (('(one)', '(ONE)'), ('cpp', 'CPP'), ('i+d+i', 'I+D+i'), ('ministerio de fomento', 'Ministerio de Fomento')):
            title = title.replace(a, b)
    return title[:1].upper() + title[1:]


def build(vocabulary, pages):
    measures, kept = [], []
    for part in parse(vocabulary):
        title = clean_title(vocabulary, part['titles'])
        found = []
        if not DIAGNOSIS.search(title):
            for item in part['items']:
                paragraphs = []
                for lines in item['parts']:
                    paragraphs.append(vocabulary.text(join(lines)).replace(' | ', ' '))
                text = '\n\n'.join(p for p in paragraphs if p)
                own = clean_title(vocabulary, item['title']) if item.get('title') else ''
                if not own:
                    own = re.split(r'(?<=[a-záéíóúñ\)]{3}\.)\s|\n\n|: ', text.lstrip('– '))[0]
                if len(re.findall(r'[^\W\d_]{3,}', text)) < 4:  # also the rows of the tax tables
                    continue
                found.append((item['page'], own, text or own, item.get('proposal')))
        if not part['items'] and part['prose'] and part['titles'][0] != CHAPTERS[part['chapter']][1]:
            paragraphs = [(p['page'], vocabulary.text(join(p['lines']))) for p in part['prose']]
            text = '\n\n'.join(t for _, t in paragraphs)
            if len(text) <= 2500:
                if (COMMITMENT.search(text) or WISH.search(text)) and len(text) > 150:
                    found.append((paragraphs[0][0], title, text, None))
            else:  # a long part with no list: one measure for each paragraph that asks for something
                for page, paragraph in paragraphs:
                    if len(paragraph) > 100 and (COMMITMENT.search(paragraph) or WISH.search(paragraph)):
                        own = re.split(r'(?<=[a-záéíóúñ\)]{3}\.)\s|: | - ', paragraph)[0]
                        found.append((page, own, paragraph, None))
        if found:
            kept.append((part['chapter'], title, found))

    blocks, sections = [], []
    chapter_ids = {}
    for chapter, title, found in kept:
        if chapter not in chapter_ids:
            chapter_ids[chapter] = len(blocks) + 1
            blocks.append({'id': len(blocks) + 1, 'titulo': CHAPTERS[chapter][1], 'lema': '', 'cita': '', 'intro': '',
                           'pagina': CHAPTERS[chapter][0]})
        block = chapter_ids[chapter]
        key = f"{block}.{sum(s['bloque'] == block for s in sections) + 1}"
        title = frase(title)
        sections.append({'id': key, 'bloque': block, 'titulo': title, 'tituloFrase': title, 'intro': '', 'subapartados': []})
        for page, own, text, proposal in found:
            heading = frase(own[:1].upper() + own[1:])
            everything = f'{own}\n{text}'
            measures.append({
                'n': len(measures) + 1, 'bloque': block, 'seccion': key, 'subapartado': None, 'pagina': page,
                'titulo': heading, 'tituloFrase': heading, 'texto': text, 'oculta': False,
                'categoria': category(page, chapter), 'colectivos': coincidencias(everything, COLECTIVOS),
                'palancas': coincidencias(everything, PALANCAS), 'territorios': coincidencias(everything, TERRITORIOS),
                'cifras': [], 'plazo': None, 'deroga': None,
                **({'propuesta': proposal} if proposal else {}),
            })
    return blocks, sections, measures


def main():
    pdf = sys.argv[1]
    if '--render' in sys.argv:
        render(pdf)
        return
    vocabulary = Vocabulary()
    blocks, sections, measures = build(vocabulary, len(fitz.open(pdf)))
    if '--depurar' in sys.argv:
        with open(sys.argv[sys.argv.index('--depurar') + 1], 'w', encoding='utf-8') as out:
            for m in measures:
                s = next(s for s in sections if s['id'] == m['seccion'])
                out.write(f"## {m['n']} p{m['pagina']} [{m['categoria']}] {s['id']} {s['titulo']}"
                          f"{' (Propuesta %d)' % m['propuesta'] if 'propuesta' in m else ''}\n= {m['titulo']}\n{m['texto']}\n\n")
    for m in measures:
        m.pop('propuesta', None)
    old = json.loads(OUT.read_text(encoding='utf-8'))
    document = {
        'id': 'cs', 'partido': 'Ciudadanos', 'siglas': 'Cs',
        'observaciones': NOTES, 'vacio': False, 'color': old['color'], 'colorClaro': old['colorClaro'],
        'programa': 'El nuevo proyecto común para España', 'subtitulo': 'Programa electoral · Elecciones generales 2015',
        'elecciones': 'Elecciones generales · 20 de diciembre de 2015', 'pdf': SOURCE, 'paginas': 338,
        'fechaPdf': '2015-11-29', 'unidadMedida': 'medida', 'unidadMedidas': 'medidas',
        'presentacion': {'titulo': 'El nuevo proyecto común para España', 'texto': ''},
        'cifras': add_figures(measures), 'plazos': [], 'ordenPlazos': [], 'verbos': [],
        'bloques': blocks, 'secciones': sections, 'medidas': measures,
    }
    if 'resultados' in old:
        document['resultados'] = old['resultados']
    OUT.write_bytes((json.dumps(document, ensure_ascii=False, indent=1) + '\n').encode('utf-8'))
    print(len(blocks), 'bloques', len(sections), 'secciones', len(measures), 'medidas')
    print(collections.Counter(m['categoria'] for m in measures))


if __name__ == '__main__':
    main()
