"""Extract ERC's framework program for the municipal elections of 28 May 2023 («Programa marc»).

    python scripts/extract_erc_am_2023.py PDF src/data/2023/municipales/programas/erc.json [--depurar FILE]

Layout of the PDF (160 pages; the body is pages 7 to 146, the annex of the SDGs is not read):
  - Metric Black 36: block (one of the transformations). Metric Bold 18: topic, a section of the site.
  - Metric Semibold 13, «N. TITLE (ODS …)»: numbered heading, a subsection. The cased title comes from the bookmarks.
  - Metric Bold 11: a smaller heading; «Proposta destacada», «Mesures» and «Accions» only announce a list.
  - A bullet «·» (Metric Black) starts a measure; its other lines are indented. «–» starts a sub-point of it.
  - Metric Light 10 at the margin: prose, the introduction of the section or subsection.
The introduction of the program (pages 7 to 10) is the presentation: it has no measures.
Measures have no numbers in the document: the number is the order in which they appear.
"""
import json
import re
import sys
import unicodedata
from collections import Counter

import fitz

PAGES = 160
FIRST, LAST = 7, 146
TOTAL_BLOCKS = 5
WHITE = 0xffffff
MARKERS = {'proposta destacada', 'mesures', 'accions'}

# The category of each topic. SUBSECTIONS and the keyword rules of CATEGORY_RULES change it.
TOPICS = {
    'El país sencer': 'rural',
    'Democràcia': 'democracia',
    'Administració pública': 'administracion',
    'Economia i finances': 'administracion',
    'Societat digital': 'innovacion',
    'Comunicació': 'democracia',
    'Seguretat': 'seguridad',
    'Memòria': 'identidad',
    'Feminismes': 'social',
    'LGTBI': 'social',
    'Medi ambient': 'energia',
    'Energia': 'energia',
    'Agricultura, ramaderia i alimentació': 'rural',
    'Política marítima i pesca': 'rural',
    'Benestar animal': 'rural',
    'Urbanisme': 'vivienda',
    'Mobilitat': 'infraestructuras',
    'Habitatge': 'vivienda',
    'Drets socials': 'social',
    'Salut': 'sanidad',
    'Esport': 'identidad',
    'Ciutadania i migracions': 'inmigracion',
    'Joventut': 'social',
    'Cooperació': 'exterior',
    'Política lingüística': 'identidad',
    'Educació': 'educacion',
    'Cultura': 'identidad',
    'Empresa': 'innovacion',
    'Emprenedoria i autònoms': 'empleo',
    'Comerç': 'innovacion',
    'Turisme': 'innovacion',
    'Consum': 'innovacion',
    'Universitats, recerca i innovació': 'innovacion',
    'Treball': 'empleo',
    'Ocupació': 'empleo',
    'Economia social': 'empleo',
}
TOPIC_NAMES = {'Política martíma i pesca': 'Política marítima i pesca'}
# Words of the heading of a subsection that give it another category than its topic.
SUBSECTIONS = [
    (r'cohesi[oó] social', 'social'),
    (r'innovaci[oó] rural', 'rural'),
    (r'digitalitzaci[oó] inclusiva', 'infraestructuras'),
    (r'transici[oó] ecol[oò]gica i mesures', 'energia'),
    (r'^governan[cç]a$', 'territorio'),
    (r'fiscalitat', 'fiscalidad'),
    (r'protecci[oó] civil', 'emergencias'),
    (r'viol[eè]ncies masclistes', 'seguridad'),
    (r'corresponsables|inf[aà]ncia|fam[ií]li', 'familia'),
    (r'habitatge', 'vivienda'),
    (r'transparència\. lluita contra la corrupci[oó]|lluita contra la corrupci[oó]', 'democracia'),
    (r'aigua', 'infraestructuras'),
    (r'gent gran|envelliment|depend[eè]ncia|discapacitat|diversitat funcional', 'social'),
]

