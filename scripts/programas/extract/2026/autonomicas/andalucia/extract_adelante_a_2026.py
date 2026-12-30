"""Extract the program of Adelante Andalucia for the Parliament of Andalusia election of 17 May 2026.

    python scripts/extract_adelante_a_2026.py PDF src/data/2026/autonomicas/andalucia/programas/adelante-andalucia.json [--depurar FILE]

The PDF («Programa de Gobierno», 307 pages, A4, one column) has the text layer damaged in some parts (pages 2-9,
about 161-167, 179-194, 238-246 and 295-306): the letter «u» is written «ú», and an accented letter (á, é, ó, ñ, í, ú)
is written as the plain letter followed by a space («econo micas», «factúracio n», «Andalúcí a»). The text is
repaired with a vocabulary made of the other programs of the same election and of the pages that are not damaged.
Fonts of each level:
  - Arial-Black 18: title of a chapter (a block here). Calibri-Bold 12 at the foot of the page is the page number.
  - Cambria-Bold 14 that starts with «N.M» (the number and the title can be two pieces on the same line, and the
    title can use a second line): title of a section. «N.M.K» and deeper levels are subsections of the section.
  - Cambria-Bold 14 (or Calibri-Bold 14) that starts with «Propuesta N»: a proposal. It is a measure; its text goes on
    in Cambria 12 until the next title or proposal. A «•» in SymbolMT is a point of the proposal («– » in the text).
The proposals of the chapters are numbered from 1 with some restarts: the numbers of the program are not used.
The first pages (4-9) list «las 50 principales medidas»; they repeat the program and go to the presentation.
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
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / 'scripts'))
from regional_programs_lib import (  # noqa: E402
    LEVERS, TARGETS, Text, animal_category, clean, found, sentence_case, short, write_program,
)

FIRST_PAGE = 9              # index of the first page of the first chapter
INTRO_PAGES = range(4, 9)
TOTAL_BLOCKS = 12

BLOCK_TITLES = {
    1: 'Servicios públicos',
    2: 'Economía',
    3: 'Bienes comunes',
    4: 'Unas instituciones limpias',
    5: 'Feminismos',
    6: 'LGTBIQA+ de Adelante Andalucía',
    7: 'Derechos de los animales',
    8: 'Memoria histórica y democrática',
    9: 'Cultura e identidad andaluza: interculturalidad',
    10: 'Derechos humanos y civiles, solidaridad, cooperación y pueblo gitano',
    11: 'Territorio: cohesión, ordenación, sostenibilidad',
    12: 'Anexo: líneas para una política económica transformadora para Andalucía',
}

# (pattern on «chapter | section», category), first match. The subsection can change it (SUB_CATEGORY).
SECTION_CATEGORY = [
    (r'^empleo p[uú]blico|administraci[oó]n p[uú]blica|^unas instituciones.*administraci[oó]n', 'administracion'),
    (r'\|\s*sanidad|salud', 'sanidad'),
    (r'\|\s*educaci[oó]n', 'educacion'),
    (r'\|\s*vivienda|urbanismo', 'vivienda'),
    (r'\|\s*justicia|derechos civiles y prisiones', 'justicia'),
    (r'\|\s*consumo|cuidados|capacidades diversas|pueblo gitano', 'social'),
    (r'\|\s*deporte|memoria hist|\|\s*cultura', 'identidad'),
    (r'comunicaci[oó]n|participaci[oó]n, democracia|transparencia|higiene democr', 'democracia'),
    (r'infancia, juventud', 'familia'),
    (r'hacienda y fiscalidad', 'fiscalidad'),
    (r'\|\s*empleo|cambio de modelo socioecon', 'empleo'),
    (r'nueva econom', 'innovacion'),
    (r'agua|transporte', 'infraestructuras'),
    (r'emergencia clim|energ|calidad ambiental|residuos', 'energia'),
    (r'usos de la tierra', 'rural'),
    (r'\|\s*seguridad', 'seguridad'),
    (r'migraciones y cooperaci|derechos humanos, migraciones', 'inmigracion'),
    (r'solidaridad y cooperaci', 'exterior'),
    (r'cohesi[oó]n territorial|cohesi[oó]n territorial\.', 'territorio'),
    (r'familias', 'familia'),
]
CHAPTER_CATEGORY = {
    1: 'social', 2: 'innovacion', 3: 'energia', 4: 'democracia', 5: 'social', 6: 'social', 7: 'social',
    8: 'identidad', 9: 'identidad', 10: 'social', 11: 'territorio', 12: 'innovacion',
}
SUB_CATEGORY = [
    (r'agricultura|ganader|pesca|marisqueo|agrari|rural|\bpac\b', 'rural'),
    (r'migraci', 'inmigracion'),
    (r'violencia', 'seguridad'),
    (r'universidad|i\+d', 'educacion'),
    (r'turismo', 'empleo'),
    (r'banca', 'fiscalidad'),
    (r'industri|miner', 'innovacion'),
    (r'mayores|pensiones', 'social'),
    (r'vivienda', 'vivienda'),
    (r'tributari|fiscal|deuda|financiaci[oó]n auton', 'fiscalidad'),
]

TERRITORIES = {
    'Andalucía': r'\bAndaluc[ií]a\b|\bandalu(?:z|za|ces|zas)\b|\bJunta\b|\bSevilla\b|\bM[aá]laga\b|\bC[aá]diz\b|\bGranada\b|\bJa[eé]n\b|\bAlmer[ií]a\b|\bHuelva\b|\bC[oó]rdoba\b',
    'España': r'\bEspa[ñn]a\b|\bGobierno de Espa|\bEstado\b',
    'Unión Europea': r'\bUni[oó]n Europea\b|\bUE\b|\bEuropa\b|\beuropeos?\b|\bBruselas\b',
}

# Quantified commitments (value, unit, what it is, literal quote), deadlines and repeals: filled in after reading.
FIGURES = [
    ('24', 'semanas', 'Bajas maternales y paternales de toda la Administración de la Junta',
     'Aumentar las bajas maternales y paternales a 24 semanas'),
    ('30', 'días', 'Plazo máximo para las pruebas diagnósticas',
     'Se garantizará su realización en un plazo máximo de 30 días'),
    ('10', 'minutos', 'Duración mínima de las consultas de Atención Primaria',
     'Garantizar las consultas de, al menos, 10 minutos por usuario'),
    ('90', 'días', 'Plazo máximo para la reconstrucción de la mama tras el cáncer',
     'Garantizar un plazo máximo de 90 días para la intervención quirúrgica de reconstrucción de la mam'),
    ('7 %', 'del PIB andaluz', 'Suelo de gasto garantizado en sanidad',
     'suelo de gasto garantizado del 7% del PIB andaluz para sanidad'),
    ('25 %', 'del gasto sanitario', 'Financiación mínima de la Atención Primaria',
     'umbral mínimo de financiación para Atención Primaria del 25% respecto al gasto sanitario total'),
    ('2.700', 'aulas', 'Aulas suprimidas que se recuperan',
     'Recuperación de las 2.700 aulas suprimidas en los últimos años'),
    ('15', 'alumnos por aula', 'Ratio máxima en Infantil y Primaria',
     '15 alumnos por aula en infantil y primaria'),
    ('20 %', 'más de gasto', 'Partidas de gastos y funcionamiento de los centros',
     'Incrementar un 20 % las partidas de gastos y funcionamiento'),
    ('250', 'alumnos por orientador', 'Ratio máxima de orientación',
     'ratio máxima de 1 orientador/a por cada 250 alumnos/as'),
    ('80 %', 'de las líneas', 'Líneas públicas de Educación Infantil en 4 años',
     'una implantación de líneas públicas de un 80% de las ofertadas en los próximos 4 años'),
    ('16', 'millones de euros al año', 'Plan Funciona FP',
     'con una dotación inicial de 16 millones de euros anuales'),
    ('20 %', 'de la renta', 'Gasto máximo de los hogares en vivienda',
     'garantizando que los hogares no destinen más del 20% de su renta a la vivienda'),
    ('30 %', 'de los ingresos', 'Alquiler asequible que no supere ese tope',
     'alquiler asequible que no supere el 30 % de los ingresos de la unidad familiar'),
    ('100 %', 'de las viviendas de la SAREB', 'Viviendas que pasan a la empresa pública',
     'Incorporaremos de forma inmediata el 100% de las viviendas propiedad de SAREB'),
    ('50 %', 'de la superficie', 'Reserva para vivienda protegida en las nuevas promociones',
     'al menos el 50% de la superficie para vivienda protegida'),
    ('20', 'euros por hora', 'Precio mínimo del servicio de ayuda a domicilio',
     'garantizando un precio/hora mínimo de 20€'),
    ('30', 'días', 'Plazo máximo para atender y valorar a las personas con capacidades diversas',
     'atendidas y asesoradas en el plazo máximo de 30 días'),
    ('40 %', 'menos de menores', 'Reducción de menores en hogares con pocos ingresos',
     'reducir en un 40% el número de menores que viven en hogares con ingresos por'),
    ('1 %', 'de los Presupuestos', 'Suelo de gasto de la Junta (política de salud mental)',
     'suelo de gasto del 1% de los Presupuestos Generales de la Junta de Andalucía'),
    ('5 %', 'más de plazas', 'Plazas en residencias públicas durante el primer año',
     'plazas para mayores en residencias públicas un 5% durante el primer año de legislatura'),
    ('35.000', 'millones de euros', 'Suelo de gasto en educación, sanidad y protección social en el primer año',
     'suelo 35.000 millones de euros para las tres funciones conjuntas en el primer año de legislatura'),
    ('2 %', 'del PIB', 'Suelo de la financiación pública de las universidades',
     'suelo mínimo del 2% del PIB'),
    ('18 %', 'más de inversión', 'Inversión en I+D+i en Andalucía',
     'Incrementar en un 18% las inversiones en I+D+i'),
    ('65 %', 'del alumnado', 'Contratación del alumnado de los procesos formativos',
     'compromiso de contratación de al menos un 65% del alumnado'),
    ('32', 'horas semanales', 'Jornada laboral sin reducción salarial',
     'Reducción progresiva de la jornada laboral a 32 horas semanales sin reducción salarial'),
    ('2 %', 'del PIB andaluz', 'Inversión mínima en políticas ambientales',
     'inversión mínima del 2% del PIB andaluz en cada presupuesto anual'),
    ('70 %', 'del consumo eléctrico', 'Origen renovable del consumo de los edificios públicos en 2030',
     'el 70% del consumo de energía eléctrica del conjunto de edificios'),
    ('20 %', 'menos de residuos', 'Reducción en peso de los residuos generados',
     'Alcanzar en la legislatura al menos un 20% de reducción en peso de los residuos generados'),
    ('1 %', 'del presupuesto anual', 'Gasto de la Junta (participación ciudadana)',
     'Dedicar un 1% del presupuesto anual del Gobierno de la Junta'),
    ('5 %', 'del presupuesto autonómico', 'Políticas feministas',
     'Asignar el 5% del total del presupuesto autonómico'),
    ('0,7 %', 'del presupuesto de la Junta', 'Ayuda Oficial al Desarrollo al finalizar la legislatura',
     'Destinar a Ayuda Oficial para el Desarrollo el 0,7% del presupuesto de la Junta de Andalucía al finalizar la legislatura'),
    ('20.000', 'habitantes', 'Localidades con conexión ferroviaria de cercanías o media distancia',
     'todas las localidades de más de 20.000 habitantes tengan conexión ferroviaria'),
    ('65-80 %', 'menos de energía fósil', 'Consumo de energía fósil en Andalucía en 2050',
     'reducir el consumo de energía fósil actual en un 65-80% para el año 2050'),
    ('6', 'meses', 'Permiso de maternidad de las empleadas públicas (en lo inmediato)',
     'permisos de maternidad de las empleadas públicas a 6 meses en lo inmediato'),
]

# When a measure is applied (plazo, what, literal quote), from the nearest to the farthest.
DEADLINES = [
    ('de forma inmediata', 'Estabilizar a todo el personal que cumple los requisitos',
     'para todo el personal que cumple los requisitos de forma inmediata'),
    ('de forma inmediata', 'Pasar el 100 % de las viviendas de la SAREB a la empresa pública',
     'Incorporaremos de forma inmediata el 100% de las viviendas propiedad de SAREB'),
    ('de forma inmediata', 'Plan de choque contra las listas de espera de la dependencia',
     'plan de choque inmediato para la eliminación de las listas de espera'),
    ('de forma inmediata', 'Fijar tasas universitarias que no superen las de la matrícula ordinaria',
     'Garantizar, con carácter inmediato, que las tasas universitarias'),
    ('de forma inmediata', 'Moratoria a la construcción en el litoral',
     'Establecer, de manera inmediata, una moratoria a la construcción en el litoral'),
    ('de forma inmediata', 'Permiso de maternidad de 6 meses para las empleadas públicas',
     'permisos de maternidad de las empleadas públicas a 6 meses en lo inmediato'),
    ('en el primer trimestre de legislatura', 'Proponer la derogación de la declaración de la Caza con Rehala como BIC',
     'Proponer su derogación formal en el primer trimestre de legislatura'),
    ('en el primer año de legislatura', 'Elevar un 5 % las plazas en residencias públicas',
     'plazas para mayores en residencias públicas un 5% durante el primer año de legislatura'),
    ('en el primer año de legislatura', 'Suelo de 35.000 millones de euros para educación, sanidad y protección social',
     'suelo 35.000 millones de euros para las tres funciones conjuntas en el primer año de legislatura'),
    ('en el plazo máximo de dos años', 'Realojar a las personas que viven en asentamientos del campo',
     'realojando en el plazo máximo de dos años'),
    ('en 2026 y el resto de la legislatura', 'Recuperar en el Presupuesto los derechos recortados a los empleados públicos',
     'para 2026 y siguientes años de la legislatura'),
    ('en los próximos 4 años', 'Llegar al 80 % de líneas públicas de Educación Infantil',
     'una implantación de líneas públicas de un 80% de las ofertadas en los próximos 4 años'),
    ('en los próximos 5 años', 'Estrategia Andaluza de Seguridad y Salud Laboral',
     'Estrategia Andaluza de Seguridad y Salud Laboral para los próximos 5 años'),
    ('en la próxima legislatura', 'Reforzar el cuerpo de inspectores de vivienda',
     'Reforzar en la próxima legislatura el cuerpo de inspectores de vivienda'),
    ('en la próxima legislatura', 'Reforzar el cuerpo de Agentes de Medioambiente',
     'Reforzar en la próxima legislatura el cuerpo de Agentes de Medioambiente'),
    ('en la próxima legislatura', 'Aprobar el Catálogo de Caminos Públicos de todos los ayuntamientos',
     'aprobar el Catálogo de Caminos Públicos de todos los ayuntamientos en la próxima legislatura'),
    ('en la legislatura', 'Reducir un 20 % los residuos generados',
     'Alcanzar en la legislatura al menos un 20% de reducción en peso de los residuos generados'),
    ('al finalizar la legislatura', 'Destinar el 0,7 % del presupuesto a la Ayuda Oficial al Desarrollo',
     'Destinar a Ayuda Oficial para el Desarrollo el 0,7% del presupuesto de la Junta de Andalucía al finalizar la legislatura'),
    ('en 2030', 'Origen renovable del 70 % del consumo eléctrico de los edificios públicos',
     'el 70% del consumo de energía eléctrica del conjunto de edificios'),
    ('en 2050', 'Reducir un 65-80 % el consumo de energía fósil',
     'reducir el consumo de energía fósil actual en un 65-80% para el año 2050'),
]

REPEALS = [
    ('para derogar o dejar sin efecto el Pacto de Estabilidad y Crecimiento', 'Pacto de Estabilidad y Crecimiento'),
    ('la necesidad de derogar la última reforma del artículo 135 de la Constitución', 'Reforma del artículo 135 de la Constitución'),
    ('a través de la derogación de la Disposición decimoquinta de la Ley 22/2012', 'Disposición decimoquinta de la Ley 22/2012 (trasvase del río Castril)'),
    ('Proponer su derogación formal en el primer trimestre de legislatura', 'Declaración de la Caza con Rehala como Bien de Interés Cultural de Andalucía'),
    ('una propuesta de derogación de la Ley de Amnistía de 1977', 'Ley de Amnistía de 1977'),
    ('derogación del Decreto-Ley 8/2022', 'Decreto-Ley 8/2022, de 27 de septiembre (vehículos de turismo con conductor)'),
    ('la Derogación de la Ley LISTA', 'Ley LISTA (Ley del suelo de Andalucía)'),
]

WORD_FIXES = {
    'qúimioterapia': 'quimioterapia', 'búlimia': 'bulimia', 'minútaje': 'minutaje', 'adjúdicación': 'adjudicación',
    'disminúye': 'disminuye',
}
WORD = re.compile(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+")


ANIMAL_CRITERION = 'cada medida de protección animal va a la categoría más cercana: el marco legal y penal a «Justicia», la caza, la ganadería y la fauna a «Campo, mar y mundo rural», y los espectáculos con animales a «Lengua, cultura y memoria»'


def strip_accents(word):
    word = word.lower().replace('ñ', 'n')
    return ''.join(c for c in unicodedata.normalize('NFD', word) if not unicodedata.combining(c))


class Vocabulary:
    """Words of clean Spanish text: how often each form appears, and the forms of each accent-less key."""

    def __init__(self):
        self.freq = Counter()
        self.forms = defaultdict(Counter)

    def add_text(self, text):
        for word in WORD.findall(text):
            low = word.lower()
            if 'ú' in low and len(low) > 1 and low.replace('ú', 'u') in ('que', 'qu'):
                continue
            self.freq[low] += 1
        return self

    def build(self):
        for word, count in self.freq.items():
            self.forms[strip_accents(word)][word] = count

    def known(self, word):
        return self.freq[word.lower()] >= 2

    def best(self, key):
        forms = self.forms.get(key)
        return forms.most_common(1)[0][0] if forms else None


def match_case(model, form):
    if len(model) > 1 and model.isupper():
        return form.upper()
    if model[:1].isupper():
        return form[:1].upper() + form[1:]
    return form


def repair_line(text, vocabulary, damaged=False):
    """Repairs one line of text with the damage described in the docstring."""
    tokens = text.split(' ')
    # A word with «ú» is a plain «u» when the form with «u» is the common one.
    for i, token in enumerate(tokens):
        if 'ú' in token.lower():
            core = ''.join(WORD.findall(token))
            plain = token.replace('ú', 'u').replace('Ú', 'U')
            if core and vocabulary.freq[core.lower().replace('ú', 'u')] > vocabulary.freq[core.lower()]:
                tokens[i] = plain
            elif damaged and core and vocabulary.freq[core.lower()] < 2:
                tokens[i] = plain
    out, i = [], 0
    while i < len(tokens):
        token = tokens[i]
        if i + 1 < len(tokens):
            nxt = tokens[i + 1]
            a = re.match(r'^([^\wÁ-ÿ]*)([A-Za-zÁ-ÿ]+)$', token)
            b = re.match(r'^([A-Za-zÁ-ÿ]+)([^\wÁ-ÿ]*)$', nxt)
            if a and b:
                joined = a.group(2) + b.group(1)
                key = strip_accents(joined)
                a_known, b_known = vocabulary.known(a.group(2)), vocabulary.known(b.group(1))
                form = vocabulary.best(key)
                if form and not (a_known and b_known) and (len(b.group(1)) > 1 or b.group(1).lower() in 'nsaeiou' and not a_known):
                    out.append(a.group(1) + match_case(joined, form) + b.group(2))
                    i += 2
                    continue
                if a.group(2)[-1:] in 'íáéóú' and not a_known and len(b.group(1)) > 1 and b.group(1).islower():
                    out.append(a.group(1) + a.group(2) + b.group(1) + b.group(2))
                    i += 2
                    continue
                if b.group(1) in ('n', 's') and a.group(2)[-1:].lower() in 'aeiou' and not a_known:
                    base = a.group(2)
                    accented = base[:-1] + {'a': 'á', 'e': 'é', 'o': 'ó', 'i': 'í', 'u': 'ú'}[base[-1].lower()]
                    out.append(a.group(1) + match_case(base, accented) + b.group(1) + b.group(2))
                    i += 2
                    continue
        out.append(token)
        i += 1
    line = ' '.join(out)
    for wrong, right in WORD_FIXES.items():
        line = line.replace(wrong, right)
    return line


def build_vocabulary(pdf_path):
    vocabulary = Vocabulary()
    for name in ('psoe', 'pp'):
        path = ROOT / f'src/data/2026/autonomicas/andalucia/programas/{name}.json'
        if path.exists():
            data = json.loads(path.read_text(encoding='utf-8'))
            vocabulary.add_text(data['presentacion']['texto'])
            for m in data['medidas']:
                vocabulary.add_text(f"{m['titulo']} {m['texto']}")
    doc = fitz.open(pdf_path)
    for page in doc:
        text = page.get_text()
        damaged = len(re.findall(r'\b[ns]\b(?=[\s.,;:])', text)) > 2 or len(re.findall(r'[a-z]ú[a-z]', text)) > 4
        if not damaged:
            vocabulary.add_text(text)
    vocabulary.build()
    return vocabulary


def fix_case(title):
    title = clean(title)
    letters = [c for c in title if c.isalpha()]
    if letters and all(c.isupper() for c in letters):
        title = title.lower()
        title = title[:1].upper() + title[1:]
    return title


def first_sentence(text):
    cut = re.search(r'[.;:](?:\s|$)', text)
    if cut and cut.end() < len(text):
        return text[:cut.end()].strip(), text[cut.end():].strip()
    return text.strip(), ''


def page_rows(page, vocabulary):
    """Lines of a page: the pieces at the same height are one line, ordered by x."""
    pieces = []
    for block in page.get_text('dict')['blocks']:
        for line in block.get('lines', []):
            spans = [s for s in line['spans'] if s['text'].strip()]
            if not spans:
                continue
            y = line['bbox'][1]
            if y < 40 or y > 735:
                continue
            first = spans[0]
            pieces.append({
                'x': line['bbox'][0], 'y': y, 'text': clean(''.join(s['text'] for s in line['spans'])),
                'font': first['font'], 'size': round(first['size'], 1), 'color': first['color'],
            })
    pieces.sort(key=lambda p: p['y'])
    rows, current = [], []
    for piece in pieces:
        if current and piece['y'] - current[0]['y'] >= 4:
            rows.append(current)
            current = []
        current.append(piece)
    if current:
        rows.append(current)
    evidence = 0
    for word in WORD.findall(' '.join(p['text'] for p in pieces)):
        low = word.lower()
        if 'ú' in low and vocabulary.freq[low.replace('ú', 'u')] > vocabulary.freq[low]:
            evidence += 1
    damaged = evidence >= 3
    result = []
    for row in rows:
        row.sort(key=lambda p: p['x'])
        first = row[0]
        text = repair_line(' '.join(p['text'] for p in row), vocabulary, damaged)
        result.append({'x': first['x'], 'y': first['y'], 'text': text, 'font': first['font'], 'size': first['size'], 'color': first['color']})
    return result


HEADING_NUMBER = re.compile(r'^(\d+(?:\.\s?\d+)+)\.?\s*(.*)$')
PROPOSAL = re.compile(r'^Prop[uú]esta\s*\d+\s*(.*)$', re.S)


def kind_of(row):
    text, font, size = row['text'], row['font'], row['size']
    if font.startswith('Arial-Black') and size >= 17:
        return 'chapter'
    if size >= 13.5 and font.startswith(('Cambria-Bold', 'Calibri-Bold')) and PROPOSAL.match(text):
        return 'proposal'
    if font.startswith('Cambria-Bold') and size >= 13.5:
        return 'heading'
    if text.startswith('•'):
        return 'bullet'
    return 'text'


def extract(path):
    vocabulary = build_vocabulary(path)
    doc = fitz.open(path)
    presentation = Text()
    blocks, sections, measures = [], [], []
    state = {'block': None, 'section': None, 'sub': None, 'open': None, 'heading': None, 'prev': None}

    def new_section(title, page):
        section = {'block': state['block'], 'title': title, 'page': page, 'intro': Text(), 'subs': []}
        sections.append(section)
        state.update(section=section, sub=None, open=None)
        return section

    for number in range(len(doc)):
        if number < 4 or (number in INTRO_PAGES and False):
            continue
        rows = page_rows(doc[number], vocabulary)
        if number in INTRO_PAGES:
            previous = None
            for row in rows:
                if previous is not None and (row['y'] - previous > 22 or PROPOSAL.match(row['text'])):
                    presentation.cut()
                presentation.add(row['text'])
                previous = row['y']
            presentation.cut()
            continue
        if number < FIRST_PAGE:
            continue
        index = 0
        while index < len(rows):
            row = rows[index]
            kind = kind_of(row)
            index += 1
            text = row['text']
            if kind == 'chapter':
                title = text
                while index < len(rows) and kind_of(rows[index]) == 'chapter':
                    title += ' ' + rows[index]['text']
                    index += 1
                blocks.append({'id': len(blocks) + 1, 'title': clean(title), 'page': number + 1})
                state.update(block=blocks[-1], section=None, sub=None, open=None, heading=None)
                continue
            if kind == 'heading':
                # A title can use several lines of the same style; the numbers can be two pieces of the same line.
                while index < len(rows) and kind_of(rows[index]) == 'heading' and rows[index]['y'] - rows[index - 1]['y'] < 22 \
                        and not HEADING_NUMBER.match(rows[index]['text']):
                    text += ' ' + rows[index]['text']
                    index += 1
                match = HEADING_NUMBER.match(text)
                if not match:
                    if state['block'] is not None and state['block']['id'] == TOTAL_BLOCKS:
                        new_section(fix_case(text), number + 1)
                    elif state['open'] is not None:
                        state['open']['body'].add(text)
                    continue
                parts = re.sub(r'(\d)\.\s+(\d)', r'\1.\2', match.group(1)).split('.')
                title = fix_case(match.group(2).strip().rstrip(':'))
                if state['block'] is None:
                    continue
                state['open'] = None
                if len(parts) == 2:
                    new_section(title, number + 1)
                else:
                    if state['section'] is None:
                        new_section(BLOCK_TITLES.get(state['block']['id'], state['block']['title']), number + 1)
                    state['section']['subs'].append({'title': title, 'intro': Text()})
                    state['sub'] = len(state['section']['subs']) - 1
                continue
            if state['block'] is None:
                continue
            if kind == 'proposal':
                if state['section'] is None:
                    new_section(BLOCK_TITLES.get(state['block']['id'], state['block']['title']), number + 1)
                body = Text()
                rest = clean(PROPOSAL.match(text).group(1))
                if rest:
                    body.add(rest)
                item = {'section': state['section'], 'sub': state['sub'], 'page': number + 1, 'body': body}
                measures.append(item)
                state.update(open=item, prev=(row['y'], row['x']))
                continue
            item = state['open']
            if item is None:
                if state['section'] is not None:
                    target = state['section']['subs'][state['sub']]['intro'] if state['sub'] is not None else state['section']['intro']
                    if state['prev'] and row['y'] - state['prev'][0] > 22:
                        target.cut()
                    target.add(text.lstrip('• ').strip())
                    state['prev'] = (row['y'], row['x'])
                continue
            body = item['body']
            if kind == 'bullet':
                body.cut()
                body.add('– ' + clean(text.lstrip('•').strip()))
            else:
                prev = state['prev']
                if prev and (row['y'] - prev[0] > 22 or (prev[1] > 100 and row['x'] < 80)):
                    body.cut()
                body.add(text)
            state['prev'] = (row['y'], row['x'])
    return doc, presentation, blocks, sections, measures


def category_of(block_id, section_title, sub_title):
    for pattern, category in SUB_CATEGORY:
        if sub_title and re.search(pattern, sub_title, re.I):
            return category
    key = f"{BLOCK_TITLES[block_id]} | {section_title}".lower()
    for pattern, category in SECTION_CATEGORY:
        if re.search(pattern, key, re.I):
            return category
    return CHAPTER_CATEGORY[block_id]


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
        raise ValueError(f'Expected {TOTAL_BLOCKS} chapters; found {[b["title"] for b in blocks]}')
    for block in blocks:
        block['title'] = BLOCK_TITLES[block['id']]
    used = [s for s in sections if any(m['section'] is s for m in raw)]
    used_blocks = [b for b in blocks if any(s['block'] is b for s in used)]
    new_id = {b['id']: i + 1 for i, b in enumerate(used_blocks)}
    out_blocks = [{'id': new_id[b['id']], 'titulo': b['title'], 'lema': '', 'cita': '', 'intro': '', 'pagina': b['page']}
                  for b in used_blocks]
    renumber, count = {}, {}
    for section in used:
        bid = new_id[section['block']['id']]
        count[bid] = count.get(bid, 0) + 1
        renumber[id(section)] = f'{bid}.{count[bid]}'
    out_sections = []
    for section in used:
        out_sections.append({
            'id': renumber[id(section)], 'bloque': new_id[section['block']['id']], 'titulo': section['title'].rstrip('.'),
            'tituloFrase': short(section['title']), 'intro': section['intro'].value(), 'pagina': section['page'],
            'subapartados': [{'titulo': s['title'], 'intro': s['intro'].value()} for s in section['subs']],
        })
    out_measures = []
    for item in raw:
        section = item['section']
        sub_title = section['subs'][item['sub']]['title'] if item['sub'] is not None else ''
        title, text = first_sentence(item['body'].value())
        title = sentence_case(title).rstrip('.:')
        full = f'{title} {text}'
        out_measures.append({
            'n': len(out_measures) + 1,
            'bloque': new_id[section['block']['id']],
            'seccion': renumber[id(section)],
            'pagina': item['page'],
            'subapartado': item['sub'],
            'titulo': title,
            'tituloFrase': short(title),
            'texto': text,
            'oculta': False,
            'categoria': animal_category(full) if section['block']['id'] == 7 else category_of(section['block']['id'], section['title'], sub_title),
            'colectivos': found(TARGETS, full),
            'palancas': found(LEVERS, full),
            'territorios': found(TERRITORIES, full),
            'cifras': [],
            'plazo': None,
            'deroga': None,
        })
    figures, deadlines = apply_commitments(out_measures)
    return {
        'id': 'adelante-andalucia',
        'partido': 'Adelante Andalucía',
        'siglas': 'Adelante Andalucía',
        'comunidad': 'Andalucía',
        'color': '#1dd17b',
        'colorClaro': '#c4f3dc',
        'programa': 'Programa de Gobierno 2026',
        'subtitulo': 'Programa de Gobierno de Adelante Andalucía para las elecciones al Parlamento de Andalucía del 17 de mayo de 2026',
        'elecciones': 'Elecciones autonómicas de Andalucía · 17 de mayo de 2026',
        'pdf': '/programas/adelante-andalucia-programa-de-gobierno-2026.pdf',
        'fuentePdf': 'https://adelanteandalucia.org/wp-content/uploads/2026/04/PROGRAMA-AA-2026-DEF.pdf',
        'paginas': len(doc),
        'fechaPdf': '2026-04-29',
        'unidadMedida': 'propuesta',
        'unidadMedidas': 'propuestas',
        'presentacion': {'titulo': 'Las 50 principales medidas', 'texto': presentation.value()},
        'notaMetodo': METHOD_NOTE,
        'observaciones': [
            'El texto del PDF está dañado en varias partes (la «u» sale como «ú» y las letras con tilde, como la letra '
            'sin tilde y un espacio). El texto se ha reparado con un vocabulario de los otros programas y de las '
            'páginas sin daño; puede quedar alguna errata que el PDF no tiene.',
            'El programa numera las propuestas de cada capítulo y reinicia la numeración en algunos apartados: aquí se '
            f'numeran del 1 al {len(out_measures)} por su orden. Las 50 principales medidas de la introducción repiten '
            'propuestas del programa y están en la presentación, no se cuentan aparte.',
            f'La taxonomía no tiene protección animal: {ANIMAL_CRITERION}.',
        ],
        'cifras': figures,
        'plazos': deadlines,
        'ordenPlazos': list(dict.fromkeys(d[0] for d in DEADLINES)),
        'verbos': [],
        'bloques': out_blocks,
        'secciones': out_sections,
        'medidas': out_measures,
    }


METHOD_NOTE = "El texto se extrae del PDF oficial del programa de Adelante Andalucía para las elecciones al Parlamento de Andalucía del 17 de mayo de 2026 ({pdf}; la fecha es la de creación del archivo). El texto del PDF está dañado en varias partes: se ha reparado con un vocabulario de los otros programas y de las páginas sin daño, y puede quedar alguna errata que el original no tiene; para citar vale el PDF. Cada «Propuesta» es una medida, numeradas del 1 al {n} por su orden (el programa reinicia su numeración en algunos apartados), y su título es la primera frase. Los puntos con «•» son parte de la propuesta. Las 50 principales medidas de la introducción repiten propuestas del programa y están en la presentación, no se cuentan aparte. La categoría principal de cada medida sale de su subapartado o de su sección; la taxonomía no tiene protección animal, por eso cada medida de «Derechos de los animales» va a la categoría más cercana: el marco legal y penal a «Justicia», la caza, la ganadería y la fauna a «Campo, mar y mundo rural», y los espectáculos con animales a «Lengua, cultura y memoria». Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. Las cifras, los plazos y las derogaciones se han revisado a mano. El número de página es el del PDF."


def main():
    program = build(*extract(sys.argv[1]))
    debug = sys.argv[sys.argv.index('--depurar') + 1] if '--depurar' in sys.argv else None
    write_program(program, sys.argv[2], debug)


if __name__ == '__main__':
    main()
