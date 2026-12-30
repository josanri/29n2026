"""Extract the program of IU-Sumar for the Cortes de Aragon election of 8 February 2026.

    python scripts/extract_iu_sumar_2026.py PDF src/data/2026/autonomicas/aragon/programas/iu-sumar.json [--depurar FILE]

Layout of the PDF (80 pages; index on pages 3-6, «Presentación» on page 7, body on pages 9-78, «Nota final» on 79):
  - Izquierda-Bold 40 red: title of a block («Bloque 1. Servicios públicos…»), on three or four lines. 4 blocks.
  - Izquierda-Bold 20 red: title of a section of a block; it can take two lines.
  - Izquierda-Regular 16 red: title of a part of a section (subsection).
  - A bullet (SymbolMT «•», x ~ 103; its text starts at x ~ 121) is a measure. Sub-bullets («o», Courier) belong to it.
  - Izquierda-Regular 11 black at x ~ 85: prose; it is the introduction of the section or of the subsection.
  - The number of the page is at the foot (y > 770).
The program does not number its measures: each bullet is one, numbered by its order; its first sentence is its title.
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
    LEVERS, TARGETS, Text, animal_category, clean, found, order_pieces, sentence_case, short, write_program,
)

TOTAL_BLOCKS = 4
PRESENTATION_PAGE = 7
LAST_BODY_PAGE = 78
BULLET = re.compile(r'^[•●]\s*')
SUBBULLET = re.compile(r'^o\s+')

# Category of each section by the words of its title; SUB_CATEGORY refines by the title of the subsection.
SECTION_CATEGORY = [
    (r'^garantizar el acceso|servicios p[uú]blicos fuertes|calidad de los servicios', 'administracion'),
    (r'sanidad', 'sanidad'),
    (r'educaci[oó]n p[uú]blica', 'educacion'),
    (r'^vivienda', 'vivienda'),
    (r'pol[ií]ticas sociales|interseccionales', 'social'),
    (r'la cultura|deporte', 'identidad'),
    (r'ciudadan[ií]a global', 'exterior'),
    (r'financiaci[oó]n auton[oó]mica', 'fiscalidad'),
    (r'modelo econ[oó]mico', 'innovacion'),
    (r'pleno empleo', 'empleo'),
    (r'consumidoras', 'innovacion'),
    (r'ordenaci[oó]n del territorio', 'infraestructuras'),
    (r'desarrollo rural', 'rural'),
    (r'cambio clim[aá]tico|medio natural', 'energia'),
    (r'^agua$', 'infraestructuras'),
    (r'protecci[oó]n animal', 'social'),
    (r'participaci[oó]n y transparencia|informaci[oó]n veraz|comunidad laica', 'democracia'),
    (r'memoria democr', 'identidad'),
    (r'justicia democr', 'justicia'),
    (r'ciudadan[ií]a aragonesa en el exterior', 'exterior'),
]

SUB_CATEGORY = [
    (r'infancia|familia', 'familia'),
    (r'violencia machista', 'seguridad'),
    (r'refugio|asilo|migraci|integraci[oó]n basadas', 'inmigracion'),
    (r'trabajo aut[oó]nomo|econom[ií]a social', 'empleo'),
    (r'organizaci[oó]n administrativa', 'administracion'),
    (r'urbanismo', 'vivienda'),
    (r'memoria, identidad', 'identidad'),
    (r'^turismo|^comercio|^construcci|^log[ií]stica|^automoci', 'innovacion'),
]

TERRITORIES = {
    'Aragón': r'\bArag[oó]n\b|\baragon(?:és|esa|eses|esas)\b|\bZaragoza\b|\bHuesca\b|\bTeruel\b|\bPirineo|\bcomarcas?\b',
    'España': r'\bEspa[ñn]a\b|\bEstado\b|\bGobierno de Espa',
    'Unión Europea': r'\bUni[oó]n Europea\b|\bUE\b|\bEuropa\b|\beuropeos?\b',
}

# Quantified commitments (value, unit, what it is, literal quote); filled in after reading the whole program.
FIGURES = [
    ('25 %', 'del presupuesto sanitario', 'Presupuesto propio de la Gerencia de Atención Primaria',
     'presupuesto diferenciado que suponga el 25% del presupuesto sanitario'),
    ('1 %', 'del gasto no financiero', 'Presupuesto de la Comunidad para vivienda pública',
     'hasta el 1% del gasto no financiero'),
    ('100 %', 'de la actuación', 'Subvención de la rehabilitación para las familias vulnerables',
     'subvenciones de rehabilitación subvencionen el 100% de la actuación'),
    ('965', 'euros por persona', 'Umbral de pobreza que deben cubrir las prestaciones económicas',
     'unos 965 euros por persona en España'),
    ('2 %', 'del presupuesto', 'Inversión cultural en 8 años',
     'Compromiso de un horizonte del 2% presupuestario de la inversión cultural en 8 años'),
    ('0,7 %', 'de la renta (en 2030)', 'Financiación de la cooperación: suelo del 0,2 % y subida lineal hasta el 0,7 %',
     'blinde un suelo mínimo del 0,2% y calendarizar un incremento lineal para alcanzar el 0,7% en 2030'),
    ('1 millón', 'euros', 'Mínimo exento del impuesto sobre el patrimonio',
     'un mínimo exento amplio hasta 1 millón de euros'),
    ('20 %', 'de las licitaciones', 'Parte de las licitaciones que reserva a empresas de menos de 20 personas',
     'Reservar el 20% de las licitaciones'),
    ('35', 'horas semanales', 'Jornada que quiere en las administraciones públicas',
     'reducción de jornada laboral hasta las 35 horas semanales en las administraciones públicas'),
    ('10', 'MW', 'Tamaño desde el que moratoria a los proyectos de producción eléctrica',
     'moratoria para la implantación de proyectos de producción eléctrica de más de 10 MW'),
    ('1 %', 'de la inversión en obras públicas', 'Presupuesto para la gestión forestal',
     'Dedicar el 1% del presupuesto en materia de inversión de obras públicas a la gestión forestal'),
]

# When a measure is applied (plazo, what, literal quote).
DEADLINES = [
    ('de forma inmediata', 'Plan de recogida selectiva de la materia orgánica',
     'recogida selectiva de la materia orgánica de forma inmediata'),
    ('en 5 años', 'Plan de infraestructuras educativas',
     'Desarrollar un plan de infraestructuras educativas a 5 años'),
    ('en 8 años', 'Llegar al 2 % del presupuesto en inversión cultural',
     'inversión cultural en 8 años'),
    ('en 2030', 'Llegar al 0,7 % en cooperación al desarrollo',
     'alcanzar el 0,7% en 2030'),
]

REPEALS = [
    ('Derogar la Ley Anti-Ayuntamientos y las reglas fiscales del PP', 'Ley Anti-Ayuntamientos y reglas fiscales del PP'),
]


ANIMAL_CRITERION = 'cada medida de protección animal va a la categoría más cercana: el marco legal y penal a «Justicia», la caza, la ganadería y la fauna a «Campo, mar y mundo rural», y los espectáculos con animales a «Lengua, cultura y memoria»'


def line_rows(doc):
    rows = []
    for page_number, page in enumerate(doc, start=1):
        if page_number < PRESENTATION_PAGE or page_number > LAST_BODY_PAGE:
            continue
        pieces = []
        for block in page.get_text('dict')['blocks']:
            for line in block.get('lines', []):
                spans = [s for s in line['spans'] if s['text'].strip()]
                if not spans or line['bbox'][1] > 770:
                    continue
                first = spans[0]
                pieces.append({
                    'x': line['bbox'][0], 'y': line['bbox'][1],
                    'text': ''.join(s['text'] for s in line['spans']).strip(),
                    'bold': 'Bold' in first['font'], 'size': round(first['size']), 'font': first['font'],
                    'page': page_number,
                })
        pieces = order_pieces(pieces)
        merged = []
        for piece in pieces:
            last = merged[-1] if merged else None
            same_line = last and abs(last['y'] - piece['y']) < 4 and piece['x'] > last['x']
            if same_line and last['text'] in ('•', 'o') and last['x'] < 125:
                # The bullet and its first line: keep the bullet mark in front of the text.
                last['text'] = f"{last['text']} {piece['text']}"
                last['size'] = piece['size']
                last['font'] = piece['font']
                last['bold'] = piece['bold']
                continue
            if same_line and last['size'] == piece['size'] and last['bold'] == piece['bold']:
                last['text'] = f"{last['text']} {piece['text']}"
                continue
            merged.append(piece)
        rows.extend(merged)
    return rows


def extract(pdf_path):
    doc = fitz.open(pdf_path)
    rows = line_rows(doc)
    presentation = Text()
    blocks, sections, measures = [], [], []
    state = {'block': None, 'section': None, 'sub': None, 'measure': None, 'last_heading': None, 'prev_y': None, 'prev_page': None}

    for row in rows:
        text, size = row['text'], row['size']
        gap = state['prev_page'] == row['page'] and state['prev_y'] is not None and row['y'] - state['prev_y'] > 20
        state['prev_y'], state['prev_page'] = row['y'], row['page']

        if row['page'] == PRESENTATION_PAGE or (state['block'] is None and row['page'] < 9):
            if size == 11:
                if gap:
                    presentation.cut()
                presentation.add(text)
            continue

        heading = None
        if size >= 39 and row['bold']:
            heading = 'block'
        elif size == 20 and row['bold']:
            heading = 'section'
        elif size == 16 and not row['bold']:
            heading = 'sub'
        if heading:
            last = state['last_heading']
            if last and last['kind'] == heading and last['page'] == row['page'] and row['y'] - last['y'] < (70 if heading == 'block' else 32):
                last['item']['title'] = f"{last['item']['title']} {text}"
                last['y'] = row['y']
                continue
            if heading == 'block':
                item = {'id': len(blocks) + 1, 'title': text, 'page': row['page'], 'intro': Text()}
                blocks.append(item)
                state['block'], state['section'], state['sub'] = item, None, None
            elif heading == 'section':
                block = state['block']
                item = {'id': f"{block['id']}.{sum(1 for s in sections if s['block'] is block) + 1}", 'block': block, 'title': text,
                        'page': row['page'], 'intro': Text(), 'subs': []}
                sections.append(item)
                state['section'], state['sub'] = item, None
            else:
                section = state['section']
                item = {'title': text, 'intro': Text()}
                section['subs'].append(item)
                state['sub'] = item
            state['measure'] = None
            state['last_heading'] = {'kind': heading, 'item': item, 'page': row['page'], 'y': row['y']}
            continue
        state['last_heading'] = None

        section = state['section']
        if section is None:
            continue
        if row['text'].startswith('Nota final'):
            break
        is_bullet = bool(BULLET.match(text))
        measure = state['measure']
        if is_bullet:
            measure = {'section': section, 'sub': len(section['subs']) - 1 if section['subs'] else None, 'page': row['page'], 'body': Text()}
            measures.append(measure)
            state['measure'] = measure
            measure['body'].add(BULLET.sub('', text))
            continue
        if measure is not None and row['x'] >= 100:
            if SUBBULLET.match(text):
                measure['body'].cut()
                measure['body'].add('– ' + SUBBULLET.sub('', text))
            else:
                measure['body'].add(text)
            continue
        # Prose at the left margin: the introduction of the section or of the subsection.
        state['measure'] = None
        target = state['sub']['intro'] if state['sub'] else section['intro']
        if gap:
            target.cut()
        target.add(text)

    return doc, presentation, blocks, sections, measures


def category_of(section_title, sub_title):
    for pattern, category in SUB_CATEGORY:
        if sub_title and re.search(pattern, sub_title, re.I):
            return category
    for pattern, category in SECTION_CATEGORY:
        if re.search(pattern, section_title, re.I):
            return category
    raise ValueError(f'Section without category: {section_title}')


def first_sentence(text):
    cut = re.search(r'[.;:](?:\s|$)', text)
    if cut and cut.end() < len(text):
        return text[:cut.end()].strip(), text[cut.end():].strip()
    return text.strip(), ''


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
    out_blocks, out_sections, out_measures = [], [], []
    for block in blocks:
        title = re.sub(r'^Bloque \d+\.\s*', '', clean(block['title']))
        out_blocks.append({'id': block['id'], 'titulo': sentence_case(title).rstrip('.'), 'lema': '', 'cita': '', 'intro': '', 'pagina': block['page']})
    section_ids = {}
    for section in sections:
        if not any(m['section'] is section for m in raw):
            raise ValueError(f"Section with no measure: {section['title']}")
        title = sentence_case(section['title']).rstrip('.')
        section_ids[id(section)] = section['id']
        out_sections.append({
            'id': section['id'], 'bloque': section['block']['id'], 'titulo': title, 'tituloFrase': short(title),
            'intro': section['intro'].value(), 'pagina': section['page'],
            'subapartados': [{'titulo': sentence_case(s['title']), 'intro': s['intro'].value()} for s in section['subs']],
        })
    for item in raw:
        section = item['section']
        sub_title = section['subs'][item['sub']]['title'] if item['sub'] is not None else ''
        title, text = first_sentence(item['body'].value())
        title = sentence_case(title).rstrip('.')
        full = f'{title} {text}'
        out_measures.append({
            'n': len(out_measures) + 1,
            'bloque': section['block']['id'],
            'seccion': section['id'],
            'pagina': item['page'],
            'subapartado': item['sub'],
            'titulo': title,
            'tituloFrase': short(title),
            'texto': text,
            'oculta': False,
            'categoria': animal_category(full) if re.search(r'protecci[oó]n animal', f"{section['title']} {sub_title}", re.I) else category_of(section['title'], sub_title),
            'colectivos': found(TARGETS, full),
            'palancas': found(LEVERS, full),
            'territorios': found(TERRITORIES, full),
            'cifras': [],
            'plazo': None,
            'deroga': None,
        })
    figures, deadlines = apply_commitments(out_measures)
    return {
        'id': 'iu-sumar',
        'partido': 'Izquierda Unida - Movimiento Sumar',
        'siglas': 'IU-Sumar',
        'comunidad': 'Aragón',
        'color': '#a91e22',
        'colorClaro': '#ecc8c9',
        'programa': 'El valor de la gente',
        'subtitulo': 'Más derechos, menos derechas · Programa electoral de IU-Sumar para las elecciones a las Cortes de Aragón del 8 de febrero de 2026',
        'elecciones': 'Elecciones autonómicas de Aragón · 8 de febrero de 2026',
        'pdf': '/programas/iu-sumar-el-valor-de-la-gente-2026.pdf',
        'fuentePdf': 'https://www.iuaragon.com/wp-content/uploads/2026/01/iu_sumar_programa_revista.pdf',
        'paginas': len(doc),
        'fechaPdf': '2026-01-21',
        'unidadMedida': 'medida',
        'unidadMedidas': 'medidas',
        'presentacion': {'titulo': 'Presentación', 'texto': presentation.value()},
        'notaMetodo': METHOD_NOTE,
        'observaciones': [
            'El programa no numera las medidas: cada viñeta es una medida, numeradas del 1 al '
            f'{len(out_measures)} por su orden, y su primera frase es el título. La fecha es la de creación del PDF.',
            'La taxonomía no tiene un tema de protección animal ni de cultura y deporte por separado: '
            f'{ANIMAL_CRITERION}. La cultura y el deporte van a «Lengua, cultura y memoria».',
        ],
        'cifras': figures,
        'plazos': deadlines,
        'ordenPlazos': [d[0] for d in DEADLINES],
        'verbos': [],
        'bloques': out_blocks,
        'secciones': out_sections,
        'medidas': out_measures,
    }


METHOD_NOTE = "El texto se extrae del PDF oficial del programa de IU-Sumar para las elecciones a las Cortes de Aragón del 8 de febrero de 2026 ({pdf}; la fecha es la de creación del archivo). El documento no numera sus medidas: cada viñeta es una medida, numeradas del 1 al {n} por su orden, y su primera frase es el título. Los apartados con título propio son subapartados de su sección. La categoría principal de cada medida sale de su sección o de su subapartado; la taxonomía no tiene protección animal, por eso cada medida de «Protección animal» va a la categoría más cercana: el marco legal y penal a «Justicia», la caza, la ganadería y la fauna a «Campo, mar y mundo rural», y los espectáculos con animales a «Lengua, cultura y memoria». Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. Las cifras, los plazos y las derogaciones se han revisado a mano. El número de página es el del PDF."


def main():
    program = build(*extract(sys.argv[1]))
    debug = sys.argv[sys.argv.index('--depurar') + 1] if '--depurar' in sys.argv else None
    write_program(program, sys.argv[2], debug)


if __name__ == '__main__':
    main()