TARGETS = {
    'empresas': r'\bempres(?:a|es|arial|arials)\b|\bindústr(?:ia|ies)\b|\bcomer(?:ç|ços|ciants)\b',
    'familias': r'\bfam[ií]li(?:a|es)\b|\bfamiliars?\b|\bconciliaci[oó]\b',
    'infancia': r'\binf[aà]n(?:cia|ts?)\b|\badolescents?\b|\bmenors?\b|\balumn(?:e|es|at)\b',
    'inmigrantes': r'\bmigraci(?:ó|ons)\b|\b(?:im)?migrants?\b|\bnouvinguts?\b|\brefugiats?\b|\basil\b',
    'jovenes': r'\bjov(?:e|es|ent|entut)\b',
    'rural': r'\bpages(?:ia|os|es)?\b|\bagr[aà]ri(?:a|es|s)?\b|\bpesquer(?:s|a|es)?\b|\bramader(?:ia|s|es)?\b|\bm[oó]n rural\b|\brurals?\b',
    'autonomos': r'\baut[oò]nom(?:s)?\b|\bpimes\b|\bemprenedor(?:s|es|ia)?\b',
    'agentes': r'\bpolicia(?:l|ls)?\b|\bpolicies\b|\bMossos\b',
    'mayores': r'\bpersones grans\b|\bgent gran\b|\bpensionistes?\b|\benvelliment\b',
    'discapacidad': r'\bdiscapacitats?\b|\bdepend[eè]ncia\b|\bdiversitat funcional\b',
    'mujeres': r'\bdones\b|\bfemin(?:isme|ista|istes|ismes)\b|\bmasclist(?:a|es)\b',
    'victimas': r'\bv[ií]ctim(?:a|es)\b',
    'pacientes': r'\bpacients?\b|\bsanit[aà]ri(?:a|es|s)?\b|\bsalut\b',
    'funcionarios': r'\bfuncionari(?:s|es|at)?\b|\b(?:treballador(?:s|es)?|servidor(?:s|es)?|empleat(?:s|des)?) p[uú]blic(?:s|a|ques)?\b|\bpersonal municipal\b',
}
LEVERS = {
    'ley': r'\bllei(?:s)?\b|\bderogar\b|\bordenan[cç](?:a|es)\b|\bnormativ(?:a|es)\b|\bmodificar\b|\bregula(?:r|ció)\b',
    'impuestos': r'\bfiscal(?:itat|s)?\b|\bimpost(?:os)?\b|\btax(?:a|es)\b|\btribut(?:s|ari|aris|ària|àries|ació)?\b|\bbonificaci(?:ó|ons)\b|\bIBI\b',
    'gasto': r'\bfinan[cç](?:ament|ar|ant)\b|\binversi(?:ó|ons)\b|\brecursos econ[oò]mics\b|\bpressupost(?:ari|os|àries)?\b|\bajut(?:s)?\b|\bsubvenci(?:ó|ons)\b|\bbe(?:ca|ques)\b',
    'organizacion': r'\bcrear\b|\bcreaci[oó]\b|\bag[eè]ncia\b|\borganisme\b|\boficin(?:a|es)\b|\bregidoria\b|\b(?:consell|taula|comissi[oó])(?:s)? (?:municipals?|de)\b',
    'plan': r'\bplans?\b|\bestrat[eè]gi(?:a|es)\b|\bprogram(?:a|es)\b|\bpacte(?:s)?\b|\bprotocols?\b',
}
TERRITORIES = {
    'Cataluña': r'\bCatalunya\b',
    'España': r'\bEspanya\b|\b[Ee]stat espanyol\b',
    'Unión Europea': r'\bUni[oó] Europea\b|\bUE\b',
    'País Valencià': r'\bPa[ií]s Valenci[aà]\b',
    'Illes Balears': r'\bIlles Balears\b',
}
DEADLINE = re.compile(r'\b(?:(?:abans (?:de|del)|fins (?:al?|el)|per al?|l[’\']any|horitz[oó](?: de| del)?) (?:20(?:2[3-9]|30|50))|primers? (?:100|cent) dies|primer any(?: de mandat)?)\b', re.I)


