"""Extract the program of VOX for the Asamblea de Extremadura election of 21 December 2025.

    python scripts/extract_vox_ex_2025.py PDF .../programas/vox.json [--depurar FILE]

The PDF is a set of images, so the text comes from the OCR of Windows (scripts/ocr_pages.ps1 on pages rendered at
200 dpi), stored in scripts/data/2025/autonomicas/extremadura-vox-ocr.json. The text of a measure is indented, and
its number is in the margin beside the first line. The OCR drops some numbers, so a new measure is detected by the
ink in the margin, and the printed numbers that the OCR did read are compared with the count.
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import json
import pathlib
import re
import sys

import fitz

sys.path.insert(0, __file__.rsplit('scripts', 1)[0] + 'scripts')
from regional_build import build, run, split_title  # noqa: E402
from regional_programs_lib import Text, clean  # noqa: E402

OCR = pathlib.Path(__file__).parent / 'data/2025/autonomicas/extremadura-vox-ocr.json'
TERRITORIES = {'Extremadura': r'\bExtremadura\b|\bextreme[ñn]', 'España': r'\bEspa[ñn]a\b|\bEstado\b',
               'Unión Europea': r'\bUni[oó]n Europea\b|\bUE\b|\bEuropa\b'}
# (page of the title, title, category)
CHAPTERS = [
    (6, 'Lucha contra la corrupción y derogación de las leyes ideológicas', 'democracia'),
    (13, 'Infraestructuras y transporte', 'infraestructuras'), (21, 'Sanidad y servicios públicos', 'sanidad'),
    (34, 'Educación de calidad y libre de adoctrinamiento', 'educacion'),
    (46, 'Extremadura rural, tradiciones y caza', 'rural'), (57, 'Sector primario y producto extremeño', 'rural'),
    (68, 'Trabajadores, reindustrialización y soberanía energética', 'empleo'),
    (77, 'Fin del despilfarro político', 'administracion'), (85, 'Bajada de impuestos y de la burocracia', 'fiscalidad'),
    (94, 'Prioridad nacional, seguridad e inmigración', 'inmigracion'), (102, 'Vivienda', 'vivienda'),
    (110, 'Familias, natalidad y demografía', 'familia'),
]
FIXES = [(r'\bEI\b', 'El'), (r'\beI\b', 'el'), (r'\bIos\b', 'los'), (r'\bIas\b', 'las'), (r'\bIa\b', 'la'),
         
         # The OCR reads «%» as «96»; «196.» alone is the number of a measure.
         (r'(\d)96\b(?!\.)', r'\1 %'), (r"proteg'dos", 'protegidos'), (r'desde los O a', 'desde los 0 a'),
         # «lo» is read as «10» before these words, and «o» as «0» between two roads.
         (r'\b10(?= (?:que|necesiten|actualizaremos|preserve|relativo|largo|posible|sean|sea|diga|contrario)\b)', 'lo'),
         (r'(EX-\d+) 0 ', r'\1 o '),
         (r'\bvictima', 'víctima'), (r'\bPOBLICOS\b', 'PÚBLICOS'),
         (r'\bconcesidn\b', 'concesión'), (r'\breglón\b', 'región'), (r'\bMl- GRA', 'MIGRA')]
FIGURES = [
    ('1,5 % a 0,5 %', 'Actos Jurídicos Documentados', 'Rebaja del tipo general', 'del 1,5 % al 0,5% del Impuesto de Actos Jurídicos Documentados para fomentar'),
    ('22.000', 'euros', 'Mínimo exento en la reforma del IRPF', 'un mínimo exento de 22.000€'),
    ('100 %', 'deducción', 'Gastos escolares de 0 a 3 años', 'una deducción del 100% de los gastos escolares'),
    ('90 %', 'del IBI', 'Bonificación a familias numerosas', 'hasta el 90 % permitido por ley'),
]
DEADLINES = [
    ('24 horas', 'Expulsión de ocupantes ilegales de viviendas', 'la expulsión inmediata de los okupas en 24h'),
    ('Inmediato', 'Reapertura de Angiología y Cirugía Vascular', 'reabrir de forma inmediata el Servicio de Angiología'),
]
REPEALS = [
    ('Superaremos y derogaremos todas las leyes que impongan adoctrinamiento', 'Leyes de adoctrinamiento'),
    ('Derogaremos la Ley 3/2023', 'Ley 3/2023 de Cooperación y Solidaridad'),
    ('derogaremos todas las leyes de género', 'Leyes de género'),
]
OVERRIDES = {}


def fix(text):
    for pattern, new in FIXES:
        text = re.sub(pattern, new, text)
    return clean(text)


def fix_paragraphs(value):
    return '\n\n'.join(fix(p) for p in value.split('\n\n'))


def ink(pixels, line):
    """Whether there is something printed in the margin beside the line."""
    count = 0
    for x in range(max(line['x0'] - 88, 0), line['x0'] - 30):
        for y in range(line['y0'], line['y1']):
            if sum(pixels.pixel(x, y)[:3]) < 650:
                count += 1
    return count > 12


def extract(path):
    doc = fitz.open(path)
    pages = json.loads(OCR.read_text(encoding='utf-8'))
    measures, body, bottom, printed = [], None, 0, []
    presentation = Text()
    for index in range(CHAPTERS[0][0] - 1, len(doc) - 1):
        number_of_page = index + 1
        chapter = sum(p <= number_of_page for p, _, _ in CHAPTERS) - 1
        lines = sorted(pages[str(number_of_page)], key=lambda l: (l['y0'] // 20, l['x0']))
        lines = [l for l in lines if 100 < l['y0'] < 1570]
        if not lines:
            continue
        pixels = doc[index].get_pixmap(dpi=200)
        if number_of_page == CHAPTERS[chapter][0]:
            body = None
        bottom = 0
        for line in lines:
            text = fix(line['t'])
            # The OCR sometimes joins the dot of the number with the first line.
            if text.startswith('. ') and line['x0'] > 190:
                text, line = text[2:], {**line, 'x0': 237}
            if re.fullmatch(r'\d{1,3}\s*\.?', text) and line['x0'] < 200:
                printed.append((line['y0'], int(text.rstrip(' .')), number_of_page))
                continue
            if line['y1'] - line['y0'] >= 36:
                continue
            if line['x0'] < 225:
                if number_of_page == CHAPTERS[0][0]:
                    presentation.add(text)
                body = None
                continue
            # Points of a list are indented further than the text of a measure.
            point = line['x0'] > 265
            if not point and ink(pixels, line):
                body = Text()
                measures.append({'section': chapter, 'page': number_of_page, 'body': body, 'y': line['y0']})
            if body is not None:
                if bottom and line['y0'] - bottom > 30:
                    body.cut()
                    if point:
                        text = '– ' + text
                body.add(text)
            bottom = line['y1']
    drift = []
    for y, number, page in printed:
        own = next((i + 1 for i, m in enumerate(measures) if m['page'] == page and abs(m['y'] - y) < 15), None)
        if own != number:
            drift.append((own, number, page))
    for item in measures:
        del item['y']
        value = fix_paragraphs(re.sub(r'([a-záéíóú])- C([a-z])', r'\1c\2', item.pop('body').value()))
        item['title'], item['text'] = split_title(value)
    if drift:
        print('Números leídos que no coinciden (propio, impreso, página):', drift[:20], len(drift), 'de', len(printed))
    blocks = [{'title': t, 'page': p, 'category': c} for p, t, c in CHAPTERS]
    sections = [{'block': i, 'title': t, 'page': p} for i, (p, t, _) in enumerate(CHAPTERS)]
    return doc, presentation, blocks, sections, measures


def main():
    doc, presentation, blocks, sections, measures = extract(sys.argv[1])
    head = {
        'id': 'vox', 'partido': 'VOX Extremadura', 'siglas': 'VOX', 'comunidad': 'Extremadura',
        'color': '#63be21', 'colorClaro': '#c5eaa9', 'programa': 'Sentido común',
        'subtitulo': 'Programa de VOX para las elecciones a la Asamblea de Extremadura del 21 de diciembre de 2025',
        'elecciones': 'Elecciones autonómicas de Extremadura · 21 de diciembre de 2025',
        'pdf': '/programas/vox-sentido-comun-extremadura-2025.pdf',
        'fuentePdf': 'https://www.eldebate.com/uploads/files/2025/12/18/programa_vox_extremadura_2025_compressed%20-1-.pdf',
        'paginas': len(doc), 'fechaPdf': '2025-11-27',
        'presentacion': {'titulo': 'Acabar con la estafa del bipartidismo', 'texto': presentation.value()},
        'notaMetodo': 'El PDF no se ha obtenido de la web del partido, sino de la copia que publicó El Debate ({pdf}). Sus páginas son imágenes: el texto de las {n} medidas se ha leído por reconocimiento óptico de caracteres y puede tener erratas. La categoría de cada medida sale de su capítulo. Los colectivos, las palancas y los territorios se detectan con palabras clave. El número de página es el del PDF.',
        'observaciones': ['La fuente es una copia publicada por El Debate, no la web del partido.',
                          'El texto se ha leído con OCR porque el PDF solo contiene imágenes.'],
    }
    run(build(head, blocks, sections, measures, TERRITORIES, FIGURES, DEADLINES, REPEALS, OVERRIDES), sys.argv)


if __name__ == '__main__':
    main()
