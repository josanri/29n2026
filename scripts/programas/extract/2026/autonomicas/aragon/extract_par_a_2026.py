"""Extract the program of the Partido Aragones for the Cortes de Aragon election of 8 February 2026.

    python scripts/extract_par_a_2026.py PDF .../programas/par.json [--depurar FILE]

The PDF (30 pages) is prose: the title of a chapter is in Amasis MT Pro (16 or more), its slogan in Aptos Bold and the
body in Aptos 12 in the left column; the column on the right (x over 420) repeats ideas and is ignored. The program has
no numbered measures: each paragraph of the body that states a commitment is a proposal.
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

CATEGORIES = [
    ('diferentes', None), ('Autonom', 'territorio'), ('Financiaci', 'fiscalidad'), ('España y Europa', 'exterior'),
    ('Identidad', 'identidad'), ('Territorio', 'territorio'), ('Medio rural', 'rural'), ('Agua', 'infraestructuras'),
    ('Medio ambiente', 'energia'), ('Infraestructuras', 'infraestructuras'), ('Sanidad', 'sanidad'),
    ('Educaci', 'educacion'), ('Vivienda', 'vivienda'), ('Deporte', 'identidad'), ('Cohesi', 'social'),
    ('Familias', 'familia'), ('Mujer', 'social'), ('Inmigraci', 'inmigracion'), ('Derechos', 'democracia'),
    ('Desarrollo econ', 'empleo'), ('Industria', 'empleo'), ('Agricultura', 'rural'), ('Comercio', 'empleo'),
    ('Turismo', 'identidad'), ('Energ', 'energia'),
]
COMMITMENT = re.compile(
    r'\w+(?:remos|ará|erá|irá|arán|erán|irán)\b|\b(?:apostamos|proponemos|defendemos|exigimos|reclamamos|impulso|defensa|'
    r'queremos|abogamos|consideramos|debe[n]? |hay que|es necesario|creación|apoyo|fomento|desarrollo|mejora|promoción)\b', re.I)
TERRITORIES = {
    'Aragón': r'\bArag[oó]n\b|\baragon[eé]s', 'España': r'\bEspa[ñn]a\b|\bEstado\b',
    'Unión Europea': r'\bUni[oó]n Europea\b|\bUE\b|\bEuropa\b',
}
FIGURES = [('3 %', 'del PIB', 'Gasto público y privado en I+D+i', 'alcance el 3% del PIB de la Comunidad')]
DEADLINES, REPEALS = [], []
OVERRIDES = expand({
    'sanidad': '34', 'educacion': '18 28 86', 'identidad': '142 143 144 145 146 147 148 149 150 151', 'rural': '123 124 125 126 127 128 129 130 131 132 133 134 135', 'energia': '43 130 153 154 155',
    'innovacion': '118 120', 'infraestructuras': '116', 'fiscalidad': '22', 'empleo': '27 113', 'justicia': '19 20',
})


def extract(path):
    doc = fitz.open(path)
    blocks, sections, measures = [], [], []
    presentation = Text()
    paragraph, previous = None, None
    for index, page in enumerate(doc):
        if index < 3:
            continue
        rows = []
        for block in page.get_text('dict')['blocks']:
            for line in block.get('lines', []):
                spans = [s for s in line['spans'] if s['text'].strip()]
                x, y = line['bbox'][0], line['bbox'][1]
                if spans and x < 420 and 60 < y < 750:
                    rows.append((round(y), x, spans[0]['font'], spans[0]['size'], ''.join(s['text'] for s in line['spans'])))
        merged = []
        for y, x, font, size, text in sorted(rows):
            if merged and abs(merged[-1][0] - y) < 4:
                merged[-1][3] += ' ' + text
            else:
                merged.append([y, font, size, text])
        previous = None
        for y, font, size, text in merged:
            text = clean(text)
            if font.startswith('Amasis') and size >= 15:
                match = next((c for c in CATEGORIES if c[0] in text), None)
                if match is None:
                    continue
                text = {'Infraestructuras y': 'Infraestructuras y comunicaciones', 'Familias, mayores, infancia y': 'Familias, mayores, infancia y juventud', 'Desarrollo económico y': 'Desarrollo económico y empleo'}.get(text.strip(), text)
                blocks.append({'title': text.strip(), 'page': index + 1, 'category': match[1]})
                sections.append({'block': len(blocks) - 1, 'title': text.strip(), 'page': index + 1})
                paragraph = None
                continue
            if not blocks or 'Bold' in font:
                paragraph = None
                continue
            continues = paragraph is not None and (
                (previous is not None and y - previous < 21) or (previous is None and text[:1].islower()))
            if continues:
                paragraph['text'] = join_lines(paragraph['text'], text)
            elif text.startswith(('•', '-', '', '–')) and paragraph is not None and previous is not None:
                paragraph['text'] += '\n\n– ' + clean(text.lstrip('•-– '))
            else:
                paragraph = {'section': len(sections) - 1, 'page': index + 1, 'text': clean(text.lstrip('•-– '))}
                measures.append(paragraph)
            previous = y
    kept = []
    for item in measures:
        if blocks[sections[item['section']]['block']]['category'] is None:
            presentation.add(item['text'])
            presentation.cut()
        elif (COMMITMENT.search(item['text']) or re.match(r'\w+(?:ar|er|ir)\b', item['text'])) and len(item['text']) > 40:
            item['title'], item['text'] = split_title(item['text'])
            kept.append(item)
        elif len(item['text']) > 3:
            sections[item['section']].setdefault('rest', []).append(item['text'])
    for section in sections:
        section['intro'] = '\n\n'.join(section.pop('rest', []))
    for block in blocks:
        block['category'] = block['category'] or 'territorio'
    return doc, presentation, blocks, sections, kept


def main():
    doc, presentation, blocks, sections, measures = extract(sys.argv[1])
    head = {
        'id': 'par', 'partido': 'Partido Aragonés', 'siglas': 'PAR', 'comunidad': 'Aragón',
        'color': '#c8102e', 'colorClaro': '#f2c2c9', 'programa': 'Aragón, primero',
        'subtitulo': 'Programa electoral 2026-2030 del Partido Aragonés para las elecciones a las Cortes de Aragón del 8 de febrero de 2026',
        'elecciones': 'Elecciones autonómicas de Aragón · 8 de febrero de 2026',
        'pdf': '/programas/par-aragon-primero-2026.pdf',
        'fuentePdf': 'https://partidoaragones.es/wp-content/uploads/2026/01/programa2026PAR.pdf',
        'paginas': len(doc), 'fechaPdf': '2026-01-18',
        'unidadMedida': 'propuesta', 'unidadMedidas': 'propuestas',
        'presentacion': {'titulo': '¿Por qué somos diferentes?', 'texto': presentation.value()},
        'notaMetodo': 'El texto se extrae del PDF oficial del programa del Partido Aragonés ({pdf}). El programa es prosa sin medidas numeradas: cada párrafo con un compromiso es una propuesta, numeradas del 1 al {n}; los párrafos que solo explican quedan en la introducción de su capítulo. La columna lateral de cada página, que resume ideas, no se cuenta. La categoría sale del capítulo. Los colectivos, las palancas y los territorios se detectan con palabras clave. El número de página es el del PDF.',
        'observaciones': ['El programa no numera medidas: el recuento depende de cómo separa sus párrafos.'],
    }
    run(build(head, blocks, sections, measures, TERRITORIES, FIGURES, DEADLINES, REPEALS, OVERRIDES), sys.argv)


if __name__ == '__main__':
    main()
