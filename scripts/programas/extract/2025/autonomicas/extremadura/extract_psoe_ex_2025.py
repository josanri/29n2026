"""Extract the program of the PSOE de Extremadura for the Asamblea election of 21 December 2025.

    python scripts/extract_psoe_ex_2025.py PDF .../programas/psoe.json [--depurar FILE]

Two columns. «2. …» (state Bold 16) opens a block and «2.5. …» a chapter; a measure starts with its number («31.») and
its lines are indented. The numbers restart in each block, so the measures are numbered here by their order.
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

sys.path.insert(0, __file__.rsplit('scripts', 1)[0] + 'scripts')
from regional_build import build, expand, run, split_title  # noqa: E402
from regional_numbered import open_pdf, page_rows  # noqa: E402
from regional_programs_lib import Text  # noqa: E402

TERRITORIES = {'Extremadura': r'\bExtremadura\b|\bextreme[ñn]', 'España': r'\bEspa[ñn]a\b|\bEstado\b',
               'Unión Europea': r'\bUni[oó]n Europea\b|\bUE\b|\bEuropa\b'}
# The first fragment found in the title of the chapter gives its category.
KEYWORDS = [
    ('SANID', 'sanidad'), ('SALUD', 'sanidad'), ('EDUCA', 'educacion'), ('UNIVERS', 'educacion'), ('CIENCIA', 'innovacion'),
    ('INNOVA', 'innovacion'), ('DIGITAL', 'innovacion'), ('VIVIENDA', 'vivienda'), ('EMPLEO', 'empleo'),
    ('INDUSTR', 'empleo'), ('EMPRES', 'empleo'), ('AUTÓNOM', 'empleo'), ('COMERCIO', 'empleo'), ('ECONOMÍA CULTURAL', 'identidad'),
    ('AGRICULT', 'rural'), ('CAMPO', 'rural'), ('AGUA', 'infraestructuras'), ('INFRAESTR', 'infraestructuras'),
    ('TRANSPORT', 'infraestructuras'), ('MOVILIDAD', 'infraestructuras'), ('CONECT', 'infraestructuras'),
    ('ENERG', 'energia'), ('CLIMA', 'energia'), ('AMBIENT', 'energia'), ('SOSTENIB', 'energia'), ('TURISMO', 'identidad'),
    ('CULTUR', 'identidad'), ('DEPORTE', 'identidad'), ('IGUALDAD', 'social'), ('DEPENDENCIA', 'social'),
    ('CUIDADOS', 'social'), ('SOCIAL', 'social'), ('MAYORES', 'social'), ('INFANCIA', 'familia'), ('JUVENTUD', 'familia'),
    ('JÓVENES', 'familia'), ('FAMILIA', 'familia'), ('DEMOGR', 'territorio'), ('MUNICIP', 'territorio'),
    ('TERRITOR', 'territorio'), ('MEMORIA', 'democracia'), ('DEMOCRA', 'democracia'), ('TRANSPAREN', 'democracia'),
    ('PARTICIP', 'democracia'), ('FISCAL', 'fiscalidad'), ('FINANCIA', 'fiscalidad'), ('JUSTICIA', 'justicia'),
    ('SEGURIDAD', 'seguridad'), ('EMERGENC', 'emergencias'), ('INCENDIO', 'emergencias'), ('EUROPA', 'exterior'),
    ('COOPERACI', 'exterior'), ('ADMINISTRA', 'administracion'), ('PÚBLIC', 'administracion'),
]
# Chapters where the words of the title give a wrong category, by the code of the PDF.
CHAPTER = {'2.1': 'empleo', '2.4': 'identidad', '2.9': 'fiscalidad', '3.4': 'empleo', '4.7': 'empleo', '7.5': 'social',
           '7.7': 'identidad', '9.1': 'energia', '9.6': 'energia', '9.7': 'rural', '10.2': 'infraestructuras'}
FIGURES = [
    ('6 %', 'del PIB regional para educación', 'Inversión educativa', 'llegando al 6% del PIB regional'),
    ('3.000', 'plazas', 'Plazas públicas gratuitas de 0 a 3 años', '3.000 plazas públicas gratuitas'),
    ('200', 'euros al mes', 'Subida del salario docente', 'propuesta de 200 euros al mes'),
    ('25 %', 'del presupuesto sanitario', 'Objetivo para la Atención Primaria', '25% del presupuesto sanitario en Atención Primaria'),
    ('1.000', 'viviendas', 'Construcción y rehabilitación a un máximo de 90.000 euros', '1.000 viviendas con un precio máximo de 90.000 euros'),
    ('5.000', 'viviendas', 'Rehabilitación de viviendas vacías rurales', 'Rehabilitaremos 5.000 viviendas vacías'),
    ('40', 'millones de euros', 'Fondo de Rescate para el campo', 'Fondo de Rescate de 40 millones de euros'),
]
DEADLINES = [
    ('1 de enero de 2026', 'Subida del salario docente', 'desde el 1 de enero de 2026'),
    ('Fin de la legislatura', 'Tasa de paro en la media española', 'en la media española al final de la legislatura'),
    ('Antes de 2030', 'Fibra o 5G en todos los municipios', 'Garantizaremos fibra o 5G en todos los municipios antes de 2030, corrigiendo'),
]
REPEALS = [('Derogaremos la Ley de Concordia', 'Ley de Concordia')]
OVERRIDES = {}


def category_of(title, default='social'):
    return next((c for k, c in KEYWORDS if k in title.upper()), default)


def sentence(title):
    title = title.capitalize()
    for noun in ('Extremadura', 'España', 'Europa'):
        title = title.replace(noun.lower(), noun)
    return title


def extract(path):
    doc = open_pdf(path)
    blocks, sections, measures, body, left, heading = [], [], [], None, 0, None
    presentation = Text()
    for index, page in enumerate(doc):
        rows = page_rows(page, 40, 540, columns=2)
        if index in (3, 4) and not measures:
            for row in rows:
                if row['size'] <= 12:
                    presentation.add(row['text'])
        # A chapter title crosses the page: both columns above it come before the text below it.
        cuts = [r['y'] for r in rows if r['size'] >= 15 and re.match(r'^\d{1,2}\.\d', r['text'])]
        rows.sort(key=lambda r: sum(r['y'] >= y - 3 for y in cuts))
        for row in rows:
            text, size, x = row['text'], row['size'], row['x']
            if size >= 15 or (size >= 13 and re.match(r'^\d{1,2}\. CUIDA', text)):
                chapter = re.match(r'^(\d{1,2})\.(\d{1,2})\.?\s*(.+)', text)
                block = re.match(r'^(\d{1,2})\.\s+(\D.+)', text)
                body = None
                if chapter and index > 12:
                    if not blocks or blocks[-1]['key'] != chapter.group(1):
                        blocks.append({'key': chapter.group(1), 'title': f'Bloque {chapter.group(1)}', 'page': index + 1})
                    sections.append({'block': len(blocks) - 1, 'title': chapter.group(3), 'page': index + 1,
                                     'code': f'{chapter.group(1)}.{chapter.group(2)}'})
                    heading = sections[-1]
                elif block and index > 12:
                    if not blocks or blocks[-1]['key'] != block.group(1):
                        blocks.append({'key': block.group(1), 'title': block.group(2), 'page': index + 1})
                    else:
                        blocks[-1]['title'] = block.group(2)
                    heading = blocks[-1]
                elif heading is not None and text.isupper():
                    heading['title'] += ' ' + text
                continue
            heading = None
            number = re.match(r'^(\d{1,3})\.\s*(\D.*)', text)
            if number and sections:
                body = Text()
                left = x
                body.add(number.group(2))
                measures.append({'printed': int(number.group(1)), 'section': len(sections) - 1, 'page': index + 1, 'body': body})
            elif body is not None and (x > left + 8 or (abs(x - left) > 150 and text[:1].islower())):
                body.add(text)
            else:
                body = None
    printed = [m.pop('printed') for m in measures]
    breaks = [(a, b) for a, b in zip(printed, printed[1:]) if b != a + 1 and b != 1]
    if breaks:
        print('Saltos en la numeración del documento:', breaks)
    for item in measures:
        item['title'], item['text'] = split_title(item.pop('body').value())
    for block in blocks:
        block.pop('key')
        block['category'] = category_of(block['title'])
        block['title'] = sentence(block['title'])
    for section in sections:
        section['category'] = CHAPTER.get(section.pop('code'), category_of(section['title'], blocks[section['block']]['category']))
        section['title'] = sentence(section['title'])
    return doc, presentation, blocks, sections, measures


def main():
    doc, presentation, blocks, sections, measures = extract(sys.argv[1])
    head = {
        'id': 'psoe', 'partido': 'PSOE de Extremadura', 'siglas': 'PSOE', 'comunidad': 'Extremadura',
        'color': '#e30613', 'colorClaro': '#f7b4b8', 'programa': 'Hazlo por Extremadura',
        'subtitulo': 'Programa del PSOE para las elecciones a la Asamblea de Extremadura del 21 de diciembre de 2025',
        'elecciones': 'Elecciones autonómicas de Extremadura · 21 de diciembre de 2025',
        'pdf': '/programas/psoe-hazlo-por-extremadura-2025.pdf',
        'fuentePdf': 'https://www.eldebate.com/uploads/files/2025/12/18/programa_psoe_extremadura_2025.pdf',
        'paginas': len(doc), 'fechaPdf': '2025-11-29',
        'presentacion': {'titulo': 'Un nuevo compromiso con Extremadura', 'texto': presentation.value()},
        'notaMetodo': 'El PDF no se ha obtenido de la web del partido, sino de la copia que publicó El Debate ({pdf}). El documento numera las medidas por bloques: aquí se numeran seguidas, del 1 al {n}. La categoría de cada medida sale de su capítulo. Los colectivos, las palancas y los territorios se detectan con palabras clave. El número de página es el del PDF.',
        'observaciones': ['La fuente es una copia publicada por El Debate, no la web del partido.'],
    }
    run(build(head, blocks, sections, measures, TERRITORIES, FIGURES, DEADLINES, REPEALS, OVERRIDES), sys.argv)


if __name__ == '__main__':
    main()
