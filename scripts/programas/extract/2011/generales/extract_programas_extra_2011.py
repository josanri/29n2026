"""Extrae las ediciones de ICV–EUiA, Anticapitalistas, Foro y Pirates del 20N."""

# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import argparse
import json
import re
import subprocess
import tempfile
from pathlib import Path

import fitz

from clasificacion import coincidencias
from extract_2023_common import EXTRA_COLECTIVOS, EXTRA_PALANCAS, EXTRA_TERRITORIOS

ROOT = Path(__file__).resolve().parents[5]
ELECTION = '2011/generales'
DATA = ROOT / f'src/data/{ELECTION}'
PUBLIC = ROOT / f'public/{ELECTION}/programas'
SOURCES = {
    'icv-euia': ('Iniciativa per Catalunya Verds–Esquerra Unida i Alternativa', 'ICV–EUiA',
                 '#47751e', '#e3efd1', 'Programa marc',
                 'https://web.archive.org/web/20111218121338id_/http://www.iniciativa.cat/protected_media/documents/3950/programa_definitiu__2_Novembre_2011.pdf'),
    'anticapitalistas': ('Anticapitalistas', 'Anticapitalistas', '#b91c1c', '#f9dada',
                         'Programa electoral',
                         'https://web.archive.org/web/20111125010143id_/http://www.anticapitalistas.org:80/IMG/pdf/Programa_electoral_ANTICAPITALISTAS.pdf'),
    'fac': ('Foro Asturias', 'FAC', '#1e40af', '#dce7fc', 'Más Foro, mejor España',
            'https://web.archive.org/web/20111201043134/http://www.foroasturias.es/programa-electoral-20-noviembre/'),
    'pirata-cat': ('Pirates de Catalunya', 'PIRATA.CAT', '#344451', '#dce7ef',
                   'Programa de les Eleccions Generals 2011',
                   'https://web.archive.org/web/20111130024803/http://pirata.cat/programa-generals-2011/'),
}
METHOD = {
    'icv-euia': (
        'Se extraen los puntos numerados de los cinco bloques y sus ejes. Los títulos breves '
        'se forman con el inicio de cada punto y conservan el número impreso. El impreso repite '
        'el 378 y salta del 390 al 392. Los balances y las introducciones no cuentan como propuestas.'
    ),
    'anticapitalistas': (
        'Se conservan los diez capítulos y se divide el texto por los encabezados destacados '
        'del impreso. Cada apartado puede contener varios compromisos, antecedentes o diagnósticos. '
        'Las páginas de apertura de capítulo no cuentan como apartados.'
    ),
    'fac': (
        'La copia de lectura reúne los cuatro PDF de la web de campaña con una sola portada y un solo índice. '
        'Los cuatro capítulos se dividen en apartados por sus epígrafes numerados, que pueden contener '
        'varias propuestas, antecedentes o diagnósticos. Los enlaces usan las páginas de la copia reunida.'
    ),
    'pirata-cat': (
        'El programa marco tiene cinco capítulos. La ficha recoge los párrafos de contenido dentro de cada '
        'capítulo. El ideario figura en la presentación y las preguntas del anexo se incluyen en la '
        'traducción completa. El propio documento indica que el anexo reúne propuestas sin consenso.'
    ),
}
FIGURES = {
    'icv-euia': [
        (5, '0,3', '%', 'Taxa sobre les transaccions financeres', 'taxa del 0,3% sobre les transaccions financeres'),
        (27, '50', '%', 'Tipus marginal de l’IRPF per sobre de 100.000 euros', 'tipus marginal del 50%'),
        (31, '0,5', '%', 'Taxa sobre els dipòsits bancaris', 'taxa al voltant del 0,5%'),
        (61, '65', 'anys', 'Edat general de jubilació', 'jubilació generalitzada als 65 anys'),
        (81, '60', '%', 'Salari mínim respecte del salari mitjà', '60% del salari mitjà'),
    ],
    'fac': [
        (12, '25', '%', 'Reducción máxima del impuesto sobre sociedades para pymes', 'de hasta un 25% según tramos'),
        (26, '99', '%', 'Bonificación de sucesiones para parentescos directos', 'Bonificación al 99% de la cuota tributaria'),
        (40, '0,7', '%', 'Ayuda a la cooperación al desarrollo', '0,7% de la ayuda a la cooperación al desarrollo'),
        (43, '1', '%', 'Uno por ciento cultural para el patrimonio', 'Aplicaremos el 1% cultural al patrimonio'),
    ],
    'anticapitalistas': [
        (5, '1.200', 'euros mensuales', 'Salario mínimo interprofesional', '1.200 euros mensuales'),
        (9, '35', 'horas semanales', 'Límite de jornada', '35 horas semanales'),
        (11, '2.400', 'euros', 'Tope de las pensiones más altas', 'topar o reducir las pensiones más altas (a 2.400 euros)'),
        (29, '100', '%', 'Matriz energética renovable', '100% renovables'),
    ],
}