# The quantified commitments, read in the program: (value, unit, what it is, literal quote, measure that has the quote).
FIGURES = [
    ('100', 'Mb', 'Acceso a internet en todas las conexiones de fibra antes de 2025',
     'assolir un accés de 100 Mb a totes les connexions de fibra abans del 2025'),
    ('30 %', '', 'De la vivienda protegida pública, para jóvenes',
     'Establir que el 30 % dels habitatges de protecció públics es destinin a joves'),
    ('60 %', '', 'Recogida selectiva de residuos que deben garantizar los nuevos sistemas',
     'garanteixin la recollida selectiva de més del 60 %'),
    ('100 %', '', 'Modelo energético renovable al que quiere avanzar con cooperativas de consumo',
     'avançar a un model energètic 100 % renovable'),
    ('20 %', '', 'Peso mínimo de los ayuntamientos en el gasto público',
     'gestionant un volum per sobre del 20 % de la despesa pública'),
    ('0,7 %', '', 'De los recursos propios para cooperación, como horizonte',
     'amb l’horitzó de dedicar-hi el 0,7 % dels recursos propis'),
]
# Deadlines read one by one. «El primer any» of a free service is how long it lasts, not when it starts.
DEADLINES = {
    'abans del 2025': 'Acceso a internet de 100 Mb en todas las conexiones de fibra',
    'l’any 2025': 'Horarios de Cataluña equiparados a los europeos',
}
REPEALS = [('La derogació de la LRSAL', 'Ley de racionalización y sostenibilidad de la Administración local (LRSAL)')]


def key_findings_data(measures):
    full = {m['n']: f"{m['titulo']} {m['texto']}" for m in measures}

    def number_of(quote):
        found = [n for n, text in full.items() if quote in text]
        if len(found) != 1:
            raise ValueError(f'The quote is in {len(found)} measures: {quote}')
        return found[0]

    figures, deadlines = [], []
    for value, unit, text, quote in FIGURES:
        n = number_of(quote)
        figures.append({'valor': value, 'unidad': unit, 'texto': text, 'contexto': quote, 'medida': n})
        sentence = next(s for s in re.split(r'(?<=[.!?])\s+', full[n]) if quote in s)
        measures[n - 1]['cifras'].append(sentence.strip())
    for measure in measures:
        deadline = measure['plazo']
        if deadline not in DEADLINES:
            measure['plazo'] = None
            continue
        deadlines.append({'plazo': deadline, 'texto': DEADLINES[deadline], 'medida': measure['n']})
    if len(deadlines) != len(DEADLINES):
        raise ValueError(f'Expected {len(DEADLINES)} deadlines; found {deadlines}')
    for quote, law in REPEALS:
        measures[number_of(quote) - 1]['deroga'] = law
    return figures, deadlines


def clean(text):
    text = text.replace('­', '').replace('ﬁ', 'fi').replace('ﬂ', 'fl')
    return unicodedata.normalize('NFC', re.sub(r'\s+', ' ', text)).strip()


