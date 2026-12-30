"""PSdeG-PSOE, Parliament of Galicia, 18 February 2024.

    python scripts/extract_psdeg_gal_2024.py PDF .../programas/psoe.json [--depurar FILE]

212 numbered measures in Galician, in four parts. The font of the part titles has no usable text layer, so they are
written here from the rendered page. The categories were set after reading the measures, by ranges of numbers.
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

from regional_build import build, expand, run, split_title
from regional_numbered import open_pdf, page_rows
from regional_programs_lib import Text

TERRITORIES = {'Galicia': r'\bGalicia\b|\bgaleg|\bGaliza\b', 'España': r'\bEspa[ñn]a\b|\bEstado\b',
               'Unión Europea': r'\bUnión Europea\b|\bUE\b|\bEuropa\b'}
# (first measure, title)
PARTS = [
    (1, 'Un novo modelo económico ao servizo dos galegos e galegas'),
    (68, 'A cohesión social: uns servizos públicos para garantir a igualdade de oportunidades'),
    (139, 'Avanzar na cohesión territorial de Galicia'),
    (188, 'Un novo modelo para propiciar a segunda gran transformación de Galicia'),
]
CATEGORIES = expand({
    'empleo': '1-7', 'educacion': '8-11 79-107', 'innovacion': '12-31', 'energia': '32-38 147-149 155-156',
    'rural': '39-66 150-151 153', 'exterior': '67 208-212', 'sanidad': '68-78', 'social': '108-118 120-134',
    'familia': '119', 'identidad': '135-138 180-187 201-202 204-207', 'infraestructuras': '139-146 154 164-175 179',
    'emergencias': '152', 'vivienda': '157-163', 'territorio': '176-178 188', 'administracion': '189-194 196-197',
    'democracia': '195 203', 'fiscalidad': '198-200',
})
FIGURES = [
    ('25 %', 'más de partidas', 'Seguros agrarios y ganaderos', 'Incrementaremos un 25% das partidas'),
    ('1 %', 'del presupuesto de la Xunta', 'Mínimo para políticas de igualdad', 'como mínimo o 1% do orzamento consolidado'),
    ('25 %', 'más el primer año', 'Becas pre y posdoctorales', 'Ampliaremos nun 25% o primeiro ano'),
    ('35 %', 'más', 'Convocatoria turística', 'Incrementaremos un 35% da dotación'),
]
DEADLINES = [
    ('Inmediato', 'Plan de choque para reducir las esperas', 'de forma inmediata un Plan de choque'),
    ('Inmediato', 'Centros de crisis de 24 horas en las cuatro provincias', 'de maneira inmediata e simultánea'),
]


def extract(path):
    doc = open_pdf(path)
    measures, body = [], None
    for index, page in enumerate(doc):
        for row in page_rows(page, 20, 825):
            number = re.match(r'^(\d{1,3})\.\s*(.*)', row['text'])
            if row['size'] >= 14:
                body = None
            elif number and row['x'] < 60 and int(number.group(1)) == len(measures) + 1:
                body = Text()
                measures.append({'page': index + 1, 'body': body})
                if number.group(2):
                    body.add(number.group(2))
            elif body is not None and row['x'] > 60:
                body.add(row['text'])
            else:
                body = None
    if len(measures) != 212:
        raise ValueError(f'{len(measures)} measures, expected 212')
    for n, item in enumerate(measures, 1):
        item['section'] = sum(first <= n for first, _ in PARTS) - 1
        item['title'], item['text'] = split_title(item.pop('body').value())
    blocks = [{'title': t, 'page': measures[first - 1]['page'], 'category': 'social'} for first, t in PARTS]
    sections = [{'block': i, 'title': b['title'], 'page': b['page']} for i, b in enumerate(blocks)]
    return doc, blocks, sections, measures


def main():
    doc, blocks, sections, measures = extract(sys.argv[1])
    head = {
        'id': 'psoe', 'partido': 'PSdeG-PSOE', 'siglas': 'PSdeG', 'comunidad': 'Galicia', 'color': '#e30613',
        'colorClaro': '#f7b4b8', 'programa': 'Medidas para o cambio real en Galicia',
        'subtitulo': 'Programa do PSdeG-PSOE para as eleccións ao Parlamento de Galicia do 18 de febreiro de 2024',
        'elecciones': 'Elecciones al Parlamento de Galicia · 18 de febrero de 2024',
        'pdf': '/programas/psdeg-medidas-para-o-cambio-2024.pdf',
        'fuentePdf': 'https://estaticos-cdn.prensaiberica.es/epi/public/content/file/original/2024/0207/17/programa-de-goberno-psdeg-pdf.pdf',
        'paginas': len(doc), 'fechaPdf': '2024-02-06',
        'presentacion': {'titulo': 'Medidas para o cambio real en Galicia', 'texto': ''},
        'notaMetodo': 'El PDF no se ha obtenido de la web del partido, sino de la copia que publicó Prensa Ibérica ({pdf}). El programa está en gallego y aquí se reproduce sin traducir: {n} medidas numeradas. La categoría se ha asignado tras leerlas, por tramos de números. Los colectivos, las palancas y los territorios se detectan con palabras clave pensadas para el castellano. El número de página es el del PDF.',
        'observaciones': ['La fuente es una copia publicada por Prensa Ibérica, no la web del partido.'],
    }
    run(build(head, blocks, sections, measures, TERRITORIES, FIGURES, DEADLINES, overrides=CATEGORIES), sys.argv)


if __name__ == '__main__':
    main()