# Each section gets a category from its title. The order prioritizes specific subjects.
CATEGORIES = [
    ('sanidad', r'salut|sanitat|sanidad|salud'), ('vivienda', r'habitatge|vivienda'),
    ('educacion', r'educaci|universita|ensenyament|enseñanza'),
    ('energia', r'climàtic|climático|energ|residu|contamin|biodiversidad|biodiversitat'),
    ('rural', r'agrari|agricultur|rural|ganader|ramader|pesca'),
    ('infraestructuras', r'transport|mobilitat|movilidad|infraestructura|cultura de l.aigua'),
    ('identidad', r'cultur|memòria|lingüíst|deportes|esport'),
    ('empleo', r'ocupació|treball|empleo|trabajo|autònoms'),
    ('fiscalidad', r'fisc|imposit'), ('exterior', r'europa|internaciona|exterior|cooperaci'),
    ('justicia', r'just[íi]cia|poder judicial'), ('seguridad', r'seguretat|seguridad|terrorismo'),
    ('inmigracion', r'ciutadania nova|nova ciutadania|inmigraci|immigraci'),
    ('social', r'social|gènere|género|llibertats personals|libertades sexuales|pensi|benestar'),
    ('territorio', r'autogovern|autodeterminació|federalisme|territorial|autonom'),
    ('innovacion', r'patent|informació|comerç|competitiv|empresa|productiv'),
    ('democracia', r'democr|transpar|participa|parlamento|constituy|lli[bv]ertat|comunicaci'),
]


def clean(text):
    text = text.replace('\u00ad', '').replace('\u0001', '•').replace('\uf0b7', '•').replace('\uf0fc', '•')
    return ' '.join(text.split())


def lines(page):
    for block in page.get_text('dict', flags=fitz.TEXTFLAGS_TEXT)['blocks']:
        for line in block.get('lines', []):
            if line['dir'] != (1.0, 0.0):
                continue
            spans = line['spans']
            text = clean(''.join(span['text'] for span in spans))
            if text:
                yield text, spans[0], line['bbox']


def page_text(page):
    text = page.get_text(flags=fitz.TEXTFLAGS_TEXT | fitz.TEXT_DEHYPHENATE)
    return '\n'.join(clean(block) for block in re.split(r'\n[ \t]*\n', text) if clean(block))


def category(title, fallback='administracion'):
    return next((key for key, pattern in CATEGORIES if re.search(pattern, title, re.I)), fallback)


def short_title(text):
    title = re.split(r'(?<=[a-zà-ü])\.\s', text, maxsplit=1, flags=re.I)[0].rstrip('.')
    return title if len(title) <= 125 else title[:122].rsplit(' ', 1)[0] + '…'


