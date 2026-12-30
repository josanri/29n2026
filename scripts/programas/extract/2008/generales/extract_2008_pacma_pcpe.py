"""Extrae PACMA 2008 y PCPE 2008 (Elecciones generales 9M 2008, PDFs de GVA Argos).

Uso: uv run --no-project --with pymupdf python scripts/programas/extract_2008_pacma_pcpe.py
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
from gva_common import construir_programa, guardar_json, unir

ROOT = Path(__file__).resolve().parents[5]


def extract_pacma_2008():
    pdf = ROOT / 'public/2008/generales/programas/pacma-programa-9m-2008.pdf'
    out = ROOT / 'src/data/2008/generales/programas/pacma.json'
    doc = fitz.open(pdf)
    paginas = len(doc)

    bloques_meta = [
        (1, 'Sobre los espectáculos taurinos', 'identidad'),
        (2, 'Sobre las instituciones y normativa', 'justicia'),
        (3, 'Sobre la educación y sensibilización', 'educacion'),
        (4, 'Sobre mejoras para la atención de los animales', 'sanidad'),
        (5, 'Sobre el trato a los animales', 'rural'),
        (6, 'Sobre la experimentación', 'innovacion'),
        (7, 'Sobre la utilización de los animales', 'rural'),
        (8, 'Sobre medidas indirectas en pro de los animales', 'democracia'),
    ]
    cat_by_block = {bid: cat for bid, _, cat in bloques_meta}
    title_by_block = {bid: t for bid, t, _ in bloques_meta}

    bloques = []
    secciones = []
    medidas_raw = []
    cur_bid = None
    cur_pieces = []
    cur_page = 2
    intro_lines = []

    def flush():
        if cur_bid and cur_pieces:
            medidas_raw.append({
                'bloque': cur_bid,
                'seccion': f'{cur_bid}.1',
                'pagina': cur_page,
                'subapartado': None,
                'completo': unir(cur_pieces),
                'default_cat': cat_by_block[cur_bid],
            })
            cur_pieces.clear()

    for pno in range(1, paginas):
        for raw in doc[pno].get_text().splitlines():
            s = raw.strip()
            if not s or s.startswith('Programa político del Partido'):
                continue
            m_sec = re.match(r'^(\d+)\.\s+(.+)$', s)
            if m_sec:
                flush()
                cur_bid = int(m_sec.group(1))
                tit = title_by_block[cur_bid]
                bloques.append({'id': cur_bid, 'titulo': tit, 'lema': '', 'cita': '', 'intro': '', 'pagina': pno + 1})
                secciones.append({
                    'id': f'{cur_bid}.1', 'bloque': cur_bid, 'titulo': tit, 'tituloFrase': tit,
                    'intro': '', 'pagina': pno + 1, 'subapartados': [],
                })
                continue
            if cur_bid is None:
                intro_lines.append(s)
                continue
            if s.startswith('*'):
                flush()
                cur_page = pno + 1
                cur_pieces.append(s.lstrip('* ').strip())
            elif cur_pieces:
                cur_pieces.append(s)
    flush()

    overrides = {
        3: 'rural',
        5: 'administracion',
        9: 'seguridad',
        10: 'administracion',
        11: 'administracion',
        12: 'fiscalidad',
        13: 'administracion',
        14: 'identidad',
        17: 'emergencias',
        18: 'infraestructuras',
        20: 'identidad',
        24: 'rural',
        28: 'justicia',
        29: 'identidad',
        30: 'sanidad',
        31: 'energia',
        32: 'democracia',
    }
    for idx, m in enumerate(medidas_raw, 1):
        if idx in overrides:
            m['categoria'] = overrides[idx]

    data = construir_programa(
        pid='pacma',
        partido='Partido Antitaurino Contra el Maltrato Animal',
        siglas='PACMA',
        resultados=['pacma'],
        color='#a5be1e',
        color_claro='#e8f0bf',
        programa='El partido que defiende los derechos de TODOS los animales',
        subtitulo='Programa electoral de PACMA para las elecciones generales del 9 de marzo de 2008',
        elecciones='Elecciones generales · 9 de marzo de 2008',
        pdf='/programas/pacma-programa-9m-2008.pdf',
        fuente_pdf='https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/PACMA2008.pdf',
        paginas=paginas,
        fecha_pdf='2008-03-01',
        unidad_medida='propuesta',
        unidad_medidas='propuestas',
        presentacion_titulo='Programa político del Partido Antitaurino Contra el Maltrato Animal',
        presentacion_texto=unir(intro_lines),
        observaciones=[
            'Procede del archivo de programas electorales de la Generalitat Valenciana (Argos).',
            'Cada viñeta bajo los ocho apartados numerados del programa constituye una propuesta.',
        ],
        nota_metodo=(
            'Se extraen las {n} propuestas del PDF conservado por la Generalitat Valenciana (Argos, {pdf}). '
            'La taxonomía común no tiene una categoría específica de protección animal, por lo que cada propuesta '
            'se asigna a la categoría más cercana (normativa y sanciones en Justicia; caza, cría y fauna en Campo, '
            'mar y mundo rural; espectáculos taurinos y zoológicos en Lengua, cultura y memoria).'
        ),
        bloques=bloques,
        secciones=secciones,
        medidas_raw=medidas_raw,
        cifras=[
            {
                'valor': '> 2',
                'unidad': 'años de cárcel',
                'texto': 'Pena mínima de prisión por maltrato animal en el Código Penal',
                'contexto': 'penas de cárcel superior a 2 años',
            },
        ],
        deroga={
            'Derogación de la Ley 10/1991': 'Ley 10/1991, de 4 de abril, sobre potestades administrativas en materia de espectáculos taurinos',
        },
    )
    guardar_json(out, data)


def extract_pcpe_2008():
    pdf = ROOT / 'public/2008/generales/programas/pcpe-programa-9m-2008.pdf'
    out = ROOT / 'src/data/2008/generales/programas/pcpe.json'
    doc = fitz.open(pdf)
    paginas = len(doc)

    # Página 2: presentación / manifiesto
    pres_lines = []
    for raw in doc[1].get_text().splitlines():
        s = raw.strip()
        if not s or s in ('.', 'PCPE', 'PARTIDO COMUNISTA DE LOS PUEBLOS DE ESPAÑA'):
            continue
        if s in ('LA ALTERNATIVA', 'UNA POLÍTICA PARA EL PUEBLO Y PARA LA CLASE OBRERA',
                 'EL VOTO COMUNISTA PARA EL PARTIDO COMUNISTA', 'PROGRAMA ELECTORAL',
                 'PARTIDO COMUNISTA DE LOS PUEBLOS DE ESPAÑA.', 'MARZO 2008'):
            continue
        pres_lines.append(s)

    # Páginas 3-6: líneas ordenadas por y0
    all_lines = []
    for pno in range(2, 6):
        page_lines = []
        for b in doc[pno].get_text('dict')['blocks']:
            for l in b.get('lines', []):
                spans = sorted(l['spans'], key=lambda sp: sp['bbox'][0])
                txt = ''.join(sp['text'] for sp in spans).strip()
                if not txt or txt in ('PCPE', 'PARTIDO COMUNISTA DE LOS PUEBLOS DE ESPAÑA'):
                    continue
                sz = spans[0]['size']
                col = spans[0]['color']
                if sz > 30:  # VOTA COMUNISTA gráfico
                    continue
                page_lines.append({
                    'p': pno + 1,
                    'y0': l['bbox'][1],
                    'x0': l['bbox'][0],
                    'x1': l['bbox'][2],
                    'sz': sz,
                    'color': col,
                    'font': spans[0]['font'],
                    'txt': txt,
                })
        page_lines.sort(key=lambda r: (round(r['y0'], 1), round(r['x0'], 1)))
        all_lines.extend(page_lines)

    # Recoger intro de página 3 antes del primer título rojo
    intro_p3 = []
    start_idx = 0
    for idx, ln in enumerate(all_lines):
        if ln['color'] == 0xed1c24 and ln['txt'] != 'VALE LA PENA LUCHAR':
            start_idx = idx
            break
        if ln['txt'] != 'VALE LA PENA LUCHAR':
            intro_p3.append(ln['txt'])

    # Agrupar bloques por encabezados rojos (color == 0xed1c24), uniendo títulos consecutivos en dos líneas
    section_defs = [
        ('Hacia un Proceso Constituyente Republicano', 'democracia'),
        ('República de carácter Confederal', 'territorio'),
        ('Propiedad colectiva de los grandes medios de producción y cambio', 'empleo'),
        ('Por un mundo en paz con justicia y sin explotación. Fin del negocio de la guerra', 'defensa'),
        ('Por una Europa de los trabajadores, trabajadoras y los pueblos', 'exterior'),
        ('Contrapoder Popular', 'democracia'),
        ('Hacia una sociedad de personas libres e iguales', 'social'),
        ('Un mundo con justicia y sin explotación. En equilibrio con la naturaleza', 'energia'),
    ]

    # Mapear cada línea de all_lines[start_idx:] a su encabezado rojo
    blocks = []
    sections = []
    medidas_raw = []

    def match_heading(txt_norm):
        norm = ' '.join(txt_norm.split()).lower()
        if 'trabajadores' in norm and 'pueblos' in norm:
            return 5
        for i, (t, _) in enumerate(section_defs, 1):
            if t.lower()[:28] in norm:
                return i
        return None

    cur_bid = None
    cur_para = []
    cur_para_page = 3
    prev_ln = None

    def flush_para():
        if cur_bid and cur_para:
            completo = unir(cur_para)
            # Evitar párrafos puramente retóricos de cierre si son citas sueltas; conservar todo contenido propositivo
            if len(completo) >= 12:
                medidas_raw.append({
                    'bloque': cur_bid,
                    'seccion': f'{cur_bid}.1',
                    'pagina': cur_para_page,
                    'subapartado': None,
                    'completo': completo,
                    'default_cat': section_defs[cur_bid - 1][1],
                })
            cur_para.clear()

    seen_blocks = set()
    i = start_idx
    while i < len(all_lines):
        ln = all_lines[i]
        if ln['color'] == 0xed1c24:
            flush_para()
            # Juntar si la siguiente línea también es roja y parte del mismo título (en p4 y p6)
            htxt = ln['txt']
            if i + 1 < len(all_lines) and all_lines[i + 1]['color'] == 0xed1c24 and all_lines[i + 1]['p'] == ln['p']:
                nxt = all_lines[i + 1]['txt']
                if match_heading(htxt + ' ' + nxt):
                    htxt = unir([htxt, nxt])
                    i += 1
            bid = match_heading(htxt)
            if bid is not None:
                cur_bid = bid
                if bid not in seen_blocks:
                    seen_blocks.add(bid)
                    tit = section_defs[bid - 1][0]
                    blocks.append({'id': bid, 'titulo': tit, 'lema': '', 'cita': '', 'intro': '', 'pagina': ln['p']})
                    sections.append({
                        'id': f'{bid}.1', 'bloque': bid, 'titulo': tit, 'tituloFrase': tit,
                        'intro': '', 'pagina': ln['p'], 'subapartados': [],
                    })
            prev_ln = None
            i += 1
            continue

        # Cuerpo: detectar inicio de nueva propuesta por cambio de página sin continuación, gap vertical > 16 o línea anterior corta
        new_para = False
        if not cur_para:
            new_para = True
        elif prev_ln is not None:
            if ln['p'] != prev_ln['p']:
                # Si la última línea de la página anterior terminaba en punto o era corta, nueva propuesta
                if prev_ln['x1'] < 500 or prev_ln['txt'].endswith('.'):
                    new_para = True
            else:
                gap = ln['y0'] - prev_ln['y0']
                if gap > 16.5 or prev_ln['x1'] < 495:
                    new_para = True

        if new_para:
            flush_para()
            cur_para_page = ln['p']
        cur_para.append(ln['txt'])
        prev_ln = ln
        i += 1
    flush_para()

    # Corregir pequeños detalles tipográficos del PDF (ej. 'contratadosen', 'Extranjería.No')
    for m in medidas_raw:
        m['completo'] = m['completo'].replace('contratadosen', 'contratados en').replace('Extranjería.No', 'Extranjería. No')

    pcpe_overrides = {
        'Denuncia de todos los convenios': 'sanidad',
        'Jubilación a los 60 años': 'social',
        'Nueva Ley Fiscal': 'fiscalidad',
        'Apoyo a la pequeña y mediana producción': 'innovacion',
        'Reforma agraria': 'rural',
        'Recuperación de la soberanía monetaria': 'fiscalidad',
        'Apuesta decidida por la soberanía energética': 'energia',
        'Prohibición de las empresas de seguridad privadas': 'seguridad',
        'Garantías contra la tortura': 'justicia',
    }
    for m in medidas_raw:
        for needle, cat in pcpe_overrides.items():
            if needle in m['completo']:
                m['categoria'] = cat
                break

    pres_full = unir(pres_lines) + '\n\n' + unir(intro_p3)

    data = construir_programa(
        pid='pcpe',
        partido='Partido Comunista de los Pueblos de España',
        siglas='PCPE',
        resultados=['x-p-c-p-e'],
        color='#dc2626',
        color_claro='#fee2e2',
        programa='Una política para el pueblo y para la clase obrera',
        subtitulo='Programa electoral del PCPE para las elecciones generales del 9 de marzo de 2008',
        elecciones='Elecciones generales · 9 de marzo de 2008',
        pdf='/programas/pcpe-programa-9m-2008.pdf',
        fuente_pdf='https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/pcpe2008.pdf',
        paginas=paginas,
        fecha_pdf='2008-03-01',
        unidad_medida='propuesta',
        unidad_medidas='propuestas',
        presentacion_titulo='La alternativa: una política para el pueblo y para la clase obrera',
        presentacion_texto=pres_full,
        observaciones=[
            'Procede del archivo de programas electorales de la Generalitat Valenciana (Argos).',
            'Cada párrafo programático de los siete ejes temáticos (páginas 3 a 6) se extrae como una propuesta correlativa.',
        ],
        nota_metodo=(
            'Se extraen los {n} apartados y propuestas de los siete bloques programáticos del PDF conservado por la '
            'Generalitat Valenciana (Argos, {pdf}).'
        ),
        bloques=blocks,
        secciones=sections,
        medidas_raw=medidas_raw,
        cifras=[
            {'valor': '35', 'unidad': 'horas/semana', 'texto': 'Jornada laboral máxima', 'contexto': '35 horas semanales'},
            {'valor': '5', 'unidad': 'semanas', 'texto': 'Vacaciones anuales mínimas', 'contexto': 'Cinco semanas de vacaciones'},
            {'valor': '60', 'unidad': 'años', 'texto': 'Edad de jubilación', 'contexto': 'Jubilación a los 60 años'},
            {'valor': '1.000', 'unidad': '€/mes', 'texto': 'Salario mínimo y pensión mínima', 'contexto': 'pensión mínima a 1.000€'},
        ],
        deroga={
            'derogación de la actual Constitución de 1978': 'Constitución española de 1978',
            'Derogación de toda la legislación que ampara la precarización': 'Legislación laboral de precarización',
            'Derogación de la Ley de Partidos': 'Ley Orgánica 6/2002 de Partidos Políticos y Ley Antiterrorista',
        },
    )
    guardar_json(out, data)


if __name__ == '__main__':
    extract_pacma_2008()
    extract_pcpe_2008()
