"""Extract UPN's joint foral and municipal program for 28 May 2023 («Elecciones Forales y Municipales 2023»).

    python scripts/extract_upn_2023.py PDF src/data/2023/municipales/programas/upn.json [--depurar FILE]

Layout of the PDF (164 pages; presentation on pages 2-3, index on 4-5, body on pages 6 to 164):
  - GlosaHeadline-Roman 46 white on red divider page: block (3 blocks).
  - GlosaHeadline-Roman 20 black: numbered section («1.1. Fuero y autogobierno», 34 sections).
  - TheFuture-Bold 12 red: numbered subsection code («1.1.1.»); TheFuture-Medium 12 black: ALL-CAPS subsection title.
  - A bullet «•» (TheFuture-Light 12, x ~ 165.6) starts a measure; continuation lines and sub-bullets («o», «*») are indented (x > 170).
  - Left margin (x < 140) and page footer (y > 760) are ignored.
Measures have no numbers in the document: the number is the order in which they appear.
"""
import json
import re
import sys
import unicodedata
from collections import Counter

import fitz

PAGES = 164
PRESENTATION_PAGES = (2, 3)
FIRST, LAST = 6, 164
TOTAL_BLOCKS = 3
TOTAL_SECTIONS = 34
WHITE = 0xffffff
RED = 0xee302f

# Default category of each section; SUBSECTIONS can override it.
SECTIONS = {
    '1.1': 'territorio',
    '1.2': 'exterior',
    '1.3': 'territorio',
    '1.4': 'democracia',
    '1.5': 'identidad',
    '1.6': 'identidad',
    '1.7': 'identidad',
    '2.1': 'empleo',
    '2.2': 'fiscalidad',
    '2.3': 'innovacion',
    '2.4': 'infraestructuras',
    '2.5': 'innovacion',
    '2.6': 'innovacion',
    '2.7': 'empleo',
    '2.8': 'empleo',
    '2.9': 'rural',
    '2.10': 'territorio',
    '2.11': 'energia',
    '2.12': 'innovacion',
    '2.13': 'administracion',
    '2.14': 'seguridad',
    '3.1': 'sanidad',
    '3.2': 'educacion',
    '3.3': 'social',
    '3.4': 'social',
    '3.5': 'social',
    '3.6': 'social',
    '3.7': 'social',
    '3.8': 'inmigracion',
    '3.9': 'social',
    '3.10': 'familia',
    '3.11': 'vivienda',
    '3.12': 'exterior',
    '3.13': 'identidad',
}

SUBSECTIONS = [
    (r'justicia independiente', 'justicia'),
    (r'transparen|corrupci[oó]n|participaci[oó]n ciudadana', 'democracia'),
    (r'protecci[oó]n civil|incendios forestales', 'emergencias'),
    (r'violencia sexual|violencia de g[eé]nero', 'seguridad'),
    (r'despoblamiento|medio rural', 'rural'),
    (r'agua|saneamiento|depuraci[oó]n', 'infraestructuras'),
    (r'emancipaci[oó]n juvenil', 'vivienda'),
    (r'desempleo juvenil|pleno empleo', 'empleo'),
]

