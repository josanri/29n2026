"""Extract the program of Teruel Existe for the Cortes de Aragon election of 8 February 2026.

    python scripts/extract_teruel_existe_a_2026.py PDF .../programas/teruel-existe.json [--depurar FILE]

The PDF (30 pages, two columns) has 17 chapters; ArchivoExtraCondensed 25 or more is the title of a chapter and
Archivo 10 is the text. A measure starts with its number («12.») and goes on while the lines keep the leading of a
paragraph. The numbers restart in each chapter, so the measures are numbered here by their order.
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
from regional_build import build, expand, run, split_title  # noqa: E402
from regional_programs_lib import Text, clean, join_lines  # noqa: E402

CHAPTERS = [
    ('Sanidad: Pacto Aragonés de Salud', 'sanidad', 4), ('Educación primaria, secundaria y FP', 'educacion', 6),
    ('Universidad y ciencia', 'educacion', 8), ('Economía, industria y empleo', 'empleo', 9),
    ('Comercio y hostelería', 'empleo', 10), ('Una administración accesible y bien financiada', 'administracion', 11),
    ('Democratización de la energía', 'energia', 13), ('Medio ambiente, biodiversidad y paisaje', 'energia', 15),
    ('Ordenación del territorio y paisaje', 'territorio', 17), ('Conectividad y digitalización', 'infraestructuras', 18),
    ('Sector primario', 'rural', 19), ('Servicios sociales e igualdad', 'social', 21),
    ('Cultura, patrimonio y turismo', 'identidad', 25), ('Deporte', 'identidad', 26),
    ('Infraestructuras', 'infraestructuras', 27), ('Vivienda', 'vivienda', 28), ('Un territorio seguro', 'seguridad', 29),
]
TERRITORIES = {
    'Aragón': r'\bArag[oó]n\b|\baragon[eé]s', 'Teruel': r'\bTeruel\b|\bturolens', 'España': r'\bEspa[ñn]a\b|\bEstado\b',
    'Unión Europea': r'\bUni[oó]n Europea\b|\bUE\b|\bEuropa\b',
}
FIGURES = [
    ('40', 'millones de euros anuales más', 'Ayudas de apoyo al territorio', 'en 40 millones anuales'),
    ('50 %', 'más (como mínimo)', 'Fondo Aragonés de Financiación Municipal para los pequeños municipios', 'en al menos un 50%'),
    ('30 %', 'de superficie', 'Espacios protegidos de la Red Natura 2000', 'de la Red Natura 2000 hasta el 30%'),
    ('4', 'viviendas por núcleo', 'Construcción en cada núcleo de población', 'la construcción de 4 viviendas en cada núcleo'),
]
DEADLINES, REPEALS = [('inmediato', 'Moratoria a los macroproyectos energéticos', 'Moratoria Estratégica Inmediata')], [('Derogaremos la vigente ley de energía aragonesa', 'Ley de energía de Aragón')]
OVERRIDES = expand({
    'identidad': '99-100 179-180',
    'vivienda': '49 74-76 126',
    'fiscalidad': '82 127',
    'energia': '189-191 243',
    'educacion': '244-245',
    'infraestructuras': '31 367-369',
})


def column_lines(page):
    pieces = []
    for block in page.get_text('dict')['blocks']:
        for line in block.get('lines', []):
            spans = [s for s in line['spans'] if s['text'].strip()]
            if spans and 40 < line['bbox'][1] < 800 and spans[0]['size'] < 12:
                x = line['bbox'][0]
                pieces.append((int(x > 290), line['bbox'][1], x, ''.join(s['text'] for s in line['spans'])))
    rows = []
    for column, y, x, text in sorted(pieces, key=lambda p: (p[0], round(p[1]), p[2])):
        if rows and rows[-1][0] == column and abs(rows[-1][1] - y) < 4:
            rows[-1][3] += ' ' + text
        else:
            rows.append([column, y, x, text])
    return rows


def parts_order(first, count):
    return list(range(first, first + count))


def extract(path):
    doc = fitz.open(path)
    blocks = [{'title': t, 'page': p, 'category': c} for t, c, p in CHAPTERS]
    sections = [{'block': i, 'title': b['title'], 'page': b['page']} for i, b in enumerate(blocks)]
    measures, chapter, open_item = [], -1, None
    presentation = Text()
    for index, page in enumerate(doc):
        number = index + 1
        if number == 3:
            for _, _, _, text in column_lines(page):
                presentation.add(clean(text))
        if number < 4:
            continue
        while chapter + 1 < len(CHAPTERS) and CHAPTERS[chapter + 1][2] <= number:
            chapter += 1
            open_item = None
        last = None
        for column, y, x, text in column_lines(page):
            text = clean(text)
            head = re.match(r'^(\d{1,3})\s?\.\s*(\S.*)', text)
            if head:
                open_item = {'section': chapter, 'page': number, 'text': head.group(2), 'printed': int(head.group(1))}
                measures.append(open_item)
                last = (column, y)
                continue
            if open_item is not None:
                same = last and column == last[0] and 0 < y - last[1] < 19
                carried = (last is None or column != last[0]) and text[:1].islower()
                if same or carried:
                    if text.startswith(('•', '-', '–')):
                        open_item['text'] += '\n\n– ' + clean(text.lstrip('•-– '))
                    else:
                        open_item['text'] = join_lines(open_item['text'], text)
                    last = (column, y)
                    continue
                if text.startswith(('•', '– ', '- ')):
                    open_item['text'] += '\n\n– ' + clean(text.lstrip('•-– '))
                    last = (column, y)
                    continue
                open_item = None
    # The printed number restarts at 1 in each chapter (and in the parts 12.1 to 12.3): that gives the exact limits.
    parts = {13: ('Infancia y juventud', 'familia'), 14: ('Personas mayores', 'social'), 15: ('Mujer', 'social')}
    order = list(range(12)) + parts_order(len(sections), len(parts)) + list(range(12, 17))
    for title, category in parts.values():
        sections.append({'block': 11, 'title': title, 'page': 23, 'category': category})
    restart = -1
    for item in measures:
        if item.pop('printed') == 1:
            restart += 1
        item['section'] = order[restart]
    if restart + 1 != len(order):
        raise ValueError(f'Expected {len(order)} restarts of the numbering, found {restart + 1}')
    for item in measures:
        item['title'], item['text'] = split_title(item.pop('text'))
    return doc, presentation, blocks, sections, measures


def main():
    doc, presentation, blocks, sections, measures = extract(sys.argv[1])
    head = {
        'id': 'teruel-existe', 'partido': 'Teruel Existe', 'siglas': 'Existe', 'comunidad': 'Aragón',
        'color': '#1f7a54', 'colorClaro': '#bfe0d1', 'programa': 'Tú decides',
        'subtitulo': 'Programa electoral de Teruel Existe para las elecciones a las Cortes de Aragón del 8 de febrero de 2026',
        'elecciones': 'Elecciones autonómicas de Aragón · 8 de febrero de 2026',
        'pdf': '/programas/teruel-existe-tu-decides-2026.pdf',
        'fuentePdf': 'https://teruelexiste.info/wp-content/uploads/2026/01/Programa-elecciones-autonomicas-8F-2026.-Teruel-Existe.pdf',
        'paginas': len(doc), 'fechaPdf': '2026-01-23',
        'presentacion': {'titulo': 'Tú decides', 'texto': presentation.value()},
        'notaMetodo': 'El texto se extrae del PDF oficial del programa de Teruel Existe ({pdf}). El documento numera las medidas dentro de cada capítulo: aquí se numeran seguidas, del 1 al {n}. La categoría principal sale del capítulo y se corrige medida a medida. Los colectivos, las palancas y los territorios se detectan con palabras clave. El número de página es el del PDF.',
        'observaciones': ['La numeración del PDF vuelve a empezar en cada capítulo; aquí es correlativa.'],
    }
    run(build(head, blocks, sections, measures, TERRITORIES, FIGURES, DEADLINES, REPEALS, OVERRIDES), sys.argv)


if __name__ == '__main__':
    main()
