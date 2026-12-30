"""Extrae las 215 propuestas del programa de Ciudadanos (Cs) para las Corts Valencianes de 2019 (58 páginas).

Maquetación del PDF:
- Páginas 1-2: portada e índice.
- Páginas 3-57: 12 capítulos (`01` a `12` en `Raleway-Bold` 32,6 pt blanco con título en 20 pt blanco), secciones (`1.1.`, `1.2.`, ...,
  `12.9.` en `Raleway-Bold` 9 pt naranja `0xe9530e`) y exactamente 215 propuestas numeradas (`1.` a `215.`) en `Raleway-Bold`
  9 pt naranja (`0xe9530e`) seguidas de su explicación en `Raleway-Regular` 9 pt negro.
- Página 58: contraportada sin medidas.

Uso: python scripts/programas/extract_cs_cv_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
from prog_lib import frase_titulo, unir  # noqa: E402

TOTAL = 215

BLOCK_CATS = {
    1: 'empleo',
    2: 'democracia',
    3: 'territorio',
    4: 'sanidad',
    5: 'educacion',
    6: 'identidad',
    7: 'social',
    8: 'familia',
    9: 'social',
    10: 'innovacion',
    11: 'infraestructuras',
    12: 'rural',
}

SEC_RE = re.compile(r'^(\d{1,2}\.\d{1,2})\.\s*(.*)$')
NUM_RE = re.compile(r'^(\d{1,3})\.\s*(.*)$')


def parse(pdf_path: Path):
    doc = fitz.open(pdf_path)
    assert len(doc) == 58, f'Esperadas 58 páginas, hay {len(doc)}'

    bloques = []
    secciones = []
    medidas_raw = []
    actual = None
    expected_num = 1

    for pno in range(3, 58):
        rows = []
        for b in doc[pno - 1].get_text('dict')['blocks']:
            for l in b.get('lines', []):
                sp = l['spans'][0]
                t = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
                y = l['bbox'][1]
                if not t or y > 790:
                    continue
                if re.fullmatch(r'\d{1,2}', t) and sp['font'].startswith('MyriadPro'):
                    continue
                rows.append((y, l['bbox'][0], t, sp['font'], sp['size'], sp['color']))
        rows.sort()

        chap_num = [r for r in rows if r[4] >= 30 and r[5] == 0xFFFFFF]
        chap_title = [r[2] for r in rows if 18 <= r[4] <= 24 and r[5] == 0xFFFFFF]
        if chap_num and chap_title:
            b_id = int(chap_num[0][2])
            title = frase_titulo(' '.join(chap_title))
            for mal, bien in (('comunidad valenciana', 'Comunidad Valenciana'), ('españoles', 'españoles')):
                title = title.replace(mal, bien)
            bloques.append({'id': b_id, 'titulo': title, 'lema': '', 'cita': '', 'intro': '', 'pagina': pno})
            actual = None
            continue

        if not bloques:
            continue

        b_id = bloques[-1]['id']
        y_sec_prev = None
        for y, x, t, font, sz, color in rows:
            is_bold = 'Bold' in font and 8.5 <= sz <= 9.5
            is_orange_bold = is_bold and color == 0xE9530E

            if is_orange_bold:
                ms = SEC_RE.match(t)
                if ms and int(ms.group(1).split('.')[0]) == b_id:
                    s_id = ms.group(1)
                    s_title = ms.group(2).strip()
                    secciones.append({
                        'id': s_id, 'bloque': b_id, 'titulo': s_title, 'tituloFrase': s_title,
                        'intro': '', 'pagina': pno, 'subapartados': [],
                    })
                    y_sec_prev = y
                    actual = None
                    continue
                if y_sec_prev is not None and y - y_sec_prev < 16 and actual is None and secciones:
                    secciones[-1]['titulo'] = (secciones[-1]['titulo'] + ' ' + t).strip()
                    secciones[-1]['tituloFrase'] = secciones[-1]['titulo']
                    y_sec_prev = y
                    continue

            y_sec_prev = None
            mn = NUM_RE.match(t)
            if 8.5 <= sz <= 9.5 and color in (0xE9530E, 0x000000) and x < 120 and mn and int(mn.group(1)) == expected_num:
                expected_num += 1
                if not secciones or secciones[-1]['bloque'] != b_id:
                    secciones.append({
                        'id': f'{b_id}.1', 'bloque': b_id, 'titulo': bloques[-1]['titulo'],
                        'tituloFrase': bloques[-1]['titulo'], 'intro': '', 'pagina': pno, 'subapartados': [],
                    })
                actual = {'bloque': b_id, 'seccion': secciones[-1]['id'], 'pagina': pno,
                          'piezas': [mn.group(2).strip()]}
                medidas_raw.append(actual)
                continue

            if actual is not None and 'Raleway' in font:
                actual['piezas'].append(t)

    assert expected_num == TOTAL + 1, f'Esperadas {TOTAL} medidas, llegamos a {expected_num - 1}'

    for s in secciones:
        s['titulo'] = s['titulo'].rstrip(' .:')
        s['tituloFrase'] = s['titulo']

    medidas_final = []
    for m in medidas_raw:
        completo = unir(m['piezas'])
        sec_title = next((s['titulo'] for s in secciones if s['id'] == m['seccion']), '')
        cat = clasificar_medida(sec_title + ' ' + completo, BLOCK_CATS[m['bloque']])
        medidas_final.append({
            'bloque': m['bloque'], 'seccion': m['seccion'], 'pagina': m['pagina'],
            'completo': completo, 'categoria': cat,
        })

    return construir_programa(
        pid='cs',
        partido='Ciudadanos',
        siglas='Cs',
        comunidad='Comunitat Valenciana',
        color='#eb6109',
        color_claro='#fbd5bc',
        programa='Programa electoral 2019 · Comunitat Valenciana',
        subtitulo='Programa de Ciudadanos para las elecciones a las Corts Valencianes del 28 de abril de 2019',
        elecciones='Elecciones a las Corts Valencianes · 28 de abril de 2019',
        pdf='/programas/cs-programa-corts-2019.pdf',
        fuente_pdf='https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/corts_valencianes/2019/ciudadanos.pdf',
        paginas=58,
        fecha_pdf='2019-04-01',
        presentacion_titulo='Programa electoral Comunitat Valenciana',
        presentacion_texto='',
        bloques=bloques,
        secciones=secciones,
        medidas_raw=medidas_final,
        unidad_medida='medida',
        unidad_medidas='medidas',
        observaciones=[
            'El PDF procede de la Biblioteca de Programas Electorales de la Generalitat Valenciana, no de la web del partido.',
            'Las 215 medidas numeradas se organizan en los doce bloques y sus subapartados.',
        ],
        nota_metodo=(
            'El texto se extrae del PDF del programa de Ciudadanos para las Corts Valencianes 2019 (/programas/cs-programa-corts-2019.pdf). '
            f'Cada capítulo es un bloque y cada punto numerado del 1 al 215 es una medida ({len(medidas_final)} en total); el título es su primera frase. '
            'Las categorías, colectivos, palancas y territorios se detectan por palabras clave.'
        ),
        cifras=[
            {'valor': '100 %', 'unidad': 'bonificación Sucesiones y Donaciones',
             'texto': 'bonificación del 100 % en las herencias y donaciones entre parientes directos',
             'contexto': 'Bonificaremos el 100% del impuesto en las herencias y donaciones'},
        ],
        extra_territorios=['Comunidad Valenciana'],
    )


if __name__ == '__main__':
    data = parse(Path(sys.argv[1]))
    guardar_json(Path(sys.argv[2]), data)
