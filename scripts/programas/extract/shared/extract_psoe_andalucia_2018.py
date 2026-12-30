"""Extrae el programa del PSOE de Andalucía para las elecciones al Parlamento de Andalucía de 2018 (140 páginas).

Maquetación del PDF:
- Páginas 3-6: índice. Páginas 8-9: presentación inicial («Más Andalucía»).
- Páginas 10-139: 9 capítulos grandes en `Montserrat-Bold` 16-19 pt verde (`0x38aa64`) -> bloques.
- Secciones dentro de cada capítulo: títulos en `Montserrat-Bold` 12 pt rojo (`0xe12122`) en `x < 50`.
- Medidas: 634 medidas numeradas (`1.` a `634.`) en `Maneo` 25 pt verde (`0x38aa64`), más 19 propuestas en `Montserrat-Regular`
  11 pt verde (`0x38aa64`) en `x < 50` dentro de los subapartados sin numeración del capítulo 1 (pp. 13-17).
- Pie de página y número de página (`y > 780` o `y < 60`) se omiten.

Uso: python scripts/programas/extract_psoe_andalucia_2018.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

BLOCK_CATS = {
    1: 'empleo',
    2: 'empleo',
    3: 'innovacion',
    4: 'sanidad',
    5: 'educacion',
    6: 'social',
    7: 'energia',
    8: 'territorio',
    9: 'democracia',
}

NUM_RE = re.compile(r'^(\d{1,3})\.(?:\s+(.*))?$')


def extract_lines(page):
    rows = []
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            sp = l['spans'][0]
            t = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
            y = l['bbox'][1]
            if not t or y < 60 or y > 780:
                continue
            if re.fullmatch(r'\d{1,3}', t) and sp['size'] <= 11:
                continue
            rows.append({
                'x': l['bbox'][0], 'y': y, 'texto': t,
                'font': sp['font'], 'size': sp['size'], 'color': sp['color'],
            })
    return sorted(rows, key=lambda r: (r['y'], r['x']))


def parse(pdf_path: Path):
    doc = fitz.open(pdf_path)
    assert len(doc) == 140, f'Esperadas 140 páginas, hay {len(doc)}'

    # Presentación (pp. 8-9)
    pres_piezas = []
    for p in (8, 9):
        for r in extract_lines(doc[p - 1]):
            if r['size'] <= 13:
                pres_piezas.append(r['texto'])
    presentacion = unir(pres_piezas)[:2000]

    bloques = []
    secciones = []
    medidas_raw = []
    sec_counters = {}
    actual = None
    expected_num = 1
    y_block_prev = None
    y_sec_prev = None

    for pno in range(10, 141):
        y_block_prev = None
        y_sec_prev = None
        for r in extract_lines(doc[pno - 1]):
            t, x, y, font, sz, color = r['texto'], r['x'], r['y'], r['font'], r['size'], r['color']

            # Capítulo principal (bloque): portada en 19 pt; el título repetido en 16 pt en la página siguiente se ignora
            if font == 'Montserrat-Bold' and color == 0x38AA64 and sz >= 15.5:
                if sz >= 18.0:
                    if bloques and y_block_prev is not None and y - y_block_prev < 28:
                        bloques[-1]['titulo'] = (bloques[-1]['titulo'] + ' ' + t).strip()
                    else:
                        b_id = len(bloques) + 1
                        bloques.append({'id': b_id, 'titulo': t, 'lema': '', 'cita': '', 'intro': '', 'pagina': pno})
                        sec_counters[b_id] = 0
                    y_block_prev = y
                actual = None
                continue
            y_block_prev = None

            if not bloques:
                continue

            # Sección en rojo al margen izquierdo
            if font == 'Montserrat-Bold' and color == 0xE12122 and sz >= 11.5 and x < 50:
                b_id = bloques[-1]['id']
                if secciones and secciones[-1]['bloque'] == b_id and y_sec_prev is not None and y - y_sec_prev < 20:
                    secciones[-1]['titulo'] = (secciones[-1]['titulo'] + ' ' + t).strip()
                    secciones[-1]['tituloFrase'] = secciones[-1]['titulo']
                else:
                    sec_counters[b_id] += 1
                    s_id = f"{b_id}.{sec_counters[b_id]}"
                    secciones.append({
                        'id': s_id, 'bloque': b_id, 'titulo': t, 'tituloFrase': t,
                        'intro': '', 'pagina': pno, 'subapartados': [],
                    })
                y_sec_prev = y
                actual = None
                continue
            y_sec_prev = None

            # Medida numerada (Maneo)
            if font == 'Maneo':
                m = NUM_RE.match(t)
                if m and int(m.group(1)) == expected_num:
                    expected_num += 1
                    b_id = bloques[-1]['id']
                    if not secciones or secciones[-1]['bloque'] != b_id:
                        sec_counters[b_id] += 1
                        s_id = f"{b_id}.{sec_counters[b_id]}"
                        secciones.append({
                            'id': s_id, 'bloque': b_id, 'titulo': bloques[-1]['titulo'],
                            'tituloFrase': bloques[-1]['titulo'], 'intro': '', 'pagina': pno, 'subapartados': [],
                        })
                    resto = (m.group(2) or '').strip()
                    actual = {'bloque': b_id, 'seccion': secciones[-1]['id'], 'pagina': pno,
                              'titulo_piezas': [resto] if resto else [], 'piezas': []}
                    medidas_raw.append(actual)
                    continue
                if t == '•' and actual is not None:
                    actual['piezas'].append('•')
                    continue

            # Propuestas sin numerar del capítulo 1 (pp. 13-17) en Montserrat-Regular verde al margen x < 50
            if (pno <= 17 and font == 'Montserrat-Regular' and color == 0x38AA64
                    and 10.5 <= sz <= 11.5 and x < 50):
                b_id = bloques[-1]['id']
                actual = {'bloque': b_id, 'seccion': secciones[-1]['id'], 'pagina': pno,
                          'titulo_piezas': [], 'piezas': [t]}
                medidas_raw.append(actual)
                continue

            if actual is not None:
                if font == 'Montserrat-Bold' and color == 0xE12122 and sz >= 11.5 and x >= 85 and not actual['piezas']:
                    actual['titulo_piezas'].append(t)
                elif font in ('Montserrat-Light', 'Montserrat-Regular', 'Montserrat-SemiBold', 'Montserrat-Bold'):
                    actual['piezas'].append(t)

    assert expected_num == 635, f'Esperadas 634 medidas Maneo, llegamos a {expected_num - 1}'

    # Formatear títulos de bloques y secciones y filtrar secciones vacías si hubiera alguna
    for b in bloques:
        b['titulo'] = frase_titulo(re.sub(r'^\d+\.\s*', '', b['titulo']))
    for s in secciones:
        s['titulo'] = frase_titulo(s['titulo'].lstrip('+ ').strip())
        s['tituloFrase'] = s['titulo']

    usadas = {m['seccion'] for m in medidas_raw}
    secciones = [s for s in secciones if s['id'] in usadas]

    medidas_final = []
    for m in medidas_raw:
        tit_red = unir(m['titulo_piezas'])
        body = unir(m['piezas'])
        if not tit_red and not body:
            continue
        default_cat = BLOCK_CATS.get(m['bloque'], 'democracia')
        sec_title = next((s['titulo'] for s in secciones if s['id'] == m['seccion']), '')
        if tit_red and body:
            completo = tit_red.rstrip('.') + '. ' + body
            cat = clasificar_medida(sec_title + ' ' + completo, default_cat)
            medidas_final.append({
                'bloque': m['bloque'], 'seccion': m['seccion'], 'pagina': m['pagina'],
                'titulo': tit_red.rstrip(' .:') if len(tit_red) <= 125 else tit_red[:122].rsplit(' ', 1)[0].rstrip(' ,;') + '…',
                'texto': body,
                'completo': completo, 'categoria': cat,
            })
        else:
            completo = tit_red or body
            cat = clasificar_medida(sec_title + ' ' + completo, default_cat)
            medidas_final.append({
                'bloque': m['bloque'], 'seccion': m['seccion'], 'pagina': m['pagina'],
                'completo': completo, 'categoria': cat,
            })

    return construir_programa(
        pid='psoe',
        partido='Partido Socialista Obrero Español de Andalucía',
        siglas='PSOE-A',
        comunidad='Andalucía',
        color='#e30613',
        color_claro='#f7b4b8',
        programa='Programa electoral Andalucía 2018',
        subtitulo='Programa electoral del PSOE de Andalucía para las elecciones al Parlamento de Andalucía del 2 de diciembre de 2018',
        elecciones='Elecciones al Parlamento de Andalucía · 2 de diciembre de 2018',
        pdf='/programas/psoe-programa-andalucia-2018.pdf',
        fuente_pdf='https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/Andalucia/2018/PSOE.pdf',
        paginas=140,
        fecha_pdf='2018-12-01',
        presentacion_titulo='Más Andalucía',
        presentacion_texto=presentacion,
        bloques=bloques,
        secciones=secciones,
        medidas_raw=medidas_final,
        unidad_medida='medida',
        unidad_medidas='medidas',
        observaciones=[
            'El PDF procede de la Biblioteca de Programas Electorales de la Generalitat Valenciana, no de la web del partido.',
            'Recoge las 634 medidas numeradas de los nueve bloques temáticos junto con las 19 líneas de reforma del bloque inicial.',
        ],
        nota_metodo=(
            'El texto se extrae del PDF del PSOE de Andalucía 2018 (/programas/psoe-programa-andalucia-2018.pdf). '
            f'Cada capítulo es un bloque y cada medida numerada o línea de reforma del bloque 1 cuenta como una medida ({len(medidas_final)} en total). '
            'Las categorías, colectivos, palancas y territorios se detectan por palabras clave.'
        ),
        extra_territorios=['Andalucía'],
    )


if __name__ == '__main__':
    data = parse(Path(sys.argv[1]))
    guardar_json(Path(sys.argv[2]), data)
