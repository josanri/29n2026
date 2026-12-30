"""Extrae el programa de Por Un Mundo Más Justo (PUM+J) para las elecciones generales del 20N de 2011.

Estructura del PDF (10 páginas, PDFCreator / Ghostscript, 7 de noviembre de 2011):
- Páginas 1 y 2 (hasta el encabezado en negrita de 14 pt): presentación con los tres objetivos estratégicos
  y el índice de los 17 objetivos.
- Páginas 2 a 10: 17 objetivos en TimesNewRoman,Bold 14 pt. El objetivo 1 contiene cinco puntos numerados;
  los objetivos 2 a 17 contienen propuestas introducidas por viñeta «•» (Symbol 10 pt), algunas con subpuntos
  con guion «-» que se conservan dentro del texto de la propuesta.

Uso:
  python scripts/programas/extract_pumj_2011.py <pdf> <salida.json>
"""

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

from clasificacion import coincidencias
from extract_2023_common import EXTRA_COLECTIVOS, EXTRA_PALANCAS, EXTRA_TERRITORIOS

BLOQUES_META = {
    1: ('Modelo de sociedad', 'social'),
    2: ('Política económica', 'fiscalidad'),
    3: ('Empleo', 'empleo'),
    4: ('Consumo responsable', 'energia'),
    5: ('Territorio y medioambiente', 'territorio'),
    6: ('Vivienda y urbanismo', 'vivienda'),
    7: ('Transparencia', 'democracia'),
    8: ('Participación ciudadana', 'democracia'),
    9: ('Educación', 'educacion'),
    10: ('Servicios públicos', 'social'),
    11: ('Migración', 'inmigracion'),
    12: ('Gobernanza global y derechos humanos', 'exterior'),
    13: ('Fiscalidad internacional', 'fiscalidad'),
    14: ('Comercio e inversiones', 'exterior'),
    15: ('Construcción de la paz', 'exterior'),
    16: ('Cooperación internacional', 'exterior'),
    17: ('Sostenibilidad medioambiental', 'energia'),
}

CATEGORY_OVERRIDES = [
    ('vivienda', r'mercado hipotecario|deudas hipotecarias|desahucio|vivienda habitual|daci[oó]n en pago|sector inmobiliario'),
    ('sanidad', r'cobertura sanitaria|materia de salud|cooperaci[oó]n espa[nñ]ola en salud|medicamentos|investigaci[oó]n biom[eé]dica'),
    ('educacion', r'derecho a una educaci[oó]n|cooperaci[oó]n espa[nñ]ola en educaci[oó]n|educaci[oó]n primaria y secundaria|acercar la universidad'),
    ('empleo', r'derecho a un trabajo|salario m[ií]nimo|negociaci[oó]n colectiva|pol[ií]ticas activas de empleo|empleo estable|conciliaci[oó]n'),
    ('fiscalidad', r'impuesto|fiscalidad|para[ií]sos fiscales|fraude fiscal|presupuestos generales del estado'),
    ('defensa', r'comercio de armas|ley 53/2007|material armament[ií]stico|comisi[oó]n de defensa'),
]


def clean(text: str) -> str:
    text = text.replace('\u00ad', '').replace('\u2192', '-')
    return ' '.join(text.split())


def short_title(text: str) -> str:
    base = text.split('\n', 1)[0].strip()
    base = re.sub(r'^-\s*', '', base)
    base = re.split(r'(?<=[a-zà-ü0-9%])\.\s+', base, maxsplit=1, flags=re.I)[0]
    base = base.rstrip('.:;')
    if len(base) <= 120:
        return base
    return base[:117].rsplit(' ', 1)[0] + '…'


def pick_category(default_cat: str, text: str) -> str:
    low = text.lower()
    for cat, pat in CATEGORY_OVERRIDES:
        if re.search(pat, low, re.I):
            return cat
    return default_cat


