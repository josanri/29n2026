"""Extract the program of Unidas por Extremadura for the Asamblea election of 21 December 2025.

    python scripts/extract_unidas_ex_2025.py PDF .../programas/unidas-por-extremadura.json [--depurar FILE]

«BLOQUE I…V» pages open the blocks; a chapter title (Signika 22 pt or more) opens a section; a measure starts with
its number («017.», Signika Bold 26) and its text (12 pt) is indented. «PROPUESTAS:» (14–16 pt) ends the narrative.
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
from regional_numbered import open_pdf, page_rows  # noqa: E402
from regional_programs_lib import Text  # noqa: E402

TERRITORIES = {'Extremadura': r'\bExtremadura\b|\bextreme[ñn]', 'España': r'\bEspa[ñn]a\b|\bEstado\b',
               'Unión Europea': r'\bUni[oó]n Europea\b|\bUE\b|\bEuropa\b'}
BLOCKS = [(6, 'La Extremadura del futuro y de las oportunidades', 'empleo'),
          (44, 'Una Extremadura para vivir en ella', 'territorio'),
          (60, 'La Extremadura que te cuida', 'social'),
          (110, 'Extremadura con derechos', 'social'),
          (170, 'Extremadura no se vende', 'energia')]
# Chapter by the page of its title.
CHAPTERS = {
    7: ('Un modelo productivo alternativo', 'empleo'), 14: ('Investigación, desarrollo e innovación', 'innovacion'),
    16: ('Defendamos nuestra agricultura y ganadería', 'rural'), 26: ('Servicios de calidad, empleo de calidad', 'empleo'),
    29: ('Una política fiscal y una financiación justa', 'fiscalidad'), 34: ('Más empleo y mejor empleo', 'empleo'),
    40: ('Autónomos, pymes y economía social', 'empleo'), 45: ('La vivienda es un derecho', 'vivienda'),
    48: ('Coser y conectar Extremadura: territorio y movilidad', 'infraestructuras'),
    55: ('Mundo rural y lucha contra la despoblación', 'rural'),
    62: ('Una Administración fuerte, cercana y moderna', 'administracion'), 68: ('Reforzar la sanidad pública', 'sanidad'),
    75: ('Educación pública y de calidad', 'educacion'), 87: ('Apoyar la universidad pública', 'educacion'),
    90: ('Derechos sociales y servicios sociales', 'social'), 95: ('Envejecimiento activo y dependencia', 'social'),
    100: ('Un nuevo modelo de atención a la infancia', 'familia'), 104: ('Atención a la discapacidad', 'social'),
    112: ('Avanzar en igualdad', 'social'), 119: ('Juventud con futuro', 'familia'),
    124: ('Diversidad sexual (LGTBIQA+)', 'social'), 128: ('Derecho a la cultura', 'identidad'),
    135: ('Derecho al deporte', 'identidad'), 138: ('Extremadura, tierra de acogida', 'inmigracion'),
    140: ('Pueblo gitano, pueblo con derechos', 'social'), 143: ('Paz, solidaridad y cooperación', 'exterior'),
    147: ('Protección de las personas consumidoras', 'social'), 151: ('Extremadura con memoria democrática', 'democracia'),
    156: ('Protección y bienestar animal', 'social'), 157: ('Ampliar derechos y suprimir privilegios', 'democracia'),
    167: ('Derecho a la información', 'democracia'), 171: ('Blindemos nuestros recursos', 'energia'),
    173: ('El agua no se vende', 'infraestructuras'), 178: ('La tierra se cuida', 'rural'),
    181: ('La energía no se regala', 'energia'), 185: ('Defendamos nuestra biodiversidad', 'energia'),
    190: ('Protejamos nuestro patrimonio forestal', 'emergencias'),
}
FIGURES = [
    ('2 %', 'del PIB regional', 'Mínimo para investigación', 'el 2% del PIB regional para investigación'),
    ('250', 'millones de euros', 'Plan de Empleo Público Municipal para 15.000 empleos', 'dotado con 250 millones de euros'),
    ('5.000', 'viviendas', 'Vivienda protegida a un máximo de 80.000 euros', 'al menos 5.000 viviendas de Protección Oficial'),
    ('25 %', 'del gasto sanitario', 'Inversión en Atención Primaria', 'en el 25 % del gasto sanitario'),
    ('7 %', 'del PIB', 'Inversión educativa', 'Elevaremos la inversión hasta el 7% del PIB'),
    ('1.000', 'plazas', 'Plazas residenciales públicas más', 'Al menos 1.000 plazas residenciales públicas más'),
    ('200', 'euros al mes', 'Complemento a las pensiones no contributivas', '200 euros mensuales como complemento a las pensiones no contributivas'),
]
DEADLINES = [
    ('Primeros seis meses', 'Plan de modernización de la Administración', 'en los primeros seis meses de un Plan de modernización'),
    ('Fin de la legislatura', 'Fibra en todos los municipios', 'Antes de finalizar la legislatura, todos los municipios'),
    ('2030', 'Alcanzar el 0,7 % para cooperación', 'para llegar a esa cifra en 2030'),
]
REPEALS = [
    ('Derogaremos el decreto que permite a los jefes de servicio', 'Decreto sobre jefes de servicio y sección'),
    ('Derogaremos la Ley de Concordia', 'Ley de Concordia'),
    ('Derogaremos la Ley Extremeña de Grandes Instalaciones de Ocio', 'Ley Extremeña de Grandes Instalaciones de Ocio'),
    ('Derogaremos la ley para una Administración más Ágil', 'Ley para una Administración más Ágil'),
]
OVERRIDES = {}


def extract(path):
    doc = open_pdf(path)
    blocks = [{'title': t, 'page': p, 'category': c} for p, t, c in BLOCKS]
    sections, measures, body, printed = [], [], None, []
    presentation = Text()
    for index, page in enumerate(doc):
        number_of_page = index + 1
        if number_of_page in (4, 5):
            for row in page_rows(page, 60, 780):
                if row['size'] <= 13:
                    presentation.add(row['text'])
        if number_of_page in CHAPTERS:
            title, category = CHAPTERS[number_of_page]
            block = sum(p <= number_of_page for p, _, _ in BLOCKS) - 1
            sections.append({'block': block, 'title': title, 'page': number_of_page, 'category': category})
        for row in page_rows(page, 60, 780):
            text, size, x = row['text'], row['size'], row['x']
            if size >= 14:
                number = re.match(r'^(\d{3})\s*\.?\s*(.*)', text)
                if number and size >= 20 and sections:
                    body = Text()
                    printed.append(int(number.group(1)))
                    measures.append({'section': len(sections) - 1, 'page': number_of_page, 'body': body})
                    if number.group(2):
                        body.add(number.group(2))
                else:
                    body = None
            elif body is not None:
                if x < 90:
                    body = None
                    continue
                if re.match(r'^[•▪◦o]\s', text):
                    body.cut()
                    text = '– ' + text[2:]
                body.add(text)
    breaks = [(a, b) for a, b in zip(printed, printed[1:]) if b != a + 1]
    if breaks:
        print('Saltos en la numeración del documento:', breaks)
    for item in measures:
        item['title'], item['text'] = split_title(item.pop('body').value())
    return doc, presentation, blocks, sections, measures, printed


def main():
    doc, presentation, blocks, sections, measures, printed = extract(sys.argv[1])
    head = {
        'id': 'unidas-por-extremadura', 'partido': 'Unidas por Extremadura', 'siglas': 'Unidas', 'comunidad': 'Extremadura',
        'color': '#6b2c91', 'colorClaro': '#cdb3de', 'programa': 'La fuerza de Extremadura',
        'subtitulo': 'Programa de Unidas por Extremadura para la Asamblea, 21 de diciembre de 2025',
        'elecciones': 'Elecciones autonómicas de Extremadura · 21 de diciembre de 2025',
        'pdf': '/programas/unidas-por-extremadura-2025.pdf',
        'fuentePdf': 'https://www.eldebate.com/uploads/files/2025/12/18/programa_unidas_por_extremadura_2025.pdf',
        'paginas': len(doc), 'fechaPdf': '2025-12-01',
        'presentacion': {'titulo': 'Extremadura merece más', 'texto': presentation.value()},
        'notaMetodo': 'El PDF no se ha obtenido de la web del partido, sino de la copia que publicó El Debate ({pdf}). El documento numera sus {n} propuestas. La categoría de cada una sale de su capítulo. Los colectivos, las palancas y los territorios se detectan con palabras clave. El número de página es el del PDF.',
        'observaciones': ['La fuente es una copia publicada por El Debate, no la web del partido.'],
        'unidadMedida': 'propuesta', 'unidadMedidas': 'propuestas',
    }
    run(build(head, blocks, sections, measures, TERRITORIES, FIGURES, DEADLINES, REPEALS, OVERRIDES), sys.argv)


if __name__ == '__main__':
    main()