def page_rows(page):
    """The rows of a page: the pieces at the same height, from left to right."""
    pieces = []
    for block in page.get_text('dict')['blocks']:
        for line in block.get('lines', []):
            spans = [s for s in line['spans'] if s['color'] != WHITE]
            if not ''.join(s['text'] for s in spans).strip():
                continue
            x, y = line['bbox'][0], line['bbox'][1]
            if y < 60 or y > 790:
                continue
            pieces.append((y, x, spans))
    rows = []
    for y, x, spans in sorted(pieces, key=lambda p: (p[0], p[1])):
        if rows and abs(rows[-1]['y'] - y) < 3:
            rows[-1]['parts'].append((x, spans))
        else:
            rows.append({'y': y, 'parts': [(x, spans)]})
    for row in rows:
        row['parts'].sort(key=lambda p: p[0])
        spans = [s for _, part in row['parts'] for s in part]
        text = ''.join(s['text'] for s in spans)
        first = next(s for s in spans if s['text'].strip())
        row['text'] = clean(text)
        row['font'] = first['font'].split('-', 1)[-1]
        row['size'] = first['size']
        row['x'] = row['parts'][0][0]
        words = [(x, s) for x, part in row['parts'] for s in part if s['text'].strip() not in ('', '·')]
        row['text_x'] = next((s['bbox'][0] for _, s in words), row['x'])
    return rows


class Text:
    """Paragraphs made from the rows of a PDF."""

    def __init__(self):
        self.paragraphs = []
        self.fresh = True

    def add(self, line):
        if self.fresh or not self.paragraphs:
            self.paragraphs.append(line)
        else:
            self.paragraphs[-1] = join(self.paragraphs[-1], line)
        self.fresh = False

    def cut(self):
        self.fresh = True

    def value(self):
        return '\n\n'.join(p for p in self.paragraphs if p)


def join(before, after):
    if before.endswith('-') and after[:1].islower() and not re.search(r'\s-$', before):
        # A real hyphen of Catalan stays: «dur-hi», «donar-ne», «sud-est».
        if re.match(r'(?:hi|ho|ne|la|lo|les|los|se|nos|li|me|te|est|oest)\b', after):
            return before + after
        return before[:-1] + after
    return f'{before} {after}'


def key_of(title):
    """The letters of a heading, without the SDGs: the same for the page and for the bookmark."""
    title = re.sub(r'\(?\[?ODS.*$', '', title)
    return re.sub(r'\W', '', title).lower()[:40]


