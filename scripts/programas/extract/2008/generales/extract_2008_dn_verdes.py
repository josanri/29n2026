"""Extrae DN 2008 y Los Verdes 2008 (Elecciones generales 9M 2008, PDFs de GVA Argos).

Uso: uv run --no-project --with pymupdf python scripts/programas/extract_2008_dn_verdes.py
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


def extract_dn_2008():
    pdf = ROOT / 'public/2008/generales/programas/dn-programa-9m-2008.pdf'
    out = ROOT / 'src/data/2008/generales/programas/dn.json'
    doc = fitz.open(pdf)
    paginas = len(doc)

    # Presentación: Doce principios (p4-5) + Introducción general (p7-10)
    pres_parts = []
    for pno in [3, 4, 6, 7, 8, 9]:
        lines = [
            l.strip() for l in doc[pno].get_text().splitlines()
            if l.strip() and not re.fullmatch(r'\d{1,2}', l.strip())
        ]
        pres_parts.append(unir(lines))
    pres_text = '\n\n'.join(pres_parts)

    titulo_defs = [
        (1, 11, 'Identidad nacional', 'identidad'),
        (2, 18, 'La democracia', 'democracia'),
        (3, 22, 'Economía y sociedad', 'empleo'),
        (4, 31, 'Crisis espiritual y ética comunitaria', 'identidad'),
        (5, 34, 'Ecología', 'energia'),
        (6, 38, 'Relaciones internacionales', 'exterior'),
        (7, 43, 'Justicia y orden público', 'justicia'),
        (8, 46, 'Familia y demografía', 'familia'),
        (9, 50, 'Educación', 'educacion'),
        (10, 53, 'Inmigración masiva', 'inmigracion'),
    ]

    # Extraer líneas con dict (para distinguir viñetas SymbolMT '•' de '-' o 'o' sub-viñetas)
    def page_lines(pno):
        out_lines = []
        for b in doc[pno].get_text('dict')['blocks']:
            for l in b.get('lines', []):
                spans = sorted(l['spans'], key=lambda sp: sp['bbox'][0])
                raw_txt = ''.join(sp['text'] for sp in spans)
                raw_stripped = raw_txt.replace('\xa0', ' ').lstrip(' ')
                is_bullet = raw_stripped.startswith(('\x1f', '•'))
                txt = raw_stripped.strip()
                if not txt or re.fullmatch(r'\d{1,2}', txt):
                    continue
                first_font = spans[0]['font']
                out_lines.append({
                    'p': pno + 1,
                    'y0': l['bbox'][1],
                    'x0': l['bbox'][0],
                    'font': first_font,
                    'sz': spans[0]['size'],
                    'is_bullet': is_bullet,
                    'txt': txt,
                })
        out_lines.sort(key=lambda r: (round(r['y0'], 1), round(r['x0'], 1)))
        return out_lines

    bloques = []
    secciones = []
    medidas_raw = []

    # 1. Procesar Títulos 1..10 (páginas 11..57)
    for idx, (bid, start_p, btit, dcat) in enumerate(titulo_defs):
        end_p = titulo_defs[idx + 1][1] if idx + 1 < len(titulo_defs) else 58
        bloques.append({'id': bid, 'titulo': btit, 'lema': '', 'cita': '', 'intro': '', 'pagina': start_p})
        sid = f'{bid}.1'
        secciones.append({
            'id': sid,
            'bloque': bid,
            'titulo': btit,
            'tituloFrase': btit,
            'intro': '',
            'pagina': start_p,
            'subapartados': [],
        })

        lines = []
        for pno in range(start_p - 1, end_p - 1):
            lines.extend(page_lines(pno))

        # Localizar inicio de propuestas (excepto en Título 1 y 3 donde hay viñetas intercaladas por subapartados)
        intro_lines = []
        cur_pieces = []
        cur_page = start_p
        in_prop = False

        def flush_tit():
            nonlocal in_prop
            if cur_pieces:
                completo = unir(cur_pieces)
                completo = re.sub(r'^(?:[•\x1f]\s*|\d{1,2}\.\s+)', '', completo).strip()
                if completo and len(completo) > 12:
                    medidas_raw.append({
                        'bloque': bid,
                        'seccion': sid,
                        'pagina': cur_page,
                        'subapartado': None,
                        'completo': completo,
                        'default_cat': dcat,
                    })
                cur_pieces.clear()

        in_prop_section = False
        for k, ln in enumerate(lines):
            t = ln['txt']
            # Saltar título de bloque al inicio
            if k < 3 and (ln['sz'] >= 18 or re.match(rf'^{bid}\s+', t)):
                continue
            if re.match(r'^(?:II|//)\.\s*Propuestas?', t, re.I) or re.match(r'^II\s+Propuestas', t, re.I):
                in_prop_section = True
                continue
            if t in ('Proponemos:', 'Exigimos:'):
                in_prop_section = True
                continue

            if ln['is_bullet']:
                flush_tit()
                in_prop_section = True
                cur_page = ln['p']
                rest = t.lstrip('•\x1f ').strip()
                if rest:
                    cur_pieces.append(rest)
                continue

            # Título 10 numera sus propuestas 1..13 bajo II. Propuesta Programáticas
            if bid == 10 and in_prop_section and re.match(r'^\d{1,2}\.\s+[A-ZÁÉÍÓÚÑ]', t):
                flush_tit()
                cur_page = ln['p']
                cur_pieces.append(t)
                continue

            # Título 1 puntos 1..5 con "Exigimos:" / "Proponemos:" antes de viñetas
            if not cur_pieces and not in_prop_section:
                intro_lines.append(t)
            elif cur_pieces:
                # Si es un sub-punto a), b) o - dentro de la viñeta, incluirlo; si es encabezado nuevo tipo "5. La reivindicación..." o "De cara a las familias", cerrar viñeta
                if re.match(r'^[2-5]\.\s+[A-ZÁÉÍÓÚÑ]', t) and bid in (1, 3) and 'Bold' in ln['font']:
                    flush_tit()
                    intro_lines.append(t)
                elif t in ('De cara a las familias y a los españoles en general',):
                    flush_tit()
                else:
                    cur_pieces.append(t)
            else:
                intro_lines.append(t)
        flush_tit()
        if intro_lines:
            bloques[-1]['intro'] = unir(intro_lines[:18]) if len(intro_lines) > 18 else unir(intro_lines)

    # 2. Bloque 11: Resoluciones y medidas anexas (Conflicto con Marruecos p58-59 + 58 medidas inmigración p62-69)
    bloques.append({
        'id': 11,
        'titulo': 'Resoluciones y medidas complementarias',
        'lema': '',
        'cita': '',
        'intro': '',
        'pagina': 58,
    })

    # 11.1 Conflicto con Marruecos (p59 Propuestas Programáticas)
    secciones.append({
        'id': '11.1',
        'bloque': 11,
        'titulo': 'Resolución sobre el conflicto con Marruecos',
        'tituloFrase': 'Resolución sobre el conflicto con Marruecos',
        'intro': '',
        'pagina': 58,
        'subapartados': [],
    })
    p59_lines = page_lines(58)
    in_marr = False
    cur_pieces = []
    for ln in p59_lines:
        t = ln['txt']
        if 'Propuesta Programáticas' in t:
            in_marr = True
            continue
        if not in_marr:
            continue
        if ln['is_bullet']:
            if cur_pieces:
                medidas_raw.append({
                    'bloque': 11, 'seccion': '11.1', 'pagina': 59, 'subapartado': None,
                    'completo': unir(cur_pieces), 'default_cat': 'exterior',
                })
                cur_pieces.clear()
            rest = t.lstrip('•\x1f ').strip()
            if rest:
                cur_pieces.append(rest)
        elif cur_pieces:
            cur_pieces.append(t)
    if cur_pieces:
        medidas_raw.append({
            'bloque': 11, 'seccion': '11.1', 'pagina': 59, 'subapartado': None,
            'completo': unir(cur_pieces), 'default_cat': 'exterior',
        })

    # 11.2 58 medidas para contener la inmigración (intro p62, medidas p63-69)
    intro_58 = [
        ln['txt'] for ln in page_lines(61)
        if '58 MEDIDAS' not in ln['txt'] and 'DESACTIVAR EL EFECTO' not in ln['txt'] and ln['txt'] != 'INTRODUCCIÓN'
    ]
    secciones.append({
        'id': '11.2',
        'bloque': 11,
        'titulo': '58 medidas para contener la inmigración y desactivar el efecto llamada',
        'tituloFrase': '58 medidas para contener la inmigración y desactivar el efecto llamada',
        'intro': unir(intro_58),
        'pagina': 62,
        'subapartados': [],
    })
    cur_pieces = []
    cur_p = 63
    in_58_item = False
    for pno in range(62, paginas):
        for ln in page_lines(pno):
            t = ln['txt']
            if '58 MEDIDAS PARA CONTENER' in t or 'DESACTIVAR EL EFECTO LLAMADA' in t:
                continue
            # Cabeceras temáticas en mayúsculas
            if t.isupper() and len(t) > 10 and not re.match(r'^\d+\.', t):
                continue
            # Línea de cierre al final de la p69 ("1.- Necesidad de abordar...")
            if re.match(r'^[1-5]\.-', t):
                break
            m_num = re.match(r'^(\d{1,2})\.\s*(.*)$', t)
            if m_num and 1 <= int(m_num.group(1)) <= 58:
                if cur_pieces:
                    medidas_raw.append({
                        'bloque': 11, 'seccion': '11.2', 'pagina': cur_p, 'subapartado': None,
                        'completo': unir(cur_pieces), 'default_cat': 'inmigracion',
                    })
                    cur_pieces.clear()
                cur_p = ln['p']
                in_58_item = True
                if m_num.group(2):
                    cur_pieces.append(m_num.group(2))
            elif in_58_item:
                cur_pieces.append(t)
    if cur_pieces:
        medidas_raw.append({
            'bloque': 11, 'seccion': '11.2', 'pagina': cur_p, 'subapartado': None,
            'completo': unir(cur_pieces), 'default_cat': 'inmigracion',
        })

    data = construir_programa(
        pid='dn',
        partido='Democracia Nacional',
        siglas='DN',
        resultados=['x-d-n'],
        color='#334155',
        color_claro='#cbd5e1',
        programa='Documentos ideológicos y programáticos',
        subtitulo='Programa electoral de Democracia Nacional para las elecciones generales del 9 de marzo de 2008',
        elecciones='Elecciones generales · 9 de marzo de 2008',
        pdf='/programas/dn-programa-9m-2008.pdf',
        fuente_pdf='https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/dn2008.pdf',
        paginas=paginas,
        fecha_pdf='2008-03-01',
        unidad_medida='medida',
        unidad_medidas='medidas',
        presentacion_titulo='Doce principios ideológicos fundamentales e introducción general',
        presentacion_texto=pres_text,
        observaciones=[
            'Procede del archivo de programas electorales de la Generalitat Valenciana (Argos).',
            'Se extraen las propuestas programáticas de los diez Títulos del programa, la resolución sobre el conflicto con Marruecos y las 58 medidas sobre inmigración.',
            'Los resúmenes de las páginas 60 y 61 («Tu Nación, tus Derechos: 10 propuestas básicas» y «Diez medidas contra la inmigración masiva») sintetizan propuestas ya incluidas en los Títulos y no se duplican.',
        ],
        nota_metodo=(
            'Se extraen las {n} medidas de los diez Títulos programáticos y los anexos de resolución (Conflicto con '
            'Marruecos y 58 medidas de inmigración) del PDF conservado por la Generalitat Valenciana (Argos, {pdf}).'
        ),
        bloques=bloques,
        secciones=secciones,
        medidas_raw=medidas_raw,
        cifras=[
            {
                'valor': '3 años',
                'unidad': 'de estancia mínima',
                'texto': 'Plazo mínimo previo para solicitar reagrupación familiar',
                'contexto': 'se cumplan los 3 años',
            },
        ],
    )
    guardar_json(out, data)


def extract_verdes_2008():
    pdf = ROOT / 'public/2008/generales/programas/verdes-programa-9m-2008.pdf'
    out = ROOT / 'src/data/2008/generales/programas/verdes.json'
    doc = fitz.open(pdf)
    paginas = len(doc)

    # Páginas 14-16: Introducción
    intro_lines = []
    for pno in (13, 14, 15):
        for raw in doc[pno].get_text().splitlines():
            s = raw.replace('\xa0', ' ').strip()
            if not s or s in ('Programa Electoral', 'Los Verdes', 'INTRODUCCIÓN') or re.fullmatch(r'-\s*\d+\s*-', s):
                continue
            intro_lines.append(s)
    pres_text = unir(intro_lines)

    chap_cats = {
        1: ('Políticas contra la contaminación y el cambio climático', 'energia'),
        2: ('Política económica verde', 'innovacion'),
        3: ('Políticas de consumo', 'energia'),
        4: ('Políticas de la vida y la biodiversidad', 'rural'),
        5: ('Políticas de urbanismo', 'vivienda'),
        6: ('Políticas de la accesibilidad', 'infraestructuras'),
        7: ('Políticas de la basura', 'energia'),
        8: ('Políticas sociales', 'social'),
        9: ('Políticas de la democracia', 'democracia'),
        10: ('Políticas de la cultura', 'identidad'),
        11: ('Políticas de protección de los animales', 'rural'),
        12: ('Políticas de la educación', 'educacion'),
        13: ('Políticas de la salud', 'sanidad'),
        14: ('Políticas internacionales: cooperación y desarrollo', 'exterior'),
        15: ('Políticas de Europa', 'exterior'),
        16: ('Políticas de la inmigración', 'inmigracion'),
        17: ('Políticas de la ciencia y tecnología', 'innovacion'),
    }
    roman_map = {
        'I': 1, 'II': 2, 'III': 3, 'IV': 4, 'V': 5, 'VI': 6, 'VII': 7, 'VIII': 8, 'IX': 9,
        'X': 10, 'XI': 11, 'XII': 12, 'XIII': 13, 'XIV': 14, 'XV': 15, 'XVI': 16, 'XVII': 17,
    }

    # Extraer líneas de p17..146 limpiando nbsp y cabeceras/pies
    lines = []
    for pno in range(16, paginas):
        page_lines = []
        for b in doc[pno].get_text('dict')['blocks']:
            for l in b.get('lines', []):
                spans = sorted(l['spans'], key=lambda sp: sp['bbox'][0])
                txt = ''.join(sp['text'] for sp in spans).replace('\xa0', ' ').strip()
                if not txt:
                    continue
                if txt in ('Programa Electoral', 'Los Verdes') or re.fullmatch(r'-\s*\d+\s*-', txt):
                    continue
                page_lines.append({
                    'p': pno + 1,
                    'y0': l['bbox'][1],
                    'x0': l['bbox'][0],
                    'font': spans[0]['font'],
                    'sz': spans[0]['size'],
                    'txt': txt,
                })
        page_lines.sort(key=lambda r: (round(r['y0'], 1), round(r['x0'], 1)))
        lines.extend(page_lines)

    bloques = []
    secciones = []
    medidas_raw = []

    cur_bid = None
    cur_sid = None
    cur_sub_idx = None
    sec_counts = {}
    in_prop = False
    cur_pieces = []
    cur_page = 17
    cur_dcat = 'energia'
    seen_blocks = set()

    def flush():
        if cur_sid and cur_pieces:
            completo = unir(cur_pieces)
            completo = re.sub(r'^(?:\d{1,2}\s*[\-‐‑–]\s*|[\-‐‑–•]\s*)', '', completo).strip()
            # Evitar limpiar "6-Retirar..." sin espacio -> re.sub ya lo cubre
            completo = re.sub(r'^\d{1,2}\s*[\-‐‑–]\s*', '', completo).strip()
            if completo and len(completo) > 12:
                medidas_raw.append({
                    'bloque': cur_bid,
                    'seccion': cur_sid,
                    'pagina': cur_page,
                    'subapartado': cur_sub_idx,
                    'completo': completo,
                    'default_cat': cur_dcat,
                })
            cur_pieces.clear()

    i = 0
    while i < len(lines):
        ln = lines[i]
        t = ln['txt']
        is_bold = 'Bold' in ln['font'] or ln['sz'] >= 13.0

        # Capítulo romano I..XVII (sz >= 13)
        m_rom = re.match(r'^([IVX]+)\.\s+(.+)$', t)
        if m_rom and m_rom.group(1) in roman_map and (ln['sz'] >= 13.0 or is_bold):
            flush()
            cur_bid = roman_map[m_rom.group(1)]
            btit, cur_dcat = chap_cats[cur_bid]
            # Saltar posibles líneas de continuación del título del capítulo en sz >= 13
            while i + 1 < len(lines) and lines[i + 1]['sz'] >= 13.0 and lines[i + 1]['p'] == ln['p'] and not re.match(r'^\d+\.', lines[i + 1]['txt']):
                i += 1
            if cur_bid not in seen_blocks:
                seen_blocks.add(cur_bid)
                bloques.append({'id': cur_bid, 'titulo': btit, 'lema': '', 'cita': '', 'intro': '', 'pagina': ln['p']})
            cur_sid = None
            cur_sub_idx = None
            in_prop = False
            i += 1
            continue

        # Subapartado 3+ niveles (1.1.1, 2.4.1, 2.4.1.1, 5.8.1, etc.)
        m_sub = re.match(r'^(\d+\.\d+\.\d+(?:\.\d+)?)\s+(.+)$', t)
        if m_sub and cur_sid is not None and (is_bold or ln['sz'] >= 10.5):
            flush()
            parts = [m_sub.group(2)]
            while (
                i + 1 < len(lines)
                and lines[i + 1]['p'] == ln['p']
                and ('Bold' in lines[i + 1]['font'] or lines[i + 1]['sz'] >= 13.0)
                and not re.match(r'^(?:\d+\.|Proponemos)', lines[i + 1]['txt'])
            ):
                i += 1
                parts.append(lines[i]['txt'])
            sub_tit = limpiar(' '.join(parts)).rstrip('.:')
            secciones[-1]['subapartados'].append({'titulo': sub_tit, 'intro': ''})
            cur_sub_idx = len(secciones[-1]['subapartados']) - 1
            in_prop = 'Medidas' in sub_tit or 'actuaciones' in sub_tit
            i += 1
            continue

        # Sección 2 niveles (1.1, 1.2, ..., 17.2)
        m_sec = re.match(r'^(\d{1,2}\.\d{1,2})\s+(.+)$', t)
        if m_sec and cur_bid is not None and m_sec.group(1).startswith(f'{cur_bid}.') and (is_bold or ln['sz'] >= 10.5):
            flush()
            parts = [m_sec.group(2)]
            while (
                i + 1 < len(lines)
                and lines[i + 1]['p'] == ln['p']
                and ('Bold' in lines[i + 1]['font'] or lines[i + 1]['sz'] >= 13.0)
                and not re.match(r'^(?:\d+\.|Proponemos)', lines[i + 1]['txt'])
            ):
                i += 1
                parts.append(lines[i]['txt'])
            stit = limpiar(' '.join(parts)).rstrip('.:')
            sec_counts[cur_bid] = sec_counts.get(cur_bid, 0) + 1
            cur_sid = f'{cur_bid}.{sec_counts[cur_bid]}'
            cur_sub_idx = None
            in_prop = False
            secciones.append({
                'id': cur_sid,
                'bloque': cur_bid,
                'titulo': stit,
                'tituloFrase': stit,
                'intro': '',
                'pagina': ln['p'],
                'subapartados': [],
            })
            i += 1
            continue

        if re.match(r'^Proponemos\s*:?$', t, re.I):
            flush()
            in_prop = True
            i += 1
            continue

        # Propuesta numerada "1-", "2-", ... o "1. Texto" (también "6- 6-Retirar...")
        m_item = re.match(r'^(\d{1,2})\s*(?:[\-‐‑–]|\.(?=\s+[A-ZÁÉÍÓÚÑ¡¿]))\s*(.+)$', t)
        if m_item and cur_sid is not None and not re.match(r'^\d{4}\s*[\-‐‑–]', t):
            flush()
            cur_page = ln['p']
            in_prop = True
            cur_pieces.append(m_item.group(2))
            i += 1
            continue

        # Viñeta con guion "-" dentro de sección de propuestas (si no estamos ya dentro de una propuesta numerada con sub-letras)
        if re.match(r'^[\-‐‑–•]\s+[A-ZÁÉÍÓÚÑ¡¿]', t) and cur_sid is not None and (in_prop or not cur_pieces):
            flush()
            cur_page = ln['p']
            in_prop = True
            cur_pieces.append(re.sub(r'^[\-‐‑–•]\s*', '', t))
            i += 1
            continue

        if cur_pieces:
            cur_pieces.append(t)
        elif cur_sid is not None:
            if cur_sub_idx is not None and secciones[-1]['subapartados']:
                sub = secciones[-1]['subapartados'][cur_sub_idx]
                sub['intro'] = unir([sub['intro'], t]) if sub['intro'] else limpiar(t)
            elif secciones:
                secciones[-1]['intro'] = unir([secciones[-1]['intro'], t]) if secciones[-1]['intro'] else limpiar(t)
        elif cur_bid is not None and bloques:
            bloques[-1]['intro'] = unir([bloques[-1]['intro'], t]) if bloques[-1]['intro'] else limpiar(t)
        i += 1
    flush()

    # Verificar que no haya secciones vacías; si alguna no tuvo viñetas/números, usar su intro como medida
    used_secs = {m['seccion'] for m in medidas_raw}
    for s in secciones:
        if s['id'] not in used_secs:
            txt = s['intro'] or s['titulo']
            medidas_raw.append({
                'bloque': s['bloque'],
                'seccion': s['id'],
                'pagina': s['pagina'],
                'subapartado': None,
                'completo': txt,
                'default_cat': chap_cats[s['bloque']][1],
            })
            s['intro'] = ''
    sec_order = {s['id']: idx for idx, s in enumerate(secciones)}
    medidas_raw.sort(key=lambda m: (sec_order[m['seccion']], m['pagina']))

    bloques.sort(key=lambda b: b['id'])

    data = construir_programa(
        pid='verdes',
        partido='Los Verdes',
        siglas='VERDES',
        resultados=['x-verdes'],
        color='#16a34a',
        color_claro='#dcfce7',
        programa='Tu futuro, tú decides',
        subtitulo='Programa electoral de Los Verdes para las elecciones generales del 9 de marzo de 2008',
        elecciones='Elecciones generales · 9 de marzo de 2008',
        pdf='/programas/verdes-programa-9m-2008.pdf',
        fuente_pdf='https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/verdes2008.pdf',
        paginas=paginas,
        fecha_pdf='2008-03-01',
        unidad_medida='propuesta',
        unidad_medidas='propuestas',
        presentacion_titulo='Introducción',
        presentacion_texto=pres_text,
        observaciones=[
            'Procede del archivo de programas electorales de la Generalitat Valenciana (Argos).',
            'El programa incorpora el «Programa Por la Tierra» de organizaciones ecologistas (WWF/Adena, SEO/BirdLife, Greenpeace, Ecologistas en Acción y Amigos de la Tierra) y lo desarrolla en diecisiete capítulos.',
        ],
        nota_metodo=(
            'Se extraen las {n} propuestas de los diecisiete capítulos del PDF conservado por la Generalitat '
            'Valenciana (Argos, {pdf}), conservando sus secciones y subapartados.'
        ),
        bloques=bloques,
        secciones=secciones,
        medidas_raw=medidas_raw,
        cifras=[
            {
                'valor': '1,5 %',
                'unidad': 'del PIB',
                'texto': 'Aumento de los Fondos de Cohesión para la Europa ampliada',
                'contexto': 'al 1,5 % del PIB',
            },
        ],
    )
    guardar_json(out, data)


if __name__ == '__main__':
    extract_dn_2008()
    extract_verdes_2008()