def iter_lines(doc):
    for page in doc:
        page_num = page.number + 1
        for block in page.get_text('dict', flags=fitz.TEXTFLAGS_TEXT)['blocks']:
            if block['type'] != 0:
                continue
            for line in block['lines']:
                if line['dir'] != (1.0, 0.0):
                    continue
                y = line['bbox'][1]
                # Skip running header and footer
                if y < 60 or y > 798:
                    continue
                spans = line['spans']
                text = clean(''.join(s['text'] for s in spans))
                if not text:
                    continue
                sp0 = spans[0]
                yield {
                    'page': page_num,
                    'x': line['bbox'][0],
                    'y': y,
                    'font': sp0['font'],
                    'size': sp0['size'],
                    'text': text,
                }


def parse(doc):
    intro_lines = []
    blocks = []
    sections = []
    measures = []

    current_block = None
    in_block_intro = False
    block_intro_parts = []

    current_measure = None

    def flush_measure():
        nonlocal current_measure
        if not current_measure:
            return
        body = clean(' '.join(current_measure['parts']))
        # Restore bullet/subitem spacing cleanly for readability
        body = re.sub(r'\s+-\s+', ' — ', body)
        title = short_title(body)
        default_cat = BLOQUES_META[current_measure['bloque']][1]
        measures.append({
            'n': len(measures) + 1,
            'bloque': current_measure['bloque'],
            'seccion': f"{current_measure['bloque']}.1",
            'pagina': current_measure['page'],
            'subapartado': None,
            'titulo': title,
            'tituloFrase': title,
            'texto': body,
            'oculta': False,
            'categoria': pick_category(default_cat, body),
            'colectivos': coincidencias(body, EXTRA_COLECTIVOS),
            'palancas': coincidencias(body, EXTRA_PALANCAS),
            'territorios': coincidencias(body, EXTRA_TERRITORIOS),
            'cifras': [],
            'plazo': None,
            'deroga': None,
        })
        current_measure = None

    def flush_block_intro():
        nonlocal in_block_intro, block_intro_parts
        if current_block and block_intro_parts:
            full_intro = clean(' '.join(block_intro_parts))
            blocks[-1]['intro'] = full_intro
            sections[-1]['intro'] = full_intro
        in_block_intro = False
        block_intro_parts = []

    for item in iter_lines(doc):
        text = item['text']
        font = item['font']
        size = item['size']
        page = item['page']

        # Detect start of each of the 17 objectives (TimesNewRoman,Bold 14 pt)
        m_obj = re.match(r'^(\d{1,2})\.\s+(.+)$', text)
        if m_obj and 'Bold' in font and size >= 13.5:
            num = int(m_obj.group(1))
            if 1 <= num <= 17:
                flush_measure()
                flush_block_intro()
                current_block = num
                short_name = BLOQUES_META[num][0]
                blocks.append({
                    'id': num,
                    'titulo': short_name,
                    'pagina': page,
                    'lema': '',
                    'cita': '',
                    'intro': '',
                })
                sections.append({
                    'id': f'{num}.1',
                    'bloque': num,
                    'titulo': short_name,
                    'tituloFrase': short_name,
                    'pagina': page,
                    'intro': '',
                    'subapartados': [],
                })
                in_block_intro = True
                block_intro_parts = [text]
                continue

        if current_block is None:
            intro_lines.append(text)
            continue

        # Objective 1 has numbered items 1..5 instead of Symbol bullets
        if current_block == 1:
            m_item = re.match(r'^([1-5])\.\s+(.+)$', text)
            if m_item:
                flush_block_intro()
                flush_measure()
                current_measure = {
                    'bloque': current_block,
                    'page': page,
                    'parts': [m_item.group(2)],
                }
                continue
            if current_measure:
                current_measure['parts'].append(text)
                continue
            if in_block_intro:
                block_intro_parts.append(text)
                continue

        # Continuation lines of bold objective title (size 10 Bold)
        if in_block_intro and 'Bold' in font:
            block_intro_parts.append(text)
            continue

        # Top-level bullet (Symbol font with bullet char or starting with •)
        if font == 'Symbol' or text.startswith('•'):
            flush_block_intro()
            flush_measure()
            cleaned = re.sub(r'^[•\s]+', '', text)
            current_measure = {
                'bloque': current_block,
                'page': page,
                'parts': [cleaned],
            }
            continue

        if current_measure:
            current_measure['parts'].append(text)
        elif in_block_intro:
            block_intro_parts.append(text)

    flush_measure()
    flush_block_intro()

    if len(blocks) != 17:
        raise ValueError(f'Se esperaban 17 bloques y se encontraron {len(blocks)}')

    intro_text = clean(' '.join(intro_lines))
    return intro_text, blocks, sections, measures


