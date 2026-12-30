"""Extrae un programa histórico por los capítulos y epígrafes de su edición."""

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
import unicodedata
from pathlib import Path

import fitz

from clasificacion import coincidencias
from extract_2023_common import EXTRA_COLECTIVOS, EXTRA_PALANCAS, EXTRA_TERRITORIOS

ROOT = Path(__file__).resolve().parents[4]


def clean(text):
    text = unicodedata.normalize('NFKC', text).replace('\u00ad', '')
    text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', text)
    return ' '.join(text.split())


def paragraphs(page, header, minimum_size, heading_pattern=None):
    flags = fitz.TEXTFLAGS_TEXT | fitz.TEXT_DEHYPHENATE
    for block in page.get_text('dict', flags=flags)['blocks']:
        runs = []
        for line in block.get('lines', []):
            spans = line['spans']
            text = clean(''.join(span['text'] for span in spans))
            if not text or re.fullmatch(r'\d{1,3}', text) or (header and re.search(header, text)):
                continue
            heading = bool(
                (minimum_size and spans[0]['size'] >= minimum_size and 'Bold' in spans[0]['font'])
                or (heading_pattern and re.match(heading_pattern, text))
            )
            if not runs or runs[-1][0] != heading:
                runs.append((heading, []))
            runs[-1][1].append(text)
        for heading, lines in runs:
            yield heading, ' '.join(lines)


def extract(pdf, config):
    blocks, sections, measures = [], [], []
    specifications = config['capitulos']
    if len(pdf) != config['paginas']:
        raise ValueError(f'Se esperaban {config["paginas"]} páginas, llegaron {len(pdf)}')

    def add_section(title, first_page, body, category):
        if not body:
            return
        category = next((name for pattern, name in config.get('categoriasEpigrafe', [])
                         if re.search(pattern, title, re.I)), category)
        block = blocks[-1]['id']
        section = f'{block}.{1 + sum(s["bloque"] == block for s in sections)}'
        sections.append({
            'id': section, 'bloque': block, 'titulo': title, 'tituloFrase': title,
            'pagina': first_page, 'intro': '', 'subapartados': [],
        })
        text = re.sub(r'(?<=\w)-\n\n(?=[a-zà-ÿ])', '', '\n\n'.join(body))
        measures.append({
            'n': len(measures) + 1, 'bloque': block, 'seccion': section, 'pagina': first_page,
            'subapartado': None, 'titulo': title, 'tituloFrase': title, 'texto': text,
            'oculta': False, 'categoria': category, 'deroga': None, 'cifras': [], 'plazo': None,
            'colectivos': coincidencias(text, EXTRA_COLECTIVOS),
            'palancas': coincidencias(text, EXTRA_PALANCAS),
            'territorios': coincidencias(text, EXTRA_TERRITORIOS),
        })

    for index, (first, title, category) in enumerate(specifications, 1):
        stop = specifications[index][0] if index < len(specifications) else config.get('ultima', len(pdf)) + 1
        blocks.append({'id': index, 'titulo': title, 'lema': '', 'cita': '', 'intro': '', 'pagina': first})
        heading, heading_page, parts = title, first, []
        for page_number in range(first, stop):
            if page_number in config.get('omitirPaginas', []):
                continue
            for is_heading, text in paragraphs(pdf[page_number - 1], config.get('cabecera'),
                                               config.get('tamanoEpigrafe'), config.get('patronEpigrafe')):
                if clean(title).casefold() == text.casefold():
                    continue
                if is_heading:
                    add_section(heading, heading_page, parts, category)
                    heading, heading_page, parts = text, page_number, []
                else:
                    parts.append(text)
        add_section(heading, heading_page, parts, category)
        if not any(section['bloque'] == index for section in sections):
            raise ValueError(f'Capítulo sin texto: {title}')
    return blocks, sections, measures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pdf', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    relative = args.output.resolve().relative_to(ROOT / 'src/data')
    config_path = ROOT / 'scripts/data' / relative.parent.parent / f'{relative.stem}-apartados.json'
    config = json.loads(config_path.read_text(encoding='utf-8'))
    with fitz.open(args.pdf) as pdf:
        if pdf.is_repaired:
            raise ValueError(f'El PDF necesita reparación antes de extraerlo: {args.pdf}')
        blocks, sections, measures = extract(pdf, config)
        introduction = '\n\n'.join(
            text for n in config.get('presentacionPaginas', []) for _, text in paragraphs(pdf[n - 1], None, None)
        )
    figures = []
    for value, unit, label, quote in config.get('cifras', []):
        matched = [m for m in measures if quote in clean(m['texto'])]
        if len(matched) != 1:
            raise ValueError(f'La cifra debe corresponder a un apartado: {quote}')
        measure = matched[0]
        measure['cifras'].append(quote)
        figures.append({'valor': value, 'unidad': unit, 'texto': label, 'contexto': quote, 'medida': measure['n']})
    program = config['ficha'] | {
        'id': relative.stem, 'pdf': f'/programas/{args.pdf.name}', 'paginas': config['paginas'],
        'vacio': False, 'unidadMedida': 'apartado', 'unidadMedidas': 'apartados',
        'presentacion': {'titulo': config.get('presentacionTitulo', 'Presentación'), 'texto': introduction},
        'cifras': figures, 'plazos': [], 'ordenPlazos': [], 'verbos': [],
        'bloques': blocks, 'secciones': sections, 'medidas': measures,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(program, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'{relative.stem}: {len(measures)} apartados en {len(blocks)} capítulos')


if __name__ == '__main__':
    main()
