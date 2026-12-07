"""Aliança Catalana, Parlament de Catalunya 2024.

    python scripts/extract_alianca_cat_2024.py PDF .../programas/alianca.json [--depurar FILE]

The program has no numbered measures: it has 31 numbered subjects («6. Impost de successions») written as prose. As
for PACMA, each subject is one proposal with its whole text.
"""
import re
import sys

from regional_build import build, run
from regional_catalan import NOTE, TERRITORIES, head
from regional_numbered import open_pdf, page_rows
from regional_programs_lib import Text

CATEGORIES = ['territorio', 'inmigracion', 'identidad', 'empleo', 'fiscalidad', 'fiscalidad', 'empleo', 'familia', 'familia',
              'seguridad', 'justicia', 'administracion', 'territorio', 'vivienda', 'energia', 'sanidad', 'empleo', 'rural',
              'infraestructuras', 'educacion', 'educacion', 'rural', 'identidad', 'identidad', 'exterior', 'exterior',
              'defensa', 'identidad', 'identidad', 'democracia', 'democracia']


def extract(path):
    doc = open_pdf(path)
    items, body, bottom = [], None, 0
    for index, page in enumerate(doc):
        bottom = 0
        for row in page_rows(page, 75, 790):
            if row['size'] < 10:
                continue
            number = re.match(r'^(\d{1,2})\.\s*(\D.*)', row['text'])
            if number and 'Bold' in row['font'] and int(number.group(1)) == len(items) + 1:
                body = Text()
                items.append({'title': number.group(2), 'page': index + 1, 'body': body})
            elif body is not None:
                if bottom and row['y'] - bottom > 25:
                    body.cut()
                body.add(row['text'])
            bottom = row['y']
    if len(items) != len(CATEGORIES):
        raise ValueError(f'{len(items)} subjects, expected {len(CATEGORIES)}')
    blocks = [{'title': 'Què proposa Aliança Catalana?', 'page': 1, 'category': 'territorio'}]
    sections = [{'block': 0, 'title': 'Temes del programa', 'page': 1}]
    measures = [{'section': 0, 'page': i['page'], 'title': i['title'], 'text': i['body'].value()} for i in items]
    return doc, blocks, sections, measures


def main():
    doc, blocks, sections, measures = extract(sys.argv[1])
    info = head('alianca', 'Aliança Catalana', 'AC', '#1b3a73', '#aabbe0', 'Programa electoral 2024',
                'alianca-catalana-programa-2024.pdf',
                'https://img.beteve.cat/wp-content/uploads/2024/04/programa-alianca-catalana-eleccions-catalunya-2024-290424.pdf', '2024-04-29',
                NOTE + ' El documento no numera medidas: cada uno de sus 31 temas es aquí una propuesta con todo su texto.',
                'El PDF no se ha obtenido de la web del partido, sino de la copia que publicó betevé.')
    info.update(paginas=len(doc), presentacion={'titulo': 'Què proposa Aliança Catalana?', 'texto': ''})
    overrides = dict(enumerate(CATEGORIES, 1))
    run(build(info, blocks, sections, measures, TERRITORIES, overrides=overrides), sys.argv)


if __name__ == '__main__':
    main()