def build_cifras(measures):
    specs = [
        (7, '5 %', 'anual', 'Aumento del gasto público hasta el final de la legislatura', '5% anual'),
        (9, '25 %', 'del salario', 'Endeudamiento máximo en las nuevas hipotecas', '25% del salario'),
        (9, '20', 'años', 'Plazo máximo de amortización de las nuevas hipotecas', 'amortización de la deuda: 20 años'),
        (9, '70 %', 'de la tasación', 'Límite de financiación hipotecaria sobre la tasación pública', 'límite máximo del 70%'),
        (10, '2', 'ejercicios', 'Periodo mínimo para cumplir los requisitos de entidad financiera de carácter social', 'al menos dos ejercicios consecutivos'),
        (10, '25 %', 'de la inversión', 'Mínimo de inversión de las entidades financieras de carácter social en países menos adelantados', '25% deben ser localizados en Países Menos Adelantados'),
        (10, '25 %', 'de la inversión', 'Mínimo de inversión de las entidades financieras de carácter social en España', 'otro 25% en territorio español'),
        (10, '3 %', '', 'Reducción de la base del ahorro en el IRPF por rendimientos de entidades financieras de carácter social', 'reducción de la Base Imponible del Ahorro del 3%'),
        (10, '25 %', '', 'Tipo reducido del impuesto sobre sociedades para las entidades financieras de carácter social', 'tipo reducido del 25% en el Impuesto de Sociedades'),
        (54, '5,3 %', '', 'Objetivo de presupuesto educativo en la media europea', 'media europea (5,3%)'),
        (55, '9.839 €', 'anuales', 'Salario mínimo objetivo según el umbral de pobreza relativa de 2008', 'hasta el umbral de pobreza relativa (9.839 euros en el 2008)'),
        (111, '0,7 %', 'del PIB', 'Compromiso de ayuda oficial al desarrollo', '0,7% del Producto Interior Bruto (PIB)'),
        (112, '8 %', 'de la AOD', 'Mínimo destinado a educación básica', '8% de la AOD a Educación Básica'),
        (113, '15 %', 'de la AOD', 'Objetivo destinado a cooperación en salud', 'Destinar a cooperación en salud el 15% de la AOD'),
        (113, '5 %', 'de la cooperación en salud', 'Objetivo destinado a investigación biomédica para la salud global', '5% del total dedicado a la cooperación en salud'),
        (118, '30 %', 'de reducción', 'Objetivo europeo de recorte de emisiones para 2020', '20% de reducción hasta el 30%'),
    ]
    cifras = []
    for number, value, unit, label, quote in specs:
        measure = measures[number - 1]
        if quote not in measure['texto']:
            raise ValueError(f'No se encuentra la cita de la propuesta {number}: {quote}')
        measure['cifras'].append(quote)
        cifras.append({'valor': value, 'unidad': unit, 'texto': label, 'contexto': quote, 'medida': number})
    return cifras