def extract(path):
    document = fitz.open(path)
    if len(document) != PAGES:
        raise ValueError(f'Expected {PAGES} pages; found {len(document)}')
    toc = [(level, clean(title), page) for level, title, page in document.get_toc()]
    numbered = {}
    for level, title, _ in toc:
        match = re.match(r'(\d+)\.\s*(.+)$', title)
        if level == 3 and match:
            numbered.setdefault(key_of(match.group(2)), clean(re.sub(r'\(ODS.*$', '', match.group(2))))

    blocks, sections, measures = [], [], []
    presentation = Text()
    state = {'block': None, 'section': None, 'sub': None, 'measure': None, 'heading': None, 'block_open': False}
    last_y = None

    def close_measure():
        state['measure'] = None

    def intro():
        if state['section'] is None:
            return presentation
        if state['sub'] is None:
            return state['section']['intro']
        return state['section']['subs'][state['sub']]['intro']

    for number in range(FIRST, LAST + 1):
        last_y = None
        for row in page_rows(document[number - 1]):
            text, font, size = row['text'], row['font'], row['size']
            gap = last_y is not None and row['y'] - last_y > 18
            last_y = row['y']
            if size < 8.9 or not text:
                continue
            if size > 30:  # block
                close_measure()
                if state['block_open']:
                    blocks[-1]['title'] = join(blocks[-1]['title'], text)
                else:
                    if text == 'Introducció':
                        state['block'] = None
                        continue
                    blocks.append({'title': text, 'page': number})
                    state.update(block=len(blocks), section=None, sub=None, block_open=True)
                continue
            state['block_open'] = False
            if state['block'] is None:  # the introduction of the program
                if gap:
                    presentation.cut()
                if size > 12:
                    presentation.cut()
                presentation.add(text)
                if size > 12:
                    presentation.cut()
                continue
            if size > 16:  # topic
                close_measure()
                name = TOPIC_NAMES.get(text, text)
                if name not in TOPICS:
                    raise ValueError(f'Unknown topic on page {number}: {name}')
                same = sum(1 for s in sections if s['block'] == state['block'])
                state['section'] = {'id': f"{state['block']}.{same + 1}", 'block': state['block'], 'title': name,
                                    'page': number, 'intro': Text(), 'subs': []}
                state.update(sub=None, heading=None)
                sections.append(state['section'])
                continue
            if size > 12:  # numbered heading, or its next row
                close_measure()
                match = re.match(r'(\d+)\.\s*(.+)$', text)
                if match:
                    state['section']['subs'].append({'n': int(match.group(1)), 'raw': match.group(2), 'intro': Text()})
                    state['sub'] = len(state['section']['subs']) - 1
                    state['heading'] = state['sub']
                elif state['heading'] is not None:
                    state['section']['subs'][state['heading']]['raw'] += ' ' + text
                else:
                    raise ValueError(f'Heading without a number on page {number}: {text}')
                continue
            state['heading'] = None
            if size > 10.7:  # small heading
                close_measure()
                if text.lower().strip(' :') not in MARKERS:
                    target = intro()
                    if gap or not target.paragraphs or not state.get('small'):
                        target.cut()
                    target.add(text)
                    state['small'] = True
                else:
                    state['small'] = False
                continue
            if state.pop('small', False):
                intro().cut()
            if text.startswith('·') and clean(text.lstrip('· ')) == 'Mesures:':
                close_measure()
                continue
            # A bullet before a lower-case word is a slip of the layout: the sentence goes on.
            if text.startswith('·') and clean(text.lstrip('· '))[:1].islower() and state['measure'] is not None:
                state['measure']['body'].add(clean(text.lstrip('· ')))
                continue
            if text.startswith('·'):
                content = clean(text.lstrip('· '))
                state['measure'] = {'section': state['section'], 'sub': state['sub'], 'page': number,
                                    'x': row['text_x'], 'body': Text()}
                measures.append(state['measure'])
                if content:
                    state['measure']['body'].add(content)
                continue
            current = state['measure']
            if current is not None:
                # Another page can be a left page: only the indent against the margin counts.
                if row['x'] > 96:
                    if re.match(r'[–—-]\s|[a-l]\)\s', text):
                        current['body'].cut()
                        text = re.sub(r'^[—-]\s', '– ', text)
                    elif gap:
                        current['body'].cut()
                    current['body'].add(text)
                    continue
                close_measure()
                intro().cut()
            if gap:
                intro().cut()
            intro().add(text)
    return document, numbered, blocks, sections, measures, presentation


def sentence_case(title):
    title = clean(re.sub(r'\(?\[?ODS.*$', '', title))
    return title[:1].upper() + title[1:].lower() if title.isupper() else title


def split_title(text):
    first = text.split('\n\n', 1)[0]
    match = re.search(r'(?<=[.!?])\s+(?=[A-ZÀ-Ý«“])', first)
    if not match:
        return first.strip(), text[len(first):].strip()
    return first[:match.start()].strip(), text[match.end():].strip()


def short(title):
    title = title.rstrip(' .:;')
    if len(title) > 125:
        title = title[:122].rsplit(' ', 1)[0].rstrip(' ,;:') + '…'
    return title[:1].upper() + title[1:]


def found(patterns, text):
    return [key for key, pattern in patterns.items() if re.search(pattern, text, re.I)]


