"""Extract the program of the PP de Extremadura for the Asamblea election of 21 December 2025.

    python scripts/extract_pp_ex_2025.py PDF .../programas/pp.json [--depurar FILE]

Double pages with four columns. Each measure has a white number in a blue box, with two layouts: the box beside the
text (Axiforma HeavyItalic; the text starts a little above it) or above the text (Axiforma Black). The text is the
dark text (Axiforma 9–11 pt) of the column under that number. The measures are ordered by their printed number.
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
from regional_build import build, run, split_title  # noqa: E402
from regional_numbered import open_pdf  # noqa: E402
from regional_programs_lib import Text, clean  # noqa: E402

TERRITORIES = {'Extremadura': r'\bExtremadura\b|\bextreme[ñn]', 'España': r'\bEspa[ñn]a\b|\bEstado\b',
               'Unión Europea': r'\bUni[oó]n Europea\b|\bUE\b|\bEuropa\b'}
# (first page, title, category)
CHAPTERS = [
    (10, 'Sanidad, cuidados y familia', 'sanidad'), (23, 'Autónomos y pymes', 'empleo'),
    (25, 'Empleo y economía competitiva', 'empleo'), (31, 'Educación', 'educacion'), (45, 'Vivienda', 'vivienda'),
    (47, 'Agricultura y ganadería', 'rural'), (53, 'Mundo rural y medio ambiente', 'rural'),
    (59, 'Infraestructuras y servicios', 'infraestructuras'), (65, 'Igualdad y corresponsabilidad', 'social'),
    (68, 'Jóvenes', 'familia'), (72, 'Una región diversa e inclusiva', 'social'),
    (74, 'Cultura, turismo y deporte', 'identidad'), (85, 'Administración y municipios', 'administracion'),
    (90, 'Fiscalidad', 'fiscalidad'), (93, 'Transformación digital', 'innovacion'),
]
DARK = 2236192
FIGURES = [
    ('3.000', 'viviendas', 'Vivienda de protección oficial', 'construyendo más de 3.000 viviendas de protección oficial'),
    ('180', 'millones de euros', 'Suelo industrial y logístico 2026-2034', 'inversión de más de 180 millones de euros'),
    ('51', 'millones de euros', 'Programa de empleo municipal', 'dotado con 51 millones de euros'),
    ('33', 'millones de euros', 'Reforma del Hospital Provincial de Cáceres', 'alcanzará los 33 millones de euros'),
    ('45,8', 'millones de euros', 'Fondo de Cooperación Municipal', 'Fondo de Cooperación Municipal 45,8 millones de euros'),
    ('80', 'euros al mes', 'Incremento mensual desde enero de 2026', 'percibirán un incremento mensual de 80 euros'),
]
DEADLINES = [
    ('Enero de 2026', 'Incremento mensual de 80 euros', 'A partir del mes de enero de 2026, percibirán un incremento'),
    ('Primer cuatrimestre de 2026', 'Segundo pago parcial del 2 % de 2020', 'En el primer cuatrimestre de 2026, pagaremos'),
    ('Desde 2027', 'Rebaja gradual del impuesto ligado a Almaraz', 'de los tipos de gravamen a partir del año 2027'),
]
REPEALS, OVERRIDES = [], {}


def page_lines(page):
    """The numbers (x0, y, x1, n) and the dark lines (x0, y, x1, text) of a page."""
    numbers, lines = [], []
    for block in page.get_text('dict')['blocks']:
        for line in block.get('lines', []):
            spans = [s for s in line['spans'] if s['text'].strip()]
            if not spans:
                continue
            x0, y, x1 = line['bbox'][0], line['bbox'][1], line['bbox'][2]
            text = clean(''.join(s['text'] for s in line['spans']))
            first = spans[0]
            if first['color'] == 16777215 and first['size'] < 17 and re.fullmatch(r'\d{1,3}', text):
                numbers.append((x0, y, x1, int(text)))
            elif first['color'] == DARK and 8 < first['size'] < 12 and y < 386.5 and 'Poppins' not in first['font']:
                lines.append((x0, y, x1, text))
    return numbers, sorted(lines, key=lambda l: (round(l[1] / 4), l[0]))


def assign(numbers, lines):
    """{n: [lines]} of a page, and the lines at the top of a column that continue an earlier measure."""
    out = {n: [] for *_, n in numbers}
    centre = lambda item: (item[0] + item[2]) / 2
    # A box over its text has centred lines just under it; a box beside its text has none.
    above = [m for m in numbers if any(abs(centre(l) - centre(m)) < 20 and 8 < l[1] - m[1] < 60 for l in lines)]
    beside = [m for m in numbers if m not in above]
    used = set()
    for x in sorted({round(m[0] / 40) for m in beside}):
        column = [m for m in beside if round(m[0] / 40) == x]
        right = min([m[0] for m in numbers if m[0] > column[0][2] + 60], default=column[0][2] + 560)
        mine = [l for l in lines if column[0][2] - 2 <= l[0] and l[0] < min(right, column[0][2] + 560)]
        paragraphs = []
        for line in mine:
            if paragraphs and line[1] - paragraphs[-1][-1][1] <= 17:
                paragraphs[-1].append(line)
            else:
                paragraphs.append([line])
        for paragraph in paragraphs:
            middle = (paragraph[0][1] + paragraph[-1][1]) / 2
            nearest = min(column, key=lambda m: abs(m[1] - middle))
            out[nearest[3]].extend(l[3] for l in paragraph)
            used.update(paragraph)
    loose, last = [], {}
    for line in lines:
        if line in used:
            continue
        column = [m for m in above if abs(centre(line) - centre(m)) < 100]
        over = [m for m in column if m[1] < line[1]]
        if over:
            nearest = max(over, key=lambda m: m[1])
            # The text of a box has no big gaps: a line far below belongs to the page, not to the measure.
            if line[1] - last.get(nearest[3], nearest[1]) <= (60 if nearest[3] not in last else 20):
                out[nearest[3]].append(line[3])
                last[nearest[3]] = line[1]
        elif line[1] < 80:
            loose.append((min(column, key=lambda m: m[1])[3] if column else None, line[3]))
    return out, loose


def extract(path):
    doc = open_pdf(path)
    found, lost = {}, []
    presentation = Text()
    for block in sorted(doc[2].get_text('dict')['blocks'], key=lambda b: (b['bbox'][0] // 280, b['bbox'][1])):
        for line in block.get('lines', []):
            spans = [s for s in line['spans'] if s['text'].strip()]
            if spans and spans[0]['size'] < 13 and line['bbox'][1] < 385:
                presentation.add(clean(''.join(s['text'] for s in line['spans'])))
    for index, page in enumerate(doc):
        if index < 9:
            continue
        numbers, lines = page_lines(page)
        if not numbers:
            continue
        out, loose = assign(numbers, lines)
        for number, mine in out.items():
            found[number] = {'page': index + 1, 'lines': mine}
        for number, text in loose:
            before = found.get(number - 1) if number else None
            if before and before['lines'] and before['page'] == index + 1 and text[:1].islower() and (before.get('open') or not before['lines'][-1].endswith('.')):
                before['open'] = True
                before['lines'].append(text)
            else:
                lost.append((index + 1, text[:60]))
    for item in found.values():
        item['body'] = Text()
        for line in item['lines']:
            item['body'].add(line)
    order = sorted(found)
    missing = sorted(set(range(1, order[-1] + 1)) - set(order))
    print('Números:', order[0], 'a', order[-1], '· faltan', missing, '· líneas sin medida', len(lost))
    for item in lost[:30]:
        print('  ', item)
    blocks = [{'title': t, 'page': p, 'category': c} for p, t, c in CHAPTERS]
    sections = [{'block': i, 'title': t, 'page': p} for i, (p, t, _) in enumerate(CHAPTERS)]
    measures = []
    for number in order:
        item = found[number]
        if not item['lines']:
            print('Sin texto:', number, item['page'])
            continue
        title, text = split_title(item['body'].value())
        measures.append({'section': sum(p <= item['page'] for p, _, _ in CHAPTERS) - 1, 'page': item['page'],
                         'title': title, 'text': text})
    return doc, presentation, blocks, sections, measures


def main():
    doc, presentation, blocks, sections, measures = extract(sys.argv[1])
    head = {
        'id': 'pp', 'partido': 'PP de Extremadura', 'siglas': 'PP', 'comunidad': 'Extremadura',
        'color': '#1d84ce', 'colorClaro': '#b3d8f0', 'programa': 'Valentía y confianza',
        'subtitulo': 'Programa del PP para las elecciones a la Asamblea de Extremadura del 21 de diciembre de 2025',
        'elecciones': 'Elecciones autonómicas de Extremadura · 21 de diciembre de 2025',
        'pdf': '/programas/pp-valentia-y-confianza-2025.pdf',
        'fuentePdf': 'https://www.eldebate.com/uploads/files/2025/12/18/programa_completo_compressed-comprimido.pdf',
        'paginas': len(doc), 'fechaPdf': '2025-12-01',
        'presentacion': {'titulo': 'Valentía y confianza', 'texto': presentation.value()},
        'notaMetodo': 'El PDF no se ha obtenido de la web del partido, sino de la copia que publicó El Debate ({pdf}). El documento numera sus {n} medidas. La categoría de cada una sale de su capítulo. El balance inicial de legislatura no se cuenta como propuesta. Los colectivos, las palancas y los territorios se detectan con palabras clave. El número de página es el del PDF.',
        'observaciones': ['La fuente es una copia publicada por El Debate, no la web del partido.',
                          'La medida 589 incluye en el PDF una tabla de tipos de gravamen que aquí no se transcribe.'],
    }
    run(build(head, blocks, sections, measures, TERRITORIES, FIGURES, DEADLINES, REPEALS, OVERRIDES), sys.argv)


if __name__ == '__main__':
    main()
