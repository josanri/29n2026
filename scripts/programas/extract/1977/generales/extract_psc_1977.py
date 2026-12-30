"""Estructura la transcripción del programa electoral del PSC (Congrés) de 1977."""

# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import argparse
import json
from pathlib import Path

import fitz

from clasificacion import coincidencias
from extract_2023_common import EXTRA_COLECTIVOS, EXTRA_PALANCAS, EXTRA_TERRITORIOS

ROOT = Path(__file__).resolve().parents[5]
SOURCE = ROOT / 'scripts/data/1977/generales/psc-transcripcion.txt'
OFFICIAL = 'https://www.socialistes.cat/wp-content/uploads/2022/03/1977_programa_psc_eleccions_generals_espanya_1977_cat.pdf'

BLOCKS = [
    ('c', 'Programa constituent'),
    ('g', 'El restabliment de la Generalitat'),
    ('e', 'Una política de govern a nivell de l’Estat espanyol'),
]

SECTIONS = [
    ('c1', 'Una Constitució democràtica', 'democracia'),
    ('c2', 'Una Catalunya autònoma', 'territorio'),
    ('c3', 'Una nova legislació general', 'democracia'),
    ('c4', 'Unes noves relacions internacionals', 'exterior'),
    ('g1', 'Les atribucions de la Generalitat', 'territorio'),
    ('g2', 'Els recursos de la Generalitat', 'fiscalidad'),
    ('g3', 'Les polítiques de govern de la Generalitat', 'administracion'),
    ('g31', 'Política territorial i urbana', 'territorio'),
    ('g32', 'La política agrària', 'rural'),
    ('g33', 'Política de la salut', 'sanidad'),
    ('g34', 'Educació i política científica', 'educacion'),
    ('g35', 'Cultura, esport i comunicació de masses', 'identidad'),
    ('e1', 'Els socialistes i la democràcia. El procés constituent', 'democracia'),
    ('e2', 'L’aprofundiment i consolidació de la democràcia', 'democracia'),
    ('e3', 'Transició al socialisme', 'democracia'),
    ('e4', 'Mesures de govern', 'administracion'),
    ('e41', 'Mesures contra l’atur', 'empleo'),
    ('e42', 'Mesures contra la inflació', 'administracion'),
    ('e43', 'Mesures contra el dèficit exterior', 'innovacion'),
    ('e44', 'Mesures fiscals i pressupostàries', 'fiscalidad'),
    ('e45', 'Per una nova política de l’energia', 'energia'),
    ('e51', 'Treball', 'empleo'),
    ('e52', 'La tercera edat', 'social'),
    ('e53', 'La dona', 'social'),
    ('e54', 'Els joves', 'social'),
]

FIGURES = [
    ('c3', '18', 'anys', 'Majoria d’edat i edat de vot', 'edat de vot als 18 anys'),
    ('g2', '≈40 %', 'de la recaptació', 'Part proposada per a l’Estat', 'no haurà de diferir gaire del 40 %'),
    ('g2', '≈40 %', 'de la recaptació', 'Part que retindria la Generalitat', 'retenint la Generalitat un altre 40 %'),
    ('g2', '20 %', 'de la recaptació', 'Part per a la Caixa de Compensació', '20 % restant a la Caixa de Compensació'),
    ('g2', '50 %', 'de la recaptació', 'Part per a l’Estat fins a constituir la Caixa de Compensació', "la recaptació a entregar a l'Estat serà del 50 %"),
    ('g34', '16', 'anys', 'Edat fins a la qual es proposa un ensenyament unificat', 'unificat fins als 16 anys'),
    ('g34', '95 %', '', 'Objectiu d’escolarització del pla d’emergència', '95 % de la població escolar en edat obligatòria'),
    ('e51', '25.000', 'ptes. mensuals', 'Salari mínim', '25.000 ptes. mensuals'),
    ('e51', '40', 'hores setmanals', 'Jornada laboral', '40 hores setmanals'),
    ('e51', '5', 'dies', 'Dies en què es distribueix la jornada setmanal', 'distribuides en 5 dies'),
    ('e52', '100 %', 'del salari real', 'Pensió de jubilació', 'Jubilació al 100 % del salari real'),
    ('e52', '60', 'anys', 'Edat de jubilació de partida', 'serà als 60 anys'),
    ('e54', '16', 'anys', 'Edat laboral proposada', 'edat laboral als 16 anys'),
]