TARGETS = {
    'empresas': r'\bempres(?:a|as|arial|ariales)\b|\bindustri(?:a|as|al|ales)\b|\bcomerci(?:o|os|antes)\b|\bpymes?\b',
    'familias': r'\bfamili(?:a|as|ar|ares)\b|\bconciliaci[oó]n\b|\bpadres\b|\bmadres\b',
    'infancia': r'\binfancia\b|\bniñ(?:o|a|os|as)\b|\bmenores?\b|\balumn(?:o|a|os|as|ado)\b|\badolescentes?\b',
    'inmigrantes': r'\bmigraci(?:ó|o)n\b|\b(?:in)?migrantes?\b|\bextranjer(?:o|a|os|as)\b|\basilad(?:o|a|os|as)\b',
    'jovenes': r'\bj[oó]ven(?:es)?\b|\bjuventud\b|\bjuvenil(?:es)?\b',
    'rural': r'\bagr[ií]col(?:a|as)\b|\bagricultor(?:es|as)?\b|\bganader(?:ía|o|a|os|as)\b|\bsector primario\b|\bmedio rural\b|\bzonas? rurales?\b|\bdespoblaci[oó]n\b',
    'autonomos': r'\baut[oó]nom(?:o|a|os|as)\b|\bemprendedor(?:es|as|a)?\b|\bemprendimiento\b',
    'agentes': r'\bpolic[ií]a(?:l|les|s)?\b|\bguardia civil\b|\bbomberos?\b',
    'mayores': r'\bpersonas mayores\b|\bmayores de \d+\b|\bjubilad(?:o|a|os|as)\b|\benvejecimiento\b|\bpensionistas?\b',
    'discapacidad': r'\bdiscapacidad(?:es)?\b|\bdependencia\b|\bdependientes?\b|\baccesibilidad\b',
    'mujeres': r'\bmujer(?:es)?\b|\bigualdad entre mujeres y hombres\b|\bviolencia de g[eé]nero\b|\bbrecha salarial\b',
    'victimas': r'\bv[ií]ctim(?:a|as)\b',
    'pacientes': r'\bpacientes?\b|\bsanitari(?:o|a|os|as)\b|\bsalud\b|\bhospital(?:es|aria|ario)?\b',
    'funcionarios': r'\bfuncionari(?:o|a|os|as)\b|\bempleados? p[uú]blicos?\b|\bpersonal de la administraci[oó]n\b|\bprofesorado\b|\bdocentes?\b',
}

LEVERS = {
    'ley': r'\bley(?:es)?\b|\bderogar(?:emos)?\b|\bnormativa\b|\bdecreto\b|\bmodificar(?:emos)?\b|\breglament',
    'impuestos': r'\bfiscal(?:es|idad)?\b|\bimpuesto(?:s)?\b|\bIRPF\b|\btasa(?:s)?\b|\btribut(?:o|os|aci[oó]n|aria|ario)\b|\bdeducci[oó]n(?:es)?\b|\bbonificaci[oó]n(?:es)?\b|\bbonificar',
    'gasto': r'\bfinanciaci[oó]n\b|\binversi[oó]n(?:es)?\b|\bpresupuest(?:o|os|aria|ario)\b|\bayudas?\b|\bsubvenci[oó]n(?:es)?\b|\bbecas?\b|\bfondos?\b|\bpartida\b',
    'organizacion': r'\bcrear(?:emos)?\b|\bcreaci[oó]n\b|\boficina\b|\bobservatorio\b|\bconsejo\b|\bmesa\b|\b[oó]rgano\b|\bunidad\b|\bcentro\b',
    'plan': r'\bplan(?:es)?\b|\bestrategia(?:s)?\b|\bprograma(?:s)?\b|\bpacto(?:s)?\b|\bprotocolo(?:s)?\b',
}

TERRITORIES = {
    'Navarra': r'\bNavarra\b|\bComunidad Foral\b|\bPamplona\b|\bTudela\b|\bRibera\b|\bEstella\b|\bTafalla\b',
    'España': r'\bEspa[ñn]a\b|\bEstado\b',
    'Unión Europea': r'\bUni[oó]n Europea\b|\bUE\b|\bEuropa\b|\bEurorregi[oó]n\b',
}

DEADLINE = re.compile(
    r'\b(?:a finales de 2024|antes de que acabe la legislatura 2023/2027|en el primer a[ñn]o de legislatura|'
    r'en los primeros (?:6|seis) meses de legislatura|en el plazo m[aá]ximo de un a[ñn]o|en el a[ñn]o 2026|'
    r'en las primeras 8 semanas de cada a[ñn]o|antes del final de legislatura)\b',
    re.I,
)