class Analysis:
    def __init__(self):
        self.blocks = []
        self.sections = []
        self.measures = []
        self.intro = ''
        self.parts = []
        self.page = None
        self.title = None

    def block(self, title, page):
        self.blocks.append({'id': len(self.blocks) + 1, 'titulo': title, 'pagina': page,
                            'lema': '', 'cita': '', 'intro': ''})

    def section(self, title, page):
        block = self.blocks[-1]['id']
        number = sum(s['bloque'] == block for s in self.sections) + 1
        self.sections.append({'id': f'{block}.{number}', 'bloque': block, 'titulo': title,
                              'tituloFrase': title, 'pagina': page, 'intro': '', 'subapartados': []})

    def start(self, title, page):
        self.flush()
        self.title, self.page = title, page

    def flush(self):
        if self.parts:
            section = self.sections[-1]
            body = clean(' '.join(self.parts))
            title = self.title or short_title(body.split(' • ', 1)[0])
            body = body.replace(' • ', '\n\n• ')
            self.measures.append({
                'n': len(self.measures) + 1, 'bloque': section['bloque'], 'seccion': section['id'],
                'pagina': self.page, 'subapartado': None, 'titulo': title, 'tituloFrase': short_title(title),
                'texto': body, 'oculta': False, 'categoria': category(title, category(section['titulo'])),
                'colectivos': coincidencias(body, EXTRA_COLECTIVOS),
                'palancas': coincidencias(body, EXTRA_PALANCAS), 'territorios': coincidencias(body, EXTRA_TERRITORIOS),
                'cifras': [], 'plazo': None, 'deroga': None,
            })
        self.title, self.page, self.parts = None, None, []


def icv(doc, result):
    result.intro = '\n\n'.join(
        re.sub(r'^\d+\s*', '', page_text(doc[i])) for i in range(3, 7)
    )
    numbers = []
    for page in list(doc)[7:]:
        n = page.number + 1
        content = list(lines(page))
        idx = 0
        while idx < len(content):
            text, span, box = content[idx]
            idx += 1
            if text == str(n):
                continue
            heading = re.match(r'^(Bloc \d+\.|Eix\s+\S)', text, re.I)
            if heading and span['size'] >= 13:
                result.flush()
                while idx < len(content):
                    tail, following, _ = content[idx]
                    if re.match(r'^(Eix\b|Bloc \d+\.)', tail, re.I) or abs(following['size'] - span['size']) > .1:
                        break
                    text += ' ' + tail
                    idx += 1
                if text.startswith('Bloc'):
                    result.block(text, n)
                else:
                    result.section(text, n)
                continue
            marker = re.match(r'^(\d+)\.\s*(.*)', text)
            if marker and 98 < box[0] < 125 and 1 <= int(marker[1]) <= 870:
                result.flush()
                numbers.append(int(marker[1]))
                result.start(None, n)
                result.parts.append(marker[2])
            elif result.page:
                if box[0] < 95:
                    result.flush()
                else:
                    result.parts.append(text)
    result.flush()
    expected = [n for n in range(1, 871) if n != 391]
    expected.insert(expected.index(379), 378)
    if numbers != expected or len(result.measures) != len(numbers):
        raise ValueError(f'No coincide la numeración de ICV–EUiA: {numbers}')
    for number, item in zip(numbers, result.measures):
        item['titulo'] = f'{number}. {item["titulo"]}'
        item['tituloFrase'] = short_title(item['titulo'])


def foro(doc, result):
    chapter_pages = {entry[2] for entry in doc.get_toc()}
    for page in list(doc)[2:]:
        n = page.number + 1
        content = list(lines(page))
        idx = 0
        while idx < len(content):
            text, span, box = content[idx]
            idx += 1
            if box[1] < 56 or box[1] > 765:
                continue
            heading = re.match(r'^([1-4](?:\.\d+){0,3})\.?\s+(\S.*)', text)
            if heading and 'Bold' in span['font'] and (text.isupper() or heading[2] == 'I+D+i'):
                result.flush()
                number = heading[1]
                while idx < len(content):
                    tail, next_span, next_box = content[idx]
                    if ('Bold' not in next_span['font'] or not tail.isupper() or next_box[1] - box[3] > 10
                            or re.match(r'^\d+(?:\.\d+)*\.?\s+', tail)):
                        break
                    text += ' ' + tail
                    box = next_box
                    idx += 1
                if '.' not in number and n in chapter_pages:
                    result.block(text, n)
                    result.section(text, n)
                elif number.count('.') <= 2:
                    result.section(text, n)
                result.start(text, n)
            elif result.page:
                result.parts.append(text)
    result.flush()


