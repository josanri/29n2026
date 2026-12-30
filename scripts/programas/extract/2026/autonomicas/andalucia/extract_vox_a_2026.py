"""Extract the program of Vox for the Parliament of Andalusia election of 17 May 2026.

    python scripts/extract_vox_a_2026.py PDF src/data/2026/autonomicas/andalucia/programas/vox.json [--depurar FILE]

The PDF (239 pages, A5) has numbered measures. Fonts: GothamCondensed-Bold 20 is the title of a block («1. VOX COMO…»);
Gotham-Black 9 is the number of a measure; Gotham-Light 9 (with bold and italic words) is the text; «Medidas:»
(Gotham-Black 11) opens the list. The text of a block before the list is its introduction. The page number is Gotham-Bold 10.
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
from regional_programs_lib import Text, clean, order_pieces  # noqa: E402

TITLES = [
    ('VOX como única alternativa al bipartidismo: acabar con su estafa, la corrupción y todas sus leyes ideológicas', 'democracia'),
    ('Prioridad Nacional en el acceso a las ayudas sociales y lucha contra la inmigración masiva', 'inmigracion'),
    ('Mejorar la sanidad y los servicios públicos', 'sanidad'),
    ('Ningún andaluz sin una vivienda digna', 'vivienda'),
    ('Defensa del sector primario y del producto andaluz', 'rural'),
    ('Defensa del modo de vida en el campo, del patrimonio natural y de las tradiciones', 'rural'),
    ('Fin del despilfarro político: la Junta de Andalucía al servicio de los andaluces', 'administracion'),
    ('Bajada de impuestos y reducción de la burocracia', 'fiscalidad'),
    ('Las familias en el centro: natalidad y lucha contra la despoblación', 'familia'),
    ('Igualdad de oportunidades y una educación de calidad y libre de adoctrinamiento', 'educacion'),
    ('Por unas infraestructuras dignas', 'infraestructuras'),
    ('Protección de los trabajadores, reindustrialización y soberanía energética', 'empleo'),
]
TERRITORIES = {
    'Andalucía': r'\bAndaluc[ií]a\b|\bandalu(?:z|za|ces|zas)\b|\bJunta\b',
    'España': r'\bEspa[ñn]a\b|\bEstado\b|\bGobierno central\b',
    'Unión Europea': r'\bUni[oó]n Europea\b|\bUE\b|\bEuropa\b|\bBruselas\b',
}
FIGURES = [
    ('20 %', 'de las vacantes (como mínimo)', 'Reserva en el acceso a la Policía Local', 'un porcentaje no inferior al 20% de las vacantes'),
    ('0,7 %', 'del PIB andaluz (como mínimo)', 'Presupuesto anual de vivienda', 'al menos el 0,7% del PIB andaluz'),
    ('0,5 %', 'de tipo general (desde el 1,2 %)', 'Impuesto de Actos Jurídicos Documentados', 'Impuesto de Actos Jurídicos Documentados del 1,2% al 0,5% para fomentar'),
    ('100 %', 'de bonificación', 'Impuesto de Donaciones entre padres e hijos', 'Bonificaremos el 100% del Impuesto de Donaciones entre padres e hijos'),
    ('22.000', 'euros exentos', 'Mínimo exento en la reforma nacional del IRPF', 'un mínimo exento de 22.000€'),
    ('4 %', 'de IVA', 'IVA de las facturas de luz y gas de los hogares (a instancia estatal)', 'la rebaja del IVA al 4%'),
]
DEADLINES = [
    ('inmediato', 'Auditoría técnica integral de las carreteras', 'Realizaremos de forma inmediata una auditoría técnica integral'),
    ('inmediato', 'Declaración responsable en las actividades del campo', 'Aplicaremos de forma inmediata el principio de declaración responsable'),
    ('inmediato', 'Actualizar el precio por plaza de las escuelas infantiles', 'Actualizaremos de inmediato el precio-plaza'),
]
REPEALS = [
    ('Promoveremos la derogación de la Ley de Vivienda estatal', 'Ley 12/2023, por el derecho a la vivienda (estatal)'),
    ('Promoveremos la derogación de las leyes y estructuras autonómicas de m', 'Leyes autonómicas de memoria'),
    ('Derogaremos la falsa Ley de Participación Institucional', 'Ley de Participación Institucional'),
    ('Promoveremos la derogación del Pacto Verde Europeo', 'Pacto Verde Europeo'),
    ('Promoveremos la derogación de la Ley 7/2021', 'Ley 7/2021, de cambio climático'),
    ('Promoveremos la derogación de las leyes y planes climáticos', 'Leyes y planes climáticos'),
    ('promoviendo la derogación de la normativa que prohibirá', 'Normativa que prohibirá vender vehículos de combustión'),
    ('Derogaremos toda legislación que prioriza', 'Legislación que prioriza el acompañamiento en las ayudas al empleo'),
]
OVERRIDES = expand({
    'identidad': '8-15 51-52 237-242 291-295 299-350 702',
    'energia': '7 244 246 260-261 264 268 270-272 275 617-620 635-641 644-647 657-659 661 667 672 676',
    'social': '16-26 98-99 130 351 406 450-454 462-469 505-506',
    'inmigracion': '27-28 411',
    'seguridad': '54-55 276-277 507-508',
    'defensa': '56-57 556-558',
    'justicia': '1-4 42 359 363',
    'administracion': '58-59 387-395',
    'sanidad': '455-460 625',
    'emergencias': '267 269 273',
    'infraestructuras': '202-205 224-226 249-250 253 621',
    'fiscalidad': '161 173 232-234 412-417 437',
    'rural': '245 247-248 254-259 262-263 265-266 703',
    'territorio': '141-142 446-449 532 565',
    'familia': '533-538',
    'innovacion': '549-555 622-624 626-629 634 654',
    'vivienda': '378',
    'empleo': '372',
})


def extract(path):
    doc = fitz.open(path)
    blocks, sections, measures = [], [], []
    intro, body, number, expected, last_y = Text(), None, None, 1, None
    for index, page in enumerate(doc):
        pieces = []
        for block in page.get_text('dict')['blocks']:
            for line in block.get('lines', []):
                spans = [s for s in line['spans'] if s['text'].strip()]
                if spans:
                    pieces.append({'x': line['bbox'][0], 'y': line['bbox'][1], 'font': spans[0]['font'],
                                   'size': round(spans[0]['size']), 'text': ''.join(s['text'] for s in line['spans'])})
        if index < 5 or index >= len(doc) - 1:
            continue
        for p in order_pieces(pieces):
            text = clean(p['text'])
            if p['font'] == 'Gotham-Bold' and p['size'] == 10:
                continue
            if p['size'] >= 18:
                head = re.match(r'(\d{1,2})\.\s', text)
                if head and int(head.group(1)) == len(blocks) + 1:
                    title, category = TITLES[len(blocks)]
                    blocks.append({'title': title, 'page': index + 1, 'category': category})
                    sections.append({'block': len(blocks) - 1, 'title': title, 'page': index + 1})
                    intro, body = Text(), None
                continue
            if not blocks or text == 'Medidas:':
                continue
            if p['font'] == 'Gotham-Black' and re.match(r'^\d+\.', text):
                value = int(text.split('.')[0])
                if value == expected:
                    body = Text()
                    measures.append({'section': len(sections) - 1, 'page': index + 1, 'body': body})
                    expected += 1
                    last_y = None
                    text = clean(text.split('.', 1)[1])
                    if not text:
                        continue
            if text in ('•', '–'):
                if body:
                    body.cut()
                    body.add('–')
                continue
            target = body or intro
            if text.startswith('•'):
                target.cut()
                text = '– ' + clean(text.lstrip('•'))
            target.add(text)
            if body is None:
                blocks[-1]['intro'] = intro.value()
    for item in measures:
        item['title'], item['text'] = split_title(item.pop('body').value())
    return doc, blocks, sections, measures


def main():
    doc, blocks, sections, measures = extract(sys.argv[1])
    if len(blocks) != 12:
        raise ValueError(f'Expected 12 blocks, found {len(blocks)}')
    head = {
        'id': 'vox', 'partido': 'Vox', 'siglas': 'VOX', 'comunidad': 'Andalucía', 'color': '#63be21', 'colorClaro': '#d0ebbc',
        'programa': 'Un programa con sentido común',
        'subtitulo': 'Programa electoral de Vox para las elecciones al Parlamento de Andalucía del 17 de mayo de 2026',
        'elecciones': 'Elecciones autonómicas de Andalucía · 17 de mayo de 2026',
        'pdf': '/programas/vox-programa-andalucia-2026.pdf',
        'fuentePdf': 'https://www.voxespana.es/wp-content/uploads/2026/05/Programa-completo-A5-WEB_B-1_compressed.pdf',
        'paginas': len(doc), 'fechaPdf': '2026-04-30',
        'presentacion': {'titulo': blocks[0]['title'], 'texto': blocks[0].get('intro', '')},
        'notaMetodo': 'El texto se extrae del PDF oficial del programa de Vox para las elecciones al Parlamento de Andalucía del 17 de mayo de 2026 ({pdf}). El documento numera sus medidas: se respetan sus números, del 1 al {n}. La primera frase de cada medida es su título. La categoría principal sale del capítulo y se corrige medida a medida cuando el tema es otro. Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. Las cifras, los plazos y las derogaciones se han revisado a mano. El número de página es el del PDF.',
        'observaciones': [],
    }
    run(build(head, blocks, sections, measures, TERRITORIES, FIGURES, DEADLINES, REPEALS, OVERRIDES), sys.argv)


if __name__ == '__main__':
    main()