# Quantified commitments checked against the extracted text.
FIGURES = [
    ('6.000', 'viviendas', 'Viviendas protegidas que promete construir en la legislatura',
     'Construiremos 6.000 viviendas protegidas en la próxima legislatura.'),
    ('65 %', '', 'Reducción prometida de la lista de espera de primera consulta sanitaria (de 60.000 a 20.000)',
     'Reduciremos la lista de espera de primera consulta un 65%, pasando de las 60.000 personas que esperan actualmente a 20.000.'),
    ('1.500', 'efectivos', 'Plantilla objetivo para la Policía Foral',
     'Incrementaremos la Policía Foral hasta 1.500 efectivos'),
    ('24 %', '', 'Tipo general del Impuesto sobre Sociedades (22 % para pequeñas empresas)',
     'Reduciremos el tipo general del gravamen del Impuesto sobre Sociedades al 24% así como el tipo aplicado a las pequeñas empresas al 22%'),
    ('100 %', '', 'Bonificación del Impuesto de Patrimonio',
     'Bonificaremos al 100% el Impuesto de Patrimonio.'),
    ('1.000', '€', 'Ayuda directa por nacimiento de hijo',
     'Estableceremos una ayuda de 1000 euros por nacimiento de hijo.'),
    ('1,5 %', '', 'De los Presupuestos Generales de Navarra para cultura',
     'Dedicaremos el 1,5% de los Presupuestos Generales de Navarra al ámbito de la cultura.'),
    ('0,7 %', '', 'Del Presupuesto para Ayuda Oficial al Desarrollo en 2026',
     'con el objetivo de recuperar el 0,7% del Presupuesto en el año 2026.'),
]

DEADLINES = {
    'a finales de 2024': 'Aprobar un nuevo Plan de Empleo consensuado con los agentes sociales',
    'en los primeros 6 meses de legislatura': 'Aprobar un Plan estratégico de accesibilidad',
    'en los primeros seis meses de legislatura': 'Aprobar un Plan estratégico de servicios sociales',
    'en el primer año de legislatura': 'Publicar una Estrategia para las personas mayores de 65 años',
    'en el plazo máximo de un año': 'Aprobar el desarrollo normativo de la Ley Foral de Accesibilidad Universal',
    'en el año 2026': 'Recuperar el 0,7 % del Presupuesto para Ayuda Oficial al Desarrollo',
    'antes de que acabe la legislatura 2023/2027': 'Convertir el PAI en un modelo lingüístico del sistema educativo',
}

REPEALS = [
    ('Derogaremos la Ley Foral 4/2019', 'Ley Foral 4/2019 de Reforma de la Administración Local de Navarra (Mapa Local)'),
]


def clean(text):
    text = text.replace('\u00ad', '').replace('ﬁ', 'fi').replace('ﬂ', 'fl')
    return unicodedata.normalize('NFC', re.sub(r'\s+', ' ', text)).strip()


def join(before, after):
    if before.endswith('-') and after[:1].islower() and not re.search(r'\s-$', before):
        if re.match(r'(?:privad|sanitari|laboral|econ[oó]mic|social|juvenil|digital|educativ|p[uú]blic|foral|europe|tecnol[oó]g)', after, re.I):
            return before + after
        return before[:-1] + after
    if before.endswith('\u00ad'):
        return before[:-1] + after
    return f'{before} {after}'


class Text:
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
        return '\n\n'.join(clean(p) for p in self.paragraphs if clean(p))


def page_rows(page):
    rows = []
    for block in page.get_text('dict')['blocks']:
        for line in block.get('lines', []):
            x, y = line['bbox'][0], line['bbox'][1]
            if x < 140 or y > 760:
                continue
            spans = line['spans']
            raw = ''.join(s['text'] for s in spans)
            if not raw.strip():
                continue
            first = next(s for s in spans if s['text'].strip())
            rows.append({
                'x': x,
                'y': y,
                'raw': raw.strip(),
                'text': clean(raw),
                'font': first['font'].split('+')[-1],
                'size': first['size'],
                'color': first['color'],
            })
    rows.sort(key=lambda r: (round(r['y'], 1), r['x']))
    return rows


