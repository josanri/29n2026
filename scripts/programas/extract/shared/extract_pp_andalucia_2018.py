"""Extrae el programa del Partido Popular (PP) de Andalucía para las elecciones de 2018 (412 páginas).

Maquetación del PDF:
- Páginas 5-8: carta de presentación de Juanma Moreno (`presentacion`). Páginas 9-37: índice.
- Páginas 38-305: 13 capítulos temáticos (título de portada de capítulo en `OpenSans-Bold` 20 pt azul `0x0475bc`,
  epígrafes sobre banda azul/verde en `MyriadPro-Bold` 9,6 pt blanco `0xffffff` o `OpenSans-Extrabold` azul,
  compromisos marcados con icono `FontAwesome` `½` en `x = 42.5` y cuadros de dos columnas con `FontAwesome5Free` `M`).
- Páginas 306-412: anexos provinciales (las 8 provincias andaluzas, reunidas en el bloque 14 «Anexos provinciales» con una sección por provincia).
- Se omiten las citas destacadas en columna derecha (`x >= 350` en páginas de una columna) y los pies/cabeceras (`y < 55` o `y > 640`).

Uso: python scripts/programas/extract_pp_andalucia_2018.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
    2: 'social',
    3: 'familia',
    4: 'sanidad',
    5: 'educacion',
    6: 'social',
    7: 'social',
    8: 'administracion',
    9: 'infraestructuras',
    10: 'energia',
    11: 'rural',
    12: 'justicia',
    13: 'territorio',
    14: 'territorio',
}

FA5_PAGES = {43, 52, 118, 202, 301}


def page_lines(page, two_col=False):
    items = []
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            sp = l['spans'][0]
            t = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
            x, y = l['bbox'][0], l['bbox'][1]
            if not t or y < 55 or y > 640:
                continue
            if not two_col and x >= 350:
                continue
            col = (1 if x >= 250 else 0) if two_col else 0
            # La viñeta FontAwesome suele ir 0.5-2 pt por debajo de la primera línea de texto; restar 4 pt garantiza que la preceda
            sort_y = y - 4.0 if sp['font'] == 'FontAwesome' and t == '½' else y
            items.append({
                'col': col, 'x': x, 'y': y, 'sort_y': sort_y, 'texto': t,
                'font': sp['font'], 'size': sp['size'], 'color': sp['color'],
            })
    return sorted(items, key=lambda r: (r['col'], r['sort_y'], r['x']))


def parse(pdf_path: Path):
    doc = fitz.open(pdf_path)
    assert len(doc) == 412, f'Esperadas 412 páginas, hay {len(doc)}'

    # Presentación (pp. 5-8)
    pres_piezas = []
    for p in range(5, 9):
        for r in page_lines(doc[p - 1]):
            if r['size'] < 15:
                pres_piezas.append(r['texto'])
    presentacion = unir(pres_piezas)[:2000]

    bloques = []
    secciones = []
    medidas_raw = []
    sec_counters = {}
    actual = None
    in_annex = False

    for pno in range(38, 413):
        two_col = pno in FA5_PAGES
        rows = page_lines(doc[pno - 1], two_col=two_col)

        # Detectar portada de provincia (pp. 306-412)
        prov_title = [r['texto'] for r in rows if r['size'] >= 18 and r['color'] == 0x009D60 and 'OpenSans' in r['font']]
        if pno >= 306 and prov_title and not any('FontAwesome' in r['font'] for r in rows):
            if not in_annex:
                in_annex = True
                bloques.append({'id': 14, 'titulo': 'Anexos provinciales', 'lema': '', 'cita': '', 'intro': '', 'pagina': pno})
                sec_counters[14] = 0
            prov = frase_titulo(prov_title[0])
            sec_counters[14] += 1
            s_id = f"14.{sec_counters[14]}"
            secciones.append({
                'id': s_id, 'bloque': 14, 'titulo': prov, 'tituloFrase': prov,
                'intro': '', 'pagina': pno, 'subapartados': [],
            })
            actual = None
            continue

        # Detectar portada de capítulo temático (pp. 38-305): 20 pt, descartando letras capitulares (31 pt)
        chap_lines = [r['texto'] for r in rows if 19.0 <= r['size'] <= 24.0 and r['color'] == 0x0475BC and 'Bold' in r['font']]
        if not in_annex and chap_lines and len(' '.join(chap_lines)) > 3 and not any('FontAwesome' in r['font'] for r in rows):
            b_id = len(bloques) + 1
            title = frase_titulo(' '.join(chap_lines))
            for mal, bien in (('andalucía', 'Andalucía'), ('españa', 'España'), ('unión europea', 'Unión Europea')):
                title = title.replace(mal, bien)
            bloques.append({'id': b_id, 'titulo': title, 'lema': '', 'cita': '', 'intro': '', 'pagina': pno})
            sec_counters[b_id] = 0
            actual = None
            continue

        if not bloques:
            continue

        b_id = bloques[-1]['id']
        y_head_prev = None
        for r in rows:
            t, x, y, font, sz, color = r['texto'], r['x'], r['y'], r['font'], r['size'], r['color']

            # Ignorar letra capitular grande o número de capítulo grande
            if sz >= 19 and (len(t) <= 3 or t.isdigit()):
                continue
            # Ignorar marcador duplicado de viñeta («½» en OpenSans-Extrabold que acompaña a FontAwesome)
            if font == 'OpenSans-Extrabold' and t == '½':
                continue

            # Nueva sección blanca sobre franja azul/verde (solo en los 13 capítulos principales)
            if not in_annex and color == 0xFFFFFF and 'Bold' in font and 9.0 <= sz <= 11.0:
                if secciones and secciones[-1]['bloque'] == b_id and y_head_prev is not None and y - y_head_prev < 18:
                    secciones[-1]['titulo'] = (secciones[-1]['titulo'] + ' ' + t).rstrip(' :')
                    secciones[-1]['tituloFrase'] = secciones[-1]['titulo']
                else:
                    sec_counters[b_id] += 1
                    s_id = f"{b_id}.{sec_counters[b_id]}"
                    clean_s = t.rstrip(' :')
                    secciones.append({
                        'id': s_id, 'bloque': b_id, 'titulo': clean_s, 'tituloFrase': clean_s,
                        'intro': '', 'pagina': pno, 'subapartados': [],
                    })
                y_head_prev = y
                actual = None
                continue
            y_head_prev = None

            # Compromiso marcado con FontAwesome «½» o FontAwesome5Free «M»
            is_fa = font == 'FontAwesome' and t == '½'
            is_fa5 = 'FontAwesome5Free' in font
            if is_fa or is_fa5:
                if is_fa5 and t == 'M':
                    continue
                if not secciones or secciones[-1]['bloque'] != b_id:
                    sec_counters[b_id] += 1
                    s_id = f"{b_id}.{sec_counters[b_id]}"
                    secciones.append({
                        'id': s_id, 'bloque': b_id, 'titulo': bloques[-1]['titulo'],
                        'tituloFrase': bloques[-1]['titulo'], 'intro': '', 'pagina': pno, 'subapartados': [],
                    })
                resto = re.sub(r'^M\s*', '', t).strip() if is_fa5 else ''
                if resto == 'M':
                    resto = ''
                actual = {'bloque': b_id, 'seccion': secciones[-1]['id'], 'pagina': pno,
                          'piezas': [resto] if resto else []}
                medidas_raw.append(actual)
                continue

            if actual is not None:
                if 'MyriadPro' in font or ('OpenSans' in font and sz <= 10.5):
                    actual['piezas'].append(re.sub(r'^M\s+', '', t) if two_col else t)

    # Limpiar medidas vacías y secciones vacías
    medidas_final = []
    for m in medidas_raw:
        completo = unir(m['piezas'])
        if len(completo) < 15:
            continue
        sec_title = next((s['titulo'] for s in secciones if s['id'] == m['seccion']), '')
        default_cat = BLOCK_CATS.get(m['bloque'], 'democracia')
        cat = clasificar_medida(sec_title + ' ' + completo, default_cat)
        medidas_final.append({
            'bloque': m['bloque'], 'seccion': m['seccion'], 'pagina': m['pagina'],
            'completo': completo, 'categoria': cat,
        })

    usadas = {m['seccion'] for m in medidas_final}
    secciones = [s for s in secciones if s['id'] in usadas]

    return construir_programa(
        pid='pp',
        partido='Partido Popular de Andalucía',
        siglas='PP-A',
        comunidad='Andalucía',
        color='#1d84ce',
        color_claro='#bfddf5',
        programa='Programa de Gobierno · Garantía de cambio',
        subtitulo='Programa de gobierno del Partido Popular de Andalucía para las elecciones al Parlamento de Andalucía del 2 de diciembre de 2018',
        elecciones='Elecciones al Parlamento de Andalucía · 2 de diciembre de 2018',
        pdf='/programas/pp-programa-andalucia-2018.pdf',
        fuente_pdf='https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/Andalucia/2018/PP.pdf',
        paginas=412,
        fecha_pdf='2018-12-01',
        presentacion_titulo='Carta de Juanma Moreno',
        presentacion_texto=presentacion,
        bloques=bloques,
        secciones=secciones,
        medidas_raw=medidas_final,
        unidad_medida='medida',
        unidad_medidas='medidas',
        observaciones=[
            'El PDF procede de la Biblioteca de Programas Electorales de la Generalitat Valenciana, no de la web del partido.',
            'Incluye los 13 bloques temáticos y los anexos provinciales de las ocho provincias andaluzas (bloque 14). Cada compromiso marcado con icono cuenta como una medida.',
        ],
        nota_metodo=(
            'El texto se extrae del PDF del PP de Andalucía 2018 (/programas/pp-programa-andalucia-2018.pdf). '
            f'Los 13 capítulos temáticos y los anexos provinciales forman 14 bloques; cada compromiso señalado con icono cuenta como una medida ({len(medidas_final)} en total). '
            'Las categorías, colectivos, palancas y territorios se detectan por palabras clave.'
        ),
        extra_territorios=['Andalucía'],
    )


if __name__ == '__main__':
    data = parse(Path(sys.argv[1]))
    guardar_json(Path(sys.argv[2]), data)