def read_transcription():
    page = 0
    content = {}
    for line in SOURCE.read_text(encoding='utf-8').splitlines():
        if line.startswith('## '):
            page = int(line.removeprefix('## '))
        elif line.startswith('# '):
            section = line.removeprefix('# ')
            if section in content:
                raise ValueError(f'Apartado duplicado: {section}')
            paragraphs = []
            content[section] = (page, paragraphs)
        elif line.strip():
            if paragraphs and paragraphs[-1].endswith('-') and line[0].islower():
                paragraphs[-1] = paragraphs[-1][:-1] + line
            else:
                paragraphs.append(line)
    if set(content) != {'intro', 'govern', *(s[0] for s in SECTIONS)}:
        raise ValueError('Los apartados de la transcripción no coinciden con el índice')
    return {key: (page, '\n\n'.join(text)) for key, (page, text) in content.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pdf', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    with fitz.open(args.pdf) as pdf:
        pages = len(pdf)
    if pages != 26:
        raise ValueError(f'Se esperaban 26 páginas y se encontraron {pages}')
    content = read_transcription()
    blocks, sections, measures, figures = [], [], [], []
    measure_by_code = {}
    for block, (prefix, title) in enumerate(BLOCKS, 1):
        matching = [section for section in SECTIONS if section[0].startswith(prefix)]
        blocks.append({
            'id': block, 'titulo': title, 'lema': '', 'cita': '',
            'intro': content['govern'][1] if prefix == 'g' else '',
            'pagina': content['govern' if prefix == 'g' else matching[0][0]][0],
        })
        for index, (code, heading, category) in enumerate(matching, 1):
            page, text = content[code]
            section = f'{block}.{index}'
            sections.append({
                'id': section, 'bloque': block, 'titulo': heading, 'tituloFrase': heading,
                'intro': '', 'pagina': page, 'subapartados': [],
            })
            measure = {
                'n': len(measures) + 1, 'bloque': block, 'seccion': section, 'pagina': page,
                'subapartado': None, 'titulo': heading, 'tituloFrase': heading, 'texto': text,
                'oculta': False, 'categoria': category, 'deroga': None, 'plazo': None, 'cifras': [],
                'colectivos': coincidencias(text, EXTRA_COLECTIVOS),
                'palancas': coincidencias(text, EXTRA_PALANCAS),
                'territorios': coincidencias(text, EXTRA_TERRITORIOS),
            }
            measures.append(measure)
            measure_by_code[code] = measure

    for code, value, unit, label, quote in FIGURES:
        item = measure_by_code[code]
        if quote not in item['texto']:
            raise ValueError(f'No se encuentra la cita en {code}: {quote}')
        item['cifras'].append(quote)
        figures.append({'valor': value, 'unidad': unit, 'texto': label, 'contexto': quote, 'medida': item['n']})
    education = measure_by_code['g34']
    if 'Durant el primer any de posta en marxa' not in education['texto']:
        raise ValueError('No se encuentra el plazo del plan educativo')
    education['plazo'] = 'Primer any'

    program = {
        'id': 'psc',
        'partido': 'Partit Socialista de Catalunya (Congrés)',
        'siglas': 'PSC',
        'color': '#b72135',
        'colorClaro': '#f7d8df',
        'programa': 'Programa electoral i de govern',
        'subtitulo': 'Programa del PSC (Congrés) para las elecciones generales del 15 de junio de 1977',
        'pdf': f'/programas/{args.pdf.name}',
        'pdfOriginal': '/programas/originales/psc-programa-15j-1977-original.pdf',
        'fuentePdf': OFFICIAL,
        'paginas': pages,
        'unidadMedida': 'apartado',
        'unidadMedidas': 'apartados',
        'notaMetodo': (
            'El programa procede del archivo histórico digital del PSC. Se conserva el PDF del archivo '
            'y se ofrece una copia con una nueva capa de texto en catalán, obtenida con Tesseract. '
            'La transcripción tiene correcciones puntuales y puede conservar erratas de lectura. '
            'Cada epígrafe temático del folleto con texto propio se recoge como un apartado. La alternativa '
            'de gobierno se divide en Generalitat y Estado, de acuerdo con su estructura interna. '
            'Los {n} apartados pueden reunir varias propuestas y sus diagnósticos. Los números de página '
            'corresponden al PDF. Las cifras destacadas se han cotejado con el escaneo.'
        ),
        'presentacion': {'titulo': 'Programa electoral i de govern', 'texto': content['intro'][1]},
        'cifras': figures,
        'plazos': [{'plazo': education['plazo'], 'texto': 'Posar en funcionament el Pla d’Emergència educatiu',
                    'medida': education['n']}],
        'ordenPlazos': [education['plazo']],
        'verbos': [],
        'bloques': blocks,
        'secciones': sections,
        'medidas': measures,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(program, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'PSC 1977: {len(measures)} apartados, {len(blocks)} bloques y {len(figures)} cifras')


if __name__ == '__main__':
    main()
