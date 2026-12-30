"""Extrae CC 2004, EA 2004 y Bloc-Iniciativa-Verds 2008 (generales, PDFs de GVA Argos).

Uso: python scripts/programas/extract_cc_ea_bloc.py
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import json
import re
from pathlib import Path

import pymupdf
from prog_lib import COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias

ROOT = Path(__file__).resolve().parents[4]

GVA_NOISE = re.compile(
    r'^(?:PRESIDÈNCIA DE LA GENERALITAT VALENCIANA|Url:\s*http://|'
    r'UNITAT DE DOCUMENTACI|P\s*R\s*O\s*G\s*R\s*A\s*M\s*A\s*S|'
    r'e\s*l\s*e\s*c\s*t\s*o\s*r\s*a\s*l\s*e\s*s|E\s*L\s*E\s*C\s*C\s*I\s*O\s*N\s*E\s*S|'
    r'^\d{1,3}$)',
    re.I,
)


def clean_text(text: str) -> str:
    text = text.replace('\xad', '').replace('\xa0', ' ')
    lines = []
    for raw in text.splitlines():
        s = raw.strip()
        if not s or GVA_NOISE.match(s) or re.fullmatch(r'\d{1,3}', s):
            continue
        lines.append(s)
    out = []
    for s in lines:
        if out and out[-1].endswith('-') and re.match(r'^[a-záéíóúñàèòç]', s):
            out[-1] = out[-1][:-1] + s
        else:
            out.append(s)
    return re.sub(r'[ \t]+', ' ', ' '.join(out)).strip()


def shorten(text: str, limit: int = 115) -> str:
    clean = re.sub(r'\s+', ' ', text).strip()
    if len(clean) <= limit:
        return clean
    return clean[:limit].rsplit(' ', 1)[0].rstrip(' ,;:.') + '…'


def build_from_markers(pdf_path: Path, start_page: int, block_defs, section_defs, extra_territories):
    """Build blocks, sections, and measures using ordered (page, block_id, title, category) markers."""
    with pymupdf.open(pdf_path) as doc:
        page_count = len(doc)
        pages = [doc[i].get_text() for i in range(page_count)]

    intro_text = ''
    if start_page > 1:
        first_sec_p = section_defs[0][0]
        if first_sec_p > start_page:
            intro_text = clean_text('\n'.join(pages[start_page - 1 : first_sec_p - 1]))

    blocks = [
        {'id': bid, 'titulo': title, 'lema': '', 'cita': '', 'intro': '', 'pagina': pno}
        for bid, pno, title in block_defs
    ]
    sections = []
    measures = []
    sec_counts = {bid: 0 for bid, _, _ in block_defs}

    for idx, (pno, bid, title, cat) in enumerate(section_defs):
        end_p = section_defs[idx + 1][0] if idx + 1 < len(section_defs) else page_count + 1
        # Collect text from pno to end_p - 1 (inclusive if same page as next, take from pno)
        if end_p <= pno:
            raw_chunk = pages[pno - 1]
        else:
            raw_chunk = '\n'.join(pages[pno - 1 : end_p - 1])
        body = clean_text(raw_chunk)
        sec_counts[bid] += 1
        sid = f'{bid}.{sec_counts[bid]}'
        sections.append({
            'id': sid,
            'bloque': bid,
            'titulo': title,
            'tituloFrase': title,
            'intro': '',
            'pagina': pno,
            'subapartados': [],
        })
        measures.append({
            'n': len(measures) + 1,
            'bloque': bid,
            'seccion': sid,
            'pagina': pno,
            'subapartado': None,
            'titulo': shorten(title),
            'tituloFrase': shorten(title),
            'texto': body or title,
            'oculta': False,
            'categoria': cat,
            'deroga': None,
            'cifras': [],
            'plazo': None,
            'colectivos': coincidencias(body, COLECTIVOS),
            'palancas': coincidencias(body, PALANCAS),
            'territorios': list(dict.fromkeys(extra_territories + coincidencias(body, TERRITORIOS))),
        })

    return page_count, intro_text, blocks, sections, measures


def find_page_of(pages, needle, min_page=3):
    norm_needle = re.sub(r'\s+', ' ', needle).lower()
    for i in range(min_page - 1, len(pages)):
        if norm_needle in re.sub(r'\s+', ' ', pages[i]).lower():
            return i + 1
    return None


def extract_cc_2004():
    pdf = ROOT / 'public/2004/generales/programas/cc-programa-14m-2004.pdf'
    out = ROOT / 'src/data/2004/generales/programas/cc.json'
    with pymupdf.open(pdf) as doc:
        pages = [p.get_text() for p in doc]

    raw_sections = [
        (1, 'La reforma del Estatuto de Autonomía de Canarias', 'territorio'),
        (1, 'Una Agencia Tributaria Canaria como garantía de autogobierno', 'fiscalidad'),
        (1, 'Una política exterior propia', 'exterior'),
        (1, 'Consolidación de la cultura democrática', 'democracia'),
        (1, 'Por una Justicia ágil, eficaz y respetada', 'justicia'),
        (1, 'Plan de Seguridad de Canarias', 'seguridad'),
        (1, 'La Inmigración', 'inmigracion'),
        (1, 'canarios en el exterior', 'exterior'),
        (1, 'plataforma de paz', 'defensa'),
        (1, 'Todos contra el terrorismo', 'seguridad'),
        (2, 'Pleno empleo con seguridad', 'empleo'),
        (2, 'Por una vivienda digna', 'vivienda'),
        (2, 'Unas generaciones cada vez mejor formadas', 'educacion'),
        (2, 'Impulso de la investigación', 'innovacion'),
        (2, 'La Cultura, esencia de nuestra identidad', 'identidad'),
        (2, 'Una sanidad de calidad', 'sanidad'),
        (2, 'Seguridad Social', 'social'),
        (2, 'servicios sociales más humanos', 'social'),
        (2, 'políticas de igualdad en favor de la mujer', 'social'),
        (2, 'nuestros mayores', 'social'),
        (2, 'integración de los discapacitados', 'social'),
        (2, 'Jóvenes del siglo XXI', 'familia'),
        (2, 'Atención especial a la infancia', 'familia'),
        (3, 'Internacionalización de la economía canaria', 'innovacion'),
        (3, 'modernización de las infraestructuras', 'infraestructuras'),
        (3, 'Plan de Infraestructuras de Canarias', 'infraestructuras'),
        (3, 'La sociedad de la información', 'innovacion'),
        (3, 'carácter ultraperiférico', 'territorio'),
        (3, 'Objetivo RUP en la Unión Europea', 'exterior'),
        (3, 'Hacienda Pública canaria', 'fiscalidad'),
        (3, 'El sector primario', 'rural'),
        (3, 'nuevas formas de hacer empresa', 'innovacion'),
        (3, 'industria con mayor aporte tecnológico', 'innovacion'),
        (3, 'políticas energéticas para Canarias', 'energia'),
        (3, 'transportes y las comunicaciones', 'infraestructuras'),
        (3, 'telecomunicaciones', 'infraestructuras'),
        (3, 'Potenciar los emprendedores', 'empleo'),
        (3, 'consumidores y usuarios', 'innovacion'),
    ]
    found = []
    cursor = 18
    for bid, title, cat in raw_sections:
        p = find_page_of(pages, title, cursor)
        if p:
            found.append((p, bid, title, cat))
            cursor = p

    blocks_def = [
        (1, found[0][0], 'Por un auténtico Estado plurinacional'),
        (2, next(x[0] for x in found if x[1] == 2), 'Una sociedad del bienestar al alcance de todos'),
        (3, next(x[0] for x in found if x[1] == 3), 'Canarias sostenible, economía y medioambiente bajo un desarrollo común'),
    ]
    page_count, intro, blocks, sections, measures = build_from_markers(pdf, 5, blocks_def, found, ['Canarias'])
    program = {
        'id': 'cc',
        'partido': 'Coalición Canaria',
        'siglas': 'CC',
        'comunidad': 'Canarias',
        'color': '#075985',
        'colorClaro': '#dbeafe',
        'coalicion': False,
        'resultados': ['cc'],
        'vacio': False,
        'programa': 'La Fuerza de Canarias',
        'subtitulo': 'Programa electoral de Coalición Canaria para las elecciones generales del 14 de marzo de 2004',
        'elecciones': 'Elecciones generales · 14 de marzo de 2004',
        'pdf': '/programas/cc-programa-14m-2004.pdf',
        'fuentePdf': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/cc2004.pdf',
        'fuenteNoOficial': True,
        'paginas': page_count,
        'fechaPdf': '2004-03-01',
        'unidadMedida': 'apartado',
        'unidadMedidas': 'apartados',
        'notaMetodo': 'Se agrupan los apartados del índice de los tres bloques principales a partir del PDF conservado por la Generalitat Valenciana (Argos).',
        'presentacion': {'titulo': 'Coalición Canaria y el moderno nacionalismo canario', 'texto': intro},
        'cifras': [], 'plazos': [], 'ordenPlazos': [], 'verbos': [],
        'bloques': blocks, 'secciones': sections, 'medidas': measures,
    }
    out.write_text(json.dumps(program, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'cc-2004: {len(measures)} apartados, {len(blocks)} bloques, {page_count} páginas')


def extract_ea_2004():
    pdf = ROOT / 'public/2004/generales/programas/ea-programa-14m-2004.pdf'
    out = ROOT / 'src/data/2004/generales/programas/ea.json'
    with pymupdf.open(pdf) as doc:
        pages = [p.get_text() for p in doc]

    # Fixed reliable page markers discovered from EA 2004 PDF
    section_defs = [
        (find_page_of(pages, 'PACIFICACIÓN Y NORMALIZACIÓN', 3) or 5, 1, 'Pacificación y normalización política', 'democracia'),
        (find_page_of(pages, 'NUEVO MARCO DE CONVIVENCIA', 6) or 8, 2, 'Hacia un nuevo marco de convivencia', 'territorio'),
        (find_page_of(pages, 'DESARROLLO SOSTENIBLE', 10) or 11, 3, 'Desarrollo sostenible y protección del medio ambiente', 'energia'),
        (15, 4, 'Inserción laboral, empleo y solidaridad', 'empleo'),
        (23, 4, 'Promoción y desarrollo económico', 'innovacion'),
        (27, 4, 'Formación, investigación y sociedad del conocimiento', 'educacion'),
        (32, 4, 'Infraestructuras y transportes', 'infraestructuras'),
        (36, 4, 'Política fiscal y financiera', 'fiscalidad'),
        (38, 4, 'Agricultura y pesca', 'rural'),
        (40, 4, 'Política social y de bienestar social', 'social'),
        (46, 4, 'Igualdad de oportunidades y de derechos', 'social'),
        (49, 4, 'Cultura y sociedad de la información', 'identidad'),
        (53, 4, 'Justicia y derechos humanos', 'justicia'),
        (56, 4, 'Seguridad ciudadana', 'seguridad'),
        (find_page_of(pages, 'UNIÓN EUROPEA', 58) or 59, 5, 'Participación de Euskal Herria en la Unión Europea', 'exterior'),
        (find_page_of(pages, 'PAZ, SEGURIDAD Y DESARME', 60) or 62, 5, 'Paz, seguridad y desarme', 'defensa'),
        (find_page_of(pages, 'COOPERACIÓN, DESARROLLO', 62) or 64, 5, 'Cooperación, desarrollo y solidaridad', 'exterior'),
    ]
    blocks_def = [
        (1, section_defs[0][0], 'Pacificación y normalización política'),
        (2, section_defs[1][0], 'Hacia un nuevo marco de convivencia'),
        (3, section_defs[2][0], 'Desarrollo sostenible y protección del medio ambiente'),
        (4, 15, 'Políticas sectoriales'),
        (5, section_defs[14][0], 'Presencia de Euskal Herria en el ámbito internacional'),
    ]
    page_count, intro, blocks, sections, measures = build_from_markers(pdf, 3, blocks_def, section_defs, ['País Vasco'])
    program = {
        'id': 'ea',
        'partido': 'Eusko Alkartasuna',
        'siglas': 'EA',
        'comunidad': 'País Vasco',
        'color': '#0f7a3e',
        'colorClaro': '#bbf7d0',
        'coalicion': False,
        'resultados': ['ea'],
        'vacio': False,
        'programa': 'Programa electoral 2004',
        'subtitulo': 'Programa electoral de Eusko Alkartasuna para las elecciones generales del 14 de marzo de 2004',
        'elecciones': 'Elecciones generales · 14 de marzo de 2004',
        'pdf': '/programas/ea-programa-14m-2004.pdf',
        'fuentePdf': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/ea2004.pdf',
        'fuenteNoOficial': True,
        'paginas': page_count,
        'fechaPdf': '2004-03-01',
        'unidadMedida': 'apartado',
        'unidadMedidas': 'apartados',
        'notaMetodo': 'Se agrupan los capítulos II a VI del índice oficial (con los 11 subcapítulos sectoriales y los 3 internacionales) a partir del PDF conservado por la Generalitat Valenciana (Argos).',
        'presentacion': {'titulo': 'Introducción', 'texto': intro},
        'cifras': [], 'plazos': [], 'ordenPlazos': [], 'verbos': [],
        'bloques': blocks, 'secciones': sections, 'medidas': measures,
    }
    out.write_text(json.dumps(program, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'ea-2004: {len(measures)} apartados, {len(blocks)} bloques, {page_count} páginas')


def extract_bloc_2008():
    pdf = ROOT / 'public/2008/generales/programas/bloc-iniciativa-verds-programa-9m-2008.pdf'
    out = ROOT / 'src/data/2008/generales/programas/bloc-ev.json'
    section_defs = [
        (5, 1, 'El marc constitucional i la reforma de l’Estat', 'territorio'),
        (7, 1, 'El dret civil valencià, la justícia i la seguretat', 'justicia'),
        (8, 1, 'Educació', 'educacion'),
        (9, 1, 'Mitjans de comunicació i ràdio televisió autonòmica', 'identidad'),
        (10, 1, 'Els nous canals de televisió (TDT) i societat de la informació', 'innovacion'),
        (11, 2, 'Drets, llibertats i participació ciutadana', 'democracia'),
        (12, 2, 'L’habitatge', 'vivienda'),
        (13, 2, 'La joventut', 'familia'),
        (14, 2, 'Igualtat', 'social'),
        (15, 2, 'Moviment LGTB i diversitat sexual', 'social'),
        (16, 2, 'Els immigrants', 'inmigracion'),
        (18, 2, 'La reforma de les administracions públiques', 'administracion'),
        (21, 3, 'Energia i lluita contra el canvi climàtic', 'energia'),
        (22, 3, 'Gestió forestal', 'rural'),
        (23, 3, 'Infraestructures, transport i agricultura ecològica', 'infraestructuras'),
        (24, 3, 'Paisatge, contaminació atmosfèrica i urbanisme', 'energia'),
        (25, 3, 'Recursos naturals, animals i salut', 'sanidad'),
        (26, 3, 'Benestar social i serveis socials', 'social'),
        (27, 3, 'Desenvolupament de la Llei de dependència', 'social'),
        (30, 3, 'Discapacitats i salut mental', 'social'),
        (31, 3, 'Drogodependències', 'sanidad'),
        (32, 3, 'Política de vivienda y política del suelo', 'vivienda'),
        (33, 3, 'El món rural', 'rural'),
        (34, 3, 'Economia, ocupació de qualitat i seguretat en el treball', 'empleo'),
        (39, 3, 'El teixit social i l’economia', 'innovacion'),
        (42, 3, 'Reforma fiscal progressiva i prestacions universals', 'fiscalidad'),
        (43, 3, 'Recolzament a la investigació', 'innovacion'),
        (45, 3, 'El consum', 'innovacion'),
    ]
    blocks_def = [
        (1, 5, 'Més valencianisme: autogovern i reforma de l’Estat'),
        (2, 11, 'Més ciutadania: més participació i més democràcia'),
        (3, 21, 'Més alternativa: una societat sostenible, solidària i pacífica'),
    ]
    page_count, intro, blocks, sections, measures = build_from_markers(pdf, 3, blocks_def, section_defs, ['Comunitat Valenciana'])
    program = {
        'id': 'bloc-ev',
        'partido': 'Bloc-Iniciativa-Verds',
        'siglas': 'BLOC-EV',
        'comunidad': 'Comunitat Valenciana',
        'color': '#eb6118',
        'colorClaro': '#fde0cc',
        'coalicion': True,
        'resultados': ['x-bloc-ev'],
        'vacio': False,
        'programa': 'Units som més',
        'subtitulo': 'Programa electoral de Bloc-Iniciativa-Verds per a les eleccions generals del 9 de març de 2008',
        'elecciones': 'Elecciones generales · 9 de marzo de 2008',
        'pdf': '/programas/bloc-iniciativa-verds-programa-9m-2008.pdf',
        'fuentePdf': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/bloc2008.pdf',
        'fuenteNoOficial': True,
        'paginas': page_count,
        'fechaPdf': '2008-03-01',
        'unidadMedida': 'apartado',
        'unidadMedidas': 'apartados',
        'notaMetodo': 'Se agrupan los apartados de los tres bloques (A, B y C) del programa en valenciano conservado por la Generalitat Valenciana (Argos).',
        'presentacion': {'titulo': 'Introducció', 'texto': intro},
        'cifras': [], 'plazos': [], 'ordenPlazos': [], 'verbos': [],
        'bloques': blocks, 'secciones': sections, 'medidas': measures,
    }
    out.write_text(json.dumps(program, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'bloc-ev-2008: {len(measures)} apartados, {len(blocks)} bloques, {page_count} páginas')


if __name__ == '__main__':
    extract_cc_2004()
    extract_ea_2004()
    extract_bloc_2008()