def anticapitalistas(doc, result):
    starts = {6, 17, 27, 31, 37, 49, 58, 64, 68, 72}
    result.intro = '\n\n'.join(page_text(doc[i]) for i in range(1, 4))
    for page in list(doc)[5:-1]:
        n = page.number + 1
        if n in starts:
            result.flush()
            name = clean(page.get_text(flags=fitz.TEXTFLAGS_TEXT | fitz.TEXT_DEHYPHENATE))
            name = re.sub(r'^\d+\s+|\s+\d+$', '', name).replace('INTERNACIO NALISMO', 'INTERNACIONALISMO')
            name = name.replace('AUTODETERMI- NACIÓN', 'AUTODETERMINACIÓN')
            result.block(name, n)
            result.section(name, n)
            result.start(name, n + 1)
            continue
        blocks = page.get_text('dict', flags=fitz.TEXTFLAGS_TEXT | fitz.TEXT_DEHYPHENATE)['blocks']
        # Two columns. Removing the running heads by position keeps the column continuations together.
        blocks = sorted(blocks, key=lambda block: (block['bbox'][0] >= 299, block['bbox'][1]))
        for block in blocks:
            body = []
            is_heading = False
            for line in block.get('lines', []):
                if line['dir'] != (1.0, 0.0) or not 95 <= line['bbox'][1] < 793:
                    continue
                spans = line['spans']
                text = clean(''.join(s['text'] for s in spans))
                if text:
                    body.append(text)
                    is_heading = is_heading or (spans[0]['font'] == 'Impact' and spans[0]['size'] >= 13)
            if not body:
                continue
            text = ' '.join(body)
            if is_heading and not re.fullmatch(r'[IVX]+\.', text) and (text[0].isupper() or text[0].isdigit()):
                result.start(text, n)
            else:
                result.parts.append(text)
    result.flush()


def pirate_blocks(page):
    for block in page.get_text('dict', flags=fitz.TEXTFLAGS_TEXT)['blocks']:
        horizontal = [line for line in block.get('lines', [])
                      if line['dir'] == (1.0, 0.0) and line['bbox'][1] < 555]
        if horizontal:
            yield [(clean(' '.join(span['text'] for span in line['spans'])), line['spans'][0]['color'])
                   for line in horizontal]


def pirates(doc, result):
    result.intro = '\n\n'.join(
        ' '.join(text for text, _ in paragraph) for page in list(doc)[2:7] for paragraph in pirate_blocks(page)
    )
    headings = {page: title for _, title, page in doc.get_toc() if re.match(r'^[IVX]+ - ', title)}
    for page in list(doc)[8:26]:
        n = page.number + 1
        if n in headings:
            result.flush()
            result.block(headings[n], n)
            result.section(headings[n], n)
        for paragraph in pirate_blocks(page):
            first, _ = paragraph[0]
            if first == headings.get(n):
                continue
            if len(paragraph) == 1 and first.endswith(':'):
                result.start(first, n)
                continue
            if not result.page or result.parts:
                result.start(None, n)
            result.parts.append(' '.join(text for text, _ in paragraph))
    result.flush()


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')


def translate_texts(texts, command):
    separator = '==============='
    with tempfile.TemporaryDirectory() as temp:
        source = Path(temp) / 'catalan.txt'
        source.write_text(f'\n\n{separator}\n\n'.join(texts), encoding='utf-8')
        output = subprocess.run([*command, source.as_posix()], check=True, stdout=subprocess.PIPE).stdout
    translated = [part.strip() for part in output.decode('utf-8').split(separator)]
    if len(translated) != len(texts):
        raise ValueError('La traducción no conserva los límites de los fragmentos')
    return iter(translated)


