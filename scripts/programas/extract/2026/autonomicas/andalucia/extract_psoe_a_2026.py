"""Extract the program of the PSOE de Andalucia for the Parliament of Andalusia election of 17 May 2026.

    python scripts/extract_psoe_a_2026.py PDF src/data/2026/autonomicas/andalucia/programas/psoe.json [--depurar FILE]

The PDF («Programa de Gobierno 2026», «Plan Montero 2026», 156 pages) has two columns of text (left x ~ 34, right x ~ 315).
  - Divider page, FuturaStd-BookOblique 30 white: title of a block. The divider of page 4 opens the introduction
    («Un nuevo sistema andaluz de bienestar…», page 5): it is the presentation and has no measures.
  - FuturaStd-BoldOblique 14-15 green (x ~ 64), full width: title of a section.
  - FuturaStd-HeavyOblique 13 green, or FuturaStd-Heavy 11 in capitals: title of a subsection, in one column.
  - A bullet «•» at the margin of a column starts a measure; the lines indented by 14 points continue it, and a bullet
    indented by 14 points is a point of the measure.
  - The page header (y < 30) and the page number (y > 800) are ignored.
The program does not number its measures: each bullet is one, numbered by its order; its first sentence is its title.
Bullets on pages 5 and 70 list the failures of the PP government (not proposals): they go to the introduction.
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
    LEVERS, TARGETS, Text, animal_category, clean, found, sentence_case, short, write_program,
)

TOTAL_BLOCKS = 6
PRESENTATION_PAGE = 4
DIAGNOSIS_PAGES = {5, 70}
BULLET = re.compile(r'^•\s*')
LEFT_MARGIN, RIGHT_MARGIN = 34, 315

BLOCKS = {
    6: 'Salvar la sanidad pública y transformarla mirando al futuro',
    26: 'La vivienda como derecho: la alternativa socialista para la mayoría social',
    38: 'Un contrato educativo andaluz: garantizar oportunidades y construir futuro',
    51: 'Nuevo pilar del bienestar',
    67: 'Una nueva modernización',
    115: 'Igualdad, democracia y orgullo',
}

BLOCK_CATEGORY = {1: 'sanidad', 2: 'vivienda', 3: 'educacion', 4: 'social', 5: 'innovacion', 6: 'social'}

SECTION_CATEGORY = [
    (r'voz propia|financiaci[oó]n justa', 'fiscalidad'),
    (r'infraestructuras para el bienestar|movilidad sostenible', 'infraestructuras'),
    (r'conectividad digital|infraestructuras industriales|conocimiento e innovaci|modernizaci[oó]n sostenible', 'innovacion'),
    (r'empleo, igualdad de oportunidades', 'empleo'),
    (r'preparar andaluc[ií]a', 'innovacion'),
    (r'autogobierno|municipalismo', 'territorio'),
    (r'democracia, transparencia', 'democracia'),
    (r'identidad digital', 'democracia'),
    (r'identidad andaluza', 'identidad'),
    (r'proteger a las personas', 'seguridad'),
    (r'abierta al mundo', 'exterior'),
    (r'bienestar animal|ampliando derechos|andaluc[ií]a de derechos|feminista', 'social'),
]

# The subsection title decides the category when it names a topic of the taxonomy (first match).
SUB_CATEGORY = [
    (r'violencia|machista|acoso|trata', 'seguridad'),
    (r'justicia|tribunales|jueces', 'justicia'),
    (r'emergencias|incendios|protecci[oó]n civil|catástrofes|resiliencia', 'emergencias'),
    (r'migra|refugio|asilo', 'inmigracion'),
    (r'agricultur|ganader|pesca|rural|monte|forestal|campo|agroaliment', 'rural'),
    (r'energ|renovable|clim[aá]tic|residuos|econom[ií]a circular|descarboniz', 'energia'),
    (r'\bagua\b|h[ií]drico|sequ[ií]a|infraestructuras', 'infraestructuras'),
    (r'fiscal|impuestos|tribut', 'fiscalidad'),
    (r'vivienda|alquiler|urbanismo', 'vivienda'),
    (r'sanitari|sanidad|salud', 'sanidad'),
    (r'educaci[oó]n|universidad|formaci[oó]n profesional|escuela|docente', 'educacion'),
    (r'cultura|deporte|memoria|patrimonio|flamenco|lengua', 'identidad'),
    (r'infancia|familias|natalidad|conciliaci', 'familia'),
    (r'empleo|trabajo|paro|aut[oó]nomos|emprend|salario', 'empleo'),
    (r'defensa|fuerzas armadas', 'defensa'),
    (r'europa|cooperaci[oó]n|exterior|paz', 'exterior'),
]

TERRITORIES = {
    'Andalucía': r'\bAndaluc[ií]a\b|\bandalu(?:z|za|ces|zas)\b|\bJunta\b|\bSevilla\b|\bM[aá]laga\b|\bC[aá]diz\b|\bGranada\b|\bJa[eé]n\b|\bAlmer[ií]a\b|\bHuelva\b|\bC[oó]rdoba\b',
    'España': r'\bEspa[ñn]a\b|\bGobierno de Espa|\bEstado\b',
    'Unión Europea': r'\bUni[oó]n Europea\b|\bUE\b|\bEuropa\b|\beuropeos?\b|\bBruselas\b',
}

# Quantified commitments (value, unit, what it is, literal quote), deadlines and repeals: filled in after reading.
FIGURES = [
    ('18.000', 'profesionales', 'Profesionales que necesita contratar el sistema sanitario',
     'Contratar a los 18.000 profesionales que necesita el sistema'),
    ('18.000', 'profesionales sanitarios', 'Plan de Recuperación del Talento Sanitario',
     'incorporar, de forma urgente, 18.000 profesionales sanitarios'),
    ('24-48', 'horas', 'Plazo máximo de respuesta presencial en Atención Primaria',
     'respuesta presencial en un plazo máximo de 24 a 48 horas'),
    ('30', 'días', 'Espera máxima para las primeras consultas hospitalarias',
     'un tiempo máximo de espera de 30 días para las primeras consultas'),
    ('30', 'días', 'Plazo máximo para las pruebas diagnósticas',
     'pruebas diagnósticas en un plazo máximo de 30 días'),
    ('15', 'días', 'Plazo máximo de las consultas de salud mental',
     'consultas en un plazo máximo de 15 días'),
    ('5 %', 'del presupuesto municipal', 'Parte del presupuesto de los ayuntamientos para vivienda',
     'al menos, el 5% de su presupuesto a la construcción de viviendas'),
    ('100 %', 'del seguro de impago', 'Bonificación fiscal del seguro de impago del alquiler (máximo 600 euros al año)',
     'hasta el 100 % del coste del seguro de impago del alquiler, con un máximo de 600 euros anuales'),
    ('30 %', 'de las viviendas', 'Reserva para jóvenes en el Plan Andaluz de Vivienda para el Alquiler Asequible',
     'Aprobar un Plan Andaluz de Vivienda para el Alquiler Asequible que reserve al menos el 30 % de las viviendas'),
    ('50 %', 'de las VPO', 'Reserva de vivienda protegida a jóvenes menores de 35 años y colectivos vulnerables',
     'reservando al menos el 50 % de las VPO a jóvenes menores de 35 años'),
    ('18', 'alumnos por aula', 'Ratio máxima en Educación Infantil (calendario 2026-2030)',
     '18 alumnos y alumnas en Educación Infantil'),
    ('15', 'alumnos por aula', 'Ratio máxima en aulas con necesidades educativas especiales',
     'Máximo de 15 alumnos y alumnas en aulas con NEE'),
    ('250', 'alumnos por orientador', 'Ratio de orientación en Secundaria',
     'ratio de orientación en Secundaria de 250 alumnos y alumnas por orientador'),
    ('6.000', 'plazas', 'Plazas de acceso a Cátedras durante la legislatura',
     'Convocaremos, durante la legislatura, un mínimo de 6.000 plazas de acceso a Cátedras'),
    ('1', 'puesto por cada 300 alumnos', 'Ratio mínima de personal administrativo en los centros',
     'al menos un puesto por cada 300 alumnos y alumnas'),
    ('30 %', 'de reducción', 'Mortalidad en las carreteras andaluzas respecto a 2025',
     'Reduciremos en un 30% la mortalidad en las carreteras andaluzas'),
    ('2 %', 'del PIB andaluz', 'Inversión en I+D+i antes de 2030',
     'alcanzando el 2 % del PIB andaluz en I+D+i antes de 2030'),
    ('2 %', 'del PIB andaluz', 'Financiación de las universidades públicas (como mínimo)',
     'hasta alcanzar, como mínimo, el 2 % del PIB andaluz'),
    ('135', 'millones de euros', 'Remanentes que devolvería a las universidades',
     'devolviendo íntegramente los 135 millones'),
    ('50 %', 'más de financiación', 'Prevención de la violencia contra las mujeres y atención a las víctimas',
     'Incrementar en un 50% la financiación actual destinada a las políticas de prevención de la violencia contra las mujeres'),
    ('50 %', 'del canon del agua', 'Parte del canon del agua que se transferiría a los ayuntamientos (como mínimo)',
     'al menos, un 50% de las cuantías recaudadas en concepto de canon del agua'),
    ('5 millones', 'euros', 'Fondo de financiación incondicionada para las entidades locales autónomas',
     'Incrementaremos a 5 millones el Fondo de financiación incondicionada'),
    ('25', 'euros por andaluz', 'Gasto en políticas deportivas',
     'destinar 25 euros por andaluz y andaluza'),
    ('0,7 %', 'de la renta', 'Ayuda Oficial al Desarrollo en 2030',
     'alcanzar el 0,7 % de la Ayuda Oficial al Desarrollo en 2030'),
]

# When a measure is applied (plazo, what, literal quote).
DEADLINES = [
    ('de forma inmediata', 'Aplicar la Ley estatal de vivienda y declarar zonas tensionadas',
     'Aplicar de forma inmediata la Ley Estatal 12/2023 por el Derecho a la Vivienda'),
    ('de forma inmediata', 'Ampliar el Fondo de Contingencia ante emergencias',
     'Ampliaremos de forma inmediata la dotación del Fondo de Contingencia'),
    ('de manera inmediata', 'Recuperar el complemento específico y el de trayectoria profesional',
     'Recuperaremos de manera inmediata el complemento específico y el de trayectoria profesional'),
    ('de inmediato', 'Restablecer el control previo en los contratos de emergencia del SAS',
     'restableceremos de inmediato el control previo en contratos de emergencia'),
    ('inmediatamente', 'Poner en marcha la Participación Provincial en los Ingresos de la Comunidad',
     'Pondremos en marcha inmediatamente el mecanismo de Participación Provincial'),
    ('en los cien primeros días', 'Derogar la Ley de Vivienda del Gobierno de Moreno Bonilla',
     'Derogar la Ley de Vivienda aprobada por el Gobierno de Moreno Bonilla en los cien primeros días'),
    ('en los primeros 3 meses de legislatura', 'Reactivar el Pacto Andaluz por la Igualdad y contra la Violencia de Género',
     'Reactivar en los primeros 3 meses de legislatura el Pacto Andaluz por la Igualdad'),
    ('en los 6 primeros meses del año', 'Acabar con las listas de espera sanitarias',
     'Acabaremos con las listas de espera en los 6 primeros meses del año'),
    ('en los primeros 12 meses de legislatura', 'Aprobar la Estrategia Andaluza de Igualdad 2026-2030',
     'Aprobar en los primeros 12 meses de legislatura una Estrategia Andaluza de Igualdad'),
    ('en el plazo máximo de 12 meses', 'Aprobar los Planes de Igualdad de las empresas públicas de la Junta',
     'Aprobaremos en el plazo máximo de 12 meses los Planes de Igualdad'),
    ('en el primer año', 'Aprobar un Plan de Equidad Sanitaria Territorial',
     'Aprobar en el primer año un Plan de Equidad Sanitaria Territorial'),
    ('durante el primer año de legislatura', 'Informe sobre el coste real de los servicios de dependencia',
     'Durante el primer año de legislatura elaboraremos un informe consensuado'),
    ('durante la legislatura', 'Convocar un mínimo de 6.000 plazas de Cátedras',
     'Convocaremos, durante la legislatura, un mínimo de 6.000 plazas de acceso a Cátedras'),
    ('en la próxima legislatura', 'Reducir un 30 % la mortalidad en las carreteras',
     'Reduciremos en un 30% la mortalidad en las carreteras andaluzas en la próxima legislatura'),
    ('con un calendario 2026–2030', 'Reducir progresivamente las ratios de alumnado por aula',
     'con un calendario 2026–2030'),
    ('antes de 2030', 'Llegar al 2 % del PIB andaluz en I+D+i',
     'alcanzando el 2 % del PIB andaluz en I+D+i antes de 2030'),
    ('en 2030', 'Llegar al 0,7 % en Ayuda Oficial al Desarrollo',
     'alcanzar el 0,7 % de la Ayuda Oficial al Desarrollo en 2030'),
]

REPEALS = [
    ('Derogar la Ley de Vivienda aprobada por el Gobierno de Moreno Bonilla', 'Ley de Vivienda aprobada por el Gobierno de Moreno Bonilla'),
    ('Derogar la LUPA', 'Ley de Universidades Públicas de Andalucía (LUPA)'),
]


def read_rows(doc):
    """Lines of the body with their page, column and kind (block, section, sub, text), in reading order."""
    pages = []
    for page_number, page in enumerate(doc, start=1):
        if page_number < PRESENTATION_PAGE:
            continue
        lines = []
        for block in page.get_text('dict')['blocks']:
            for line in block.get('lines', []):
                spans = [s for s in line['spans'] if s['text'].strip()]
                x, y = line['bbox'][0], line['bbox'][1]
                if not spans or y < 30 or y > 800:
                    continue
                first = spans[0]
                text = clean(''.join(s['text'] for s in line['spans'])) if False else ''.join(s['text'] for s in line['spans']).strip()
                font, size, color = first['font'], round(first['size']), first['color']
                kind = 'text'
                if color == 0xffffff and size >= 29:
                    kind = 'block'
                elif 'BoldOblique' in font and size in (14, 15) and x < 80:
                    kind = 'section'
                elif 'HeavyOblique' in font and size == 13:
                    kind = 'sub'
                elif font.endswith('-Heavy') and size == 11 and re.sub(r'[^A-Za-zÁÉÍÓÚÑáéíóúñ]', '', text).isupper():
                    kind = 'sub'
                lines.append({'page': page_number, 'x': x, 'y': y, 'text': text, 'kind': kind,
                              'col': 0 if x < 300 else 1})
        # Join the lines of a heading (same kind, same column, close one to the other).
        lines.sort(key=lambda r: (r['col'], r['y']))
        merged = []
        for row in lines:
            last = merged[-1] if merged else None
            if (row['kind'] in ('block', 'section', 'sub') and last and last['kind'] == row['kind']
                    and (last['col'] == row['col'] or row['kind'] != 'sub') and 0 < row['y'] - last['y_end'] < (45 if row['kind'] == 'block' else 22)):
                last['text'] = f"{last['text']} {row['text']}"
                last['y_end'] = row['y']
                continue
            merged.append(dict(row, y_end=row['y']))
        separators = sorted(r['y'] for r in merged if r['kind'] in ('block', 'section'))
        for row in merged:
            row['zone'] = sum(1 for y in separators if y <= row['y'] + 0.5)
            row['order'] = -1 if row['kind'] in ('block', 'section') else row['col']
        merged.sort(key=lambda r: (r['zone'], r['order'], r['y']))
        pages.extend(merged)
    return pages


def extract(pdf_path):
    doc = fitz.open(pdf_path)
    rows = read_rows(doc)
    presentation = Text()
    blocks, sections, measures = [], [], []
    state = {'block': None, 'section': None, 'sub': None, 'measure': None, 'mode': 'start', 'prev': None}

    def ensure_section(page):
        if state['section'] is None:
            block = state['block']
            section = {'id': f"{block['id']}.{sum(1 for s in sections if s['block'] is block) + 1}", 'block': block,
                       'title': block['title'], 'page': page, 'intro': Text(), 'subs': []}
            sections.append(section)
            state['section'], state['sub'] = section, None
        return state['section']

    for row in rows:
        text, kind, page = row['text'], row['kind'], row['page']
        prev = state['prev']
        gap = prev is not None and prev['page'] == page and prev['col'] == row['col'] and row['y'] - prev['y'] > 19
        state['prev'] = row

        if kind == 'block':
            if page == PRESENTATION_PAGE:
                state['mode'] = 'presentation'
                continue
            title = BLOCKS.get(page)
            if title is None:
                raise ValueError(f'Unknown divider on page {page}: {text}')
            block = {'id': len(blocks) + 1, 'title': title, 'page': page, 'intro': Text()}
            blocks.append(block)
            state.update(block=block, section=None, sub=None, measure=None, mode='body')
            continue
        if state['mode'] == 'presentation':
            if kind == 'text':
                if gap:
                    presentation.cut()
                if BULLET.match(text):
                    presentation.cut()
                    text = '– ' + BULLET.sub('', text)
                presentation.add(text)
            continue
        if state['block'] is None:
            continue

        if kind == 'section':
            block = state['block']
            section = {'id': f"{block['id']}.{sum(1 for s in sections if s['block'] is block) + 1}", 'block': block,
                       'title': text, 'page': page, 'intro': Text(), 'subs': []}
            sections.append(section)
            state.update(section=section, sub=None, measure=None)
            continue
        if kind == 'sub':
            section = ensure_section(page)
            sub = {'title': text, 'intro': Text()}
            section['subs'].append(sub)
            state.update(sub=sub, measure=None)
            continue

        section = ensure_section(page)
        margin = LEFT_MARGIN if row['col'] == 0 else RIGHT_MARGIN
        indented = row['x'] >= margin + 8
        measure = state['measure']
        if BULLET.match(text):
            if indented and measure is not None:
                measure['body'].cut()
                measure['body'].add('– ' + BULLET.sub('', text))
                continue
            if page in DIAGNOSIS_PAGES:
                target = state['sub']['intro'] if state['sub'] else section['intro']
                target.cut()
                target.add('– ' + BULLET.sub('', text))
                state['measure'] = None
                continue
            lead = measures[-1] if measures else None
            if lead is not None and lead['section'] is section and lead['sub'] == (len(section['subs']) - 1 if section['subs'] else None)                     and lead['body'].value().endswith(':'):
                # The previous measure is a lead-in («…un sistema que:»): this bullet is one of its points.
                lead['body'].cut()
                lead['body'].add('– ' + BULLET.sub('', text))
                state['measure'] = lead
                continue
            measure = {'section': section, 'sub': len(section['subs']) - 1 if section['subs'] else None, 'page': page, 'body': Text()}
            measures.append(measure)
            state['measure'] = measure
            measure['body'].add(BULLET.sub('', text))
            continue
        if measure is not None and indented:
            measure['body'].add(text)
            continue
        state['measure'] = None
        target = state['sub']['intro'] if state['sub'] else section['intro']
        if gap:
            target.cut()
        target.add(text)

    return doc, presentation, blocks, sections, measures


PROPER_NOUNS = ['Andalucía', 'Europa', 'España', 'Bruselas', 'Junta de Andalucía', 'Unión Europea', 'LGTBI', 'LGTBIQA+', 'Sevilla', 'Málaga',
                'Granada', 'Almería', 'Córdoba', 'Huelva', 'Jaén', 'Cádiz', 'Mediterráneo', 'Doñana', 'Estado', 'Gobierno', 'UE', 'IA', 'PP', 'FP']


def fix_case(text):
    """Sentence case for a title written in capitals; the names of places keep their capital letter."""
    text = text.strip().lower()
    for noun in PROPER_NOUNS:
        text = re.sub(rf'(?<![\wáéíóúñ]){re.escape(noun.lower())}(?![\wáéíóúñ])', noun, text)
    text = re.sub(r'(^|[.?!]\s+)([a-záéíóúñ])', lambda m: m.group(1) + m.group(2).upper(), text)
    return text[:1].upper() + text[1:]


def category_of(block_id, section_title, sub_title):
    text = (sub_title or '').lower()
    for pattern, category in SUB_CATEGORY:
        if sub_title and re.search(pattern, text, re.I):
            return category
    for pattern, category in SECTION_CATEGORY:
        if re.search(pattern, section_title, re.I):
            return category
    return BLOCK_CATEGORY[block_id]


def refine_category(category, title, section_title='', full=''):
    if re.search(r'bienestar animal', section_title, re.I):
        return animal_category(full)
    """A housing measure inside the youth employment section is a housing measure."""
    if category == 'empleo' and re.search(r'\bvivienda|\bVPO\b', title, re.I):
        return 'vivienda'
    return category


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
    out_blocks = [{'id': b['id'], 'titulo': b['title'], 'lema': '', 'cita': '', 'intro': '', 'pagina': b['page']} for b in blocks]
    out_sections, out_measures = [], []
    used = [s for s in sections if any(m['section'] is s for m in raw)]
    # A section with no measure is joined to the previous one of its block (its introduction goes to it).
    renumber = {}
    count = {}
    for section in used:
        count[section['block']['id']] = count.get(section['block']['id'], 0) + 1
        renumber[id(section)] = f"{section['block']['id']}.{count[section['block']['id']]}"
    for block in blocks:
        if not any(m['section']['block'] is block for m in raw):
            raise ValueError(f"Block with no measure: {block['title']}")
    for section in used:
        title = fix_case(section['title']).rstrip('.')
        out_sections.append({
            'id': renumber[id(section)], 'bloque': section['block']['id'], 'titulo': title, 'tituloFrase': short(title),
            'intro': section['intro'].value(), 'pagina': section['page'],
            'subapartados': [{'titulo': fix_case(s['title']), 'intro': s['intro'].value()} for s in section['subs']],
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
            'seccion': renumber[id(section)],
            'pagina': item['page'],
            'subapartado': item['sub'],
            'titulo': title,
            'tituloFrase': short(title),
            'texto': text,
            'oculta': False,
            'categoria': refine_category(category_of(section['block']['id'], section['title'], sub_title), title, section['title'], full),
            'colectivos': found(TARGETS, full),
            'palancas': found(LEVERS, full),
            'territorios': found(TERRITORIES, full),
            'cifras': [],
            'plazo': None,
            'deroga': None,
        })
    figures, deadlines = apply_commitments(out_measures)
    return {
        'id': 'psoe',
        'partido': 'Partido Socialista Obrero Español de Andalucía',
        'siglas': 'PSOE-A',
        'comunidad': 'Andalucía',
        'color': '#e30613',
        'colorClaro': '#f7c3c7',
        'programa': 'Plan Montero 2026',
        'subtitulo': 'Programa de Gobierno 2026 · Programa electoral del PSOE de Andalucía para las elecciones al Parlamento de Andalucía del 17 de mayo de 2026',
        'elecciones': 'Elecciones autonómicas de Andalucía · 17 de mayo de 2026',
        'pdf': '/programas/psoe-a-plan-montero-2026.pdf',
        'fuentePdf': 'https://defiendelopublico.es/PROGRAMA%20ELECTORAL%20MARIA%20JESUS%20MONTERO.pdf',
        'fuenteNoOficial': True,
        'paginas': len(doc),
        'fechaPdf': '2026-04-30',
        'unidadMedida': 'medida',
        'unidadMedidas': 'medidas',
        'presentacion': {'titulo': 'Un nuevo sistema andaluz de bienestar que defienda lo público', 'texto': presentation.value()},
        'notaMetodo': METHOD_NOTE,
        'observaciones': [
            'El PDF viene de la web de la campaña de la candidata (defiendelopublico.es), no de la web del PSOE de Andalucía; '
            'por eso la ficha lo marca como copia no oficial. La fecha es la de creación del PDF.',
            'El programa no numera las medidas: cada viñeta es una medida, numeradas del 1 al '
            f'{len(out_measures)} por su orden, y su primera frase es el título. Las viñetas que describen los fallos del '
            'gobierno del PP (páginas 5 y 70) no son propuestas y van a la introducción.',
        ],
        'cifras': figures,
        'plazos': deadlines,
        'ordenPlazos': list(dict.fromkeys(d[0] for d in DEADLINES)),
        'verbos': [],
        'bloques': out_blocks,
        'secciones': out_sections,
        'medidas': out_measures,
    }


METHOD_NOTE = "El texto se extrae de una copia del programa «Plan Montero» publicada en defiendelopublico.es, no de la web del partido ({pdf}; la fecha es la de creación del archivo). El documento tiene dos columnas y no numera sus medidas: cada viñeta es una medida, numeradas del 1 al {n} por su orden, y su primera frase es el título. Las viñetas anidadas son parte de la medida de la que cuelgan. Los fallos del PP que el programa enumera en el diagnóstico no son medidas y están en la presentación. La categoría principal de cada medida sale de su subapartado, de su sección o de su bloque; la taxonomía no tiene protección animal, por eso cada medida de «Bienestar animal» va a la categoría más cercana: el marco legal y penal a «Justicia», la caza, la ganadería y la fauna a «Campo, mar y mundo rural», y los espectáculos con animales a «Lengua, cultura y memoria». Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. Las cifras, los plazos y las derogaciones se han revisado a mano. El número de página es el del PDF."


def main():
    program = build(*extract(sys.argv[1]))
    debug = sys.argv[sys.argv.index('--depurar') + 1] if '--depurar' in sys.argv else None
    write_program(program, sys.argv[2], debug)


if __name__ == '__main__':
    main()
