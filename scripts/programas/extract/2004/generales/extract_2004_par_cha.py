"""Extrae PAR 2004 y CHA 2004 (Elecciones generales 14M 2004, PDFs de GVA Argos).

Uso: uv run --no-project --with pymupdf python scripts/programas/extract_2004_par_cha.py
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
from pathlib import Path

import fitz
from gva_common import construir_programa, frase_titulo, guardar_json, limpiar, unir

ROOT = Path(__file__).resolve().parents[5]


def extract_par_2004():
    pdf = ROOT / 'public/2004/generales/programas/par-programa-14m-2004.pdf'
    out = ROOT / 'src/data/2004/generales/programas/par.json'
    doc = fitz.open(pdf)
    paginas = len(doc)

    # Páginas 4-5: presentación (principios iniciales)
    pres_lines = []
    for pno in (3, 4):
        for raw in doc[pno].get_text().splitlines():
            s = raw.strip()
            if s:
                pres_lines.append(s)

    sec_cats_b1 = {
        '1.1': 'empleo',
        '1.2': 'infraestructuras',
        '1.3': 'rural',
        '1.4': 'social',
        '1.5': 'innovacion',
        '1.6': 'territorio',
        '1.7': 'democracia',
        '1.8': 'fiscalidad',
        '1.9': 'territorio',
        '1.10': 'infraestructuras',
        '1.11': 'innovacion',
        '1.12': 'rural',
    }
    sec_cats_b2 = {
        '2.1': 'territorio',
        '2.2': 'innovacion',
        '2.3': 'rural',
        '2.4': 'social',
        '2.5': 'energia',
    }
    sub_cats_b2 = {
        ('2.1', 0): 'territorio',
        ('2.1', 1): 'fiscalidad',
        ('2.1', 2): 'democracia',
        ('2.1', 3): 'exterior',
        ('2.1', 4): 'territorio',
        ('2.1', 5): 'administracion',
        ('2.2', 0): 'infraestructuras',
        ('2.2', 1): 'empleo',
        ('2.2', 2): 'innovacion',
        ('2.2', 3): 'innovacion',
        ('2.2', 4): 'innovacion',
        ('2.2', 5): 'innovacion',
        ('2.2', 6): 'rural',
        ('2.3', 0): 'rural',
        ('2.3', 1): 'infraestructuras',
        ('2.3', 2): 'inmigracion',
        ('2.3', 3): 'familia',
        ('2.3', 4): 'social',
        ('2.3', 5): 'social',
        ('2.3', 6): 'familia',
        ('2.4', 0): 'educacion',
        ('2.4', 1): 'sanidad',
        ('2.4', 2): 'vivienda',
        ('2.4', 3): 'social',
        ('2.4', 4): 'identidad',
        ('2.4', 5): 'seguridad',
        ('2.5', 0): 'energia',
        ('2.5', 1): 'rural',
        ('2.5', 2): 'infraestructuras',
        ('2.5', 3): 'energia',
        ('2.5', 4): 'rural',
    }

    # Extraer líneas con fuente/tamaño de páginas 9 a 66 (p67 es contraportada GVA)
    lines = []
    for pno in range(8, 66):
        page_lines = []
        for b in doc[pno].get_text('dict')['blocks']:
            for l in b.get('lines', []):
                spans = sorted(l['spans'], key=lambda sp: sp['bbox'][0])
                txt = ''.join(sp['text'] for sp in spans).strip()
                if not txt or txt in ('PAR', 'Partido', 'Aragonés') or re.fullmatch(r'\d{1,2}', txt):
                    continue
                page_lines.append({
                    'p': pno + 1,
                    'y0': l['bbox'][1],
                    'font': spans[0]['font'],
                    'sz': spans[0]['size'],
                    'txt': txt,
                })
        page_lines.sort(key=lambda r: r['y0'])
        lines.extend(page_lines)

    bloques = [
        {'id': 1, 'titulo': 'Nuestras prioridades para Aragón', 'lema': '', 'cita': '', 'intro': '', 'pagina': 9},
        {'id': 2, 'titulo': 'Nuestros compromisos con los aragoneses', 'lema': '', 'cita': '', 'intro': '', 'pagina': 33},
    ]
    secciones = []
    medidas_raw = []

    cur_bid = 1
    cur_sid = None
    cur_sub_idx = None
    cur_pieces = []
    cur_page = 9
    in_bullet = False

    def flush():
        nonlocal in_bullet
        if cur_sid and cur_pieces:
            completo = unir(cur_pieces)
            completo = re.sub(r'^[•\s]+', '', completo).strip()
            if completo:
                if cur_bid == 1:
                    dcat = sec_cats_b1.get(cur_sid, 'territorio')
                else:
                    dcat = sub_cats_b2.get((cur_sid, cur_sub_idx), sec_cats_b2.get(cur_sid, 'territorio'))
                medidas_raw.append({
                    'bloque': cur_bid,
                    'seccion': cur_sid,
                    'pagina': cur_page,
                    'subapartado': cur_sub_idx,
                    'completo': completo,
                    'default_cat': dcat,
                })
            cur_pieces.clear()
        in_bullet = False

    i = 0
    while i < len(lines):
        ln = lines[i]
        is_demi = 'Demi' in ln['font'] or 'Bold' in ln['font']

        # Cabecera principal de bloque
        if ln['sz'] >= 11.5 and ('Nuestras prioridades' in ln['txt'] or 'Nuestros compromisos' in ln['txt'] or 'con los aragoneses' in ln['txt']):
            flush()
            if 'Nuestros compromisos' in ln['txt']:
                cur_bid = 2
                cur_sid = None
                cur_sub_idx = None
            i += 1
            continue

        # Cabecera de sección 1.x o 2.x (Demi ~9pt o texto 1.1..2.5)
        m_sec = re.match(r'^([12]\.\d+)\.\s*(.*)$', ln['txt'])
        if m_sec and (is_demi or ln['sz'] >= 8.8):
            flush()
            sid = m_sec.group(1)
            cur_bid = int(sid.split('.')[0])
            cur_sid = sid
            cur_sub_idx = None
            parts = [m_sec.group(2)] if m_sec.group(2) else []
            while i + 1 < len(lines) and ('Demi' in lines[i + 1]['font'] or 'Bold' in lines[i + 1]['font']) and lines[i + 1]['p'] == ln['p'] and lines[i + 1]['sz'] >= 8.8:
                if re.match(r'^1\.\s+', lines[i + 1]['txt']):
                    break
                i += 1
                parts.append(lines[i]['txt'])
            tit = frase_titulo(' '.join(parts))
            tit = re.sub(r'\baragón\b', 'Aragón', tit)
            tit = re.sub(r'\bespaña\b', 'España', tit)
            tit = re.sub(r'\bconstitución\b', 'Constitución', tit)
            tit = re.sub(r'\bestado\b', 'Estado', tit)
            secciones.append({
                'id': sid,
                'bloque': cur_bid,
                'titulo': tit,
                'tituloFrase': tit,
                'intro': '',
                'pagina': ln['p'],
                'subapartados': [],
            })
            i += 1
            continue

        # Subapartados dentro del bloque 2 (Demi >= 8.9pt, pág >= 33)
        if cur_bid == 2 and cur_sid is not None and is_demi and ln['sz'] >= 8.9 and not ln['txt'].startswith('•'):
            flush()
            parts = [ln['txt']]
            while i + 1 < len(lines) and 'Demi' in lines[i + 1]['font'] and lines[i + 1]['sz'] >= 8.9 and lines[i + 1]['p'] == ln['p'] and not lines[i + 1]['txt'].startswith('•'):
                i += 1
                parts.append(lines[i]['txt'])
            sub_raw = limpiar(' '.join(parts))
            sub_tit = re.sub(r'^\d+\.\s*', '', sub_raw).strip()
            secciones[-1]['subapartados'].append({'titulo': sub_tit, 'intro': ''})
            cur_sub_idx = len(secciones[-1]['subapartados']) - 1
            i += 1
            continue

        # Viñeta de propuesta
        if ln['txt'].startswith('•'):
            flush()
            cur_page = ln['p']
            in_bullet = True
            rest = ln['txt'].lstrip('• ').strip()
            if rest:
                cur_pieces.append(rest)
            i += 1
            continue

        # Texto de continuación o intro
        if in_bullet:
            cur_pieces.append(ln['txt'])
        elif cur_sid is not None:
            # Saltar líneas introductorias repetitivas tipo "Desde las Cortes Generales, el PAR trabajará para"
            if cur_sub_idx is not None and secciones[-1]['subapartados']:
                sub = secciones[-1]['subapartados'][cur_sub_idx]
                sub['intro'] = unir([sub['intro'], ln['txt']]) if sub['intro'] else limpiar(ln['txt'])
            elif secciones:
                if cur_sid == '1.1' and not bloques[0]['intro'] and 'El PAR quiere hacer de Aragón' in ln['txt']:
                    bloques[0]['intro'] = limpiar(ln['txt'])
                elif not secciones[-1]['intro'] and cur_bid == 1 and 'El PAR quiere' in ln['txt']:
                    bloques[0]['intro'] = unir([bloques[0]['intro'], ln['txt']]) if bloques[0]['intro'] else limpiar(ln['txt'])
                else:
                    secciones[-1]['intro'] = unir([secciones[-1]['intro'], ln['txt']]) if secciones[-1]['intro'] else limpiar(ln['txt'])
        i += 1
    flush()

    data = construir_programa(
        pid='par',
        partido='Partido Aragonés',
        siglas='PAR',
        comunidad='Aragón',
        resultados=['par'],
        color='#facc15',
        color_claro='#fef9c3',
        programa='Tenemos mucho que hablar',
        subtitulo='Programa electoral del Partido Aragonés para las elecciones generales del 14 de marzo de 2004',
        elecciones='Elecciones generales · 14 de marzo de 2004',
        pdf='/programas/par-programa-14m-2004.pdf',
        fuente_pdf='https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/par2004.pdf',
        paginas=paginas,
        fecha_pdf='2004-03-01',
        unidad_medida='propuesta',
        unidad_medidas='propuestas',
        presentacion_titulo='Programa para las Elecciones Generales · Marzo 2004',
        presentacion_texto=unir(pres_lines),
        observaciones=[
            'Procede del archivo de programas electorales de la Generalitat Valenciana (Argos).',
            'Recoge las propuestas con viñeta de los dos bloques del programa: Prioridades (1.1–1.12) y Compromisos sectoriales (2.1–2.5, organizados en subapartados).',
        ],
        nota_metodo=(
            'Se extraen las {n} propuestas de los dos bloques del PDF conservado por la Generalitat Valenciana '
            '(Argos, {pdf}). En el bloque 2 se mantiene la estructura en subapartados del índice.'
        ),
        bloques=bloques,
        secciones=secciones,
        medidas_raw=medidas_raw,
        extra_territorios=['Aragón'],
        cifras=[
            {
                'valor': '40 %',
                'unidad': 'del PIB',
                'texto': 'Mantener el gasto público en torno al 40 % del PIB',
                'contexto': 'mantener el gasto público en el 40 % del PIB',
            },
            {
                'valor': '0,7 %',
                'unidad': 'del PIB',
                'texto': 'Ayuda oficial al desarrollo',
                'contexto': '0,7 % del PIB en ayuda',
            },
        ] if False else [
            {
                'valor': '40 %',
                'unidad': 'del PIB',
                'texto': 'Mantener el gasto público en el 40 % del PIB',
                'contexto': 'mantener el gasto público en el 40 % del PIB',
            },
        ],
    )
    guardar_json(out, data)


def extract_cha_2004():
    pdf = ROOT / 'public/2004/generales/programas/cha-programa-14m-2004.pdf'
    out = ROOT / 'src/data/2004/generales/programas/cha.json'
    doc = fitz.open(pdf)
    paginas = len(doc)

    # Capítulos 1..18 con su bloque agrupador (4 grandes bloques temáticos) y categoría por defecto
    chapters = [
        (1, 'Autogobierno', 1, 'territorio'),
        (2, 'Administraciones públicas', 1, 'administracion'),
        (3, 'Sociedad de la información', 3, 'innovacion'),
        (4, 'Ordenación del territorio', 2, 'infraestructuras'),
        (5, 'Política hidrológica', 2, 'infraestructuras'),
        (6, 'Medioambiente', 2, 'energia'),
        (7, 'Economía', 3, 'fiscalidad'),
        (8, 'Empleo', 3, 'empleo'),
        (9, 'Agricultura', 3, 'rural'),
        (10, 'Educación', 4, 'educacion'),
        (11, 'Sanidad', 4, 'sanidad'),
        (12, 'Política social', 4, 'social'),
        (13, 'Cultura', 4, 'identidad'),
        (14, 'Deporte', 4, 'identidad'),
        (15, 'Turismo', 3, 'innovacion'),
        (16, 'Juventud', 4, 'familia'),
        (17, 'No discriminación', 4, 'social'),
        (18, 'Solidaridad', 4, 'exterior'),
    ]
    bloques_meta = [
        (1, 'Autogobierno y administraciones públicas'),
        (2, 'Territorio, agua y medioambiente'),
        (3, 'Economía, empleo, agricultura y turismo'),
        (4, 'Educación, sanidad, políticas sociales y solidaridad'),
    ]

    # Extraer líneas de páginas 2..45 (p46 es contraportada GVA)
    raw_lines = []
    for pno in range(1, paginas - 1):
        for b in doc[pno].get_text('dict')['blocks']:
            for l in b.get('lines', []):
                spans = sorted(l['spans'], key=lambda sp: sp['bbox'][0])
                txt = ''.join(sp['text'] for sp in spans).strip()
                if not txt:
                    continue
                if ('CHUNTA ARAGONESISTA' in txt or 'Conde de Aranda' in txt
                        or 'sedenacional@chunta.com' in txt or txt == 'www.chunta.com'
                        or re.fullmatch(r'\d{1,2}', txt)):
                    continue
                first_font = spans[0]['font']
                first_txt = spans[0]['text'].strip()
                is_bullet_font = (
                    'Symbol' in first_font or 'Wingdings' in first_font
                    or (first_txt == '?' and ('Bold' not in first_font))
                )
                raw_lines.append({
                    'p': pno + 1,
                    'y0': l['bbox'][1],
                    'x0': l['bbox'][0],
                    'font': first_font,
                    'sz': spans[0]['size'],
                    'is_q_bullet': is_bullet_font and first_txt.startswith('?'),
                    'txt': txt,
                })

    # Localizar el inicio de cada uno de los 18 capítulos en orden
    chap_starts = []
    expected_num = 1
    i = 0
    while i < len(raw_lines) and expected_num <= 18:
        ln = raw_lines[i]
        # Caso A: "1.-" solo y título en la línea siguiente
        if re.fullmatch(rf'{expected_num}\.-', ln['txt']):
            chap_starts.append((expected_num, i, ln['p']))
            expected_num += 1
            i += 2
            continue
        # Caso B: "10.- EDUCACIÓN" en una línea
        if re.match(rf'^{expected_num}\.-\s+[A-ZÁÉÍÓÚÑ]', ln['txt']):
            chap_starts.append((expected_num, i, ln['p']))
            expected_num += 1
            i += 1
            continue
        i += 1
    assert len(chap_starts) == 18, f'Encontrados {len(chap_starts)} capítulos en CHA 2004: {chap_starts}'

    bloques = []
    secciones = []
    medidas_raw = []
    sec_counts = {1: 0, 2: 0, 3: 0, 4: 0}

    for idx, (cnum, start_i, start_p) in enumerate(chap_starts):
        end_i = chap_starts[idx + 1][1] if idx + 1 < len(chap_starts) else len(raw_lines)
        _, chap_title, bid, dcat = chapters[cnum - 1]
        sec_counts[bid] += 1
        sid = f'{bid}.{sec_counts[bid]}'
        if not any(b['id'] == bid for b in bloques):
            btit = dict(bloques_meta)[bid]
            bloques.append({'id': bid, 'titulo': btit, 'lema': '', 'cita': '', 'intro': '', 'pagina': start_p})

        # Saltar la cabecera del capítulo ("N.-" + título)
        body_start = start_i + 1
        if re.fullmatch(rf'{cnum}\.-', raw_lines[start_i]['txt']):
            body_start = start_i + 2

        chunk = raw_lines[body_start:end_i]
        secciones.append({
            'id': sid,
            'bloque': bid,
            'titulo': chap_title,
            'tituloFrase': chap_title,
            'intro': '',
            'pagina': start_p,
            'subapartados': [],
        })

        # Clasificar líneas del capítulo: detectar si usa numeración N.M., N.-, N., o viñetas (? / • / -)
        has_nm = any(re.match(r'^\d{1,2}\.\d{1,2}(?!\d)\.?(?:\s|$)', l['txt']) for l in chunk)
        has_q_or_dash = any(
            l['is_q_bullet'] or l['txt'].startswith('•') or l['txt'] == '-'
            or re.match(r'^(?:,\s*)?-\s*[A-ZÁÉÍÓÚÑ¡¿%]', l['txt'])
            for l in chunk
        )
        has_num_dot = any(re.match(r'^\d{1,2}(?:º\.-|\.-|\.(?:\s|$))', l['txt']) for l in chunk)

        intro_parts = []
        items = []  # lista de (pagina, [lineas])
        cur_item = None
        cur_p = start_p

        def flush_item():
            nonlocal cur_item
            if cur_item is not None:
                completo = unir(cur_item)
                completo = re.sub(r'^(?:\d{1,2}\.\d{1,2}(?!\d)\.?\s*|\d{1,2}º?\.-\s*|\d{1,2}\.\s+|[•?\-]\s*)', '', completo).strip()
                if completo and len(completo) > 15:
                    items.append((cur_p, completo))
                cur_item = None

        for k, ln in enumerate(chunk):
            t = ln['txt']
            # Ignorar sub-cabeceras cortas en mayúsculas tipo "PROPUESTAS", "POR UN...", "1.1 FINANCIACIÓN..."
            if (re.match(r'^\d+\.\d+\s+[A-ZÁÉÍÓÚÑ]{3,}', t)
                    or t in ('PROPUESTAS', 'CHA propone', 'Nuestras propuestas, entre otras, son:',
                             'De esta manera proponemos:', 'Para conseguir todo esto proponemos:',
                             'Desde Chunta Aragonesista proponemos:')
                    or (t.isupper() and len(t) < 75 and not t.startswith('-'))):
                flush_item()
                continue

            is_new = False
            if (ln['is_q_bullet'] or t.startswith('•') or t == '-'
                    or re.match(r'^(?:,\s*)?-\s*[A-ZÁÉÍÓÚÑ¡¿%]', t)):
                is_new = True
                if ln['is_q_bullet']:
                    t = t.lstrip('? ').strip()
                elif t == '-':
                    t = ''
                elif t.startswith(', -'):
                    t = t[3:].strip()
            elif has_nm and re.match(r'^\d{1,2}\.\d{1,2}(?!\d)\.?(?:\s|$)', t):
                is_new = True
            elif not has_nm and has_num_dot and re.match(r'^\d{1,2}(?:º\.-|\.-|\.(?:\s|$))', t):
                is_new = True
            elif not has_q_or_dash and not has_nm and not has_num_dot:
                # Capítulos en párrafos (p. ej. 9 Agricultura, 11 Sanidad, 15 Turismo, 18 Solidaridad)
                prev = chunk[k - 1] if k > 0 else None
                gap = (ln['y0'] - prev['y0']) if (prev and prev['p'] == ln['p']) else 99
                if cur_item is None or gap > 16 or (prev and prev['p'] != ln['p'] and prev['txt'].endswith('.')):
                    is_new = True

            if is_new:
                flush_item()
                cur_p = ln['p']
                cur_item = [t] if t else []
            elif cur_item is not None:
                cur_item.append(t)
            else:
                intro_parts.append(t)

        flush_item()

        # En capítulos en párrafos sin viñetas (9, 15, etc.), mover párrafos puramente diagnósticos iniciales si hay >3
        if not has_q_or_dash and not has_nm and not has_num_dot and len(items) > 3:
            while len(items) > 3 and not re.match(
                r'^(Creación|Implant|Foment|Favorec|Elabor|Propon|Garant|Apost|Reform|Desarroll|Potenc|Aument|Constru|Equipar|Defender|Exigir|Solicit|Retirar|Modific|A este respecto|Para facilitar)',
                items[0][1],
            ):
                intro_parts.append(items.pop(0)[1])

        if intro_parts:
            secciones[-1]['intro'] = unir(intro_parts)

        for pno_item, completo in items:
            medidas_raw.append({
                'bloque': bid,
                'seccion': sid,
                'pagina': pno_item,
                'subapartado': None,
                'completo': completo,
                'default_cat': dcat,
            })

    bloques.sort(key=lambda b: b['id'])

    data = construir_programa(
        pid='cha',
        partido='Chunta Aragonesista',
        siglas='CHA',
        comunidad='Aragón',
        resultados=['cha'],
        color='#e11d48',
        color_claro='#ffe4e6',
        programa='Programa electoral 2004',
        subtitulo='Programa electoral de Chunta Aragonesista para las elecciones generales del 14 de marzo de 2004',
        elecciones='Elecciones generales · 14 de marzo de 2004',
        pdf='/programas/cha-programa-14m-2004.pdf',
        fuente_pdf='https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/cha2004.pdf',
        paginas=paginas,
        fecha_pdf='2004-03-01',
        unidad_medida='propuesta',
        unidad_medidas='propuestas',
        presentacion_titulo='Programa electoral 2004',
        presentacion_texto=(
            'Programa electoral de Chunta Aragonesista para las elecciones generales del 14 de marzo de 2004, '
            'estructurado en dieciocho capítulos sectoriales sobre autogobierno, administraciones públicas, '
            'territorio, agua, medioambiente, economía, empleo, agricultura y derechos sociales.'
        ),
        observaciones=[
            'Procede del archivo de programas electorales de la Generalitat Valenciana (Argos).',
            'Los dieciocho capítulos del documento original (numerados 1 a 18) se agrupan en cuatro bloques temáticos conservando la numeración y el texto de cada propuesta.',
        ],
        nota_metodo=(
            'Se extraen las {n} propuestas de los dieciocho capítulos del PDF conservado por la Generalitat Valenciana '
            '(Argos, {pdf}), agrupadas en cuatro bloques temáticos.'
        ),
        bloques=bloques,
        secciones=secciones,
        medidas_raw=medidas_raw,
        extra_territorios=['Aragón'],
        cifras=[
            {
                'valor': '80 %',
                'unidad': 'pensión de viudedad',
                'texto': 'Elevación de la pensión de viudedad respecto a la base reguladora',
                'contexto': 'elevar las pensiones de viudedad al 80%',
            },
            {
                'valor': '1 %',
                'unidad': 'del presupuesto',
                'texto': 'Presupuesto del Estado destinado a Cooperación al Desarrollo',
                'contexto': '1 % del presupuesto del estado a la Cooperación',
            },
        ],
    )
    guardar_json(out, data)


if __name__ == '__main__':
    extract_par_2004()
    extract_cha_2004()
