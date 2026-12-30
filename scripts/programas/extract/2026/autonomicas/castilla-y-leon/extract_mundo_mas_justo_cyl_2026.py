"""Extract the program of Por un Mundo mas Justo for the Cortes de Castilla y Leon election of 15 March 2026.

    python scripts/extract_mundo_mas_justo_cyl_2026.py PDF .../programas/mundo-mas-justo.json [--depurar FILE]

A short PDF: the title of a chapter is Amerigo 23 («1. CUIDAR A LAS PERSONAS…»), the parts are italic («1.1 …») and
each «•» is a measure.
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

TERRITORIES = {'Castilla y León': r'\bCastilla y Le[oó]n\b', 'España': r'\bEspa[ñn]a\b', 'Unión Europea': r'\bEuropa\b|\bUE\b'}
CATEGORIES = {'1': 'social', '2': 'democracia', '3': 'empleo', '4': 'territorio', '5': 'sanidad', '6': 'vivienda',
              '7': 'energia', '8': 'exterior'}
SECTION_CATEGORY = {'Educación': 'educacion', 'mujer y a las familias': 'familia', 'diversa y acogedora': 'inmigracion',
                    'Agricultura': 'rural'}


def extract(path):
    doc = open_pdf(path)
    blocks, sections, measures, body = [], [], [], None
    presentation = Text()
    for index, page in enumerate(doc):
        rows = page_rows(page, 60, 790)
        if index == 2:
            for row in rows:
                presentation.add(row['text'])
        if index < 3:
            continue
        title = ' '.join(r['text'] for r in rows if r['size'] >= 20)
        head = re.match(r'^(\d)\.\s*(.+)', title)
        if head:
            name = re.sub(r'\s+', ' ', head.group(2)).capitalize().replace('castilla y león', 'Castilla y León')
            blocks.append({'title': name, 'page': index + 1, 'category': CATEGORIES.get(head.group(1), 'social')})
        for row in rows:
            text = row['text']
            part = re.match(r'^(\d\.\d)\s+(.+)', text)
            if part and 'Italic' in row['font']:
                category = next((c for k, c in SECTION_CATEGORY.items() if k in part.group(2)), None)
                sections.append({'block': len(blocks) - 1, 'title': part.group(2), 'page': index + 1, 'category': category})
                body = None
                continue
            if row['size'] >= 15 or 'Bold' in row['font'] or not sections:
                body = None
                continue
            if text.startswith('•'):
                body = Text()
                body.add(text.lstrip('• '))
                measures.append({'section': len(sections) - 1, 'page': index + 1, 'body': body})
            elif body is not None:
                body.add(text)
    for item in measures:
        item['title'], item['text'] = split_title(item.pop('body').value())
    return doc, presentation, blocks, sections, measures


def main():
    doc, presentation, blocks, sections, measures = extract(sys.argv[1])
    head = {
        'id': 'mundo-mas-justo', 'partido': 'Por un Mundo Más Justo', 'siglas': 'M+J', 'comunidad': 'Castilla y León',
        'color': '#9c5379', 'colorClaro': '#e6cfdb', 'programa': 'Cuidar para cambiar Castilla y León',
        'subtitulo': 'Programa electoral de Por un Mundo Más Justo para las elecciones a las Cortes de Castilla y León del 15 de marzo de 2026',
        'elecciones': 'Elecciones autonómicas de Castilla y León · 15 de marzo de 2026',
        'pdf': '/programas/mundo-mas-justo-castilla-y-leon-2026.pdf',
        'fuentePdf': 'https://www.porunmundomasjusto.es/wp-content/uploads/2026/02/MJ-Castilla-y-Leo%CC%81n-Autono%CC%81micas-2026-programa-1-1-1.pdf',
        'paginas': len(doc), 'fechaPdf': '2026-02-26',
        'presentacion': {'titulo': 'Cuidar para cambiar Castilla y León', 'texto': presentation.value()},
        'notaMetodo': 'El texto se extrae del PDF oficial de Por un Mundo Más Justo ({pdf}). Cada viñeta es una medida, numeradas del 1 al {n}. La categoría sale del capítulo. Los colectivos, las palancas y los territorios se detectan con palabras clave.',
        'observaciones': [],
    }
    run(build(head, blocks, sections, measures, TERRITORIES), sys.argv)


if __name__ == '__main__':
    main()