def build_plazos(measures):
    specs = [
        (52, 'Inmediato', 'Paralizar los desahucios de familias en riesgo de perder su vivienda', 'paralización inmediata de los desahucios'),
        (60, 'Inmediato', 'Cerrar los centros de internamiento para extranjeros', 'Cierre inmediato de los Centros de Internamiento'),
        (7, '2012', 'Recuperar el nivel de gasto público de 2010', 'presupuesto de 2012'),
        (100, '2013', 'Incorporar el enfoque de Desarrollo Global Sostenible al Plan Director de la Cooperación Española', 'entrar en vigor en 2013'),
        (69, '2015', 'Impulsar los Objetivos de Desarrollo Sostenible a partir de 2015', 'a partir del 2015'),
        (71, '2015', 'Alcanzar una moratoria mundial sobre la pena de muerte', 'moratoria sobre el uso de la pena de muerte en 2015'),
        (75, '2015', 'Financiar los Objetivos de Desarrollo del Milenio para alcanzarlos en 2015', 'alcanzarlos en 2015'),
        (118, '2020', 'Endurecer el objetivo europeo de reducción de gases de efecto invernadero del 20 % al 30 %', 'a 2020'),
    ]
    plazos = []
    for number, deadline, label, quote in specs:
        measure = measures[number - 1]
        if quote not in measure['texto']:
            raise ValueError(f'No se encuentra la cita de la propuesta {number}: {quote}')
        measure['plazo'] = deadline
        plazos.append({'plazo': deadline, 'texto': label, 'medida': number})
    return plazos, list(dict.fromkeys(entry['plazo'] for entry in plazos))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pdf', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()

    with fitz.open(args.pdf) as doc:
        page_count = len(doc)
        intro_text, blocks, sections, measures = parse(doc)

    cifras = build_cifras(measures)
    plazos, orden_plazos = build_plazos(measures)

    program = {
        'id': 'pum-j',
        'partido': 'Por Un Mundo Más Justo',
        'siglas': 'PUM+J',
        'color': '#F6C293',
        'colorClaro': '#fdf0e4',
        'programa': 'Programa elecciones generales 2011',
        'subtitulo': 'Programa electoral de Por Un Mundo Más Justo para las elecciones generales del 20 de noviembre de 2011',
        'elecciones': 'Elecciones generales · 20 de noviembre de 2011',
        'pdf': f'/programas/{args.pdf.name}',
        'fuentePdf': 'https://www.mjgestion.org/web/assets/uploader/docs_eventos/DcNHKYeZ5Ugh.pdf',
        'fuenteNoOficial': False,
        'paginas': page_count,
        'fechaPdf': '2011-11-07',
        'unidadMedida': 'propuesta',
        'unidadMedidas': 'propuestas',
        'notaMetodo': (
            'Se extraen los 17 objetivos del programa como bloques y sus viñetas principales como propuestas '
            '(el objetivo 1 recoge sus cinco puntos numerados). Los subapartados con guion se mantienen dentro '
            'de cada propuesta. Las flechas de la página 10 se sustituyen por guiones para evitar caracteres '
            'de flecha en la interfaz. Las categorías se asignan por tema con ajustes puntuales por palabras clave.'
        ),
        'observaciones': [
            'En la página 7 el texto indica que subir el SMI de 7.596 € a 9.839 € anuales equivale a un incremento del 23 %; el aumento porcentual real sobre 7.596 € es del 29,5 %.',
        ],
        'presentacion': {
            'titulo': 'Los Derechos Humanos como punto de partida',
            'texto': intro_text,
        },
        'cifras': cifras,
        'plazos': plazos,
        'ordenPlazos': orden_plazos,
        'verbos': [],
        'bloques': blocks,
        'secciones': sections,
        'medidas': measures,
        'resultados': ['x-pum-j'],
    }

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(program, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'pum-j: {len(measures)} propuestas, {len(blocks)} bloques, {page_count} páginas, {len(cifras)} cifras, {len(plazos)} plazos')


if __name__ == '__main__':
    main()
