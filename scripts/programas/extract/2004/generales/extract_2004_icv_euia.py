"""Extrae ICV-EUiA 2004 (Elecciones generales 14M 2004, PDF de GVA Argos).

Uso: uv run --no-project --with pymupdf python scripts/programas/extract_2004_icv_euia.py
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


def extract_icv_2004():
    pdf = ROOT / 'public/2004/generales/programas/icv-euia-programa-14m-2004.pdf'
    out = ROOT / 'src/data/2004/generales/programas/icv-euia.json'
    doc = fitz.open(pdf)
    paginas = len(doc)

    # Los 28 capítulos del índice agrupados en 5 bloques contiguos
    # (titulo_corto, bloque_id, categoria_por_defecto)
    chapter_meta = [
        ('Ocupació de qualitat, formació, innovació i seguretat en el treball', 1, 'empleo'),
        ('Protegir el medi ambient, garantir el desenvolupament sostenible i la qualitat de vida', 1, 'energia'),
        ('Un món rural viu i sostenible', 1, 'rural'),
        ('Garantir la qualitat i seguretat alimentària', 1, 'rural'),
        ('Per unes polítiques de consum responsable', 1, 'innovacion'),
        ('Feminitzar la societat incorporant la diversitat de valors, desitjos i necessitats de les dones', 2, 'social'),
        ('Per una sanitat de drets i deures', 2, 'sanidad'),
        ('Serveis socials: per la sostenibilitat i solidaritat social', 2, 'social'),
        ('Les polítiques per a l’autonomia personal de les persones amb discapacitats', 2, 'social'),
        ('Garantir els drets i necessitats de la gent gran', 2, 'social'),
        ('L’habitatge, dret social fonamental', 2, 'vivienda'),
        ('L’educació: un dret a l’emancipació personal i al desenvolupament social', 3, 'educacion'),
        ('Per un sistema d’ensenyament superior públic i de recerca de qualitat', 3, 'educacion'),
        ('Dret universal a la cultura, garantia de benestar i cohesió', 3, 'identidad'),
        ('Tecnologies de la informació i la comunicació', 3, 'innovacion'),
        ('Viure en català, dret de ciutadania', 3, 'identidad'),
        ('Per un esport més autònom i més responsable', 3, 'identidad'),
        ('Els i les joves volem igualtat d’oportunitats i igualtat de drets', 3, 'familia'),
        ('Política exterior europea a favor de la pau i de la cooperació', 4, 'exterior'),
        ('Apostem per la radicalitat democràtica i una veritable participació ciutadana', 4, 'democracia'),
        ('Impulsar la pluralitat i la independència dels mitjans de comunicació', 4, 'democracia'),
        ('Polítiques per a gais, lesbianes i homes i dones transsexuals', 4, 'social'),
        ('Per la igualtat de drets dels immigrants i el reconeixement de la diversitat', 4, 'inmigracion'),
        ('La justícia ha de prestar un veritable servei públic a les persones', 5, 'justicia'),
        ('Per una seguretat al servei de la població', 5, 'seguridad'),
        ('Des de Catalunya avancem cap a un estat federal plural', 5, 'territorio'),
        ('Per una administració pública capdavantera en drets laborals i qualitat dels serveis', 5, 'administracion'),
        ('L’Estat espanyol en el marc de la Unió Europea: promoure el diàleg, dins i fora', 5, 'exterior'),
    ]
    bloques_titles = {
        1: 'Treball, medi ambient, món rural i consum',
        2: 'Drets socials, igualtat, sanitat i habitatge',
        3: 'Educació, recerca, cultura, llengua i joventut',
        4: 'Pau, democràcia, mitjans i diversitat',
        5: 'Justícia, seguretat, estat federal i Unió Europea',
    }

    # Extraer líneas con fuente y tamaño de páginas 6..230 (p231 es contraportada GVA)
    lines = []
    for pno in range(5, paginas - 1):
        page_lines = []
        for b in doc[pno].get_text('dict')['blocks']:
            for l in b.get('lines', []):
                spans = sorted(l['spans'], key=lambda sp: sp['bbox'][0])
                txt = ''.join(sp['text'] for sp in spans).strip()
                if not txt:
                    continue
                if txt.startswith('ELECCIONS GENERALS 2004') or re.fullmatch(r'\d{1,3}', txt):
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

    # Detectar capítulos por Arial-BoldMT >= 13.4 pt
    bloques = []
    secciones = []
    medidas_raw = []
    sec_counts = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}

    chap_idx = 0
    cur_bid = None
    cur_sid = None
    cur_dcat = 'empleo'
    cur_sub_idx = None
    cur_pieces = []
    cur_page = 6
    in_bullet = False

    def flush():
        nonlocal in_bullet
        if cur_sid and cur_pieces:
            completo = unir(cur_pieces)
            completo = re.sub(r'^[•\-\s]+', '', completo).strip()
            if completo and len(completo) > 10:
                medidas_raw.append({
                    'bloque': cur_bid,
                    'seccion': cur_sid,
                    'pagina': cur_page,
                    'subapartado': cur_sub_idx,
                    'completo': completo,
                    'default_cat': cur_dcat,
                })
            cur_pieces.clear()
        in_bullet = False

    i = 0
    while i < len(lines):
        ln = lines[i]
        is_bold = 'Bold' in ln['font']

        # Cabecera de capítulo (sz >= 13.4 y Bold)
        if is_bold and ln['sz'] >= 13.4:
            flush()
            parts = [ln['txt']]
            while (
                i + 1 < len(lines)
                and 'Bold' in lines[i + 1]['font']
                and lines[i + 1]['sz'] >= 13.4
                and lines[i + 1]['p'] == ln['p']
            ):
                i += 1
                parts.append(lines[i]['txt'])
            if chap_idx < len(chapter_meta):
                ctit, cur_bid, cur_dcat = chapter_meta[chap_idx]
                chap_idx += 1
            else:
                ctit = frase_titulo(' '.join(parts))
                cur_bid = 5
                cur_dcat = 'exterior'

            sec_counts[cur_bid] += 1
            cur_sid = f'{cur_bid}.{sec_counts[cur_bid]}'
            cur_sub_idx = None
            if not any(b['id'] == cur_bid for b in bloques):
                bloques.append({
                    'id': cur_bid,
                    'titulo': bloques_titles[cur_bid],
                    'lema': '',
                    'cita': '',
                    'intro': '',
                    'pagina': ln['p'],
                })
            secciones.append({
                'id': cur_sid,
                'bloque': cur_bid,
                'titulo': ctit,
                'tituloFrase': ctit,
                'intro': '',
                'pagina': ln['p'],
                'subapartados': [],
            })
            i += 1
            continue

        # Subapartado numerado en Bold (sz >= 10.5 y empieza por "N. " o "N.M. ")
        if cur_sid is not None and is_bold and ln['sz'] >= 10.5 and re.match(r'^\d{1,2}\.\s+[A-Za-zÀ-ÿ\'"«]', ln['txt']):
            flush()
            parts = [ln['txt']]
            while (
                i + 1 < len(lines)
                and 'Bold' in lines[i + 1]['font']
                and 10.5 <= lines[i + 1]['sz'] < 13.4
                and lines[i + 1]['p'] == ln['p']
                and not re.match(r'^\d{1,2}\.\s+', lines[i + 1]['txt'])
                and not lines[i + 1]['txt'].startswith('•')
            ):
                i += 1
                parts.append(lines[i]['txt'])
            sub_tit = re.sub(r'^\d{1,2}\.\s*', '', limpiar(' '.join(parts))).strip().rstrip(':')
            secciones[-1]['subapartados'].append({'titulo': sub_tit, 'intro': ''})
            cur_sub_idx = len(secciones[-1]['subapartados']) - 1
            i += 1
            continue

        # Sub-punto numerado "2.1. Título" en capítulos sin viñetas (p. ej. Discapacitats p99 o Mitjans p177)
        if cur_sid is not None and is_bold and re.match(r'^\d{1,2}\.\d{1,2}\.\s+[A-Za-zÀ-ÿ]', ln['txt']):
            flush()
            cur_page = ln['p']
            in_bullet = True
            cur_pieces.append(re.sub(r'^\d{1,2}\.\d{1,2}\.\s*', '', ln['txt']).strip() + '.')
            i += 1
            continue

        # Viñeta de primer nivel (• o - en x0 < 120)
        if cur_sid is not None and (ln['txt'].startswith('•') or ln['txt'] == '-' or (ln['txt'].startswith('- ') and ln['x0'] < 120)):
            flush()
            cur_page = ln['p']
            in_bullet = True
            rest = ln['txt'].lstrip('•- ').strip()
            if rest:
                cur_pieces.append(rest)
            i += 1
            continue

        # Sub-viñetas "o " dentro de una viñeta • se integran en la misma propuesta
        if cur_sid is not None and in_bullet:
            t = ln['txt']
            if t.startswith('o '):
                cur_pieces.append('— ' + t[2:].strip())
            else:
                cur_pieces.append(t)
        elif cur_sid is not None:
            # Intro de subapartado o de capítulo
            if cur_sub_idx is not None and secciones[-1]['subapartados']:
                sub = secciones[-1]['subapartados'][cur_sub_idx]
                sub['intro'] = unir([sub['intro'], ln['txt']]) if sub['intro'] else limpiar(ln['txt'])
            elif secciones:
                secciones[-1]['intro'] = unir([secciones[-1]['intro'], ln['txt']]) if secciones[-1]['intro'] else limpiar(ln['txt'])
        i += 1
    flush()

    assert chap_idx == 28, f'Esperados 28 capítulos en ICV-EUiA 2004, encontrados {chap_idx}'

    # Si alguna sección quedó sin medidas (por usar prosa en lugar de viñetas •), extraer párrafos de su intro/subapartados
    by_sec = {}
    for m in medidas_raw:
        by_sec.setdefault(m['seccion'], []).append(m)

    extra_meds = []
    for s in secciones:
        if s['id'] not in by_sec:
            if s['subapartados']:
                for sub_i, sub in enumerate(s['subapartados']):
                    txt = sub['intro'] or sub['titulo']
                    extra_meds.append({
                        'bloque': s['bloque'],
                        'seccion': s['id'],
                        'pagina': s['pagina'],
                        'subapartado': sub_i,
                        'completo': f"{sub['titulo']}. {txt}" if sub['intro'] else sub['titulo'],
                        'default_cat': next(c[2] for c in chapter_meta if c[0] == s['titulo']),
                    })
                    sub['intro'] = ''
            elif s['intro']:
                extra_meds.append({
                    'bloque': s['bloque'],
                    'seccion': s['id'],
                    'pagina': s['pagina'],
                    'subapartado': None,
                    'completo': s['intro'],
                    'default_cat': next(c[2] for c in chapter_meta if c[0] == s['titulo']),
                })
                s['intro'] = ''

    if extra_meds:
        medidas_raw.extend(extra_meds)
        sec_order = {s['id']: idx for idx, s in enumerate(secciones)}
        medidas_raw.sort(key=lambda m: (sec_order[m['seccion']], m['pagina'], m['subapartado'] or 0))

    bloques.sort(key=lambda b: b['id'])

    data = construir_programa(
        pid='icv-euia',
        partido='Iniciativa per Catalunya Verds - Esquerra Unida i Alternativa',
        siglas='ICV-EUiA',
        comunidad='Cataluña',
        coalicion=True,
        resultados=[],
        color='#22c55e',
        color_claro='#dcfce7',
        programa='Programa electoral 2004',
        subtitulo='Programa d’ICV-EUiA per a les Eleccions Generals del 14 de març de 2004',
        elecciones='Elecciones generales · 14 de marzo de 2004',
        pdf='/programas/icv-euia-programa-14m-2004.pdf',
        fuente_pdf='https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/icv2004.pdf',
        paginas=paginas,
        fecha_pdf='2004-03-01',
        unidad_medida='proposta',
        unidad_medidas='propostes',
        presentacion_titulo='Programa d’ICV-EUiA per a les Eleccions Generals del 14 de març de 2004',
        presentacion_texto=(
            'Programa electoral en català de la coalició Iniciativa per Catalunya Verds – Esquerra Unida i Alternativa '
            '(ICV-EUiA) per a les eleccions generals del 14 de març de 2004, estructurat en vint-i-vuit capítols '
            'sobre treball, sostenibilitat, serveis públics, drets civils, federalisme plural i política europea.'
        ),
        observaciones=[
            'Procede del archivo de programas electorales de la Generalitat Valenciana (Argos).',
            'Texto en catalán original. Se extraen las propuestas con viñeta de los veintiocho capítulos del índice, manteniendo sus subapartados numerados.',
            'ICV-EUiA concurrió en Cataluña dentro del espacio de Izquierda Unida en las elecciones generales de 2004.',
        ],
        nota_metodo=(
            'Se extraen las {n} propuestas de los veintiocho capítulos del PDF en catalán conservado por la '
            'Generalitat Valenciana (Argos, {pdf}), agrupadas en cinco bloques temáticos.'
        ),
        bloques=bloques,
        secciones=secciones,
        medidas_raw=medidas_raw,
        lang='ca',
        extra_territorios=['Cataluña'],
        cifras=[
            {
                'valor': '35',
                'unidad': 'hores setmanals',
                'texto': 'Jornada laboral per llei de 35 hores setmanals',
                'contexto': 'jornada laboral de 35 hores',
            },
            {
                'valor': '1,2 %',
                'unidad': 'del PIB',
                'texto': 'Pressupost per a polítiques actives d’ocupació',
                'contexto': 'fins a l’1,2% PIB',
            },
        ],
    )
    guardar_json(out, data)


if __name__ == '__main__':
    extract_icv_2004()
