"""Extract the program of the PP de Castilla y Leon for the Cortes election of 15 March 2026.

    python scripts/extract_pp_cyl_2026.py PDF .../programas/pp.json [--depurar FILE]

Each PDF page is a spread of two pages (IBM Plex Mono). Bold 20 «I. EMPLEO…» is a block; Bold 14 «1. Para que…» is a
chapter; a measure starts with its number («12.») at the margin of a column and its lines are indented. The numbers
restart often, so the measures are numbered here by their order.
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
from regional_programs_lib import Text, clean  # noqa: E402

TERRITORIES = {
    'Castilla y León': r'\bCastilla y Le[oó]n\b|\bcastellano', 'España': r'\bEspa[ñn]a\b|\bEstado\b|\bGobierno de Espa',
    'Unión Europea': r'\bUni[oó]n Europea\b|\bUE\b|\bEuropa\b',
}
BLOCK_CATEGORY = {'I': 'empleo', 'II': 'vivienda', 'III': 'educacion', 'IV': 'sanidad', 'V': 'social', 'VI': 'infraestructuras',
                  'VII': 'rural', 'VIII': 'energia', 'IX': 'identidad'}
# Chapters whose topic is not the one of their block (a fragment of the title).
CHAPTER_CATEGORY = {
    'Bajamos impuestos': 'fiscalidad', 'universidad y la investigación': 'educacion', 'turístico': 'identidad',
    'urbanismo': 'vivienda', 'Investigar e innovar': 'innovacion', 'El deporte': 'identidad',
    'apoyo a la familia': 'familia', 'infancia, una': 'familia', 'conectividad digital': 'infraestructuras',
    'Competencias digitales': 'educacion', 'Protección Civil': 'emergencias', 'gestión eficaz del agua': 'infraestructuras',
    'En defensa de lo que somos': 'territorio', 'Europa y en el Mundo': 'exterior', 'Buen Gobierno': 'administracion',
}
FIGURES = [
    ('5.000', 'euros por nacimiento', 'Bono nacimiento, que se duplica', 'duplicaremos hasta los 5.000 euros por nacimiento'),
    ('20 %', 'de aval (frente al 17,5 %)', 'Avales hipotecarios a jóvenes', 'Ampliaremos los avales hasta un 20%'),
    ('10', 'millones de euros anuales', 'Bonificación de los peajes de autopista', '10 millones de euros anuales'),
    ('50 millones', 'de árboles', 'Plantación y regeneración de montes', 'plantaremos más de 50 millones de árboles'),
    ('25 %', 'más', 'Desarrollo de patentes', 'Incrementaremos en un 25% el desarrollo de patentes'),
    ('20 %', 'más', 'Empresas internacionalizadas', 'Incrementaremos en un 20% el número de empresas internacionalizadas'),
]
DEADLINES, REPEALS, OVERRIDES = [], [], {}


def half_lines(page, left):
    rows = []
    for block in page.get_text('dict')['blocks']:
        for line in block.get('lines', []):
            spans = [s for s in line['spans'] if s['text'].strip()]
            x, y = line['bbox'][0], line['bbox'][1]
            if spans and y < 785 and (x < page.rect.width / 2 - 5) == left:
                rows.append((y, x, spans[0]['font'], round(spans[0]['size']), ''.join(s['text'] for s in line['spans'])))
    merged = []
    for y, x, font, size, text in sorted(rows, key=lambda r: (round(r[0] / 4), r[1])):
        if merged and abs(merged[-1][0] - y) < 4:
            merged[-1][4] += ' ' + text
        else:
            merged.append([y, x, font, size, text])
    return merged


def extract(path):
    doc = fitz.open(path)
    blocks, sections, measures = [], [], []
    presentation = Text()
    body, left_edge, heading = None, 0, None
    for index, page in enumerate(doc):
        for half in (True, False):
            for y, x, font, size, text in half_lines(page, half):
                text = clean(text)
                if index in (2, 3) and size in (9, 10, 11):
                    presentation.add(text)
                block = re.match(r'^([IVX]+)\.\s+(.{4,})', text)
                if size >= 19 and block:
                    if not blocks or blocks[-1]['key'] != block.group(1):
                        blocks.append({'key': block.group(1), 'title': block.group(2), 'page': index + 1})
                        heading = blocks[-1]
                    else:
                        heading = None
                    body = None
                    continue
                if size >= 19:
                    if heading is not None and heading is blocks[-1] and text.isupper():
                        heading['title'] += ' ' + text
                    body = None
                    continue
                if size == 14:
                    chapter = re.match(r'^(\d{1,2})\.\s*(.+)', text)
                    if chapter and blocks:
                        sections.append({'block': len(blocks) - 1, 'title': chapter.group(2), 'page': index + 1})
                        heading = sections[-1]
                    elif heading is not None and sections and heading is sections[-1]:
                        heading['title'] += ' ' + text
                    body = None
                    continue
                heading = None
                if size >= 12:
                    body = None
                    continue
                if not sections:
                    continue
                number = re.match(r'^(\d{1,3})\.(?:\s+|$)(.*)', text)
                if number and size == 9:
                    body = Text()
                    left_edge = x
                    measures.append({'section': len(sections) - 1, 'page': index + 1, 'body': body})
                    if number.group(2):
                        body.add(number.group(2))
                    continue
                if body is not None and size == 9:
                    column_changed = abs(x - left_edge) > 80
                    if column_changed and text[:1].islower():
                        left_edge = x - 28
                    if x > left_edge + 15:
                        bullet = re.match(r'^(?:[•\-–]|o\s+(?=[A-ZÁÉÍÓÚÑ¿]))\s*', text)
                        if bullet:
                            body.cut()
                            text = '– ' + text[bullet.end():].strip()
                        body.add(text)
                        continue
                body = None
    for item in measures:
        item['title'], item['text'] = split_title(item.pop('body').value())
    for block in blocks:
        title = block['title'].capitalize().replace('Castilla y león', 'Castilla y León')
        block['title'] = title
        block['category'] = BLOCK_CATEGORY.get(block.pop('key'), 'empleo')
    for section in sections:
        section['category'] = next((c for k, c in CHAPTER_CATEGORY.items() if k in section['title']), None)
    return doc, presentation, blocks, sections, [m for m in measures if len(m['title']) > 5]


def main():
    doc, presentation, blocks, sections, measures = extract(sys.argv[1])
    head = {
        'id': 'pp', 'partido': 'Partido Popular de Castilla y León', 'siglas': 'PP', 'comunidad': 'Castilla y León',
        'color': '#1d84ce', 'colorClaro': '#bfddf5', 'programa': 'Entre las 3 mejores comunidades de España',
        'subtitulo': 'Programa electoral del PP para las elecciones a las Cortes de Castilla y León del 15 de marzo de 2026',
        'elecciones': 'Elecciones autonómicas de Castilla y León · 15 de marzo de 2026',
        'pdf': '/programas/pp-castilla-y-leon-2026.pdf',
        'fuentePdf': 'https://www.ppcyl.es/wp-content/uploads/2026/02/Programa-electoral-2026_PP_VF.pdf',
        'paginas': len(doc), 'fechaPdf': '2026-02-16',
        'presentacion': {'titulo': 'Introducción', 'texto': presentation.value()},
        'notaMetodo': 'El texto se extrae del PDF oficial del programa del PP de Castilla y León ({pdf}). Cada página del PDF son dos páginas del programa. El documento numera las medidas por apartados: aquí se numeran seguidas, del 1 al {n}. La categoría de cada medida sale de su capítulo. Los colectivos, las palancas y los territorios se detectan con palabras clave. El número de página es el del PDF.',
        'observaciones': ['La numeración del PDF vuelve a empezar en varios apartados; aquí es correlativa.'],
    }
    run(build(head, blocks, sections, measures, TERRITORIES, FIGURES, DEADLINES, REPEALS, OVERRIDES), sys.argv)


if __name__ == '__main__':
    main()
