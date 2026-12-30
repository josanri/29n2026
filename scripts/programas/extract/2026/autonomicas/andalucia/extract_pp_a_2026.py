"""Extract the program of the PP de Andalucia for the Parliament of Andalusia election of 17 May 2026.

    python scripts/extract_pp_a_2026.py PDF src/data/2026/autonomicas/andalucia/programas/pp.json [--depurar FILE]

The PDF («Programa electoral 2026», 446 pages, square pages of 595 points) has one column of text. The body is
Inter-Regular 10; the page header and the page number are Inter-Bold 7 (they are ignored). Fonts of each level:
  - Inter-Bold 27 white, alone on a page: divider with the title of a block («Con la fuerza de Andalucía: …»).
  - CrimsonText-Bold 30: title of a chapter («Una Andalucía que crece. …»); the title can use up to four lines.
    In the block «A tu servicio» the chapters are Inter-Bold 11 in capitals that start with «UNA ANDALUCÍA».
  - Inter-Bold 11 in capitals (other than a chapter), or Inter-Bold 10 in capitals: title of a subsection.
  - Inter-Bold 17 white («PROPUESTAS») opens a list of proposals. It is not a title.
  - FontAwesome «⚪» at the left margin of the page: a bullet. It starts a measure; the lines indented by 14 points
    continue it. A line that starts with «–» (MyriadPro) inside a measure is a point of the measure.
  - CrimsonText-Bold 17/18 (a quote at the margin of the page) and the drop cap (Inter-Regular 21) are ignored.
The margin of the text changes by page (71, 177 or 191), so each page finds its own margin.
The program does not number its measures: each bullet is one, numbered by its order; its first sentence is its title.
Text outside the bullets is the introduction of its chapter or subsection.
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

import fitz

sys.path.insert(0, __file__.rsplit('scripts', 1)[0] + 'scripts')
from regional_programs_lib import (  # noqa: E402
    LEVERS, TARGETS, Text, clean, found, sentence_case, short, write_program,
)

TOTAL_BLOCKS = 10
CHAPTER_STYLE_BLOCK = 5
FIRST_PAGE = 11          # index (0-based) of the first divider
PRESENTATION_PAGES = (4, 5, 6)
BULLET = '⚪'
MARGINS = (71, 177, 191)

PROPER = ['Andalucía', 'Junta de Andalucía', 'Unión Europea', 'Policía Local', 'Policía Nacional', 'Guardia Civil',
          'Estatuto de Autonomía', 'España', 'Europa', 'Marca Andalucía', 'Parlamento de Andalucía', 'Gobierno de España']

# The chapter (or the block, where it has no chapters) decides the category; the subsection title can change it.
SECTION_CATEGORY = [
    (r'crece\. l[ií]deres en creaci[oó]n de empleo|emprendedora|promueve\. pol[ií]ticas de emprendimiento', 'empleo'),
    (r'impulsa\. una econom', 'empleo'),
    (r'saneada', 'fiscalidad'),
    (r'innova e investiga|se transforma|con motor', 'innovacion'),
    (r'con fuerza\. l[ií]deres en energ', 'energia'),
    (r'investiga\. por una universidad', 'educacion'),
    (r'te cuida', 'sanidad'),
    (r'con futuro\. apuesta por la educaci', 'educacion'),
    (r'atiende|con bienestar|diversa|centrada en las personas|rompe barreras|cierra brechas|se implica', 'social'),
    (r'para todos\. impulso a la vivienda', 'vivienda'),
    (r'en familia|comienza\. con nuestra infancia', 'familia'),
    (r'alimenta', 'rural'),
    (r'sostenible\. preservaci', 'energia'),
    (r'con garant[ií]as\. agua|cohesionada\. infraestructuras', 'infraestructuras'),
    (r'creativa|activa\. deporte|con identidad|l[ií]der\. turismo', 'identidad'),
    (r'm[aá]s cercana\. un nuevo modelo|con retos', 'territorio'),
    (r'm[aá]s democracia', 'democracia'),
    (r'm[aá]s eficaz|con estrategia|con objetivos', 'administracion'),
    (r'preparada\. con una polic[ií]a local|responde\. con seguridad|que avanza\. innovaci|reforzada', 'seguridad'),
    (r'preparada\. nuevo modelo integral', 'emergencias'),
    (r'con confianza\. justicia', 'justicia'),
    (r'comprometida y solidaria|firme\. nuestra voz|que lidera\. acci', 'exterior'),
    (r'tratada con justicia', 'fiscalidad'),
    (r'con valores', 'democracia'),
]
BLOCK_CATEGORY = {
    'regeneraci': 'democracia', 'juventud': 'familia', 'igualdad': 'social', 'espa[ñn]a y europa': 'exterior',
}

# The subsection title decides the category when it names a topic of the taxonomy (first match).
SUB_CATEGORY = [
    (r'violencia de g[eé]nero|machista|v[ií]ctimas del terrorismo', 'seguridad'),
    (r'\bvivienda\b|alquiler|urbanismo', 'vivienda'),
    (r'\bempleo\b|emprend|aut[oó]nomos', 'empleo'),
    (r'\bcultura\b|\bdeporte\b|patrimonio', 'identidad'),
    (r'impuestos|fiscal', 'fiscalidad'),
    (r'\bagua\b|h[ií]drico', 'infraestructuras'),
    (r'\bsalud\b|sanitari|sanidad', 'sanidad'),
]

TERRITORIES = {
    'Andalucía': r'\bAndaluc[ií]a\b|\bandalu(?:z|za|ces|zas)\b|\bJunta\b|\bSevilla\b|\bM[aá]laga\b|\bC[aá]diz\b|\bGranada\b|\bJa[eé]n\b|\bAlmer[ií]a\b|\bHuelva\b|\bC[oó]rdoba\b',
    'España': r'\bEspa[ñn]a\b|\bGobierno de Espa|\bEstado\b',
    'Unión Europea': r'\bUni[oó]n Europea\b|\bUE\b|\bEuropa\b|\beuropeos?\b|\bBruselas\b',
}

# Quantified commitments (value, unit, what it is, literal quote), deadlines and repeals: filled in after reading.
FIGURES = [
    ('20 %', 'del PIB autonómico', 'Peso de la inversión productiva en la legislatura (por encima de)',
     'por encima del 20% del PIB autonómico'),
    ('5 %', 'anual acumulado', 'Peso de las exportaciones de alto valor añadido (por encima de)',
     'por encima del 5% anual acumulado'),
    ('2 %', 'del PIB', 'Inversión en I+D+i',
     'con el objetivo de alcanzar el 2% del PIB'),
    ('1 %', 'del PIB', 'Inversión universitaria que se mantiene (como mínimo)',
     'mantener, al menos, el 1% del PIB de inversión universitaria'),
    ('300', 'plazas', 'Plazas de ayudante doctor del programa María Goyri',
     'Financiaremos 300 plazas de ayudante doctor'),
    ('20.000', 'viviendas protegidas', 'Segunda fase del Plan Vive 2020-2030',
     'promover en este periodo 20.000 nuevas viviendas protegidas'),
    ('1.197', 'millones de euros', 'Fondos de la segunda fase del Plan Vive en 2026-2030',
     'será de 1.197 millones de euros en los próximos años 2026-2030'),
    ('5.476', 'viviendas protegidas', 'Viviendas del programa P-6 y del FPA que se culminan',
     'Culminaremos la ejecución de 5.476 de nuevas viviendas protegidas'),
    ('22.000', 'viviendas', 'Rehabilitación residencial y regeneración urbana',
     'que beneficiará a 22.000 viviendas'),
    ('66.000', 'personas', 'Ayudas al alquiler y a la compra para jóvenes y familias',
     'que beneficiará a 66.000 personas'),
    ('110', 'millones de euros al año', 'Conservación de carreteras en 2026-2032 (como mínimo)',
     'una inversión de al menos 110 millones al año'),
    ('150', 'millones de euros', 'Mejora de más de 1.000 km de firmes en 2026 y 2027',
     'Mejoraremos el estado de los firmes en más de 1.000 km en toda Andalucía'),
    ('15', 'millones de euros', 'Subvención para la integración Puerto-Ciudad de Almería',
     'con una subvención de 15 millones de euros'),
    ('80 %', 'de la población', 'Población con competencias digitales básicas (programa «Vuela 2030»)',
     'Conseguiremos que el 80 % de la población andaluza disponga de competencias digitales básicas'),
    ('100 %', 'del parque móvil', 'Renovación del parque móvil de los agentes medioambientales',
     'Renovaremos el 100% del parque móvil de los agentes medioambientales'),
    ('3.000', 'nuevos residentes al año', 'Plan de alquiler de vivienda en el medio rural',
     'asentamiento de 3.000 nuevos residentes al año'),
    ('8 %', 'de temporalidad', 'Temporalidad estructural del empleo público (por debajo de)',
     'Reduciremos la temporalidad estructural por debajo del 8%'),
    ('2 años', 'y 12 meses', 'Plazos máximos de los procesos selectivos del empleo público',
     'máximo dos años desde la oferta pública de empleo y máximo doce meses desde la fecha de primer examen'),
    ('5.000', 'euros al año', 'Prestación para los hijos e hijas huérfanos de víctimas de violencia de género (hasta los 26 años)',
     'con una prestación de 5.000 euros anuales'),
    ('5 %', 'de la contratación pública', 'Reserva para centros especiales de empleo y empresas de inserción',
     'reserva del 5% de la contratación pública'),
]

# When a measure is applied (plazo, what, literal quote), from the nearest to the farthest.
DEADLINES = [
    ('en la legislatura', 'Elevar el peso de la inversión productiva por encima del 20 % del PIB',
     'del PIB autonómico en la legislatura'),
    ('a lo largo de la legislatura', 'Mejorar las ayudas a las artes escénicas y la música',
     'la música a lo largo de la legislatura'),
    ('entre 2026 y 2027', 'Mejorar más de 1.000 km de firmes con 150 millones de euros',
     'en toda Andalucía con una inversión extraordinaria de más de 150 M€ entre los años 2026 y 2027'),
    ('en los próximos 4 años', 'Orientación de las políticas migratorias con la estrategia andaluza',
     'en los próximos 4 años'),
    ('en los próximos 5 años', 'Segunda fase del Plan Vive 2020-2030',
     'para los próximos 5 años'),
    ('en la próxima legislatura', 'Complemento Autonómico de Excelencia',
     'a que sea una realidad en la próxima legislatura'),
    ('en la próxima legislatura', 'Culminar los proyectos de la ITI de Cádiz que no están acabados',
     'se van a culminar en la próxima legislatura'),
    ('septenio 2026-2032', 'Invertir al menos 110 millones al año en conservar carreteras',
     'para el septenio 2026-2032'),
]

REPEALS = []


def fix_case(title):
    """Capital-letter title to sentence case, keeping the proper nouns."""
    title = clean(title)
    letters = [c for c in title if c.isalpha()]
    if not letters or not all(c.isupper() for c in letters):
        return title.replace('Andalucia', 'Andalucía')
    text = title.lower()
    text = re.sub(r'(^|[.?!]\s+)(\w)', lambda m: m.group(1) + m.group(2).upper(), text)
    for noun in PROPER:
        text = re.sub(re.escape(noun.lower()), noun, text)
    return text


def default_title(block):
    """A block with no chapter has one section; its title is the block title without the common start."""
    title = re.sub(r'^Con la fuerza de Andaluc[ií]a:\s*', '', block['title'])
    return title[:1].upper() + title[1:]


def first_sentence(text):
    cut = re.search(r'[.;:](?:\s|$)', text)
    if cut and cut.end() < len(text):
        return text[:cut.end()].strip(), text[cut.end():].strip()
    return text.strip(), ''


def page_lines(page):
    """Lines of a page as dicts, in reading order, with the style of their first span."""
    rows = []
    for block in page.get_text('dict')['blocks']:
        for line in block.get('lines', []):
            spans = [s for s in line['spans'] if s['text'].strip() or s['text']]
            text = ''.join(s['text'] for s in spans).replace('\t', ' ')
            if not clean(text):
                continue
            first = next(s for s in spans if s['text'].strip())
            rows.append({
                'x': line['bbox'][0], 'y': line['bbox'][1], 'text': clean(text), 'font': first['font'],
                'size': round(first['size'], 1), 'color': first['color'], 'raw': text,
            })
    rows.sort(key=lambda r: (round(r['y']), r['x']))
    return rows


def kind_of(row):
    font, size, color, text = row['font'], row['size'], row['color'], row['text']
    if font.startswith('Inter-Bold') and size <= 8:
        return 'skip'
    if font.startswith('Inter-Bold') and size >= 26 and color == 0xFFFFFF:
        return 'divider'
    if font.startswith('CrimsonText') and size >= 29:
        return 'chapter'
    if font.startswith('CrimsonText') or size > 12 and not font.startswith('Inter-Bold'):
        return 'skip'
    if font.startswith('Inter-Bold') and size >= 16 and color == 0xFFFFFF:
        return 'proposals'
    if font.startswith('FontAwesome') or text.startswith(BULLET):
        return 'bullet'
    if font.startswith('MyriadPro') and text.startswith('–'):
        return 'dash'
    if font.startswith('Inter-Bold') and size == 11 and color != 0xFFFFFF:
        return 'h11'
    letters = [c for c in re.sub(r'^[a-z]\.\s*', '', text) if c.isalpha()]
    if font.startswith('Inter-Bold') and size == 10 and letters and all(c.isupper() for c in letters) and len(letters) > 3:
        return 'h10'
    return 'text'


def page_margin(rows, footer_left):
    xs = [r['x'] for r in rows if r['kind'] in ('text', 'bullet', 'h11', 'h10', 'proposals') and r['font'] != 'x']
    if not xs:
        return None
    low = min(xs)
    margin = max((m for m in MARGINS if m <= low + 1), default=MARGINS[0])
    if footer_left and low >= 177:
        margin = 177
    return margin


def extract(path):
    doc = fitz.open(path)
    presentation = Text()
    blocks, sections, measures = [], [], []
    state = {'block': None, 'section': None, 'sub': None, 'open': None, 'last': None, 'chapter_open': None}

    def close():
        state['open'] = None

    def new_section(title, page):
        section = {'block': state['block'], 'title': title, 'page': page, 'intro': Text(), 'subs': []}
        sections.append(section)
        state.update(section=section, sub=None)
        close()
        return section

    for number in range(len(doc)):
        rows = page_lines(doc[number])
        for row in rows:
            row['kind'] = kind_of(row)
        footer = [r for r in rows if r['kind'] == 'skip' and r['font'].startswith('Inter-Bold') and r['size'] <= 8 and r['y'] > 540]
        rows = [r for r in rows if r['kind'] != 'skip']
        page = number + 1
        if number in PRESENTATION_PAGES:
            last_y = None
            for row in rows:
                if row['kind'] in ('text',) or (row['kind'] == 'h11' and number != 4):
                    if last_y is not None and row['y'] - last_y > 20:
                        presentation.cut()
                    presentation.add(row['text'])
                    last_y = row['y']
            continue
        if number < FIRST_PAGE:
            continue
        footer_left = bool(footer) and footer[0]['x'] < 100
        margin = page_margin(rows, footer_left)
        dividers = [r['text'] for r in rows if r['kind'] == 'divider']
        if dividers:
            title = fix_case(' '.join(dividers))
            blocks.append({'id': len(blocks) + 1, 'title': title, 'page': page, 'intro': Text()})
            state.update(block=blocks[-1], section=None, sub=None)
            close()
            continue
        index = 0
        while index < len(rows):
            row = rows[index]
            kind, text = row['kind'], row['text']
            index += 1
            if kind == 'skip':
                continue
            if kind in ('chapter', 'h11', 'h10'):
                # A title can use several lines of the same style, close to each other.
                while index < len(rows) and rows[index]['kind'] == kind and rows[index]['y'] - rows[index - 1]['y'] < (45 if kind == 'chapter' else 20) \
                        and abs(rows[index]['x'] - row['x']) < 25 and not (kind == 'h11' and rows[index]['text'].startswith('UNA ANDALUC')):
                    text = f"{text} {rows[index]['text']}"
                    index += 1
            # In the block "A tu servicio" the chapters have the style of a subsection of the other blocks.
            if kind == 'h11':
                kind = 'chapter' if state['block']['id'] == CHAPTER_STYLE_BLOCK and text.startswith('UNA ANDALUC') else 'h10'
            if kind == 'chapter':
                new_section(fix_case(text), page)
                continue
            if kind == 'h10':
                text = re.sub(r'^[a-z]\.\s*', '', text)
                if state['section'] is None:
                    new_section(default_title(state['block']), page)
                state['section']['subs'].append({'title': fix_case(text), 'intro': Text()})
                state['sub'] = len(state['section']['subs']) - 1
                close()
                continue
            if kind == 'proposals':
                close()
                continue
            if kind == 'bullet':
                if state['section'] is None:
                    new_section(default_title(state['block']), page)
                body = Text()
                body.add(clean(text.replace(BULLET, '')))
                item = {'section': state['section'], 'sub': state['sub'], 'page': page, 'body': body}
                measures.append(item)
                state['open'] = item
                state['last'] = row['y']
                continue
            if kind == 'dash' and state['open']:
                state['open']['body'].cut()
                state['open']['body'].add('– ' + clean(text.lstrip('–').strip()))
                continue
            # Plain text: it continues the open measure when it is indented; otherwise it is an introduction.
            indented = margin is not None and row['x'] > margin + 8
            if state['open'] and indented:
                if text.startswith('•'):
                    state['open']['body'].cut()
                    text = '– ' + clean(text.lstrip('•').strip())
                state['open']['body'].add(text)
                continue
            close()
            if state['section'] is None:
                continue
            target = state['section']['subs'][state['sub']]['intro'] if state['sub'] is not None else state['section']['intro']
            if state['last'] is not None and row['y'] - state['last'] > 20:
                target.cut()
            target.add(text)
            state['last'] = row['y']
    return doc, presentation, blocks, sections, measures


def category_of(block_title, section_title, sub_title):
    for pattern, category in SUB_CATEGORY:
        if sub_title and re.search(pattern, sub_title, re.I):
            return category
    for pattern, category in SECTION_CATEGORY:
        if re.search(pattern, section_title, re.I):
            return category
    for pattern, category in BLOCK_CATEGORY.items():
        if re.search(pattern, block_title, re.I):
            return category
    raise ValueError(f'No category for {section_title} / {sub_title}')


def apply_commitments(measures):
    full = {m['n']: f"{m['titulo']} {m['texto']}" for m in measures}

    def number_of(quote):
        found_in = [n for n, text in full.items() if quote in text]
        if len(found_in) != 1:
            raise ValueError(f'Quote found in {len(found_in)} measures: {quote}')
        return found_in[0]

    figures, deadlines = [], []
    for value, unit, what, quote in FIGURES:
        n = number_of(quote)
        figures.append({'valor': value, 'unidad': unit, 'texto': what, 'contexto': quote, 'medida': n})
        sentence = next((x for x in re.split(r'(?<=[.;])\s+|\n+', full[n]) if quote in x), quote)
        measures[n - 1]['cifras'].append(sentence.strip())
    for deadline, what, quote in DEADLINES:
        n = number_of(quote)
        deadlines.append({'plazo': deadline, 'texto': what, 'medida': n})
        measures[n - 1]['plazo'] = deadline
    for quote, law in REPEALS:
        measures[number_of(quote) - 1]['deroga'] = law
    return figures, deadlines


def build(doc, presentation, blocks, sections, raw):
    if len(blocks) != TOTAL_BLOCKS:
        raise ValueError(f'Expected {TOTAL_BLOCKS} blocks; found {[b["title"] for b in blocks]}')
    out_blocks = [{'id': b['id'], 'titulo': b['title'], 'lema': '', 'cita': '', 'intro': b['intro'].value(), 'pagina': b['page']}
                  for b in blocks]
    used = [s for s in sections if any(m['section'] is s for m in raw)]
    renumber, count = {}, {}
    for section in used:
        count[section['block']['id']] = count.get(section['block']['id'], 0) + 1
        renumber[id(section)] = f"{section['block']['id']}.{count[section['block']['id']]}"
    for block in blocks:
        if not any(m['section']['block'] is block for m in raw):
            raise ValueError(f"Block with no measure: {block['title']}")
    out_sections = []
    for section in used:
        out_sections.append({
            'id': renumber[id(section)], 'bloque': section['block']['id'], 'titulo': section['title'].rstrip('.'),
            'tituloFrase': short(section['title']), 'intro': section['intro'].value(), 'pagina': section['page'],
            'subapartados': [{'titulo': s['title'], 'intro': s['intro'].value()} for s in section['subs']],
        })
    out_measures = []
    for item in raw:
        section = item['section']
        sub_title = section['subs'][item['sub']]['title'] if item['sub'] is not None else ''
        title, text = first_sentence(item['body'].value())
        title = sentence_case(title).rstrip('.')
        full = f'{title} {text}'
        out_measures.append({
            'n': len(out_measures) + 1,
            'bloque': section['block']['id'],
            'seccion': renumber[id(section)],
            'pagina': item['page'],
            'subapartado': item['sub'],
            'titulo': title,
            'tituloFrase': short(title),
            'texto': text,
            'oculta': False,
            'categoria': category_of(section['block']['title'], section['title'], sub_title),
            'colectivos': found(TARGETS, full),
            'palancas': found(LEVERS, full),
            'territorios': found(TERRITORIES, full),
            'cifras': [],
            'plazo': None,
            'deroga': None,
        })
    figures, deadlines = apply_commitments(out_measures)
    return {
        'id': 'pp',
        'partido': 'Partido Popular de Andalucía',
        'siglas': 'PP',
        'comunidad': 'Andalucía',
        'color': '#1d84ce',
        'colorClaro': '#bfddf5',
        'programa': 'Con la fuerza de Andalucía',
        'subtitulo': 'Programa electoral 2026 del PP de Andalucía para las elecciones al Parlamento de Andalucía del 17 de mayo de 2026',
        'elecciones': 'Elecciones autonómicas de Andalucía · 17 de mayo de 2026',
        'pdf': '/programas/pp-con-la-fuerza-de-andalucia-2026.pdf',
        'fuentePdf': 'https://ppandalucia.es/wp-content/uploads/2026/05/PP-programa-2026-DIGITAL.pdf',
        'paginas': len(doc),
        'fechaPdf': '2026-04-30',
        'unidadMedida': 'medida',
        'unidadMedidas': 'medidas',
        'presentacion': {'titulo': 'Queridos andaluces, queridas andaluzas', 'texto': presentation.value()},
        'notaMetodo': METHOD_NOTE,
        'observaciones': [
            'El programa no numera las medidas: cada viñeta es una medida, numeradas del 1 al '
            f'{len(out_measures)} por su orden, y su primera frase es el título. El texto entre las viñetas '
            '(balance de la legislatura, datos y explicaciones) está en la introducción de cada capítulo y no se cuenta.',
            'Muchas medidas continúan una política que ya existe («Seguiremos…», «Continuaremos…»): el programa no '
            'separa lo nuevo de lo que sigue.',
            'Las listas por provincias (por ejemplo, las oficinas del SAE o las obras de carreteras) son una medida por cada actuación.',
        ],
        'cifras': figures,
        'plazos': deadlines,
        'ordenPlazos': list(dict.fromkeys(d[0] for d in DEADLINES)),
        'verbos': [],
        'bloques': out_blocks,
        'secciones': out_sections,
        'medidas': out_measures,
    }


METHOD_NOTE = "El texto se extrae del PDF oficial del programa del PP de Andalucía para las elecciones al Parlamento de Andalucía del 17 de mayo de 2026 ({pdf}; la fecha es la de la última modificación del archivo). El documento no numera sus medidas: cada viñeta es una medida, numeradas del 1 al {n} por su orden, y su primera frase es el título; los puntos con guion o con punto que cuelgan de una viñeta son parte de la medida. El texto entre las viñetas (balance de la legislatura, datos y explicaciones) está en la introducción del capítulo y no se cuenta. Las listas por provincia son una medida por cada actuación. La categoría principal de cada medida sale de su subapartado o de su capítulo. Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. Las cifras y los plazos se han revisado a mano: solo cuentan los compromisos con una meta, no los datos del balance. El número de página es el del PDF."


def main():
    program = build(*extract(sys.argv[1]))
    debug = sys.argv[sys.argv.index('--depurar') + 1] if '--depurar' in sys.argv else None
    write_program(program, sys.argv[2], debug)


if __name__ == '__main__':
    main()
