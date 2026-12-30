"""Extract the program of the PSOE de Castilla y Leon for the Cortes election of 15 March 2026.

    python scripts/extract_psoe_cyl_2026.py PDF .../programas/psoe.json [--depurar FILE]

The PDF (118 pages) has 5 blocks and 24 chapters (the index gives their pages). A Webdings bullet starts a measure; the
lines indented after it continue it. Larger titles (NeueHaasDisplay 15 or more) close the measure.
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import sys

import fitz

sys.path.insert(0, __file__.rsplit('scripts', 1)[0] + 'scripts')
from regional_build import build, expand, run, split_title  # noqa: E402
from regional_programs_lib import Text, clean  # noqa: E402

BLOCKS = [
    ('Personas: bienestar, igualdad y cohesión social', 'social', [
        ('Sanidad pública, universal y equitativa', 'sanidad', 14), ('Servicios sociales y economía de los cuidados', 'social', 19),
        ('Educación pública y universidad', 'educacion', 24), ('Igualdad de género y feminismo', 'social', 29),
        ('Cultura y deporte', 'identidad', 34), ('Juventud', 'familia', 37)]),
    ('Prosperidad: desarrollo económico sostenible e innovador', 'empleo', [
        ('Modelo productivo innovador', 'innovacion', 46), ('Empleo', 'empleo', 51),
        ('Política industrial y reindustrialización verde', 'empleo', 54),
        ('Pymes, autónomos, turismo y economía social', 'empleo', 57), ('Una fiscalidad adaptada al territorio', 'fiscalidad', 63)]),
    ('Planeta: transición ecológica y gestión sostenible del territorio', 'energia', [
        ('Emergencia climática y transición ecológica justa', 'energia', 68), ('Agua, energía y recursos naturales', 'energia', 69),
        ('Agricultura y ganadería sostenibles', 'rural', 73), ('Recursos forestales y prevención de incendios', 'emergencias', 78),
        ('Biodiversidad y Red Natura 2000', 'energia', 83)]),
    ('Vivienda, territorio y reto demográfico', 'territorio', [
        ('Derecho a una vivienda digna y asequible', 'vivienda', 88), ('Ordenación del territorio', 'territorio', 92),
        ('Lucha contra la despoblación y derecho a quedarse', 'territorio', 96),
        ('Movilidad sostenible y accesibilidad territorial', 'infraestructuras', 99)]),
    ('Alianzas para transformar Castilla y León', 'administracion', [
        ('Administración pública cercana, eficaz y transparente', 'administracion', 108),
        ('Gobernanza multinivel y coordinación institucional', 'territorio', 111),
        ('Memoria democrática y convivencia', 'democracia', 114), ('Castilla y León en el proyecto europeo', 'exterior', 116)]),
]
TERRITORIES = {
    'Castilla y León': r'\bCastilla y Le[oó]n\b|\bcastellano', 'España': r'\bEspa[ñn]a\b|\bEstado\b',
    'Unión Europea': r'\bUni[oó]n Europea\b|\bUE\b|\bEuropa\b',
}
FIGURES = [
    ('25 %', 'del presupuesto sanitario', 'Atención Primaria', 'hasta el 25% del total del presupuesto sanitario'),
    ('0,7 %', 'del presupuesto, en ocho años', 'Cooperación al desarrollo', 'hasta alcanzar el 0,7% en ocho años'),
    ('1 %', 'del PIB autonómico (como mínimo)', 'Gasto público en universidad', 'al menos el 1% del PIB autonómico'),
    ('1 %', 'del presupuesto (como mínimo)', 'Patrimonio cultural', 'al menos el 1 % del presupuesto consolidado'),
    ('100 %', 'de la cuota, 24 meses', 'Cuota de los nuevos autónomos', 'bonificando el 100% de la cuota de nuevos autónomos'),
    ('500', 'millones de euros', 'Fondo de contingencia en el presupuesto anual', 'un fondo de contingencia de 500 millones de euros'),
    ('25 %', 'de deducción', 'Deducción autonómica del IRPF', 'deducciones hasta el 25% en la base liquidable'),
]
DEADLINES = [('en la legislatura', 'Un 25 % más de presupuesto para becas universitarias', 'Incrementaremos en la legislatura el presupuesto en un 25%')]
REPEALS, OVERRIDES = [], {}


def extract(path):
    doc = fitz.open(path)
    blocks, sections, starts = [], [], []
    for title, category, chapters in BLOCKS:
        blocks.append({'title': title, 'page': chapters[0][2], 'category': category})
        for name, kind, page in chapters:
            sections.append({'block': len(blocks) - 1, 'title': name, 'page': page, 'category': kind})
            starts.append(page)
    measures, body, left = [], None, 0
    presentation = Text()
    for index, page in enumerate(doc):
        number = index + 1
        rows = []
        for block in page.get_text('dict')['blocks']:
            for line in block.get('lines', []):
                spans = [s for s in line['spans'] if s['text'].strip()]
                if spans and 90 < line['bbox'][1] < 775:
                    mark = any('Webdings' in s['font'] for s in line['spans'])
                    rows.append((line['bbox'][1], line['bbox'][0], 'Webdings' if mark else spans[0]['font'], spans[0]['size'],
                                 ''.join(s['text'] for s in line['spans'])))
        merged = []
        for y, x, font, size, text in sorted(rows, key=lambda r: (round(r[0] / 4), r[1])):
            if merged and abs(merged[-1][0] - y) < 5:
                merged[-1][4] += ' ' + text
                merged[-1][1] = min(merged[-1][1], x)
                if font == 'Webdings':
                    merged[-1][2] = font
            else:
                merged.append([y, x, font, size, text])
        if 3 <= number <= 5:
            for _, _, _, _, text in merged:
                presentation.add(clean(text))
        if number < starts[0]:
            continue
        section = max(i for i, start in enumerate(starts) if start <= number)
        for y, x, font, size, text in merged:
            bullet = 'Webdings' in font or text.lstrip().startswith('\uf0a7')
            if size >= 14.5 or 'Italic' in font and 'Medium' in font:
                body = None
                continue
            if bullet:
                body = Text()
                left = x
                measures.append({'section': section, 'page': number, 'body': body})
                text = clean(text.replace('\uf0a7', ' '))
                if text:
                    body.add(text)
                continue
            if body is not None and x > left + 8:
                body.add(clean(text))
            else:
                body = None
    for item in measures:
        item['title'], item['text'] = split_title(item.pop('body').value())
    return doc, presentation, blocks, sections, [m for m in measures if len(m['title']) > 5]


def main():
    doc, presentation, blocks, sections, measures = extract(sys.argv[1])
    head = {
        'id': 'psoe', 'partido': 'PSOE de Castilla y León', 'siglas': 'PSOE', 'comunidad': 'Castilla y León',
        'color': '#e30613', 'colorClaro': '#f7b4b8', 'programa': 'Cambiemos Castilla y León',
        'subtitulo': 'Programa de gobierno 2026-2030 del PSOE para las elecciones a las Cortes de Castilla y León del 15 de marzo de 2026',
        'elecciones': 'Elecciones autonómicas de Castilla y León · 15 de marzo de 2026',
        'pdf': '/programas/psoe-cambiemos-castilla-y-leon-2026.pdf',
        'fuentePdf': 'https://www.psoecyl.com/8w/wp-content/uploads/2026/02/PROGRAMA_ELECTORAL_2026_compressed.pdf',
        'paginas': len(doc), 'fechaPdf': '2026-02-25',
        'presentacion': {'titulo': 'Cambiar el modelo para activar su futuro', 'texto': presentation.value()},
        'notaMetodo': 'El texto se extrae del PDF oficial del programa del PSOE de Castilla y León ({pdf}). El documento no numera sus medidas: cada viñeta es una medida, numeradas del 1 al {n} por su orden, y su primera frase es el título. El texto de presentación de cada capítulo no se cuenta. La categoría de cada medida sale de su capítulo. Los colectivos, las palancas y los territorios se detectan con palabras clave. El número de página es el del PDF.',
        'observaciones': [],
    }
    run(build(head, blocks, sections, measures, TERRITORIES, FIGURES, DEADLINES, REPEALS, OVERRIDES), sys.argv)


if __name__ == '__main__':
    main()