def sentence_case(title):
    title = clean(title).rstrip('.')
    if not title:
        return title
    if title.isupper():
        lower = title.lower()
        # Preserve common acronyms and proper nouns.
        for word, repl in [
            (r'\bnavarra\b', 'Navarra'), (r'\beuropa\b', 'Europa'), (r'\bespaña\b', 'España'),
            (r'\beuskera\b', 'euskera'), (r'\beuskara\b', 'euskara'), (r'\bpamplona\b', 'Pamplona'),
            (r'\btudela\b', 'Tudela'), (r'\bribera\b', 'Ribera'), (r'\beh bildu\b', 'EH Bildu'),
            (r'\btav\b', 'TAV'), (r'\btic\b', 'TIC'), (r'\bi\+d\+i\b', 'I+D+i'), (r'\bi\+d\+ i\b', 'I+D+i'),
            (r'\bpib\b', 'PIB'), (r'\blgtbi\+', 'LGTBI+'), (r'\bguardia civil\b', 'Guardia Civil'),
            (r'\bpolicía nacional\b', 'Policía Nacional'), (r'\bpolicía foral\b', 'Policía Foral'),
            (r'\bcamino de santiago\b', 'Camino de Santiago'), (r'\bbig data\b', 'Big Data'),
            (r'\batención primaria\b', 'Atención Primaria'), (r'\bsalud mental\b', 'Salud Mental'),
            (r'\bformación profesional\b', 'Formación Profesional'),
        ]:
            lower = re.sub(word, repl, lower)
        return lower[:1].upper() + lower[1:]
    return title


def split_title(text):
    first = text.split('\n\n', 1)[0]
    match = re.search(r'(?<=[.!?])\s+(?=[A-ZÁÉÍÓÚÑ«“])', first)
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


def extract(path):
    doc = fitz.open(path)
    if len(doc) != PAGES:
        raise ValueError(f'Expected {PAGES} pages; found {len(doc)}')

    pres = Text()
    for pno in PRESENTATION_PAGES:
        last_y = None
        for row in page_rows(doc[pno - 1]):
            if row['size'] > 16:
                continue
            gap = last_y is not None and row['y'] - last_y > 18
            last_y = row['y']
            if gap or 'Bold' in row['font']:
                pres.cut()
            pres.add(row['raw'])
            if 'Bold' in row['font']:
                pres.cut()

    blocks, sections, measures = [], [], []
    state = {'block': None, 'section': None, 'sub': None, 'measure': None, 'sec_open': False, 'sub_open': False}

    def close_measure():
        state['measure'] = None

    def intro():
        if state['sub'] is not None:
            return state['section']['subs'][state['sub']]['intro']
        return state['section']['intro']

    for pno in range(FIRST, LAST + 1):
        rows = page_rows(doc[pno - 1])
        # Block divider page (white GlosaHeadline text)
        if rows and rows[0]['color'] == WHITE and 'Glosa' in rows[0]['font']:
            close_measure()
            state.update(sec_open=False, sub_open=False)
            parts = [r['text'] for r in rows if r['color'] == WHITE and 'Glosa' in r['font']]
            num = int(parts[0])
            title = clean(' '.join(parts[1:]))
            blocks.append({'id': num, 'title': title, 'page': pno})
            state.update(block=num, section=None, sub=None)
            continue

        last_y = None
        for row in rows:
            raw, text, font, size, color, x, y = (
                row['raw'], row['text'], row['font'], row['size'], row['color'], row['x'], row['y']
            )
            gap = last_y is not None and y - last_y > 18
            last_y = y

            # Section title
            if 'Glosa' in font and size > 16:
                close_measure()
                state['sub_open'] = False
                m = re.match(r'^(\d+\.\d+)\.?\s*(.+)$', text)
                if m:
                    sec = {
                        'id': m.group(1),
                        'block': state['block'],
                        'title': m.group(2).rstrip('.'),
                        'page': pno,
                        'intro': Text(),
                        'subs': [],
                    }
                    sections.append(sec)
                    state.update(section=sec, sub=None, sec_open=True)
                elif state['sec_open'] and state['section'] is not None:
                    state['section']['title'] = clean(state['section']['title'] + ' ' + text).rstrip('.')
                continue
            state['sec_open'] = False

            # Subsection number (red)
            if color == RED and re.match(r'^\d+\.\d+\.\d+\.?$', text):
                close_measure()
                code = text.rstrip('.')
                state['section']['subs'].append({'code': code, 'raw_title': '', 'intro': Text()})
                state['sub'] = len(state['section']['subs']) - 1
                state['sub_open'] = True
                continue

            # Subsection heading lines (TheFuture-Medium right after red code)
            if state['sub_open'] and 'Medium' in font and color != RED:
                sub = state['section']['subs'][state['sub']]
                sub['raw_title'] = clean(sub['raw_title'] + ' ' + text)
                continue
            state['sub_open'] = False

            # Ignore standalone «OBJETIVOS» / «OBJETIVO» label (keep prose/list in intro)
            if color == RED and text.upper() in ('OBJETIVOS', 'OBJETIVO'):
                close_measure()
                intro().cut()
                intro().add(text)
                intro().cut()
                continue

            # Measure bullet «•»
            if raw.startswith('•'):
                content = raw.lstrip('•').strip()
                state['measure'] = {
                    'section': state['section'],
                    'sub': state['sub'],
                    'page': pno,
                    'body': Text(),
                }
                measures.append(state['measure'])
                if content:
                    state['measure']['body'].add(content)
                continue

            # Continuation or sub-bullet inside an open measure (indented x > 170)
            current = state['measure']
            if current is not None and x > 170:
                if re.match(r'^[o*–—-]\s+', raw):
                    current['body'].cut()
                    content = re.sub(r'^[o*–—-]\s+', '– ', raw)
                    current['body'].add(content)
                else:
                    if gap:
                        current['body'].cut()
                    current['body'].add(raw)
                continue

            # Otherwise, prose in section or subsection intro
            close_measure()
            if gap:
                intro().cut()
            intro().add(raw)

    return doc, blocks, sections, measures, pres


