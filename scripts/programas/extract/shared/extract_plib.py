"""Partido Libertario (P-LIB): the table «80 propuestas de gobierno para el avance de la libertad».

The PDF is a landscape table. Each row has a number (white, bold, x < 66), a title (blue, x < 165) and up to four
columns, one for each phase: «aplicación inmediata», «primera legislatura», «en 2-3 legislaturas más» and «largo
plazo». A white bold line without a number is the name of a block. Each row is a measure; its text has one
paragraph for each phase with content.

Two editions: April 2015 (used in 20D 2015 and 26J 2016) and November 2018 (April 2019 and 10N 2019).

Usage: python scripts/extract_plib.py ORIGINAL.pdf PROGRAM.json ELECTION [--depurar FILE]
ELECTION is one of: 2015, repeticiones/2016, 2019, repeticiones/2019.
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import json
import sys
from pathlib import Path

import fitz

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_pacma import COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias, frase, frase_con  # noqa: E402

TOTAL = 80
PHASES = ['Aplicación inmediata', 'Primera legislatura', 'En 2-3 legislaturas más', 'Largo plazo']
COLUMNS = [165, 370, 540, 690]
WHITE = 0xFFFFFF

ROOT = Path(__file__).resolve().parents[4]
ARCHIVE = 'https://web.archive.org/web/{}id_/http://www.p-lib.es/wp-content/uploads/{}.pdf'
OLD = ARCHIVE.format('20150922024428', '2015/04/TABLA-DE-PROPUESTAS-PROGRAM%C3%81TICAS-DEL-PARTIDO-LIBERTARIO')
NEW = ARCHIVE.format('20190505192429', '2018/11/TABLA-DE-PROPUESTAS-PROGRAM%C3%81TICAS-DEL-P-LIB')
BASE_NOTE = [
    'Copia del PDF oficial de p-lib.es (Internet Archive). El documento son «80 propuestas de gobierno», una tabla con '
    'cuatro fases; la web del partido la enlazaba como su programa de gobierno.',
    'El pie del documento dice que el Comité Ejecutivo Federal lo aprobó el 16 de marzo de 2015.',
    'El texto conserva las erratas del original. La categoría principal de cada medida es una asignación editorial.',
]
NOTE_2018 = ('Es la revisión de noviembre de 2018 de la tabla de 2015: cambia la propuesta del IVA y añade la '
             'eliminación de las plusvalías.')
EDITIONS = {
    '2015': ('20 de diciembre de 2015', OLD, '2015-04-21', 'p-lib-80-propuestas-2015.pdf', BASE_NOTE),
    'repeticiones/2016': ('26 de junio de 2016', OLD, '2015-04-21', 'p-lib-80-propuestas-2015.pdf',
                          BASE_NOTE + ['El 20 de junio de 2016 la web del partido seguía enlazando la tabla de 2015.']),
    '2019': ('28 de abril de 2019', NEW, '2018-11-27', 'p-lib-80-propuestas-2018.pdf', BASE_NOTE + [NOTE_2018]),
    'repeticiones/2019': ('10 de noviembre de 2019', NEW, '2018-11-27', 'p-lib-80-propuestas-2018.pdf',
                          BASE_NOTE + [NOTE_2018, 'El partido no publicó otra tabla para el 10 de noviembre.']),
}
# One category per row of the table.
CATEGORIES = {
    'sanidad': [1, 2, 3, 10, 17], 'familia': [4, 5, 6], 'educacion': [7, 8], 'identidad': [9, 34, 35],
    'social': [11, 15, 16, 19, 20, 28], 'innovacion': [12, 44, 46, 62, 68], 'justicia': [13, 22, 23, 24],
    'inmigracion': [14], 'seguridad': [18], 'empleo': [21, 38, 39, 40, 41, 42, 43, 73, 74],
    'democracia': [25, 26, 27, 29, 33, 36, 37], 'administracion': [30, 32, 66, 69, 70, 71],
    'territorio': [31], 'fiscalidad': [45, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 63],
    'energia': [47, 65, 80], 'exterior': [60, 61, 67, 72, 77, 78], 'rural': [64, 79], 'defensa': [75, 76],
}
# Only the repeals that the row says.
REPEALS = {12: 'Ley Sinde-Wert', 13: '«Ley mordaza»'}
DEADLINES = [
    ('Inmediato', 49, 'Abolición inmediata del impuesto de Patrimonio'),
    ('Primera legislatura', 40, 'Eliminación de la cuota de autónomos'),
    ('En cinco años', 10, 'Anuncio de legalización unilateral de las drogas'),
    ('En seis años', 65, 'Plan de liberalización del sector energético'),
    ('En diez años', 61, 'Anuncio de abolición unilateral de la banca central'),
]
# value, unit, text, row, literal quote
FIGURES = [
    ('15 %', '%', 'IVA que se restaura de inmediato', 52, 'IVA del 15%'),
    ('10 %', '%', 'Tipo único del IRPF en la primera legislatura', 50, 'tipo único del 10% en la primera legislatura'),
    ('10 %', '%', 'Tipo único del impuesto de sociedades en la primera legislatura', 53,
     'tipo único del 10% en la primera legislatura'),
    ('5 %', '%', 'IRPF en la segunda legislatura, antes de eliminarlo', 50, 'Objetivo del 5% en la segunda legislatura'),
]


def program(election, blocks, rows, pages):
    date, source, day, filename, notes = EDITIONS[election]
    old = json.loads((ROOT / 'src' / 'data' / election / 'generales' / 'programas' / 'p-lib.json').read_text(encoding='utf-8'))
    category = {n: key for key, numbers in CATEGORIES.items() for n in numbers}
    if sorted(category) != list(range(1, TOTAL + 1)) or sum(map(len, CATEGORIES.values())) != TOTAL:
        raise SystemExit('Las categorías no cubren cada fila una sola vez')
    deadline = {n: label for label, n, _ in DEADLINES}
    measures = []
    for r in rows:
        text = '\n\n'.join(f'– {PHASES[i]}: {value}' for i, value in enumerate(r['phases']) if value)
        first = next(value for value in r['phases'] if value).split('. ')[0]
        title = frase(f"{r['title']}: {first}")
        everything = f"{r['title']}\n{text}"
        measures.append({
            'n': r['n'], 'bloque': r['block'], 'seccion': f"{r['block']}.1", 'subapartado': None, 'pagina': r['page'],
            'titulo': title, 'tituloFrase': title, 'texto': text, 'oculta': False, 'categoria': category[r['n']],
            'colectivos': coincidencias(everything, COLECTIVOS), 'palancas': coincidencias(everything, PALANCAS),
            'territorios': coincidencias(everything, TERRITORIOS), 'cifras': [],
            'plazo': deadline.get(r['n']), 'deroga': REPEALS.get(r['n']),
        })
    for n in REPEALS:
        if 'derog' not in measures[n - 1]['texto'].lower():
            raise SystemExit(f'La medida {n} no dice «derogar»')
    figures = []
    for value, unit, what, n, proof in FIGURES:
        if proof not in measures[n - 1]['texto']:
            raise SystemExit(f'La cifra «{value}» no aparece en la medida {n}')
        quote = frase_con(measures[n - 1]['texto'], proof)
        measures[n - 1]['cifras'].append(quote) if quote not in measures[n - 1]['cifras'] else None
        figures.append({'valor': value, 'unidad': unit, 'texto': what, 'contexto': proof, 'medida': n})
    first_page = {b: min(r['page'] for r in rows if r['block'] == b) for b in range(1, len(blocks) + 1)}
    doc = {'id': 'p-lib', 'partido': old['partido'], 'siglas': 'P-LIB'}
    if 'resultados' in old:
        doc['resultados'] = old['resultados']
    doc.update({
        'observaciones': notes, 'vacio': False, 'color': '#1c3f95', 'colorClaro': '#c6cfea',
        'programa': '80 propuestas de gobierno', 'subtitulo': 'Para el avance de la libertad',
        'elecciones': f'Elecciones generales · {date}', 'pdf': f'/{election}/generales/programas/{filename}',
        'fuentePdf': source, 'paginas': pages, 'fechaPdf': day, 'unidadMedida': 'propuesta', 'unidadMedidas': 'propuestas',
        'presentacion': {'titulo': '80 propuestas de gobierno para el avance de la libertad',
                         'texto': 'Medidas concretas que el Partido Libertario se compromete a ejecutar en las fases indicadas'},
        'cifras': figures,
        'plazos': [{'plazo': label, 'texto': what, 'medida': n} for label, n, what in DEADLINES],
        'ordenPlazos': [label for label, _, _ in DEADLINES], 'verbos': [],
        'bloques': [{'id': i, 'titulo': name, 'lema': '', 'cita': '', 'intro': '', 'pagina': first_page[i]}
                    for i, name in enumerate(blocks, 1)],
        'secciones': [{'id': f'{i}.1', 'bloque': i, 'titulo': name, 'tituloFrase': name, 'intro': '', 'subapartados': []}
                      for i, name in enumerate(blocks, 1)],
        'medidas': measures,
    })
    return doc


def join(parts):
    """The lines of a cell: a word cut with a hyphen at the end of a line is joined."""
    text = ''
    for part in parts:
        part = ' '.join(part.split())
        if text.endswith('-') and len(text) > 1 and text[-2].isalpha() and part[:1].islower():
            text = text[:-1] + part
        else:
            text = f'{text} {part}'.strip()
    return text


def read(path):
    blocks, rows = [], []
    document = fitz.open(path)
    for number, page in enumerate(document, 1):
        spans = [s for b in page.get_text('dict')['blocks'] for line in b.get('lines', []) for s in line['spans']
                 if s['text'].strip()]
        numbers = [s for s in spans if s['bbox'][0] < 66 and s['color'] == WHITE and s['text'].strip().isdigit()]
        heads = [s for s in spans if s['color'] == WHITE and 66 <= s['bbox'][0] < 165]
        marks = sorted([(s['bbox'][1], 'row', s) for s in numbers] + [(s['bbox'][1], 'block', s) for s in heads],
                       key=lambda m: m[0])
        for index, (top, kind, span) in enumerate(marks):
            if kind == 'block':
                blocks.append(' '.join(span['text'].split()))
                continue
            bottom = marks[index + 1][0] if index + 1 < len(marks) else top + 60
            cells = [[] for _ in range(5)]
            for s in sorted(spans, key=lambda s: (round(s['bbox'][1]), s['bbox'][0])):
                x, y = s['bbox'][0], s['bbox'][1]
                if s is span or s['color'] == WHITE or s['size'] > 9 or not top - 3 <= y < bottom - 3 or x < 66 or y > page.rect.height - 40:
                    continue
                cells[sum(x >= limit for limit in COLUMNS)].append(s['text'])
            rows.append({'n': int(span['text']), 'block': len(blocks), 'page': number,
                         'title': join(cells[0]), 'phases': [join(c) for c in cells[1:]]})
    if [r['n'] for r in rows] != list(range(1, TOTAL + 1)):
        raise SystemExit(f"Se esperaban {TOTAL} filas seguidas, hay {[r['n'] for r in rows]}")
    empty = [r['n'] for r in rows if not r['title'] or not any(r['phases'])]
    if empty:
        raise SystemExit(f'Filas sin título o sin texto: {empty}')
    return document, blocks, rows


def main():
    pdf, out, election = sys.argv[1:4]
    document, blocks, rows = read(pdf)
    if '--depurar' in sys.argv:
        dump = [f'BLOQUES: {blocks}']
        for r in rows:
            dump.append(f"\n{r['n']} [{r['block']}] p{r['page']} {r['title']}")
            dump += [f'  F{i + 1}: {t}' for i, t in enumerate(r['phases']) if t]
        Path(sys.argv[sys.argv.index('--depurar') + 1]).write_text('\n'.join(dump), encoding='utf-8')
    if election in EDITIONS:
        doc = program(election, blocks, rows, document.page_count)
        Path(out).write_text(json.dumps(doc, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        print(f'{election}: {len(doc["medidas"])} propuestas en {len(blocks)} bloques')


if __name__ == '__main__':
    main()
