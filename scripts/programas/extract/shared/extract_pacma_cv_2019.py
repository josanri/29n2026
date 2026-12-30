"""Extrae el programa de PACMA para las Corts Valencianes de 2019 (92 páginas).

Maquetación del PDF:
- Páginas 2-6: índice jerárquico (`1.`, `1.1.`, `1.1.1.`, ...). (En el índice figura el error tipográfico `1.1.9.1..3` tras `1.1.8`, que en el cuerpo son `1.1.8.1..3`).
- Páginas 8-9: Presentación. Páginas 10-92: cuerpo.
- Reparación tipográfica: en `Lato-Regular` la ligadura «ti» se codifica como «N» (y en ocasiones «;» o «b» en «garantía»); en `Lato-Bold` «ti» se codifica como «A». Se reparan antes de extraer.

Uso: python scripts/programas/extract_pacma_cv_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
from prog_lib import frase_titulo, unir  # noqa: E402

BLOQUES = [
    ('1', 'Animales', 'Nuestro compromiso con el Bienestar y la Protección de los Animales'),
    ('2', 'Medio ambiente y clima', 'Nuestro compromiso con el Medio Ambiente y contra el cambio climático'),
    ('3', 'Justicia social', 'Nuestro compromiso con la Justicia Social'),
]

CATEGORIA_CODIGO = {
    '1.1.1': 'justicia', '1.1.2': 'justicia', '1.1.3': 'justicia', '1.1.4': 'justicia', '1.1.5': 'justicia',
    '1.1.6': 'identidad', '1.1.7': 'identidad', '1.1.8': 'rural', '1.1.8.1': 'rural', '1.1.8.2': 'rural', '1.1.8.3': 'rural',
    '1.1.9': 'rural', '1.1.10': 'administracion', '1.1.11': 'administracion', '1.1.12': 'administracion',
    '1.1.13': 'justicia', '1.1.14': 'justicia', '1.1.15': 'seguridad', '1.1.16': 'justicia', '1.1.17': 'justicia',
    '1.1.18': 'rural', '1.1.19': 'emergencias', '1.1.20': 'emergencias', '1.1.21': 'rural', '1.1.22': 'justicia',
    '1.1.23': 'social', '1.1.24': 'sanidad', '1.1.25': 'rural', '1.1.26': 'justicia', '1.1.27': 'justicia',
    '1.2': 'educacion', '1.3.1': 'rural', '1.3.2': 'rural', '1.3.3': 'rural', '1.3.4': 'fiscalidad',
    '1.4': 'rural', '1.5': 'justicia', '1.6': 'sanidad', '1.7': 'rural', '1.8': 'rural', '1.9': 'innovacion', '1.10': 'social',
    '2.1.1': 'energia', '2.1.2': 'educacion', '2.1.3': 'energia', '2.1.4': 'energia', '2.1.5': 'infraestructuras',
    '2.1.6': 'energia', '2.1.7': 'rural', '2.2': 'infraestructuras', '2.3': 'energia', '2.4': 'rural', '2.5': 'rural',
    '2.6': 'emergencias', '2.7': 'rural', '2.8': 'administracion', '2.9': 'rural', '2.10': 'energia', '2.11': 'rural',
    '2.12': 'infraestructuras', '2.13': 'exterior', '2.14': 'innovacion', '2.15': 'fiscalidad', '2.16': 'rural',
    '2.17': 'energia', '2.18': 'educacion', '2.19': 'exterior',
    '3.1.1': 'social', '3.1.2': 'energia', '3.1.3': 'social',
    '3.2.1': 'sanidad', '3.2.2': 'sanidad', '3.2.3': 'sanidad', '3.2.4': 'sanidad', '3.2.5': 'sanidad',
    '3.2.6': 'sanidad', '3.2.7': 'sanidad', '3.2.8': 'sanidad', '3.2.9': 'exterior', '3.2.10': 'sanidad',
    '3.3.1.1': 'educacion', '3.3.1.2': 'educacion', '3.3.1.3': 'educacion', '3.3.1.4': 'identidad',
    '3.3.1.5': 'educacion', '3.3.1.6': 'identidad', '3.4': 'identidad', '3.4.1': 'identidad',
    '3.5.1': 'empleo', '3.5.1.1': 'familia', '3.5.1.2': 'empleo', '3.5.1.3': 'empleo', '3.5.1.4': 'empleo',
    '3.5.1.5': 'innovacion', '3.5.1.6': 'innovacion', '3.5.1.7': 'rural', '3.5.1.8': 'empleo', '3.5.1.9': 'empleo',
    '3.6.1': 'vivienda', '3.6.2': 'vivienda', '3.6.3': 'vivienda',
    '3.7': 'fiscalidad', '3.8': 'innovacion', '3.9': 'fiscalidad',
    '3.10.1': 'justicia', '3.10.2': 'democracia', '3.10.2.1': 'democracia', '3.10.2.2': 'democracia',
    '3.10.3': 'democracia', '3.10.4': 'democracia', '3.10.5': 'democracia', '3.10.5.1': 'social',
    '3.10.6': 'democracia', '3.10.7': 'seguridad', '3.11': 'democracia',
    '3.12.1': 'seguridad', '3.12.2': 'social', '3.12.3': 'social', '3.12.4': 'social', '3.12.5': 'inmigracion', '3.12.6': 'seguridad',
}

CODE_RE = re.compile(r'^(\d+\.\d+(?:\.\d+)*)\.?\s*(.*)$')


def fix_ligatures(text: str, font: str = '') -> str:
    # Reparar «;» interno = ti, «garanba» / «cuanba» / «cienbﬁ» = garantía / cuantía / científi
    text = re.sub(r'(?<=[a-zA-Záéíóúñ]);(?=[a-zA-Záéíóúñ])', 'ti', text)
    text = re.sub(r'(?i)(garan|cuan)b(a|as)', r'\1tí\2', text)
    text = re.sub(r'(?i)cienb(?:ﬁ|fi)', 'científi', text)
    text = re.sub(r'(?<=[a-záéíóúñü])A', 'ti', text)
    text = re.sub(r'(?<=[a-záéíóúñü])N', 'ti', text)
    text = re.sub(r'\bN(emp|en|err|gres|ovierc|po|rad|ro|tul|v[ao]|zaci)', r'ti\1', text)
    return text


def norm_code(c: str) -> str:
    return '.'.join(str(int(p)) for p in c.split('.'))


def parse_index(doc):
    entries = {}
    order = []
    cur = None
    for p in range(1, 6):
        for b in doc[p].get_text('dict')['blocks']:
            for l in b.get('lines', []):
                raw = ''.join(fix_ligatures(s['text'], s['font']) for s in l['spans']).strip()
                s = re.sub(r'\s*P[aá]g\.?\s*\d+\s*$', '', raw).strip()
                if not s or s == 'ÍNDICE' or s.isdigit():
                    continue
                m = re.match(r'^(\d+(?:\.\d+)*)\.?\s+(.*)$', s)
                if m:
                    code = norm_code(m.group(1))
                    # Corregir el salto tipográfico del índice 1.1.9.1..3 -> 1.1.8.1..3
                    if code in ('1.1.9.1', '1.1.9.2', '1.1.9.3'):
                        code = '1.1.8.' + code.split('.')[-1]
                    cur = code
                    entries[code] = m.group(2).strip()
                    order.append(code)
                elif cur is not None:
                    entries[cur] = (entries[cur] + ' ' + s).strip()
    return order, {k: re.sub(r'\s+', ' ', v).strip().rstrip('.') for k, v in entries.items()}


def parse(pdf_path: Path):
    doc = fitz.open(pdf_path)
    assert len(doc) == 92, f'Esperadas 92 páginas, hay {len(doc)}'
    order, idx_titles = parse_index(doc)

    # Presentación (pp. 8-9)
    pres_piezas = []
    for p in (7, 8):
        for b in doc[p].get_text('dict')['blocks']:
            for l in b.get('lines', []):
                t = ''.join(fix_ligatures(s['text'], s['font']) for s in l['spans']).strip()
                if t and not re.fullmatch(r'\d+', t):
                    pres_piezas.append(t)
    presentacion = unir(pres_piezas)

    items = {}
    cur_code = None

    for pno in range(10, 93):
        pg = doc[pno - 1]
        lines = []
        for b in pg.get_text('dict')['blocks']:
            for l in b.get('lines', []):
                sp = l['spans'][0]
                t = ''.join(fix_ligatures(s['text'], s['font']) for s in l['spans']).replace('\xa0', ' ').strip()
                y = l['bbox'][1]
                if t and y < 785:
                    lines.append((y, l['bbox'][0], t, sp['font'], sp['size'], sp['color']))
        lines.sort()
        in_heading = False
        for y, x, t, font, sz, color in lines:
            if re.fullmatch(r'\d{1,2}', t) and y > 760:
                continue
            m = CODE_RE.match(t)
            is_head_font = ('Bold' in font or 'Black' in font or sz >= 11.5) and x < 120
            if m and is_head_font:
                c = norm_code(m.group(1))
                if c in idx_titles and c not in items:
                    cur_code = c
                    items[c] = {'pagina': pno, 'piezas': [], 'titulo_extra': [m.group(2).strip()]}
                    in_heading = True
                    continue
            if in_heading and ('Bold' in font or 'Black' in font or sz >= 11.5) and x < 120 and cur_code:
                joined_tit = re.sub(r'\s+', ' ', ' '.join(items[cur_code]['titulo_extra'])).strip()
                if len(joined_tit) < len(idx_titles[cur_code]):
                    items[cur_code]['titulo_extra'].append(t)
                    continue
            in_heading = False
            if cur_code is not None:
                items[cur_code]['piezas'].append(t)

    bloques = [{'id': i, 'titulo': t, 'lema': l, 'cita': '', 'intro': '',
                'pagina': items.get(f'{i}.1', {'pagina': 10})['pagina']}
               for i, (_, t, l) in enumerate(BLOQUES, 1)]
    secciones = []
    medidas_raw = []

    sec_codes = [c for c in order if c.count('.') == 1]
    for sc in sec_codes:
        b_id = int(sc.split('.')[0])
        sec_title = frase_titulo(idx_titles[sc])
        sec_page = items.get(sc, {}).get('pagina') or next((items[c]['pagina'] for c in order if c.startswith(sc + '.') and c in items), 10)
        children = [c for c in order if c.startswith(sc + '.')]
        sec_body = unir(items[sc]['piezas']) if sc in items else ''
        secciones.append({
            'id': sc, 'bloque': b_id, 'titulo': sec_title, 'tituloFrase': sec_title,
            'intro': sec_body if children else '', 'pagina': sec_page, 'subapartados': [],
        })
        if not children:
            if not sec_body:
                continue
            medidas_raw.append({
                'bloque': b_id, 'seccion': sc, 'pagina': sec_page,
                'titulo': sec_title, 'texto': sec_body,
                'completo': f'{sec_title}. {sec_body}',
                'categoria': CATEGORIA_CODIGO.get(sc, 'rural'),
            })
        else:
            # Si un nodo padre con hijos también es una propuesta con texto propio y está en CATEGORIA_CODIGO o sin sub-texto
            for ch in children:
                if ch not in items or not unir(items[ch]['piezas']):
                    continue
                ch_body = unir(items[ch]['piezas'])
                ch_title = idx_titles[ch]
                medidas_raw.append({
                    'bloque': b_id, 'seccion': sc, 'pagina': items[ch]['pagina'],
                    'titulo': ch_title, 'texto': ch_body,
                    'completo': f'{ch_title}. {ch_body}',
                    'categoria': CATEGORIA_CODIGO.get(ch, CATEGORIA_CODIGO.get(sc, 'rural')),
                })

    return construir_programa(
        pid='pacma',
        partido='Partido Animalista Contra el Maltrato Animal',
        siglas='PACMA',
        comunidad='Comunitat Valenciana',
        color='#a5be1e',
        color_claro='#e8f0bf',
        programa='Programa electoral 2019 · Corts Valencianes',
        subtitulo='Programa de PACMA para las elecciones a las Corts Valencianes del 28 de abril de 2019',
        elecciones='Elecciones a las Corts Valencianes · 28 de abril de 2019',
        pdf='/programas/pacma-programa-corts-2019.pdf',
        fuente_pdf='https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/corts_valencianes/2019/pacma.pdf',
        paginas=92,
        fecha_pdf='2019-04-01',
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
            'El texto se extrae del PDF del programa de PACMA para las Corts Valencianes 2019 (/programas/pacma-programa-corts-2019.pdf), '
            f'corrigiendo la codificación de ligaduras de la fuente. Los tres compromisos son los bloques y cada apartado final cuenta como una propuesta ({len(medidas_raw)} en total).'
        ),
        deroga={
            'Ley Orgánica de Protección de la Seguridad Ciudadana': 'Ley de Seguridad Ciudadana (2015)',
        },
        extra_territorios=['Comunidad Valenciana'],
    )


if __name__ == '__main__':
    data = parse(Path(sys.argv[1]))
    guardar_json(Path(sys.argv[2]), data)
