"""Extrae PAR 2000 y CHA 2000 (Elecciones generales 12M 2000, PDFs de GVA Argos).

Uso: uv run --no-project --with pymupdf python scripts/programas/extract_2000_par_cha.py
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


def extract_par_2000():
    pdf = ROOT / 'public/2000/generales/programas/par-programa-12m-2000.pdf'
    out = ROOT / 'src/data/2000/generales/programas/par.json'
    doc = fitz.open(pdf)
    paginas = len(doc)

    block_titles = {
        1: 'Por un poder aragonés',
        2: 'Modernización económica',
        3: 'Desarrollo y medio natural',
        4: 'Políticas sociales y de salud',
    }
    section_cats = {
        '1.1': 'territorio',
        '1.2': 'administracion',
        '1.3': 'identidad',
        '1.4': 'exterior',
        '2.1': 'infraestructuras',
        '2.2': 'infraestructuras',
        '2.3': 'innovacion',
        '2.4': 'rural',
        '2.5': 'empleo',
        '2.6': 'innovacion',
        '3.1': 'infraestructuras',
        '3.2': 'energia',
        '3.3': 'rural',
        '4.1': 'sanidad',
        '4.2': 'vivienda',
        '4.3': 'social',
        '4.4': 'democracia',
        '4.5': 'identidad',
    }

    bloques = []
    secciones = []
    medidas_raw = []
    cur_bid = None
    cur_sid = None
    cur_pieces = []
    cur_page = 3

    def flush():
        if cur_sid and cur_pieces:
            medidas_raw.append({
                'bloque': cur_bid,
                'seccion': cur_sid,
                'pagina': cur_page,
                'subapartado': None,
                'completo': unir(cur_pieces),
                'default_cat': section_cats.get(cur_sid, 'territorio'),
            })
            cur_pieces.clear()

    # Cuerpo propositivo: páginas 3 a 11 (hasta «5. LOS INCUMPLIMIENTOS DEL PP CON ARAGON»)
    stop = False
    for pno in range(2, 11):
        if stop:
            break
        lines = doc[pno].get_text().splitlines()
        i = 0
        while i < len(lines):
            s = lines[i].strip()
            if not s:
                i += 1
                continue
            if re.match(r'^5\.?\s*$', s) or 'LOS INCUMPLIMIENTOS DEL PP' in s:
                flush()
                stop = True
                break
            m_blk = re.match(r'^([1-4])\.\s+([A-ZÁÉÍÓÚÑ].+)$', s)
            if m_blk:
                flush()
                bid = int(m_blk.group(1))
                cur_bid = bid
                bloques.append({
                    'id': bid,
                    'titulo': block_titles[bid],
                    'lema': '',
                    'cita': '',
                    'intro': '',
                    'pagina': pno + 1,
                })
                i += 1
                continue
            m_sec = re.match(r'^([1-4]\.\d+)\.?\s+(.+)$', s)
            if m_sec:
                flush()
                sid = m_sec.group(1)
                cur_sid = sid
                cur_bid = int(sid.split('.')[0])
                tit = limpiar(m_sec.group(2)).rstrip('.')
                secciones.append({
                    'id': sid,
                    'bloque': cur_bid,
                    'titulo': tit,
                    'tituloFrase': tit,
                    'intro': '',
                    'pagina': pno + 1,
                    'subapartados': [],
                })
                i += 1
                continue
            if s.startswith('•'):
                flush()
                cur_page = pno + 1
                rest = s.lstrip('• ').strip()
                if rest:
                    cur_pieces.append(rest)
                i += 1
                continue
            if cur_pieces or (cur_sid and lines[i - 1].strip() == '•'):
                cur_pieces.append(s)
            i += 1
    flush()

    pres_text = unir([
        'El Partido Aragonés presenta su programa para las elecciones generales de marzo de 2000 en cuatro '
        'bloques de propuestas (Por un poder aragonés, Modernización económica, Desarrollo y medio natural y '
        'Políticas sociales y de salud), seguidos de un quinto apartado de balance crítico sobre los '
        'incumplimientos del PP con Aragón en la legislatura 1996-2000.'
    ])

    data = construir_programa(
        pid='par',
        partido='Partido Aragonés',
        siglas='PAR',
        comunidad='Aragón',
        resultados=['par'],
        color='#facc15',
        color_claro='#fef9c3',
        programa='Programa electoral febrero 2000',
        subtitulo='Programa electoral del Partido Aragonés para las elecciones generales del 12 de marzo de 2000',
        elecciones='Elecciones generales · 12 de marzo de 2000',
        pdf='/programas/par-programa-12m-2000.pdf',
        fuente_pdf='https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/par2000.pdf',
        paginas=paginas,
        fecha_pdf='2000-03-01',
        unidad_medida='propuesta',
        unidad_medidas='propuestas',
        presentacion_titulo='Presentación del programa',
        presentacion_texto=pres_text,
        observaciones=[
            'Procede del archivo de programas electorales de la Generalitat Valenciana (Argos).',
            'Se extraen todas las propuestas con viñeta de los bloques 1 a 4 (páginas 3 a 11). El capítulo 5 («Los incumplimientos del PP con Aragón», páginas 11 a 16) es un balance de legislatura y no se cuenta como propuestas.',
        ],
        nota_metodo=(
            'Se extraen las {n} propuestas de los capítulos 1 a 4 del PDF conservado por la Generalitat Valenciana '
            '(Argos, {pdf}). El capítulo 5 de balance de la legislatura 1996-2000 queda excluido del cómputo.'
        ),
        bloques=bloques,
        secciones=secciones,
        medidas_raw=medidas_raw,
        extra_territorios=['Aragón'],
        cifras=[
            {
                'valor': '200.000 millones',
                'unidad': 'de pesetas hasta 2004',
                'texto': 'Inversión mínima en los embalses del Pacto del Agua',
                'contexto': '200.000 millones de pesetas',
            },
        ],
        plazos=[
            {
                'prueba': '200.000 millones de pesetas',
                'plazo': 'Hasta 2004',
                'texto': 'Inversión mínima en los embalses del Pacto del Agua',
            },
            {
                'prueba': 'autovía Somport-Sagunto quede finalizada',
                'plazo': 'En 2004',
                'texto': 'Finalización de todos los tramos aragoneses de la autovía Somport-Sagunto',
            },
            {
                'prueba': 'Cinturones de Ronda de Zaragoza',
                'plazo': 'Antes de 2002',
                'texto': 'Finalización de los Cinturones de Ronda de Zaragoza',
            },
        ],
        orden_plazos=['Antes de 2002', 'En 2004', 'Hasta 2004'],
    )
    guardar_json(out, data)


def extract_cha_2000():
    pdf = ROOT / 'public/2000/generales/programas/cha-programa-12m-2000.pdf'
    out = ROOT / 'src/data/2000/generales/programas/cha.json'
    doc = fitz.open(pdf)
    paginas = len(doc)

    block_defs = [
        (1, 'Por el pleno autogobierno, hacia el estado federal'),
        (2, 'Por el pleno empleo'),
        (3, 'Por un desarrollo equilibrado y sostenible'),
        (4, 'Por la defensa y mejora de los derechos sociales'),
    ]
    section_cats = {
        'Construir el federalismo desde la soberanía': 'territorio',
        'Pleno autogobierno para Aragón': 'territorio',
        'Autonomía financiera y corresponsabilidad fiscal': 'fiscalidad',
        'Regeneración democrática': 'democracia',
        'Por una Europa de los pueblos y de los ciudadanos': 'exterior',
        'Un compromiso con la paz y la solidaridad': 'defensa',
        'El empleo, lo primero': 'empleo',
        'Reactivar Aragón': 'innovacion',
        'Desarrollo sostenible': 'energia',
        'Vertebrar el territorio': 'infraestructuras',
        'Un pacto por el medio rural': 'rural',
        'Por un uso racional del agua': 'infraestructuras',
        'Por una gestión integral y transparente del medio ambiente': 'energia',
        'Por una educación pública de calidad': 'educacion',
        'Por una sanidad pública de todos': 'sanidad',
        'El derecho a la vivienda': 'vivienda',
        'El derecho a vivir dignamente': 'social',
        'Igualdad y pluralidad sexual': 'social',
        'Una cultura plural y universal': 'identidad',
        'Deporte para todos': 'identidad',
        'En defensa de los consumidores': 'innovacion',
    }

    # Extraer líneas con tamaño de fuente de páginas 2..19 (p20 es contraportada GVA Argos)
    lines = []
    for pno in range(1, paginas - 1):
        for b in doc[pno].get_text('dict')['blocks']:
            for l in b.get('lines', []):
                spans = sorted(l['spans'], key=lambda s: s['bbox'][0])
                txt = ''.join(s['text'] for s in spans).strip()
                if not txt:
                    continue
                if txt in ('CHUNTA ARAGONESISTA', 'Programa Electoral para las Generales 2000') or re.fullmatch(r'\d{1,2}', txt):
                    continue
                lines.append({
                    'p': pno + 1,
                    'y0': l['bbox'][1],
                    'x0': l['bbox'][0],
                    'sz': spans[0]['size'],
                    'font': spans[0]['font'],
                    'txt': txt,
                })

    # Agrupar bloques (sz >= 17), secciones (12.8 <= sz < 17) y viñetas (•)
    bloques = []
    secciones = []
    medidas_raw = []
    intro_b1 = []
    cur_bid = 0
    cur_sid = None
    sec_count_in_block = 0
    cur_pieces = []
    cur_page = 2
    in_bullet = False

    def flush():
        nonlocal in_bullet
        if cur_sid and cur_pieces:
            completo = unir(cur_pieces)
            completo = re.sub(r'^[•\-\s]+', '', completo).strip()
            if completo:
                medidas_raw.append({
                    'bloque': cur_bid,
                    'seccion': cur_sid,
                    'pagina': cur_page,
                    'subapartado': None,
                    'completo': completo,
                    'default_cat': cur_default_cat,
                })
            cur_pieces.clear()
        in_bullet = False

    cur_default_cat = 'territorio'
    i = 0
    while i < len(lines):
        ln = lines[i]
        if ln['sz'] >= 17.0:
            flush()
            # Juntar líneas consecutivas del mismo título de bloque en la misma página
            parts = [ln['txt']]
            while i + 1 < len(lines) and lines[i + 1]['sz'] >= 17.0 and lines[i + 1]['p'] == ln['p']:
                i += 1
                parts.append(lines[i]['txt'])
            cur_bid += 1
            sec_count_in_block = 0
            cur_sid = None
            tit = frase_titulo(' '.join(parts))
            bloques.append({'id': cur_bid, 'titulo': tit, 'lema': '', 'cita': '', 'intro': '', 'pagina': ln['p']})
            i += 1
            continue

        if 12.8 <= ln['sz'] < 17.0 and not ln['txt'].startswith('•'):
            flush()
            parts = [ln['txt']]
            while (
                i + 1 < len(lines)
                and 12.8 <= lines[i + 1]['sz'] < 17.0
                and lines[i + 1]['p'] == ln['p']
                and not lines[i + 1]['txt'].startswith('•')
            ):
                i += 1
                parts.append(lines[i]['txt'])
            tit = limpiar(' '.join(parts)).rstrip('.')
            sec_count_in_block += 1
            cur_sid = f'{cur_bid}.{sec_count_in_block}'
            cur_default_cat = section_cats.get(tit, 'democracia')
            secciones.append({
                'id': cur_sid,
                'bloque': cur_bid,
                'titulo': tit,
                'tituloFrase': tit,
                'intro': '',
                'pagina': ln['p'],
                'subapartados': [],
            })
            i += 1
            continue

        if cur_sid is None and cur_bid == 1:
            intro_b1.append(ln['txt'])
            i += 1
            continue

        if ln['txt'].startswith('•'):
            flush()
            cur_page = ln['p']
            in_bullet = True
            rest = ln['txt'].lstrip('• ').strip()
            if rest:
                cur_pieces.append(rest)
            i += 1
            continue

        if cur_sid is not None:
            if in_bullet:
                cur_pieces.append(ln['txt'])
            elif secciones and ln['txt']:
                # Texto introductorio de sección antes de la primera viñeta
                secciones[-1]['intro'] = unir([secciones[-1]['intro'], ln['txt']]) if secciones[-1]['intro'] else limpiar(ln['txt'])
        i += 1
    flush()

    pres_text = unir(intro_b1)
    if bloques:
        bloques[0]['intro'] = pres_text

    data = construir_programa(
        pid='cha',
        partido='Chunta Aragonesista',
        siglas='CHA',
        comunidad='Aragón',
        resultados=['cha'],
        color='#e11d48',
        color_claro='#ffe4e6',
        programa='Por el pleno autogobierno, hacia el estado federal',
        subtitulo='Programa electoral de Chunta Aragonesista para las elecciones generales del 12 de marzo de 2000',
        elecciones='Elecciones generales · 12 de marzo de 2000',
        pdf='/programas/cha-programa-12m-2000.pdf',
        fuente_pdf='https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/cha2000.pdf',
        paginas=paginas,
        fecha_pdf='2000-03-01',
        unidad_medida='propuesta',
        unidad_medidas='propuestas',
        presentacion_titulo='Por el pleno autogobierno, hacia el estado federal',
        presentacion_texto=pres_text,
        observaciones=[
            'Procede del archivo de programas electorales de la Generalitat Valenciana (Argos).',
            'Cada viñeta bajo los cuatro bloques temáticos y veintiuna secciones constituye una propuesta.',
        ],
        nota_metodo=(
            'Se extraen las {n} propuestas del PDF conservado por la Generalitat Valenciana (Argos, {pdf}), '
            'organizadas en cuatro grandes bloques y veintiuna secciones.'
        ),
        bloques=bloques,
        secciones=secciones,
        medidas_raw=medidas_raw,
        extra_territorios=['Aragón'],
        cifras=[
            {
                'valor': '50 %',
                'unidad': 'reducción del límite',
                'texto': 'Recorte del límite máximo de gastos electorales',
                'contexto': 'reducir en un 50% el límite máximo de gastos electorales',
            },
            {
                'valor': '0,7 %',
                'unidad': 'del PIB',
                'texto': 'Ayuda oficial al desarrollo',
                'contexto': '0,7% del PIB para los fondos de ayuda al desarrollo',
            },
            {
                'valor': '35',
                'unidad': 'horas semanales',
                'texto': 'Jornada laboral máxima por ley',
                'contexto': 'Reducir por ley la jornada laboral a las 35 horas semanales',
            },
            {
                'valor': '100 %',
                'unidad': 'pensión de viudedad',
                'texto': 'Equiparación de la pensión de viudedad cuando no existan otros ingresos',
                'contexto': 'pensión de viudedad al 100%',
            },
        ],
    )
    guardar_json(out, data)


if __name__ == '__main__':
    extract_par_2000()
    extract_cha_2000()