def key_findings_data(measures):
    full = {m['n']: f"{m['titulo']} {m['texto']}" for m in measures}

    def number_of(quote):
        found_nums = [n for n, text in full.items() if quote in text]
        if len(found_nums) < 1:
            raise ValueError(f'Quote not found: {quote}')
        return found_nums[0]

    figures, deadlines = [], []
    for value, unit, text, quote in FIGURES:
        n = number_of(quote)
        figures.append({'valor': value, 'unidad': unit, 'texto': text, 'contexto': quote, 'medida': n})
        sentence = next((s for s in re.split(r'(?<=[.!?])\s+', full[n]) if quote in s), quote)
        measures[n - 1]['cifras'].append(sentence.strip())

    seen_deadlines = set()
    for measure in measures:
        dl = measure['plazo']
        if not dl:
            continue
        key = dl.lower()
        if key not in DEADLINES or key in seen_deadlines:
            measure['plazo'] = None
            continue
        seen_deadlines.add(key)
        measure['plazo'] = key
        deadlines.append({'plazo': key, 'texto': DEADLINES[key], 'medida': measure['n']})

    for quote, law in REPEALS:
        n = number_of(quote)
        measures[n - 1]['deroga'] = law

    return figures, deadlines


def build(doc, blocks, sections, raw, pres):
    if len(blocks) != TOTAL_BLOCKS:
        raise ValueError(f'Expected {TOTAL_BLOCKS} blocks; found {blocks}')
    if len(sections) != TOTAL_SECTIONS:
        raise ValueError(f'Expected {TOTAL_SECTIONS} sections; found {len(sections)}')

    out_sections = []
    for sec in sections:
        subs = []
        for sub in sec['subs']:
            title = sentence_case(sub['raw_title'])
            sub['title'] = title
            subs.append({'titulo': f"{sub['code']}. {title}", 'intro': sub['intro'].value()})
        out_sections.append({
            'id': sec['id'],
            'bloque': sec['block'],
            'titulo': sec['title'],
            'tituloFrase': sec['title'],
            'intro': sec['intro'].value(),
            'pagina': sec['page'],
            'subapartados': subs,
        })

    measures = []
    for item in raw:
        text = item['body'].value()
        if len(text) < 8:
            raise ValueError(f'Empty measure on page {item["page"]}: {text!r}')
        title, body = split_title(text)
        sec = item['section']
        category = SECTIONS[sec['id']]
        if item['sub'] is not None:
            heading = sec['subs'][item['sub']]['title'].lower()
            for pattern, other in SUBSECTIONS:
                if re.search(pattern, heading):
                    category = other
                    break
        dl = DEADLINE.search(text)
        measures.append({
            'n': len(measures) + 1,
            'bloque': sec['block'],
            'seccion': sec['id'],
            'pagina': item['page'],
            'subapartado': item['sub'],
            'titulo': title,
            'tituloFrase': short(title),
            'texto': body,
            'oculta': False,
            'categoria': category,
            'colectivos': found(TARGETS, text),
            'palancas': found(LEVERS, text),
            'territorios': found(TERRITORIES, text),
            'cifras': [],
            'plazo': dl.group(0) if dl else None,
            'deroga': None,
        })

    figures, deadlines = key_findings_data(measures)
    return {
        'id': 'upn',
        'partido': 'Unión del Pueblo Navarro',
        'siglas': 'UPN',
        'comunidad': 'Navarra',
        'color': '#1b4a8a',
        'colorClaro': '#c6d2e2',
        'programa': 'Elecciones Forales y Municipales 2023',
        'subtitulo': 'Piensa, actúa, decide · Programa electoral de UPN para las elecciones forales y municipales del 28 de mayo de 2023',
        'elecciones': 'Elecciones municipales · 28 de mayo de 2023',
        'pdf': '/programas/upn-programa-foral-municipal-2023.pdf',
        'fuentePdf': 'https://www.upn.org/wp-content/uploads/2024/04/programacastellano.pdf',
        'paginas': len(doc),
        'fechaPdf': '2023-05-08',
        'unidadMedida': 'medida',
        'unidadMedidas': 'medidas',
        'presentacion': {'titulo': 'Piensa, actúa, decide', 'texto': pres.value()},
        'observaciones': [
            'UPN publicó un programa conjunto para las elecciones forales (Parlamento de Navarra) y municipales del 28 de mayo de 2023. '
            'El documento no numera las medidas: cada viñeta es una, y el número es su orden. La fecha es la de creación del PDF.',
        ],
        'cifras': figures,
        'plazos': deadlines,
        'ordenPlazos': list(DEADLINES),
        'verbos': [],
        'bloques': [
            {'id': b['id'], 'titulo': b['title'], 'lema': '', 'cita': '', 'intro': '', 'pagina': b['page']}
            for b in blocks
        ],
        'secciones': out_sections,
        'medidas': measures,
    }


def main():
    program = build(*extract(sys.argv[1]))
    if '--depurar' in sys.argv:
        with open(sys.argv[sys.argv.index('--depurar') + 1], 'w', encoding='utf-8') as out:
            for m in program['medidas']:
                out.write(
                    f"{m['n']} [{m['seccion']}/{m['subapartado']}] p{m['pagina']} {m['categoria']}\n"
                    f"  {m['titulo']}\n  {m['texto']}\n"
                )
    with open(sys.argv[2], 'w', encoding='utf-8') as out:
        json.dump(program, out, ensure_ascii=False, indent=1)
    print('blocks', [b['titulo'] for b in program['bloques']])
    print('sections', len(program['secciones']), 'measures', len(program['medidas']))
    print('figures', len(program['cifras']), 'deadlines', len(program['plazos']))
    print(Counter(m['categoria'] for m in program['medidas']).most_common())


if __name__ == '__main__':
    main()