def add_translation(key, doc, result, command):
    texts = [b['titulo'] for b in result.blocks] + [s['titulo'] for s in result.sections]
    texts.extend(label for _, _, _, label, _ in FIGURES.get(key, ()))
    for m in result.measures:
        texts.extend([m['titulo'], m['texto']])
    pages = []
    for page in doc:
        if key == 'pirata-cat' and page.number >= 2:
            text = '\n\n'.join(' '.join(t for t, _ in para) for para in pirate_blocks(page))
            vertical = [clean(line) for line in page.get_text().splitlines() if clean(line) in
                        {'INTRODUCCIÓ', 'IDEARI', 'PROGAMA MARC', 'ANNEX'}]
            if vertical and not text.startswith(vertical[0]):
                text = vertical[0] + '\n\n' + text
        else:
            text = page_text(page)
            text = re.sub(r'^\d+\s*', '', text) if key == 'icv-euia' else text
        pages.append(text or '[Sin texto extraíble en esta página]')
    if key == 'icv-euia':
        pages[0] = 'Eleccions Generals 2011. Programa marc. I a sobre hem de callar? ICV–EUiA.'
    translated = translate_texts(texts + pages, command)
    filename = f'{key}-programa-20n-2011-castellano.txt'
    translation = {
        'id': key, 'idiomaOrigen': 'catalán', 'estado': 'automatica', 'fecha': '2026-12-25',
        'archivo': f'/programas/{filename}',
        'bloques': {str(b['id']): next(translated) for b in result.blocks},
        'secciones': {s['id']: next(translated) for s in result.sections},
        'citas': {label: next(translated) for _, _, _, label, _ in FIGURES.get(key, ())},
        'medidas': {str(m['n']): {'titulo': next(translated), 'texto': next(translated)} for m in result.measures},
    }
    save(DATA / 'traducciones' / f'{key}.json', translation)
    title = f'{SOURCES[key][0]} · Generales de 2011\nTraducción automática al castellano con Apertium.\n'
    (PUBLIC / filename).write_text(title + ''.join(
        f'\nPágina {index}\n\n{text}\n' for index, text in enumerate(translated, 1)
    ), encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pdf', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--traductor', nargs=argparse.REMAINDER,
                        help='Comando Apertium catalán-castellano para un archivo UTF-8')
    args = parser.parse_args()
    key = args.output.stem
    party, acronym, color, light, title, source = SOURCES[key]
    result = Analysis()
    extractor = {'icv-euia': icv, 'anticapitalistas': anticapitalistas, 'fac': foro, 'pirata-cat': pirates}[key]
    with fitz.open(args.pdf) as doc:
        extractor(doc, result)
        count = len(doc)
        if args.traductor:
            add_translation(key, doc, result, args.traductor)
    figures = []
    for number, value, unit_label, label, quote in FIGURES.get(key, ()):
        measure = result.measures[number - 1]
        if quote not in measure['texto']:
            raise ValueError(f'No se encuentra la cita de la cifra en el apartado {number}: {quote}')
        measure['cifras'].append(quote)
        figures.append({'valor': value, 'unidad': unit_label, 'texto': label, 'contexto': quote, 'medida': number})
    unit = 'propuesta' if key == 'icv-euia' else 'apartado'
    program = {
        'id': key, 'partido': party, 'siglas': acronym, 'color': color, 'colorClaro': light,
        'coalicion': key == 'icv-euia', 'programa': title,
        'subtitulo': f'Programa de {party} para las elecciones generales del 20 de noviembre de 2011',
        'pdf': f'/programas/{args.pdf.name}', 'fuentePdf': source, 'fuenteNoOficial': True,
        'paginas': count, 'unidadMedida': unit, 'unidadMedidas': f'{unit}s',
        'notaMetodo': METHOD[key] + ' Las categorías se asignan por tema y las demás etiquetas por palabras clave.',
        'presentacion': {'titulo': 'Manifest del programa' if key == 'icv-euia' else title, 'texto': result.intro},
        'cifras': figures, 'plazos': [], 'ordenPlazos': [], 'verbos': [],
        'bloques': result.blocks, 'secciones': result.sections, 'medidas': result.measures,
    }
    if key in {'pirata-cat', 'anticapitalistas'}:
        program['resultados'] = [f'x-{key}']
    save(args.output, program)
    print(f'{key}: {len(result.measures)} {unit}s, {len(result.blocks)} bloques, {count} páginas')


if __name__ == '__main__':
    main()
