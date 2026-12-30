"""Extrae el programa del PSPV-PSOE para las Corts Valencianes de 2019 (69 páginas simples tras dividir los 36 pliegos).

Maquetación del PDF:
- Páginas 2-3: índice con 8 ejes («01 seguir sumant coneixement» ... «08 seguir sumant per una Espanya plural i solidària»).
- Páginas 4-5: introducción («Fa quatre anys...»).
- Páginas 6-67: 8 bloques temáticos (portada con el número en `Gotham-Black` 37,3 pt blanco), que suman 130 medidas numeradas
  (`01`..`18`, `01`..`22`, `01`..`14`, `01`..`25`, `01`..`16`, `01`..`14`, `01`..`15`, `01`..`06`).
  Algunas medidas llevan número grande en `81,4 pt` rojo (`0xee0520`/`0xe40520`) y el resto en `9 pt` rojo (`01.`, `02.`, ...).

Uso: python scripts/programas/extract_pspv_cv_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
from gva_common import clasificar_medida, construir_programa, guardar_json  # noqa: E402
from prog_lib import unir  # noqa: E402

BLOQUES = [
    (1, 'Seguir sumant coneixement', 'educacion', 6),
    (2, 'Seguir sumant creixement', 'empleo', 14),
    (3, 'Seguir sumant ocupació', 'empleo', 22),
    (4, 'Seguir sumant drets', 'sanidad', 30),
    (5, 'Seguir sumant feminisme', 'social', 40),
    (6, 'Seguir sumant cultura', 'identidad', 48),
    (7, 'Seguir sumant sostenibilitat', 'energia', 56),
    (8, 'Seguir sumant per una Espanya plural i solidària', 'territorio', 62),
]

DIVIDERS = {6: 1, 14: 2, 22: 3, 30: 4, 40: 5, 48: 6, 56: 7, 62: 8}
NUM_SMALL = re.compile(r'^(\d{2})\.\s*(.*)$')


def page_cols(page):
    """Devuelve las líneas dentro de la caja útil ordenadas por columna (cuando hay dos columnas) y por y."""
    rows = []
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            sp = l['spans'][0]
            t = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
            x, y = l['bbox'][0], l['bbox'][1]
            if not t or y < 40 or y > 700:
                continue
            rows.append({'x': x, 'y': y, 'texto': t, 'font': sp['font'], 'size': sp['size'], 'color': sp['color']})
    # Detectar si la página tiene dos columnas de medidas (por ej. x < 240 y x >= 240)
    small_xs = [r['x'] for r in rows if r['font'] == 'Gotham-Black' and r['color'] == 0xE40520 and abs(r['size'] - 9.0) < 0.6 and NUM_SMALL.match(r['texto'])]
    two_cols = any(x < 220 for x in small_xs) and any(x >= 240 for x in small_xs)
    for r in rows:
        r['col'] = (1 if r['x'] >= 245 else 0) if two_cols else 0
    return sorted(rows, key=lambda r: (r['col'], r['y'], r['x']))


def parse(pdf_path: Path):
    doc = fitz.open(pdf_path)
    assert len(doc) == 69, f'Esperadas 69 páginas, hay {len(doc)}'

    pres_piezas = [r['texto'] for r in page_cols(doc[3]) if r['size'] <= 12]
    presentacion = unir(pres_piezas)

    bloques = [{'id': bid, 'titulo': tit, 'lema': '', 'cita': '', 'intro': '', 'pagina': pag}
               for bid, tit, _, pag in BLOQUES]
    secciones = [{'id': f'{bid}.1', 'bloque': bid, 'titulo': tit, 'tituloFrase': tit,
                  'intro': '', 'pagina': pag, 'subapartados': []}
                 for bid, tit, _, pag in BLOQUES]

    medidas_raw = []
    cur_block = 0
    actual = None

    for pno in range(6, 68):
        if pno in DIVIDERS:
            cur_block = DIVIDERS[pno]
            actual = None
            continue
        rows = page_cols(doc[pno - 1])
        # Ordenar dentro de cada columna: si hay números grandes (81,4 pt) en la página, emparejarlos por y
        big_nums = [r for r in rows if r['font'] == 'Gotham-Black' and r['color'] == 0xE40520 and r['size'] >= 70]
        # Nota: en p55 los números 13 y 14 están a x=358.5 y el texto sigue debajo o a su derecha; procesamos en orden de y (o col, y)
        # Reordenar big_nums antes de los bloques de texto correspondientes si tienen x < texto
        for r in rows:
            t, font, sz, color = r['texto'], r['font'], r['size'], r['color']
            # Saltar lemas gigantes (48 pt, 26.5 pt, 36 pt) y cintillos «seguir sumant ...»
            if sz >= 20 and sz < 70:
                continue
            if font == 'Gotham-Black' and color == 0xE40520 and abs(sz - 9.0) < 0.6 and t.startswith('seguir sumant'):
                continue
            if font == 'Gotham-Black' and color == 0xE40520 and sz >= 70 and re.fullmatch(r'\d{2}', t):
                actual = {'bloque': cur_block, 'seccion': f'{cur_block}.1', 'pagina': pno, 'num': int(t), 'piezas': []}
                medidas_raw.append(actual)
                continue
            m = NUM_SMALL.match(t)
            if font == 'Gotham-Black' and color == 0xE40520 and abs(sz - 9.0) < 0.6 and m:
                actual = {'bloque': cur_block, 'seccion': f'{cur_block}.1', 'pagina': pno,
                          'num': int(m.group(1)), 'piezas': [m.group(2).strip()]}
                medidas_raw.append(actual)
                continue
            if actual is not None and font in ('Gotham-Bold', 'Gotham-Light', 'Gotham-Book', 'Gotham-Medium', 'Gotham-Black') and sz <= 11:
                actual['piezas'].append(t)

    medidas_final = []
    for m in medidas_raw:
        completo = unir(m['piezas'])
        if not completo:
            continue
        default_cat = BLOQUES[m['bloque'] - 1][2]
        cat = clasificar_medida(completo, default_cat)
        medidas_final.append({
            'bloque': m['bloque'], 'seccion': m['seccion'], 'pagina': m['pagina'],
            'completo': completo, 'categoria': cat,
        })

    return construir_programa(
        pid='pspv',
        partido='PSPV-PSOE',
        siglas='PSPV-PSOE',
        comunidad='Comunitat Valenciana',
        color='#e30613',
        color_claro='#f7b4b8',
        programa='El camí per a seguir sumant · Extracte del programa de govern',
        subtitulo='Extracto del programa de gobierno del PSPV-PSOE para las elecciones a las Corts Valencianes del 28 de abril de 2019',
        elecciones='Elecciones a las Corts Valencianes · 28 de abril de 2019',
        pdf='/programas/pspv-programa-corts-2019.pdf',
        fuente_pdf='https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/corts_valencianes/2019/pspv.pdf',
        paginas=69,
        fecha_pdf='2019-04-01',
        presentacion_titulo='El camí per a seguir sumant',
        presentacion_texto=presentacion,
        bloques=bloques,
        secciones=secciones,
        medidas_raw=medidas_final,
        unidad_medida='medida',
        unidad_medidas='medidas',
        observaciones=[
            'El PDF procede de la Biblioteca de Programas Electorales de la Generalitat Valenciana, no de la web del partido.',
            'El archivo original estaba maquetado en 36 pliegos dobles y se ha dividido en páginas simples (69 páginas) conservando texto y gráficos originales.',
            'El texto está en valenciano y recoge las 130 medidas numeradas de los ocho ejes del programa.',
        ],
        nota_metodo=(
            'El texto se extrae del PDF del PSPV-PSOE para las Corts Valencianes 2019 (/programas/pspv-programa-corts-2019.pdf). '
            f'Cada uno de los ocho ejes forma un bloque y cada medida numerada cuenta como una medida ({len(medidas_final)} en total). '
            'Las categorías, colectivos, palancas y territorios se detectan por palabras clave.'
        ),
        cifras=[
            {'valor': '100 M €', 'unidad': 'inversión en reindustrialización',
             'texto': 'inversión de 100 millones de euros en los próximos 4 años para reindustrializar la Comunitat Valenciana',
             'contexto': 'invertirem 100 milions'},
        ],
        lang='ca',
        extra_territorios=['Comunidad Valenciana'],
    )


if __name__ == '__main__':
    data = parse(Path(sys.argv[1]))
    guardar_json(Path(sys.argv[2]), data)