def build(document, numbered, blocks, sections, raw, presentation):
    if len(blocks) != TOTAL_BLOCKS:
        raise ValueError(f'Expected {TOTAL_BLOCKS} blocks; found {[b["title"] for b in blocks]}')
    missing = set(TOPICS) - {s['title'] for s in sections}
    if missing:
        raise ValueError(f'Topics not found: {sorted(missing)}')
    out_sections = []
    for section in sections:
        subs = []
        for sub in section['subs']:
            # The bookmarks have the cased title; they put the headings of «Urbanisme» under another topic.
            title = numbered.get(key_of(sub['raw'])) or sentence_case(sub['raw'])
            sub['title'] = title
            subs.append({'titulo': f"{sub['n']}. {title}", 'intro': sub['intro'].value()})
        out_sections.append({'id': section['id'], 'bloque': section['block'], 'titulo': section['title'],
                             'tituloFrase': section['title'], 'intro': section['intro'].value(),
                             'pagina': section['page'], 'subapartados': subs})
    measures = []
    for item in raw:
        text = item['body'].value()
        if len(text) < 8:
            raise ValueError(f'Empty measure on page {item["page"]}: {text!r}')
        title, body = split_title(text)
        section = item['section']
        category = TOPICS[section['title']]
        if item['sub'] is not None:
            heading = section['subs'][item['sub']]['title'].lower()
            for pattern, other in SUBSECTIONS:
                if re.search(pattern, heading):
                    category = other
                    break
        deadline = DEADLINE.search(text)
        measures.append({
            'n': len(measures) + 1, 'bloque': section['block'], 'seccion': section['id'], 'pagina': item['page'],
            'subapartado': item['sub'], 'titulo': title, 'tituloFrase': short(title), 'texto': body,
            'oculta': False, 'categoria': category, 'colectivos': found(TARGETS, text),
            'palancas': found(LEVERS, text), 'territorios': found(TERRITORIES, text), 'cifras': [],
            'plazo': deadline.group(0) if deadline else None, 'deroga': None,
        })
    figures, deadlines = key_findings_data(measures)
    return {
        'id': 'erc',
        'partido': 'Esquerra Republicana - Acord Municipal',
        'siglas': 'ERC-AM',
        'comunidad': 'Cataluña',
        'resultados': ['am'],
        'color': '#ffa51f',
        'colorClaro': '#ffe9c7',
        'programa': 'Programa marc',
        'subtitulo': 'Programa marc d’Esquerra Republicana per a les eleccions municipals 2023',
        'elecciones': 'Elecciones municipales · 28 de mayo de 2023',
        'pdf': '/programas/erc-programa-marc-municipals-2023.pdf',
        'fuentePdf': 'https://static.esquerra.cat/arxius/programes/m2023_programa.pdf',
        'paginas': len(document),
        'fechaPdf': '2022-10-18',
        'unidadMedida': 'propuesta',
        'unidadMedidas': 'propuestas',
        'presentacion': {'titulo': 'Els municipis de la transformació republicana', 'texto': presentation.value()},
        'observaciones': [
            'Es el programa marco de Esquerra para los municipios: cada candidatura local tiene además su propio programa. '
            'El documento no numera las propuestas: cada viñeta es una, y el número es su orden. La fecha es la de creación del PDF.',
        ],
        'cifras': figures, 'plazos': deadlines, 'ordenPlazos': list(DEADLINES), 'verbos': [],
        'bloques': [{'id': i, 'titulo': b['title'], 'lema': '', 'cita': '', 'intro': '', 'pagina': b['page']}
                    for i, b in enumerate(blocks, 1)],
        'secciones': out_sections,
        'medidas': measures,
    }


def main():
    program = build(*extract(sys.argv[1]))
    if '--depurar' in sys.argv:
        with open(sys.argv[sys.argv.index('--depurar') + 1], 'w', encoding='utf-8') as out:
            for m in program['medidas']:
                out.write(f"{m['n']} [{m['seccion']}/{m['subapartado']}] p{m['pagina']} {m['categoria']}\n"
                          f"  {m['titulo']}\n  {m['texto']}\n")
    with open(sys.argv[2], 'w', encoding='utf-8') as out:
        json.dump(program, out, ensure_ascii=False, indent=1)
    print('blocks', [b['titulo'] for b in program['bloques']])
    print('sections', len(program['secciones']), 'measures', len(program['medidas']))
    print(Counter(m['categoria'] for m in program['medidas']).most_common())


if __name__ == '__main__':
    main()
