"""Extract the program of Por Andalucia for the Parliament of Andalusia election of 17 May 2026.

    python scripts/extract_por_andalucia_2026.py PDF .../programas/por-andalucia.json [--depurar FILE]

The text layer of the PDF is damaged (wrong ToUnicode table in Arial): `glyph_repair.py` reads the glyph names of the
embedded fonts. Some lines of page 72 use a Carlito subset without glyph names: they are transcribed here from the page
image. Levels: «BLOQUE I.» (Arial-Bold 14) is a block; other Arial-Bold 14 titles are sections; a bullet (Carlito, at
x 86) starts a measure, lines at x 100 or more continue it, and the points at x 122 are part of it. The text at the
left margin is the analysis of each topic and is not counted.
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
from glyph_repair import glyph_orders, lines  # noqa: E402
from regional_build import build, expand, run, split_title  # noqa: E402
from regional_programs_lib import Text  # noqa: E402

BLOCKS = [
    ('Andalucismo', 'territorio'), ('Una economía para la transformación de Andalucía', 'empleo'),
    ('Empleo de calidad', 'empleo'), ('Mejores servicios públicos para una mejor democracia', 'social'),
    ('Feminismos', 'social'), ('LGTBIQ+', 'social'), ('Juventud', 'familia'),
    ('Transición ecológica frente a la emergencia climática', 'energia'),
    ('Movilidad y ordenación del territorio', 'infraestructuras'), ('Medio rural vivo', 'territorio'),
    ('Democracia, cultura, memoria y derechos humanos', 'democracia'),
]
SECTION_CATEGORY = {
    'Fiscalidad': 'fiscalidad', 'Agricultura': 'rural', 'Turismo': 'identidad', 'Comercio': 'empleo',
    'Industria': 'empleo', 'Lucha contra la corrupción': 'justicia', 'Sanidad': 'sanidad', 'Educación': 'educacion',
    'Cultura': 'identidad', 'Poder local': 'territorio', 'Políticas activas': 'empleo',
}
SECTION_TITLES = {
    'FISCALIDAD': 'Fiscalidad', 'AGRICULTURA, GANADERÍA Y PESCA': 'Agricultura, ganadería y pesca', 'TURISMO': 'Turismo',
    'COMERCIO': 'Comercio', 'INDUSTRIA Y EMPLEO VERDE': 'Industria y empleo verde',
    'POLÍTICAS ACTIVAS DE EMPLEO': 'Políticas activas de empleo',
    'LUCHA CONTRA LA CORRUPCIÓN EN CONTRATACIÓN PÚBLICA': 'Lucha contra la corrupción en la contratación pública',
    'SANIDAD': 'Sanidad', 'EDUCACIÓN Y FORMACIÓN PROFESIONAL': 'Educación y Formación Profesional',
    'DERECHOS SOCIALES': 'Derechos sociales', 'VIVIENDA': 'Vivienda', 'PODER LOCAL': 'Poder local', 'CULTURA': 'Cultura',
    'EMERGENCIA CLIMÁTICA': 'Emergencia climática',
}
# 12 pt titles that open a topic of their own inside «Derechos sociales» and other chapters.
MINOR_SECTIONS = {
    'Universidades Públicas Andaluzas': 'educacion', 'Infancia': 'familia', 'Mayores': 'social',
    'JUSTICIA': 'justicia', 'DEPORTE Y ACTIVIDAD FÍSICA': 'identidad', 'RTVA': 'democracia', 'CONSUMO': 'social',
    'Bienestar animal': 'rural', 'Energía': 'energia', 'Economía circular': 'energia',
    'Memoria: verdad, justicia y reparación': 'democracia', 'MUJER RURAL': 'social', 'Ordenación del territorio': 'territorio',
    'El Agua como derecho humano y elemento esencial para la vida': 'infraestructuras',
}
VIVIENDA_TITLE = {'VIVIENDA': 'vivienda'}
# Page 72: the lines of a Carlito subset that has no glyph names, in reading order.
PAGE_72 = [
    'Registro específico y control de perros de caza.', 'Inspecciones periódicas',
    'Protocolos de seguimiento tras temporadas de caza para evitar abandonos.',
    'Sanciones agravadas en caso de abandono o maltrato en este ámbito.',
    '• Campañas autonómicas de concienciación sobre tenencia responsable',
    '• Coordinación entre Junta de Andalucía y Ayuntamientos.', '• Rehalas. Se propone:',
    'Registro de perros (chip y cartilla de vacunación) al principio de la temporada de caza.',
    'Registro al finalizar la temporada, perros perdidos, muertos etc.',
    'Cartilla sanitaria de hembras: número de camadas (máximo de tres).',
    '• Consejo Andaluz de Bienestar Animal. Se propone:',
    'Que sea paritario en cuanto a miembros: igual número de organizaciones animalistas que de',
    'criadores, cazadores y administración. Actualmente solo hay dos vocales animalistas.',
    '• Que la policía Autonómica asuma competencias en bienestar animal, ampliando el número de plazas', 'actual.',
]
TERRITORIES = {
    'Andalucía': r'\bAndaluc[ií]a\b|\bandalu(?:z|za|ces|zas)\b|\bJunta\b',
    'España': r'\bEspa[ñn]a\b|\bEstado\b|\bGobierno central\b',
    'Unión Europea': r'\bUni[oó]n Europea\b|\bUE\b|\bEuropa\b',
}
FIGURES = [
    ('25 %', 'del presupuesto sanitario (como mínimo)', 'Atención Primaria', 'al menos el 25% del presupuesto sanitario'),
    ('10 %', 'del presupuesto sanitario', 'Salud mental', 'Aumentar el gasto en salud mental hasta el 10%'),
    ('7 %', 'del PIB', 'Financiación de la educación pública', 'una financiación educativa del 7 % del PIB'),
    ('1 %', 'del PIB andaluz', 'Financiación universitaria', 'una senda hasta el 1% del PIB andaluz'),
    ('20 euros', 'de tarifa plana', 'Abono de transporte para menores de 30 años', 'una tarifa plana y única de 20 euros'),
    ('250', 'millones de euros', 'Programa de empleo joven', 'dotado con 250 millones de euros'),
    ('90 %', 'de los recursos', 'Ampliar el parque público de alquiler', 'elevando progresivamente hasta el 90 %'),
    ('25 %', 'de las inversiones viarias', 'Medio rural', 'Establecer como objetivo que el 25% de las inversiones viarias'),
]
DEADLINES = [
    ('inmediato', 'Programa de empleo joven', 'Desarrollar de forma inmediata un Programa de Empleo'),
    ('antes de 2028', 'Puntos de recarga rápida en todos los municipios', 'en todos los municipios andaluces antes de 2028'),
    ('en 2030', 'Energía en todos los municipios', 'Conseguir en 2030 que todos los municipios'),
]
REPEALS = [
    ('Derogar las normativas que han ampliado días y zonas', 'Normativa de ampliación de días y zonas de apertura comercial'),
    ('Derogar los Decretos-leyes de “simplificación”', 'Decretos-leyes de simplificación'),
    ('Derogar la Ley Universitaria para Andalucía', 'Ley Universitaria para Andalucía (LUPA)'),
    ('Derogaremos la Ley de Gestión Ambiental', 'Ley de Gestión Ambiental de Andalucía'),
]
OVERRIDES = expand({
    'fiscalidad': '1-5 19-22 458',
    'educacion': '13 16 468 505 521 548 856',
    'identidad': '10-12 14-15 17-18 385 538-539 685-686 702 724 798-799',
    'energia': '31 71 73 76-78 80 620-641 692-694',
    'innovacion': '30 68-70 74 82-83',
    'rural': '633-638 743 770 772 774-776',
    'sanidad': '174 440 495 498 534-536 559 585',
    'social': '261-309 331-333 401-411',
    'vivienda': '314 329 426 529 716',
    'familia': '297 457 459-466',
    'emergencias': '570-584 586-592 661-663',
    'infraestructuras': '531 642 646 729 744',
    'justicia': '803-805 882',
    'inmigracion': '870-877 881 883-885',
    'exterior': '878-880',
    'democracia': '392-400',
    'seguridad': '423-439 444-456 483-486',
})


def extract(path):
    doc = fitz.open(path)
    orders = glyph_orders(doc, 'Arial')
    blocks, sections, measures = [], [], []
    body, presentation = None, Text()

    def section(title, page, category=None):
        sections.append({'block': len(blocks) - 1, 'title': title, 'page': page, 'category': category})

    for index, page in enumerate(doc):
        rows = [r for r in lines(page, orders) if r['y'] < 775]
        if index == 5:
            for row in rows:
                if row['size'] < 12:
                    presentation.add(row['text'])
            continue
        if index < 6:
            continue
        if index == 71:
            damaged = [r for r in rows if '�' in r['text'][1:] and r['x'] > 80 and 'Carlito' in r['font']
                       and sum(c == '�' for c in r['text']) >= 3]
            if len(damaged) != len(PAGE_72):
                raise ValueError(f'Page 72: {len(damaged)} damaged lines')
            for row, text in zip(damaged, PAGE_72):
                row['text'] = text
        number = index + 1
        position = 0
        while position < len(rows):
            row = rows[position]
            position += 1
            text, x, font, size = row['text'], row['x'], row['font'], row['size']
            if 'Bold' in font and size == 14 and x < 90 or text.startswith('BLOQUE'):
                while position < len(rows) and rows[position]['size'] == size and 'Bold' in rows[position]['font']:
                    text += ' ' + rows[position]['text']
                    position += 1
                body = None
                if text.startswith('BLOQUE'):
                    title, category = BLOCKS[len(blocks)]
                    blocks.append({'title': title, 'page': number, 'category': category})
                    section(title, number)
                elif text in MINOR_SECTIONS:
                    section(text.capitalize(), number, MINOR_SECTIONS[text])
                else:
                    title = SECTION_TITLES.get(text, text.capitalize())
                    category = next((c for k, c in {**SECTION_CATEGORY, **VIVIENDA_TITLE}.items() if title.startswith(k) or text == k), None)
                    section(title, number, category)
                continue
            if not blocks:
                continue
            if 'Bold' in font and size in (10, 12) and x < 90 and not text.startswith('•'):
                body = None
                if text.rstrip(' .:') in MINOR_SECTIONS:
                    name = text.rstrip(' .:')
                    section(name.capitalize() if name.isupper() and name != 'RTVA' else name, number, MINOR_SECTIONS[name])
                continue
            bullet = ('Carlito' in font or text.startswith('•')) and x < 95
            if bullet:
                body = Text()
                measures.append({'section': len(sections) - 1, 'page': number, 'body': body})
                body.add(re.sub(r'^(?:[^\wÁÉÍÓÚ¿«“"]+|\d+\.)\s*', '', re.sub(r'^[^ ]{1,3} ', '', text)))
                continue
            if body is not None and x >= 100:
                if x >= 118 and x < 135:
                    body.cut()
                    body.add('– ' + re.sub(r'^(?:o|�+)\s+', '', text))
                else:
                    body.add(text.replace('�', '–'))
                continue
            body = None
    for item in measures:
        item['title'], item['text'] = split_title(item.pop('body').value())
    return doc, presentation, blocks, sections, [m for m in measures if len(m['title']) > 3]


def main():
    doc, presentation, blocks, sections, measures = extract(sys.argv[1])
    if len(blocks) != 11:
        raise ValueError(f'Expected 11 blocks, found {len(blocks)}')
    head = {
        'id': 'por-andalucia', 'partido': 'Por Andalucía', 'siglas': 'PorA', 'comunidad': 'Andalucía',
        'color': '#7b2d8e', 'colorClaro': '#e3cbe8', 'programa': 'Hay esperanza, hay soluciones, hay futuro',
        'subtitulo': 'Programa de gobierno de Por Andalucía para las elecciones al Parlamento de Andalucía del 17 de mayo de 2026',
        'elecciones': 'Elecciones autonómicas de Andalucía · 17 de mayo de 2026',
        'pdf': '/programas/por-andalucia-programa-de-gobierno-2026.pdf',
        'fuentePdf': 'https://www.eldebate.com/uploads/files/2026/05/04/PROGRAMA_POR_ANDALUCIA.pdf',
        'paginas': len(doc), 'fechaPdf': '2026-04-27',
        'unidadMedida': 'propuesta', 'unidadMedidas': 'propuestas',
        'presentacion': {'titulo': 'Introducción', 'texto': presentation.value()},
        'notaMetodo': 'El PDF no se ha obtenido de la web del partido, sino de la copia que publicó El Debate ({pdf}). Su capa de texto está dañada y se ha reparado con los nombres de los glifos de las fuentes; unas líneas de la página 72 se han transcrito de la imagen. El documento no numera sus propuestas: cada viñeta es una propuesta, numeradas del 1 al {n} por su orden. El texto de análisis de cada tema no se cuenta. La categoría sale del capítulo y se corrige propuesta a propuesta. Los colectivos, las palancas y los territorios se detectan con palabras clave. El número de página es el del PDF.',
        'observaciones': ['La fuente es una copia publicada por El Debate, no la web del partido.'],
    }
    run(build(head, blocks, sections, measures, TERRITORIES, FIGURES, DEADLINES, REPEALS, OVERRIDES), sys.argv)


if __name__ == '__main__':
    main()
