"""Genera la ficha y las traducciones del folleto gallego del FDI de 1977."""

# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import json
import re
import sys
from pathlib import Path

from clasificacion import coincidencias
from extract_2023_common import EXTRA_COLECTIVOS, EXTRA_PALANCAS, EXTRA_TERRITORIOS

ROOT = Path(__file__).resolve().parents[5]
ELECTION = '1977/generales'
SOURCE = ROOT / f'scripts/data/{ELECTION}/fdi-textos.txt'
PUBLIC = ROOT / f'public/{ELECTION}/programas'
PDF = 'fdi-programa-15j-1977.pdf'
TRANSLATION = 'fdi-programa-15j-1977-castellano.txt'
ARCHIVE = 'https://consellodacultura.gal/mediateca/extras/CCG_HISP_FMG_SOLT-CAR9-52.pdf'
BLOCK_PAGES = {9, 11, 12, 13, 14}


def short_title(text):
    first_sentence = text.split('. ', 1)[0].rstrip('.')
    if len(first_sentence) <= 125:
        return first_sentence
    return first_sentence[:122].rsplit(' ', 1)[0] + '…'


def save_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')


def main(pdf_path, output):
    if not pdf_path.is_file():
        raise FileNotFoundError(pdf_path)
    blocks, sections, measures, introduction = [], [], [], []
    translated_blocks, translated_sections, translated_measures = {}, {}, {}
    full_translation = [
        'Traducción al castellano · 15 de junio de 1977',
        'Consello da Cultura Galega · SOLT-CAR9-52',
        ARCHIVE,
        'Traducción no oficial. Las páginas corresponden al folleto impreso.',
    ]

    def add_section(title, spanish, page, intro=''):
        block = blocks[-1]['id']
        section_number = 1 + sum(item['bloque'] == block for item in sections)
        section = f'{block}.{section_number}'
        sections.append({
            'id': section, 'bloque': block, 'titulo': title, 'tituloFrase': title,
            'intro': intro, 'pagina': page, 'subapartados': [],
        })
        translated_sections[section] = spanish

    def add_measure(page, category, galician, spanish):
        number = len(measures) + 1
        title = short_title(galician)
        measures.append({
            'n': number, 'bloque': blocks[-1]['id'], 'seccion': sections[-1]['id'],
            'pagina': page, 'subapartado': None, 'titulo': title, 'tituloFrase': title,
            'texto': galician, 'oculta': False, 'categoria': category,
            'colectivos': coincidencias(spanish, EXTRA_COLECTIVOS),
            'palancas': coincidencias(spanish, EXTRA_PALANCAS),
            'territorios': coincidencias(spanish, EXTRA_TERRITORIOS),
            'cifras': [], 'plazo': None, 'deroga': None,
        })
        translated_measures[str(number)] = {'titulo': short_title(spanish), 'texto': spanish}

    current_page = None

    def mark_page(page):
        nonlocal current_page
        if page != current_page:
            current_page = page
            label = 'Páginas' if '–' in page else 'Página'
            full_translation.append(f'{label} {page}')

    parts = re.split(r'(?m)(?=^[#@!] )', SOURCE.read_text(encoding='utf-8'))
    for part in filter(str.strip, parts):
        header, *paragraphs = [line.strip() for line in part.strip().splitlines() if line.strip()]
        kind, payload = header.split(' ', 1)
        if kind == '!':
            page, category = payload.split()
            galician, spanish = paragraphs
            if not sections or sections[-1]['bloque'] != blocks[-1]['id']:
                block = blocks[-1]
                add_section(block['titulo'], translated_blocks[str(block['id'])], block['pagina'])
            add_measure(int(page), category, galician, spanish)
            mark_page(page)
            full_translation.append(f'• {spanish}')
            continue

        page_label, title, spanish_title, *category = [field.strip() for field in payload.split('|')]
        mark_page(page_label)
        page = int(page_label.split('–')[0])
        if spanish_title:
            full_translation.append(spanish_title)
        else:
            full_translation.append('[Ilustración sin pie de foto.]')
        spanish_paragraphs = paragraphs[1::2]
        galician_paragraphs = paragraphs[::2]
        if len(spanish_paragraphs) != len(galician_paragraphs):
            raise ValueError(f'Falta la traducción en {header}')
        if kind == '@':
            intro = '\n\n'.join(galician_paragraphs) if not category else ''
            add_section(title, spanish_title, page, intro)
            if category:
                add_measure(page, category[0], *paragraphs)
        elif page in BLOCK_PAGES:
            block_number = len(blocks) + 1
            blocks.append({
                'id': block_number, 'titulo': title, 'lema': '', 'cita': '',
                'intro': '', 'pagina': page,
            })
            translated_blocks[str(block_number)] = spanish_title
        elif 3 <= page <= 8:
            introduction.extend([title, *galician_paragraphs])
        full_translation.extend(spanish_paragraphs)

    program = {
        'id': 'fdi',
        'partido': 'Frente Democrático de Izquierdas',
        'siglas': 'FDI',
        'coalicion': True,
        'resultados': ['x-fdi'],
        'color': '#7f517c',
        'colorClaro': '#eadbea',
        'programa': 'Programa do Frente Democrático de Izquierdas',
        'subtitulo': 'Edición gallega del programa del FDI para las elecciones generales de 1977',
        'elecciones': 'Elecciones generales · 15 de junio de 1977',
        'pdf': f'/programas/{PDF}',
        'pdfOriginal': '/programas/originales/fdi-programa-15j-1977-solt-car9-52.pdf',
        'fuentePdf': ARCHIVE,
        'fuenteNoOficial': True,
        'paginas': 16,
        'unidadMedida': 'propuesta',
        'unidadMedidas': 'propuestas',
        'notaMetodo': (
            'El escaneo procede del Consello da Cultura Galega (Fondo Miguel Gutiérrez, signatura SOLT-CAR9-52). '
            'La copia de lectura separa los siete pliegos interiores y conserva las dos cubiertas. '
            'El PDF lleva una capa de texto generada por OCR en gallego. La lectura en la web parte de '
            'ese OCR, corregido contra el escaneo, y conserva las variantes de la edición de 1977. '
            'Se cuenta una propuesta por punto o párrafo programático, en el orden del folleto '
            '({n} en total). Los títulos breves y las categorías se asignan editorialmente. '
            'Los números de página corresponden al folleto impreso y a la copia de lectura.'
        ),
        'observaciones': [
            'El original del Consello tiene nueve hojas digitalizadas. El folleto tiene 16 páginas.',
            'La página 2 contiene solo una ilustración. La línea de imprenta de la contracubierta '
            'no se distingue con suficiente nitidez en el escaneo.',
        ],
        'presentacion': {'titulo': 'Programa do Frente Democrático de Izquierdas', 'texto': '\n\n'.join(introduction)},
        'cifras': [], 'plazos': [], 'ordenPlazos': [], 'verbos': [],
        'bloques': blocks, 'secciones': sections, 'medidas': measures,
    }
    translation = {
        'id': 'fdi', 'idiomaOrigen': 'gallego', 'estado': 'automatica', 'fecha': '2026-12-25',
        'archivo': f'/programas/{TRANSLATION}',
        'medidas': translated_measures, 'bloques': translated_blocks, 'secciones': translated_sections,
    }
    save_json(output, program)
    save_json(ROOT / f'src/data/{ELECTION}/traducciones/fdi.json', translation)
    (PUBLIC / TRANSLATION).write_text('\n\n'.join(full_translation) + '\n', encoding='utf-8')
    print(f'FDI 1977: {len(measures)} propuestas, {len(blocks)} bloques')


if __name__ == '__main__':
    main(Path(sys.argv[1]), Path(sys.argv[2]))
