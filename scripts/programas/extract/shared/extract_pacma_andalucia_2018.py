"""Extrae el programa de PACMA para las elecciones al Parlamento de Andalucía de 2018 (71 páginas).

Maquetación del PDF:
- Páginas 2-4: índice con la jerarquía completa (`1.`, `1.1.`, `1.1.1.`, `1.1.8.1.`, ...).
- Página 7: Presentación.
- Páginas 8-71: cuerpo con capítulos (`1.`, `2.`, `3.`) como bloques, secciones (`X.Y.`) en `Lato-Black` verde (`0x89a94b`) y
  propuestas (`X.Y.Z.` o `X.Y.` sin hijos) en `Lato-Bold` negro (`0x000000`). Pie: número de página (`y > 790`).

Uso: python scripts/programas/extract_pacma_andalucia_2018.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fitz  # noqa: E402
from gva_common import construir_programa, guardar_json  # noqa: E402
from prog_lib import frase_titulo, limpiar, unir  # noqa: E402

BLOQUES = [
    ('1', 'Animales', 'Nuestro compromiso con el Bienestar y la Protección de los Animales en Andalucía'),
    ('2', 'Medio ambiente', 'Nuestro compromiso con el Medio Ambiente'),
    ('3', 'Justicia social', 'Nuestro compromiso con la Justicia Social'),
]

CATEGORIA_CODIGO = {
    '1.1.1': 'justicia', '1.1.2': 'justicia', '1.1.3': 'justicia', '1.1.4': 'justicia', '1.1.5': 'justicia',
    '1.1.6': 'identidad', '1.1.7': 'identidad', '1.1.8': 'rural', '1.1.8.1': 'rural', '1.1.8.2': 'rural',
    '1.1.9': 'rural', '1.1.10': 'administracion', '1.1.11': 'justicia', '1.1.12': 'seguridad',
    '1.1.13': 'justicia', '1.1.14': 'justicia', '1.1.15': 'rural', '1.1.16': 'emergencias',
    '1.1.17': 'emergencias', '1.1.18': 'rural', '1.1.19': 'justicia', '1.1.20': 'social',
    '1.1.21': 'sanidad', '1.1.22': 'rural', '1.1.23': 'justicia', '1.1.24': 'justicia',
    '1.2': 'educacion', '1.3.1': 'rural', '1.3.2': 'rural', '1.3.3': 'rural', '1.4': 'rural', '1.5': 'infraestructuras',
    '2.1.1': 'energia', '2.1.2': 'energia', '2.1.3': 'infraestructuras', '2.1.4': 'rural',
    '2.2': 'rural', '2.3': 'rural', '2.4': 'energia', '2.5': 'rural', '2.6': 'energia',
    '2.7': 'infraestructuras', '2.8': 'rural', '2.9': 'rural', '2.10': 'rural', '2.11': 'rural',
    '2.12': 'administracion', '2.13': 'educacion', '2.14': 'innovacion', '2.15': 'energia', '2.16': 'exterior',
    '3.1.1': 'social', '3.1.2': 'energia',
    '3.2.1': 'sanidad', '3.2.2': 'sanidad', '3.2.3': 'sanidad', '3.2.4': 'sanidad', '3.2.5': 'sanidad',
    '3.2.6': 'sanidad', '3.2.7': 'sanidad',
    '3.3.1': 'educacion', '3.3.2': 'educacion', '3.3.3': 'educacion', '3.3.4': 'educacion',
    '3.3.5': 'identidad', '3.3.6': 'educacion', '3.3.7': 'identidad', '3.3.8': 'identidad', '3.3.9': 'identidad',
    '3.4.1': 'empleo', '3.4.2': 'familia', '3.4.3': 'empleo', '3.4.4': 'empleo', '3.4.5': 'empleo',
    '3.4.6': 'empleo', '3.4.7': 'innovacion', '3.4.8': 'innovacion', '3.4.9': 'rural',
    '3.4.10': 'empleo', '3.4.11': 'empleo',
    '3.5': 'vivienda', '3.6': 'innovacion', '3.7': 'fiscalidad',
    '3.8.1': 'justicia', '3.8.2': 'democracia', '3.8.2.1': 'democracia', '3.8.2.2': 'democracia', '3.8.2.3': 'democracia',
    '3.9.1': 'seguridad', '3.9.2': 'social', '3.9.3': 'social', '3.9.4': 'social',
    '3.9.5': 'inmigracion', '3.9.6': 'familia', '3.9.7': 'rural',
}

CODE_RE = re.compile(r'^(\d+\.\d+(?:\.\d+)*)\.?\s*(.*)$')


def norm_code(c: str) -> str:
    return '.'.join(str(int(p)) for p in c.split('.'))


def parse_index(doc):
    entries = {}
    order = []
    cur = None
    for p in (1, 2, 3):
        for raw in doc[p].get_text().splitlines():
            s = re.sub(r'\s*P[aá]g\.?\s*\d+\s*$', '', raw).strip()
            if not s or s == 'ÍNDICE' or s.isdigit():
                continue
            m = re.match(r'^(\d+(?:\.\d+)*)\.\s+(.*)$', s)
            if m:
                code = norm_code(m.group(1))
                cur = code
                entries[code] = m.group(2).strip()
                order.append(code)
            elif cur is not None:
                entries[cur] = (entries[cur] + ' ' + s).strip()
    return order, {k: re.sub(r'\s+', ' ', v).strip() for k, v in entries.items()}


def parse(pdf_path: Path):
    doc = fitz.open(pdf_path)
    assert len(doc) == 71, f'Esperadas 71 páginas, hay {len(doc)}'
    order, idx_titles = parse_index(doc)
    presentacion = unir(doc[6].get_text().splitlines()[:-1])

    # Recorrer páginas 8..71 buscando encabezados que coincidan con códigos del índice
    items = {}  # code -> {'pagina': int, 'piezas': [str]}
    cur_code = None
    seen_order = []

    for pno in range(8, 72):
        pg = doc[pno - 1]
        lines = []
        for b in pg.get_text('dict')['blocks']:
            for l in b.get('lines', []):
                sp = l['spans'][0]
                t = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
                y = l['bbox'][1]
                if t and y < 785:
                    lines.append((y, l['bbox'][0], t, sp['font'], sp['size'], sp['color']))
        lines.sort()
        in_heading = False
        for y, x, t, font, sz, color in lines:
            if re.fullmatch(r'\d{1,2}', t) and y > 760:
                continue
            m = CODE_RE.match(t)
            is_head_font = ('Bold' in font or 'Black' in font) and x < 75
            if m and is_head_font:
                c = norm_code(m.group(1))
                if c in idx_titles and c not in items:
                    cur_code = c
                    items[c] = {'pagina': pno, 'piezas': [], 'titulo_extra': [m.group(2).strip()]}
                    seen_order.append(c)
                    in_heading = True
                    continue
            if in_heading and ('Bold' in font or 'Black' in font) and x < 75 and cur_code:
                items[cur_code]['titulo_extra'].append(t)
                continue
            in_heading = False
            if cur_code is not None:
                items[cur_code]['piezas'].append(t)

    # Construir bloques, secciones (X.Y) y medidas (hojas o nodos con texto propio)
    bloques = [{'id': i, 'titulo': t, 'lema': l, 'cita': '', 'intro': '', 'pagina': items.get(f'{i}.1', {'pagina': 8})['pagina']}
               for i, (_, t, l) in enumerate(BLOQUES, 1)]
    secciones = []
    medidas_raw = []

    sec_codes = [c for c in order if c.count('.') == 1]
    for sc in sec_codes:
        b_id = int(sc.split('.')[0])
        sec_title = frase_titulo(idx_titles[sc])
        sec_page = items.get(sc, {}).get('pagina') or next((items[c]['pagina'] for c in order if c.startswith(sc + '.') and c in items), 8)
        children = [c for c in order if c.startswith(sc + '.')]
        sec_body = unir(items[sc]['piezas']) if sc in items else ''
        secciones.append({
            'id': sc, 'bloque': b_id, 'titulo': sec_title, 'tituloFrase': sec_title,
            'intro': sec_body if children else '', 'pagina': sec_page, 'subapartados': [],
        })
        if not children:
            assert sec_body, f'Sección hoja sin texto: {sc}'
            medidas_raw.append({
                'bloque': b_id, 'seccion': sc, 'pagina': sec_page,
                'titulo': sec_title, 'texto': sec_body,
                'completo': f'{sec_title}. {sec_body}',
                'categoria': CATEGORIA_CODIGO.get(sc, 'rural'),
            })
        else:
            for ch in children:
                if ch not in items or not unir(items[ch]['piezas']):
                    continue
                ch_body = unir(items[ch]['piezas'])
                ch_title = idx_titles[ch]
                medidas_raw.append({
                    'bloque': b_id, 'seccion': sc, 'pagina': items[ch]['pagina'],
                    'titulo': ch_title, 'texto': ch_body,
                    'completo': f'{ch_title}. {ch_body}',
                    'categoria': CATEGORIA_CODIGO.get(ch, 'rural'),
                })

    return construir_programa(
        pid='pacma',
        partido='Partido Animalista Contra el Maltrato Animal',
        siglas='PACMA',
        comunidad='Andalucía',
        color='#a5be1e',
        color_claro='#e8f0bf',
        programa='Programa electoral Andalucía 2018',
        subtitulo='Programa de PACMA para las elecciones al Parlamento de Andalucía del 2 de diciembre de 2018',
        elecciones='Elecciones al Parlamento de Andalucía · 2 de diciembre de 2018',
        pdf='/programas/pacma-programa-andalucia-2018.pdf',
        fuente_pdf='https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/Andalucia/2018/PACMA.pdf',
        paginas=71,
        fecha_pdf='2018-12-01',
        presentacion_titulo='Presentación',
        presentacion_texto=presentacion,
        bloques=bloques,
        secciones=secciones,
        medidas_raw=medidas_raw,
        unidad_medida='propuesta',
        unidad_medidas='propuestas',
        observaciones=[
            'El PDF procede de la Biblioteca de Programas Electorales de la Generalitat Valenciana, no de la web del partido.',
            'La taxonomía común no tiene categoría específica de protección animal; cada propuesta va a la más cercana (Justicia, Campo y mundo rural, Identidad o Energía).',
        ],
        nota_metodo=(
            'El texto se extrae del PDF del programa de PACMA para Andalucía 2018 (/programas/pacma-programa-andalucia-2018.pdf). '
            f'Los tres compromisos son los bloques y cada apartado final del índice cuenta como una propuesta ({len(medidas_raw)} en total). '
            'La categoría es una asignación editorial a la taxonomía común. Los colectivos, palancas y territorios se detectan por palabras clave.'
        ),
        cifras=[],
        deroga={},
        extra_territorios=['Andalucía'],
    )


if __name__ == '__main__':
    data = parse(Path(sys.argv[1]))
    guardar_json(Path(sys.argv[2]), data)
