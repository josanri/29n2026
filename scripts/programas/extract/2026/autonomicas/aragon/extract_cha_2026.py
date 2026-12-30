"""Extract the program of Chunta Aragonesista for the Cortes de Aragon election of 8 February 2026.

    python scripts/extract_cha_2026.py PDF src/data/2026/autonomicas/aragon/programas/cha.json [--depurar FILE] [--bloques]

Layout of the PDF (96 pages, Arial; presentation on pages 3-6, body from page 6 to the end):
  - Arial-BoldMT 20: title of a block («Sanidad pública y de calidad.»); it can take two lines. The colour alternates
    (ba6634 and 808b55) from block to block. 32 blocks.
  - Arial-BoldMT 16: heading of a part inside a block («Intermodalidad»). It becomes a subsection.
  - Arial-BoldMT 12 in the colour of the block: number and title of a measure («1.- Apuesta decidida por…»). The
    number restarts in each block, and it is written in several ways («10-», «12.», «4. -»). A title can take
    several lines.
  - Arial 12: text of the measure. A bullet «●» (x ~ 90) starts a point; its continuation is at x ~ 108.
  - Arial 11 at the foot of the page: number of the page (ignored).
The numbers of the measures of the site are correlative (1..N); the number of the PDF is the code of the measure
(«3.4» is the fourth measure of the third block).
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import json
import re
import sys
from collections import defaultdict

import fitz

sys.path.insert(0, __file__.rsplit('scripts', 1)[0] + 'scripts')
from regional_programs_lib import (  # noqa: E402
    LEVERS, TARGETS, Text, animal_category, clean, found, order_pieces, sentence_case, short, write_program,
)

FIRST_BODY_PAGE = 6
TOTAL_BLOCKS = 32
BOLD = 'Bold'
NUMBER = re.compile(r'^(\d+)\s*(?:\.\s*-|\.-|-|\.)\s*(.*)$')
BULLET = re.compile(r'^[●•]\s*')

# Category of each block, by the words of its title; MEASURE_CATEGORY refines a measure by its title and text.
BLOCK_CATEGORY = [
    (r'^sanidad', 'sanidad'),
    (r'^educaci', 'educacion'),
    (r'pol[ií]ticas sociales', 'social'),
    (r'^vivienda', 'vivienda'),
    (r'cultura aragonesa|^patrimonio|^deporte', 'identidad'),
    (r'medio rural|aragón, vivas', 'rural'),
    (r'^nuestros barrios', 'territorio'),
    (r'modelo energ', 'energia'),
    (r'^urbanismo', 'vivienda'),
    (r'movilidad', 'infraestructuras'),
    (r'sostenibilidad ambiental', 'energia'),
    (r'cultura del agua', 'infraestructuras'),
    (r'modelo productivo', 'innovacion'),
    (r'sociedad del conocimiento', 'innovacion'),
    (r'despoblaci', 'rural'),
    (r'agricultura', 'rural'),
    (r'tur[ií]stic', 'innovacion'),
    (r'feminismos', 'social'),
    (r'plena inclusi', 'social'),
    (r'^choventut', 'familia'),
    (r'lgtbi', 'social'),
    (r'lenguas', 'identidad'),
    (r'memoria democr', 'identidad'),
    (r'justicia aragonesa', 'justicia'),
    (r'consumo', 'innovacion'),
    (r'laicidad', 'democracia'),
    (r'animales', 'social'),
    (r'aragón, nuestro país', 'territorio'),
    (r'financiaci', 'territorio'),
    (r'transparencia', 'democracia'),
]

# Measures that do not belong to the category of their block: (title of the block, title of the measure, category).
MEASURE_CATEGORY = [
    (r'feminismos', r'violencias machistas|prostituci|protecci[oó]n frente a redes', 'seguridad'),
    (r'feminismos', r'^justicia$', 'justicia'),
    (r'feminismos', r'educaci[oó]n, ciencia', 'educacion'),
    (r'feminismos', r'^salud', 'sanidad'),
    (r'feminismos', r'^conciliaci', 'familia'),
    (r'feminismos', r'^deporte$', 'identidad'),
    (r'feminismos', r'mujeres rurales', 'rural'),
    (r'feminismos', r'^inmigraci', 'inmigracion'),
    (r'^choventut', r'vivienda', 'vivienda'),
    (r'^choventut', r'^salud', 'sanidad'),
    (r'^choventut', r'empleo', 'empleo'),
    (r'^choventut', r'educaci[oó]n', 'educacion'),
    (r'^choventut', r'lenguas|aragonesismo|identidad aragonesista', 'identidad'),
    (r'^choventut', r'medio rural', 'rural'),
    (r'^choventut', r'violencia machista', 'seguridad'),
    (r'pol[ií]ticas sociales', r'infancia', 'familia'),
    (r'pol[ií]ticas sociales', r'migraci[oó]n', 'inmigracion'),
    (r'pol[ií]ticas sociales', r'cooperaci[oó]n internacional', 'exterior'),
]


TERRITORIES = {
    'Aragón': r'\bArag[oó]n\b|\baragon(?:és|esa|eses|esas)\b|\bZaragoza\b|\bHuesca\b|\bTeruel\b|\bPirineo|\bCanfranc\b|\bComarcas?\b',
    'España': r'\bEspa[ñn]a\b|\bEstado\b|\bGobierno de Espa',
    'Unión Europea': r'\bUni[oó]n Europea\b|\bUE\b|\bEuropa\b|\beuropeos?\b',
}

# Quantified commitments (value, unit, what it is, literal quote). The script stops if a quote is not in the text.
FIGURES = [
    ('25 %', 'del gasto sanitario', 'Mínimo del gasto sanitario para la Atención Primaria',
     'Incrementar el presupuesto de Atención Primaria hasta, al menos, el 25% del gasto sanitario'),
    ('2.000', 'euros por habitante', 'Presupuesto sanitario que quiere alcanzar',
     'Aumentar progresivamente el presupuesto sanitario hasta alcanzar los 2.000 euros por habitante'),
    ('3', 'meses', 'Espera máxima en las listas de espera sanitarias',
     'reducir las listas de espera para que no superen los tres meses'),
    ('5 %', 'del PIB', 'Inversión en educación pública (el 6 % al final de la legislatura)',
     'Conseguir una inversión del 5% del PIB en educación pública, con el objetivo de alcanzar el 6% del PIB al final de la legislatura'),
    ('5 millones', 'euros', 'Inversión para que todos los colegios públicos tengan cocina in situ',
     'destinando una inversión global de 5 millones de euros'),
    ('0 %', 'ITP', 'Impuesto de transmisiones patrimoniales en la compra de primera vivienda de segunda mano',
     'tarifa plana del impuesto de transmisiones patrimoniales (ITP 0%) en compraventa de primera vivienda de segunda mano'),
    ('35', 'horas', 'Jornada del personal público que quiere universalizar',
     'universalizar la jornada de 35 horas'),
    ('4', 'días', 'Jornada laboral que quiere promover',
     'Promover la jornada laboral de 4 días'),
    ('30', 'años', 'Edad máxima de la juventud rural con transporte público gratuito',
     'garantizando la gratuidad del transporte público para la juventud del medio rural menor de 30 años'),
    ('20', 'MW', 'Tamaño desde el que moratoria a los proyectos eólicos y fotovoltaicos',
     'proyectos eólicos y fotovoltaicos de gran escala (más de 20 MW)'),
    ('80-95 %', 'de subvención', 'Subvención de los proyectos del Plan de Revitalización de Barrios y Pueblos',
     'niveles de subvención elevados, entre el 80 y el 95%'),
    ('75 %', 'de los fondos', 'Parte mínima de los fondos del Estado que las diputaciones deben repartir a los ayuntamientos',
     'repartan como mínimo el 75% de los fondos que reciben del Estado'),
    ('x 2', '', 'Inversión en cultura que quiere duplicar en la legislatura',
     'duplicar la inversión en el ámbito de la cultura en Aragón en la actual legislatura'),
]

# When a measure is applied (plazo, what, literal quote).
DEADLINES = [
    ('de forma inmediata', 'Que el Gobierno español transponga la Directiva sobre eficiencia energética (centros de datos)',
     'Instar al Gobierno español a transponer de forma inmediata la Directiva (UE) 2023/1791'),
    ('inmediata', 'Derogar los Concordatos del Estado con la Iglesia católica',
     'Proponer la derogación inmediata de los Concordatos'),
    ('de manera urgente', 'Tarifa plana del ITP para la compra de primera vivienda de segunda mano',
     'Implementar de manera urgente un programa de tarifa plana'),
    ('a la mayor brevedad posible', 'Aprobar una ley aragonesa sobre las bebidas energizantes',
     'Aprobar, a la mayor brevedad posible'),
    ('a lo largo de la legislatura', 'Cocina in situ en todos los colegios públicos',
     'a lo largo de la legislatura, todos los colegios públicos de Aragón dispongan de cocina in situ'),
    ('en la legislatura', 'Duplicar la inversión en cultura',
     'duplicar la inversión en el ámbito de la cultura en Aragón en la actual legislatura'),
    ('al final de la legislatura', 'Llegar al 6 % del PIB en educación pública',
     'alcanzar el 6% del PIB al final de la legislatura'),
    ('en 5-10 años', 'Plan de Revitalización de Barrios y Pueblos de Aragón',
     'con un horizonte de medio y largo plazo (5–10 años)'),
]

# Explicit repeals (literal quote, law).
REPEALS = [
    ('Proponer la derogación inmediata de los Concordatos', 'Concordatos del Estado con la Iglesia católica'),
]


ANIMAL_CRITERION = 'cada medida de protección animal va a la categoría más cercana: el marco legal y penal a «Justicia», la caza, la ganadería y la fauna a «Campo, mar y mundo rural», y los espectáculos con animales a «Lengua, cultura y memoria»'


def line_rows(doc):
    """Every line of the body with its page, font, size, colour and position; the pieces of one line joined by x."""
    rows = []
    for page_number, page in enumerate(doc, start=1):
        if page_number < 3:
            continue
        pieces = []
        for block in page.get_text('dict')['blocks']:
            for line in block.get('lines', []):
                spans = [s for s in line['spans'] if s['text'].strip()]
                if not spans:
                    continue
                first = spans[0]
                if first['size'] < 11.5 and line['bbox'][1] > 770:
                    continue
                pieces.append({
                    'x': line['bbox'][0], 'y': line['bbox'][1], 'text': ''.join(s['text'] for s in line['spans']).strip(),
                    'bold': BOLD in first['font'], 'size': round(first['size']), 'color': first['color'],
                })
        pieces = order_pieces(pieces)
        merged = []
        for piece in pieces:
            last = merged[-1] if merged else None
            if last and abs(last['y'] - piece['y']) < 4 and last['bold'] == piece['bold'] and piece['x'] > last['x']:
                last['text'] = f"{last['text']} {piece['text']}"
                continue
            merged.append(dict(piece, page=page_number))
        rows.extend(merged)
    return rows


def extract(pdf_path):
    doc = fitz.open(pdf_path)
    rows = line_rows(doc)
    presentation = Text()
    blocks, measures = [], []
    state = {'block': None, 'measure': None, 'title_open': False, 'prev_y': None, 'prev_page': None, 'heading20': None}
    anomalies = []

    def close_measure():
        state['measure'] = None
        state['title_open'] = False

    for row in rows:
        text, size, bold = row['text'], row['size'], row['bold']
        gap = state['prev_page'] == row['page'] and state['prev_y'] is not None and row['y'] - state['prev_y'] > 21
        state['prev_y'], state['prev_page'] = row['y'], row['page']

        if size >= 19 and bold:
            previous = state['heading20']
            if previous and previous['page'] == row['page'] and previous['color'] == row['color'] and row['y'] - previous['y'] < 30:
                previous['title'] = f"{previous['title']} {text}"
                previous['y'] = row['y']
            else:
                block = {'id': len(blocks) + 1, 'title': text, 'page': row['page'], 'color': row['color'], 'y': row['y'],
                         'intro': Text(), 'subs': []}
                blocks.append(block)
                state['heading20'] = block
                state['block'] = block
            close_measure()
            continue

        block = state['block']
        if block is None:
            if row['page'] >= 3 and size <= 12:
                if gap:
                    presentation.cut()
                presentation.add(text)
            continue

        if size == 16 and bold:
            block['subs'].append({'title': text, 'intro': Text()})
            close_measure()
            continue

        if bold and size == 12 and row['color'] == block['color']:
            match = NUMBER.match(text)
            if match:
                measure = {'code': int(match.group(1)), 'title': match.group(2), 'body': Text(), 'page': row['page'],
                           'block': block, 'sub': len(block['subs']) - 1 if block['subs'] else None}
                measures.append(measure)
                state['measure'] = measure
                state['title_open'] = True
                continue
            if state['measure'] is not None and state['title_open']:
                state['measure']['title'] = f"{state['measure']['title']} {text}"
                continue
            anomalies.append((row['page'], text))
            # A bold line without number inside a measure: part of its text.
            if state['measure'] is not None:
                state['measure']['body'].add(text)
                continue

        measure = state['measure']
        if BULLET.match(text) and (measure is None or measure.get('unnumbered')):
            # A block that has bullets and no numbered measures: each bullet is a measure (Plena inclusion).
            count = sum(1 for m in measures if m['block'] is block) + 1
            measure = {'code': count, 'title': '', 'body': Text(), 'page': row['page'], 'block': block,
                       'sub': len(block['subs']) - 1 if block['subs'] else None, 'unnumbered': True}
            measures.append(measure)
            state['measure'] = measure
            measure['body'].add(BULLET.sub('', text))
            state['title_open'] = False
            continue
        if measure is not None:
            state['title_open'] = False
            if BULLET.match(text):
                measure['body'].cut()
                measure['body'].add('– ' + BULLET.sub('', text))
            else:
                if gap:
                    measure['body'].cut()
                measure['body'].add(text)
            continue

        # Prose between the title of a block and its first measure: introduction of the block or of the subsection.
        target = block['subs'][-1]['intro'] if block['subs'] else block['intro']
        if gap:
            target.cut()
        target.add(BULLET.sub('– ', text) if BULLET.match(text) else text)

    return doc, presentation, blocks, measures, anomalies


def category_of(block_title, text):
    title = block_title.lower()
    category = next((c for pattern, c in BLOCK_CATEGORY if re.search(pattern, title)), None)
    if category is None:
        raise ValueError(f'Block without category: {block_title}')
    return category


def apply_commitments(measures):
    """Adds the figures, the deadlines and the repeals; each quote must be in one measure."""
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


def build(doc, presentation, blocks, raw, anomalies):
    if len(blocks) != TOTAL_BLOCKS:
        raise ValueError(f'Expected {TOTAL_BLOCKS} blocks; found {len(blocks)}: {[b["title"] for b in blocks]}')
    out_blocks, out_sections, out_measures = [], [], []
    used = defaultdict(int)
    for item in raw:
        used[item['block']['id']] += 1
    # A block with no measure: its text goes to the presentation of its page; the build stops to look at it.
    empty = [b['title'] for b in blocks if not used[b['id']]]
    if empty:
        raise ValueError(f'Blocks with no measure: {empty}')
    for block in blocks:
        title = sentence_case(block['title']).rstrip('.')
        out_blocks.append({'id': block['id'], 'titulo': title, 'lema': '', 'cita': '', 'intro': block['intro'].value(), 'pagina': block['page']})
        out_sections.append({
            'id': f"{block['id']}.1", 'bloque': block['id'], 'titulo': title, 'tituloFrase': title,
            'intro': '', 'pagina': block['page'],
            'subapartados': [{'titulo': sentence_case(s['title']), 'intro': s['intro'].value()} for s in block['subs']],
        })
    for item in raw:
        block = item['block']
        text = item['body'].value()
        if item.get('unnumbered'):
            cut = re.search(r'[.;:](?:\s|$)', text)
            first, rest = (text[:cut.end()].strip(), text[cut.end():].strip()) if cut else (text, '')
            item['title'], text = first, rest
        if not item.get('unnumbered') and text and not item['title'].rstrip().endswith(('.', ':', ';', '?', '!')) and (
            item['title'].rstrip().endswith(',') or text[:1].islower()
        ):
            # The bold title stops in the middle of a sentence: the title is the first sentence of the whole.
            whole = f"{item['title']} {text}"
            cut = re.search(r'[.;:](?:\s|$)', whole)
            item['title'], text = (whole[:cut.end()].strip(), whole[cut.end():].strip()) if cut else (whole, '')
        title = sentence_case(item['title']).rstrip('.')
        full = f'{title} {text}'
        category = category_of(block['title'], full)
        if re.search(r'animales', block['title'], re.I):
            category = animal_category(full)
        for block_pattern, pattern, other in MEASURE_CATEGORY:
            if re.search(block_pattern, block['title'], re.I) and re.search(pattern, title, re.I):
                category = other
                break
        out_measures.append({
            'n': len(out_measures) + 1,
            'bloque': block['id'],
            'seccion': f"{block['id']}.1",
            'pagina': item['page'],
            'subapartado': item['sub'],
            'titulo': title,
            'tituloFrase': short(title),
            'texto': text,
            'oculta': False,
            'categoria': category,
            'colectivos': found(TARGETS, full),
            'palancas': found(LEVERS, full),
            'territorios': found(TERRITORIES, full),
            'cifras': [],
            'plazo': None,
            'deroga': None,
        })
    figures, deadlines = apply_commitments(out_measures)
    return {
        'id': 'cha',
        'partido': 'Chunta Aragonesista',
        'siglas': 'CHA',
        'comunidad': 'Aragón',
        'color': '#ad0017',
        'colorClaro': '#f2c9ce',
        'programa': 'A favor de Aragón',
        'subtitulo': 'Programa electoral de Chunta Aragonesista para las elecciones a las Cortes de Aragón del 8 de febrero de 2026',
        'elecciones': 'Elecciones autonómicas de Aragón · 8 de febrero de 2026',
        'pdf': '/programas/cha-a-favor-de-aragon-2026.pdf',
        # The party took the file from its site after the election: the link is the copy of the Internet Archive.
        'fuentePdf': 'http://web.archive.org/web/20260123101534/https://www.chunta.org/wp-content/uploads/2026/01/Programa-electoral.pdf',
        'fuenteNoOficial': True,
        'paginas': len(doc),
        'fechaPdf': '2026-01-23',
        'unidadMedida': 'medida',
        'unidadMedidas': 'medidas',
        'presentacion': {'titulo': 'A favor de Aragón', 'texto': presentation.value()},
        'notaMetodo': METHOD_NOTE,
        'observaciones': [
            'La web de CHA ya no sirve el PDF (www.chunta.org/wp-content/uploads/2026/01/Programa-electoral.pdf): el enlace a la fuente '
            'lleva a la copia de Internet Archive del 23 de enero de 2026, que es la copia más antigua y la fecha que se da. '
            'Los metadatos del PDF dicen 2020 y no son fiables.',
            'El programa numera las medidas dentro de cada bloque (1.-, 2.-…) y en algunos bloques (Plena inclusión y partes de '
            'otros) solo da viñetas sin número. Aquí las medidas se numeran del 1 al 385 por su orden; la viñeta sin título '
            'toma su primera frase como título.',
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
    }, anomalies


METHOD_NOTE = "El texto se extrae de la copia del PDF de CHA para las elecciones a las Cortes de Aragón del 8 de febrero de 2026 ({pdf}; la fecha es la de la copia más antigua en Internet Archive, porque el partido ya no sirve el archivo). El programa numera las medidas dentro de cada bloque; aquí se numeran del 1 al {n} por su orden. En los bloques que solo traen viñetas, cada viñeta es una medida y su primera frase es el título. La categoría principal de cada medida sale de su bloque, con excepciones medida a medida; la taxonomía no tiene protección animal, por eso cada medida de «Derechos de los animales» va a la categoría más cercana: el marco legal y penal a «Justicia», la caza, la ganadería y la fauna a «Campo, mar y mundo rural», y los espectáculos con animales a «Lengua, cultura y memoria». Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. Las cifras, los plazos y las derogaciones se han revisado a mano. El número de página es el del PDF."


def main():
    program, anomalies = build(*extract(sys.argv[1]))
    if '--bloques' in sys.argv:
        for b in program['bloques']:
            n = sum(1 for m in program['medidas'] if m['bloque'] == b['id'])
            print(b['id'], b['pagina'], n, b['titulo'])
    print('anomalies:', anomalies)
    debug = sys.argv[sys.argv.index('--depurar') + 1] if '--depurar' in sys.argv else None
    write_program(program, sys.argv[2], debug)


if __name__ == '__main__':
    main()
