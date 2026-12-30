"""Extrae el programa de Esquerra Republicana del País Valencià (ERPV) para las Corts Valencianes de 2019 (152 páginas).

Maquetación del PDF:
- Páginas 2-4: índice con 3 grandes bloques (`BLOC I. L'ESQUERRA`, `BLOC II. LA REPÚBLICA`, `BLOC III. CAP A LA REPÚBLICA DEL PAÍS VALENCIÀ`).
  En el cuerpo:
  - Bloque 1: pp. 5-61 (Introducción en p. 5 hasta «A. Sobirania fiscal» y capítulos 1 y 2 con subsecciones A..E y A..C).
  - Bloque 2: pp. 62-116 («LA REPÚBLICA», subsecciones A..D).
  - Bloque 3: pp. 116-152 («CAP A LA REPÚBLICA DEL PAÍS VALENCIÀ», subsecciones A..E).
- Propuestas: viñetas (`●`, `•`, `✦`) y listas numeradas (`1.`, `2.`, ...) tras los epígrafes «PROPOSTES» / «Proposta:» / «proposem:».
- Pie con número de página (`y > 765`).

Uso: python scripts/programas/extract_erpv_cv_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

BLOQUES_META = [
    (1, "Bloc I. L'Esquerra", 'empleo', 5),
    (2, 'Bloc II. La República', 'democracia', 62),
    (3, 'Bloc III. Cap a la República del País Valencià', 'territorio', 116),
]

BULLET_RE = re.compile(r'^[●•✦▪\-–]\s*(.*)$')
NUM_ITEM_RE = re.compile(r'^(\d{1,2})\.\s+([A-ZÀ-Üa-zà-ü].*)$')
SEC_HEAD_RE = re.compile(r'^(?:[A-E][\.\)]\s+[A-ZÀ-Üa-zà-ü]|2\.\s+Una política social)')


def parse(pdf_path: Path):
    doc = fitz.open(pdf_path)
    assert len(doc) == 152, f'Esperadas 152 páginas, hay {len(doc)}'

    bloques = [{'id': bid, 'titulo': tit, 'lema': '', 'cita': '', 'intro': '', 'pagina': pag}
               for bid, tit, _, pag in BLOQUES_META]
    secciones = []
    sec_counters = {1: 0, 2: 0, 3: 0}
    medidas_raw = []

    cur_block = 1
    actual = None
    in_proposals = False
    started = False

    def ensure_section(pag, title=None):
        if not secciones or secciones[-1]['bloque'] != cur_block:
            sec_counters[cur_block] += 1
            s_id = f"{cur_block}.{sec_counters[cur_block]}"
            tit = title or bloques[cur_block - 1]['titulo']
            secciones.append({
                'id': s_id, 'bloque': cur_block, 'titulo': tit, 'tituloFrase': tit,
                'intro': '', 'pagina': pag, 'subapartados': [],
            })

    for pno in range(5, 153):
        rows = []
        for b in doc[pno - 1].get_text('dict')['blocks']:
            for l in b.get('lines', []):
                sp = l['spans'][0]
                t = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
                y = l['bbox'][1]
                if not t or y > 768:
                    continue
                if re.fullmatch(r'\d{1,3}', t) and sp['font'].startswith('Trebuchet'):
                    continue
                rows.append({'x': l['bbox'][0], 'y': y, 'texto': t, 'font': sp['font'],
                             'size': sp['size'], 'color': sp['color']})
        rows.sort(key=lambda r: (r['y'], r['x']))

        # Fusionar la viñeta suelta («●», «•», «✦») con su texto en la misma línea y
        merged = []
        for r in rows:
            if merged and abs(r['y'] - merged[-1]['y']) < 4 and re.fullmatch(r'[●•✦▪\-–]', merged[-1]['texto']):
                merged[-1]['texto'] = merged[-1]['texto'] + ' ' + r['texto']
            elif merged and abs(r['y'] - merged[-1]['y']) < 4:
                merged[-1]['texto'] = (merged[-1]['texto'] + ' ' + r['texto']).strip()
            else:
                merged.append(r)

        for r in merged:
            t, font, sz, color = r['texto'], r['font'], r['size'], r['color']

            if pno == 62 and t == 'LA REPÚBLICA':
                cur_block = 2
                actual = None
                in_proposals = False
                continue
            if pno == 116 and t == 'CAP A LA REPÚBLICA DEL PAÍS VALENCIÀ':
                cur_block = 3
                actual = None
                in_proposals = False
                continue

            # Encabezados de sección principales (A. Sobirania fiscal, B., 2. Una política social, etc.)
            if ('Bold' in font or sz >= 11.5) and SEC_HEAD_RE.match(t) and len(t) < 95:
                started = True
                sec_counters[cur_block] += 1
                s_id = f"{cur_block}.{sec_counters[cur_block]}"
                tit = re.sub(r'^[A-E][\.\)]\s*|\s+', ' ', t).strip()
                tit = re.sub(r'^[A-E][\.\)]\s*', '', t).strip()
                secciones.append({
                    'id': s_id, 'bloque': cur_block, 'titulo': frase_titulo(tit),
                    'tituloFrase': frase_titulo(tit), 'intro': '', 'pagina': pno, 'subapartados': [],
                })
                actual = None
                in_proposals = False
                continue

            if not started:
                continue

            if re.match(r'^(?:PROPOSTES:?|Proposta:)$', t):
                actual = None
                in_proposals = True
                continue

            mb = BULLET_RE.match(t)
            if mb:
                ensure_section(pno)
                resto = mb.group(1).strip()
                actual = {'bloque': cur_block, 'seccion': secciones[-1]['id'], 'pagina': pno,
                          'piezas': [resto] if resto else []}
                medidas_raw.append(actual)
                in_proposals = True
                continue

            mn = NUM_ITEM_RE.match(t)
            if mn and in_proposals:
                ensure_section(pno)
                actual = {'bloque': cur_block, 'seccion': secciones[-1]['id'], 'pagina': pno,
                          'piezas': [mn.group(2).strip()]}
                medidas_raw.append(actual)
                continue

            # Subtítulo en negrita (cierra propuesta en curso si no es parte de viñeta)
            if 'Bold' in font and color == 0x000000 and len(t) < 90 and actual is not None and not t.endswith('.'):
                actual = None
                in_proposals = False
                continue

            if actual is not None:
                actual['piezas'].append(t)

    medidas_final = []
    for m in medidas_raw:
        completo = unir(m['piezas'])
        if len(completo) < 20:
            continue
        sec_title = next((s['titulo'] for s in secciones if s['id'] == m['seccion']), '')
        default_cat = BLOQUES_META[m['bloque'] - 1][2]
        cat = clasificar_medida(sec_title + ' ' + completo, default_cat)
        medidas_final.append({
            'bloque': m['bloque'], 'seccion': m['seccion'], 'pagina': m['pagina'],
            'completo': completo, 'categoria': cat,
        })

    usadas = {m['seccion'] for m in medidas_final}
    secciones = [s for s in secciones if s['id'] in usadas]

    return construir_programa(
        pid='erpv',
        partido='Esquerra Republicana del País Valencià',
        siglas='ERPV',
        comunidad='Comunitat Valenciana',
        color='#ffb232',
        color_claro='#ffefc7',
        programa='Programa electoral 2019 · Corts Valencianes',
        subtitulo='Programa electoral de Esquerra Republicana del País Valencià para las elecciones a las Corts Valencianes del 28 de abril de 2019',
        elecciones='Elecciones a las Corts Valencianes · 28 de abril de 2019',
        pdf='/programas/erpv-programa-corts-2019.pdf',
        fuente_pdf='https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/corts_valencianes/2019/esquerra_republicana.pdf',
        paginas=152,
        fecha_pdf='2019-04-01',
        presentacion_titulo="Programa electoral d'ERPV",
        presentacion_texto='',
        bloques=bloques,
        secciones=secciones,
        medidas_raw=medidas_final,
        unidad_medida='propuesta',
        unidad_medidas='propuestas',
        observaciones=[
            'El PDF procede de la Biblioteca de Programas Electorales de la Generalitat Valenciana, no de la web del partido.',
            'El texto está en valenciano y se estructura en tres grandes bloques temáticos; cada viñeta o punto numerado bajo los apartados de propuestas cuenta como una propuesta.',
        ],
        nota_metodo=(
            'El texto se extrae del PDF de Esquerra Republicana del País Valencià para las Corts Valencianes 2019 (/programas/erpv-programa-corts-2019.pdf). '
            f'Los tres bloques del programa agrupan las secciones y cada viñeta o punto de propuesta cuenta como una propuesta ({len(medidas_final)} en total). '
            'Las categorías, colectivos, palancas y territorios se detectan por palabras clave.'
        ),
        lang='ca',
        extra_territorios=['Comunidad Valenciana'],
    )


if __name__ == '__main__':
    data = parse(Path(sys.argv[1]))
    guardar_json(Path(sys.argv[2]), data)
