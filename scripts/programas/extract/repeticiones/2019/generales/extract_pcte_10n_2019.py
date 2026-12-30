"""Extrae las 65 medidas numeradas de la edición de noviembre del PCTE."""

# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import argparse
import json
import re
from pathlib import Path

import fitz

from extract_programa_por_apartados import clean, paragraphs

SOURCE = 'https://s3.eu-west-3.amazonaws.com/cdn.pcte.es/wp-content/uploads/2020/04/30170100/Programa_electoral_PCTE_10N.pdf'
GROUPS = [
    (1, 2, 'Derechos laborales', 'empleo'),
    (3, 16, 'Industria y sectores estratégicos', 'innovacion'),
    (17, 23, 'Sanidad', 'sanidad'),
    (24, 29, 'Educación', 'educacion'),
    (30, 38, 'Servicios públicos, derechos e igualdad', 'social'),
    (39, 43, 'Vivienda', 'vivienda'),
    (44, 46, 'Transporte público', 'infraestructuras'),
    (47, 52, 'Medio rural y energía', 'rural'),
    (53, 55, 'Derechos y libertades', 'democracia'),
    (56, 62, 'Política exterior', 'exterior'),
    (63, 63, 'Cultura', 'identidad'),
    (64, 65, 'Control de los cargos públicos', 'democracia'),
]
FIGURES = [
    (2, '45', 'días', 'Indemnización por despido', 'indemnización por despido de 45 días'),
    (2, '35', 'horas', 'Jornada semanal sin rebaja salarial', 'jornada laboral a 35 horas'),
    (2, '60', 'años', 'Edad legal de jubilación', 'edad legal de jubilación a los 60 años'),
    (45, '2', '% del SMI', 'Límite del precio del abono de transporte', '2% del SMI'),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pdf', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    items = {}
    with fitz.open(args.pdf) as pdf:
        if pdf.is_repaired or len(pdf) != 8:
            raise ValueError('Se esperaba el programa íntegro de ocho páginas')
        intro = '\n\n'.join(text for page in list(pdf)[1:4] for _, text in paragraphs(page, None, None))
        for page in list(pdf)[4:]:
            current = None
            for heading, text in paragraphs(page, None, 24):
                if heading:
                    current = None
                    continue
                match = re.match(r'^(\d{1,2})\.\s+(.*)', text)
                if match:
                    current = int(match[1])
                    if current in items:
                        raise ValueError(f'Medida duplicada: {current}')
                    items[current] = (page.number + 1, [match[2]])
                elif current == 2:
                    items[current][1].append(text)
    if set(items) != set(range(1, 66)):
        raise ValueError(f'Desajuste de numeración: {set(items) ^ set(range(1, 66))}')

    blocks, sections, measures, figures = [], [], [], []
    for block, (first, last, name, category) in enumerate(GROUPS, 1):
        page = items[first][0]
        section = f'{block}.1'
        blocks.append({'id': block, 'titulo': name, 'lema': '', 'cita': '', 'intro': '', 'pagina': page})
        sections.append({'id': section, 'bloque': block, 'titulo': name, 'tituloFrase': name,
                         'intro': '', 'pagina': page, 'subapartados': []})
        for number in range(first, last + 1):
            page, text = items[number]
            body = '\n\n'.join(text)
            title = body.split('. ', 1)[0].split('\n', 1)[0].rstrip('.:')
            if len(title) > 120:
                title = title[:117].rsplit(' ', 1)[0] + '…'
            measures.append({
                'n': number, 'bloque': block, 'seccion': section, 'pagina': page, 'subapartado': None,
                'titulo': title, 'tituloFrase': title, 'texto': body, 'oculta': False, 'categoria': category,
                'colectivos': [], 'palancas': [], 'territorios': [], 'cifras': [], 'plazo': None, 'deroga': None,
            })
    for number, value, unit, title, quote in FIGURES:
        item = measures[number - 1]
        if quote not in clean(item['texto']):
            raise ValueError(f'Cifra sin respaldo en el punto {number}: {quote}')
        item['cifras'].append(quote)
        figures.append({'valor': value, 'unidad': unit, 'texto': title, 'contexto': quote, 'medida': number})
    program = {
        'id': 'pcte', 'partido': 'Partido Comunista de los Trabajadores de España', 'siglas': 'PCTE',
        'color': '#e3061a', 'colorClaro': '#f8c1c6', 'programa': 'Elige lo necesario',
        'subtitulo': 'Programa del PCTE para las elecciones generales del 10 de noviembre de 2019',
        'elecciones': 'Elecciones generales · 10 de noviembre de 2019',
        'pdf': f'/programas/{args.pdf.name}', 'fuentePdf': SOURCE, 'paginas': 8,
        'unidadMedida': 'propuesta', 'unidadMedidas': 'propuestas',
        'notaMetodo': 'Se sigue la numeración de las 65 propuestas del folleto del 10N. Los bloques temáticos se asignan editorialmente. La presentación recoge el texto introductorio; las páginas enlazan con el PDF.',
        'presentacion': {'titulo': 'Por un país para la clase obrera', 'texto': intro},
        'cifras': figures, 'plazos': [], 'ordenPlazos': [], 'verbos': [],
        'bloques': blocks, 'secciones': sections, 'medidas': measures,
    }
    args.output.write_text(json.dumps(program, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'PCTE 10N: {len(measures)} propuestas')


if __name__ == '__main__':
    main()
