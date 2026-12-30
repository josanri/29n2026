"""Extract the program of the PP de Aragon for the Cortes de Aragon election of 28 May 2023.

    python scripts/extract_pp_aragon_2023.py PDF src/data/2023/autonomicas/aragon/programas/pp.json [--depurar FILE]

The PDF («Aragón por encima de todo», 86 pages, A4) has two columns of text (left column x < 295, right column x >= 295).
Fonts of each level:
  - Sohne-Kraftig 39.3 black («PORTADILLA 1»): template artifact on divider pages (ignored).
  - Sohne-Kraftig 35.3 white: block divider title on cover pages (ignored; block titles come from the 26.2 blue heading).
  - Sohne-Halbfett 26.2 dark blue (#134485): block title at the start of each chapter.
  - Sohne-Kraftig 14.1 dark blue (#134485): section heading (all caps) or measure number («1.», «2.», ...).
  - Sohne-Kraftig 10.1 light blue (#7acce9): bold uppercase emphasis inside measure text.
  - Sohne-Buch 10.1 dark grey (#646363): body text and chapter introductions.
  - Sohne-Extraleicht 9.1 grey (#878787) at y > 800: page number (ignored).

Structure:
  - Pages 1-4: cover, blank divider, and table of contents (ignored).
  - Pages 5-7: «Agenda Aragón ante el Gobierno de España, gobierne quien gobierne» (27 numbered demands, 1..27).
  - Pages 8-13: «Grandes transiciones globales en un mundo en transformación» (narrative introduction without numbered
    measures; page 9 is used as `presentacion` and the narrative chapter is not counted as a block).
  - Pages 14-85: 13 thematic blocks with 1,041 numbered measures (1..1041).
  - Page 86: back cover (empty).

In the JSON, the 27 demands of Agenda Aragón are numbered 1..27 and the 1,041 thematic measures are numbered 28..1068
sequentially in document order (1,068 measures in total across 14 blocks).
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

import fitz

sys.path.insert(0, __file__.rsplit('scripts', 1)[0] + 'scripts')
from regional_programs_lib import (  # noqa: E402
    LEVERS, TARGETS, Text, clean, found, sentence_case, short, write_program,
)

TOTAL_BLOCKS = 14
TOTAL_MEASURES = 1068
COL_SPLIT_X = 295

PROPER = [
    'Aragón', 'España', 'Europa', 'Unión Europea', 'Gobierno de España', 'Cortes de Aragón',
    'Estatuto de Autonomía', 'PAC', 'FP', 'XXI', '5.0', 'COVID-19', 'Covid-19', 'PP',
    'Zaragoza', 'Huesca', 'Teruel', 'Pirineos', 'Ebro', 'AVE', 'PLAZA', 'I+D+i',
]

SECTION_CATEGORY = [
    # Sanidad
    (r'sanidad|sistema de salud|profesionales sanitarios|atenci[oó]n primaria|atenci[oó]n hospitalaria|sociosanitaria|salud p[uú]blica', 'sanidad'),
    (r'dispositivo de emergencias', 'emergencias'),
    # Sistema social
    (r'atenci[oó]n que necesitan|mayores|dependencia|discapacidad|creando oportunidades|consumidores', 'social'),
    (r'la familia como pilar|los j[oó]venes, nuestro presente', 'familia'),
    (r'violencia de g[eé]nero', 'seguridad'),
    (r'cooperaci[oó]n para el desarrollo', 'exterior'),
    # Educacion
    (r'modelo educativo|educaci[oó]n rural|sistema educativo|universidad e investigaci[oó]n|formaci[oó]n profesional|otras ense[ñn]anzas|educaci[oó]n digital', 'educacion'),
    # Cultura, patrimonio y deporte
    (r'cultura aragonesa|patrimonio aragon[eé]s|deporte aragon[eé]s', 'identidad'),
    # Fiscalidad
    (r'menos impuestos|pensando en las familias|impuestos no abusivos', 'fiscalidad'),
    # Empleo
    (r'reactivaci[oó]n de la econom[ií]a|creaci[oó]n de empleo|aut[oó]nomos|futuro de oportunidades|sectores m[aá]s vulnerables|econom[ií]a sumergida|econom[ií]a social|responsabilidad social|igualdad en la empresa|b[uú]squeda de empleo', 'empleo'),
    # Industria, comercio y turismo
    (r'peso industrial|log[ií]stica|de arag[oó]n al mundo|innovaci[oó]n, desarrollo|vender las bondades|destino tur[ií]stico', 'innovacion'),
    (r'energ[ií]a del siglo xxi', 'energia'),
    # Sector primario y medio ambiente
    (r'medidas para alcanzar|agricultura y ganader[ií]a|agroindustria|mejorar la pac|pr[aá]cticas m[aá]s sostenibles|defensa de nuestros bosques', 'rural'),
    (r'el agua, fuente de riqueza', 'infraestructuras'),
    (r'preservando nuestro medio ambiente', 'energia'),
    # Infraestructuras y vivienda
    (r'carreteras seguras|ferrocarril moderno|conexi[oó]n a[eé]rea', 'infraestructuras'),
    (r'urbanismo pensado|vivienda digna', 'vivienda'),
    # Exterior e interior
    (r'aragoneses y aragonesas en el exterior', 'exterior'),
    (r'tierra de acogida.*inmigrantes', 'inmigracion'),
    # Gobierno transparente
    (r'presupuestos para atender|m[aá]s eficiencia|apuesta por la digitalizaci[oó]n', 'administracion'),
    (r'm[aá]xima transparencia', 'democracia'),
    (r'entidades locales', 'territorio'),
    (r'administraci[oó]n de justicia', 'justicia'),
    (r'aragoneses m[aá]s seguros', 'seguridad'),
    (r'v[ií]ctimas del terrorismo', 'identidad'),
]

BLOCK_CATEGORY = {
    'agenda arag[oó]n': 'territorio',
    'sanidad': 'sanidad',
    'sistema social': 'social',
    'educaci[oó]n': 'educacion',
    'cultura, patrimonio': 'identidad',
    'fiscalidad': 'fiscalidad',
    'empleo': 'empleo',
    'industria, comercio': 'innovacion',
    'reto demogr[aá]fico': 'rural',
    'sector primario': 'rural',
    'desarrollo digital': 'innovacion',
    'infraestructuras': 'infraestructuras',
    'visi[oó]n al exterior': 'exterior',
    'gobierno transparente': 'administracion',
}

# Per-measure category overrides (keyed by sequential n in 1..1068)
MEASURE_CATEGORY = {
    # Block 1: Agenda Aragon (1..27) mixes topics
    3: 'fiscalidad',        # Nuevo sistema de financiacion autonomica
    5: 'rural',             # Estrategia nacional frente al reto demografico
    6: 'exterior',          # Participacion ante la Union Europea
    7: 'infraestructuras',  # Infraestructuras ferroviarias pendientes
    8: 'infraestructuras',  # Plazos de ejecucion de carreteras
    9: 'infraestructuras',  # Obras hidraulicas y cuenca del Ebro
    10: 'innovacion',       # Hub de logistica integral
    11: 'energia',          # Transicion energetica justa (Andorra)
    12: 'innovacion',       # Foro Estado-CCAA sector automocion
    13: 'innovacion',       # Fabrica de baterias en Aragon
    14: 'energia',          # Limpieza lindano y descontaminacion rio Gallego
    15: 'rural',            # Plan medidas urgentes despoblacion
    16: 'energia',          # Interconexion electrica con Europa a traves de Aragon
    17: 'justicia',         # Creacion de nuevos juzgados
    18: 'identidad',        # Recuperacion del patrimonio emigrado o expoliado
    19: 'identidad',        # Patronato del Archivo de la Corona de Aragon
    20: 'educacion',        # Acuerdo en materia educativa
    21: 'sanidad',          # Escasez de profesionales sanitarios
    22: 'social',           # Aportacion del Estado en dependencia
    23: 'educacion',        # Gratuidad de la educacion infantil de 0 a 3 anos
    24: 'administracion',   # Agilizacion fondos europeos
    25: 'identidad',        # Apoyo a los Juegos Olimpicos de Invierno 2034
    27: 'fiscalidad',       # Ayudas al funcionamiento de empresas en Teruel
}

TERRITORIES = {
    'Aragón': r'\bArag[oó]n\b|\baragon[eé]s(?:a|es|as)?\b|\bDGA\b|\bDiputaci[oó]n General\b|\bCortes de Arag[oó]n\b',
    'Zaragoza': r'\bZaragoza\b|\bzaragozan(?:o|a|os|as)\b|\bPLAZA\b',
    'Huesca': r'\bHuesca\b|\boscense(?:s)?\b|\bPirineo(?:s)?\b|\bCanfranc\b|\bPLHUS\b|\bBarbastro\b|\bBenabarre\b|\bBiscarru[eé]s\b|\bG[aá]llego\b|\bFraga\b|\bPLFRAGA\b',
    'Teruel': r'\bTeruel\b|\bturolense(?:s)?\b|\bPLATEA\b|\bAndorra\b|\bAlca[ñn]iz\b|\bMatarra[ñn]a\b|\bMaestrazgo\b',
    'España': r'\bEspa[ñn]a\b|\bGobierno de Espa|\bAdministraci[oó]n General del Estado\b|\bEstado\b',
    'Unión Europea': r'\bUni[oó]n Europea\b|\bUE\b|\bEuropa\b|\beurope(?:o|a|os|as)\b|\bBruselas\b|\bPAC\b',
}

# Quantified commitments (value, unit, what it is, literal quote or (n, literal quote)).
FIGURES = [
    ('20 %', 'de los costes laborales', 'Reducción en ayudas al funcionamiento empresarial en la provincia de Teruel',
     (27, 'REDUCCIÓN DEL 20% DE LOS COSTES LABORALES')),
    ('25 %', 'del presupuesto de Sanidad', 'Objetivo de gasto en Atención Primaria',
     'EL 25% DEL PRESUPUESTO DE SANIDAD'),
    ('72', 'horas', 'Demora máxima en consultas a demanda en Atención Primaria',
     'un máximo de 72 horas'),
    ('30', 'días', 'Espera máxima hospitalaria para pacientes de prioridad 1',
     'ESPERAR MÁS DE 30 DÍAS'),
    ('90', 'días', 'Espera máxima hospitalaria para pacientes de prioridad 2',
     'LO HAGAN MÁS DE 90 DÍAS'),
    ('45', 'días', 'Demora máxima para primeras consultas con el especialista',
     'DEMORA MÁXIMA DE 45 DÍAS PARA LAS PRIMERAS CONSULTAS'),
    ('30', 'días', 'Demora máxima para pruebas diagnósticas',
     'DE 30 DÍAS PARA LAS PRUEBAS DIAGNÓSTICAS'),
    ('95 %', 'del papel', 'Eliminación del papel en procesos administrativos',
     'ELIMINAREMOS EL 95% DEL PAPEL EN LOS PROCESOS ADMINISTRATIVOS'),
    ('1.500', 'euros por nacimiento', 'Cheque bebé para el fomento de la natalidad',
     'CHEQUE BEBÉ DE 1.500 EUROS POR NACIMIENTO'),
    ('0,7 %', 'del presupuesto', 'Objetivo de financiación de la cooperación para el desarrollo',
     'destinar el 0,7% del presupuesto a ello'),
    ('15', 'kilómetros', 'Radio máximo de acceso a la red de escuelas infantiles',
     'en un radio inferior a 15 kilómetros'),
    ('0,5', 'puntos', 'Rebaja en los cinco primeros tramos del IRPF',
     'REBAJAREMOS medio punto los cinco primeros TRAMOS DE RENTA'),
    ('99 %', 'de bonificación', 'Impuesto de Sucesiones y Donaciones entre padres, hijos, abuelos y cónyuges',
     'implantaremos una BONIFICACIÓN DEL 99% entre padres, hijos, abuelos y cónyuges'),
    ('700.000', 'euros', 'Mínimo exento en el Impuesto sobre el Patrimonio',
     'estará cifrado en 700.000 EUROS'),
    ('800.000', 'euros', 'Mínimo exento en Patrimonio para personas con discapacidad',
     'Elevaremos a 800.000 euros el mínimo exento'),
    ('800.000', 'euros', 'Límite de la bonificación del 99 % en patrimonios protegidos de discapacidad',
     'hasta los 800.000 euros desde los 300.000 euros actuales'),
    ('100 %', 'de bonificación', 'Patrimonio en inversiones empresariales y activos productivos',
     'Bonificaremos al 100% el patrimonio formado por INVERSIONES EN EMPRESAS'),
    ('0,75 %', 'tipo general', 'Rebaja del Impuesto de Actos Jurídicos Documentados a la mitad',
     'IMPUESTO DE ACTOS JURÍDICOS DOCUMENTADOS al 0,75%'),
    ('6 %', 'tipo general', 'Impuesto de Transmisiones Patrimoniales',
     'IMPUESTO DE TRANSMISIONES PATRIMONIALES en el 6%'),
    ('0,1 %', 'tipo reducido', 'AJD para jóvenes menores de 35 años, discapacidad y familias numerosas',
     'aplicaremos el tipo reducido del 0,1% para jóvenes menores de 35 años'),
    ('3', 'años', 'Ayudas para subvencionar la cuota de nuevos autónomos',
     'SUBVENCIONAR SU CUOTA DURANTE 3 AÑOS'),
    ('50', 'euros al mes (24 meses)', 'Tarifa plana para mujeres autónomas tras la maternidad',
     'TARIFA PLANA DE 50 EUROS DURANTE 24 MESES'),
    ('15 %', 'de ahorro energético', 'Reducción del consumo de energía en industrias aragonesas',
     'reducir el 15% el consumo de energía'),
    ('3 %', 'del PIB', 'Objetivo de presupuesto en políticas de ciencia y tecnología',
     'hasta alcanzar el 3% del Producto Interior Bruto'),
    ('25 %', 'a fondo perdido', 'Subvenciones para alquiler de naves industriales y locales comerciales',
     'subvenciones a fondo perdido del 25%'),
    ('100 %', 'renovable', 'Contratación centralizada de energía eléctrica del Gobierno de Aragón',
     'generada al 100% por fuentes renovables'),
]

DEADLINES = [
    ('De forma inmediata', 'Impulsar un Pacto contra la Despoblación al llegar al Gobierno',
     'impulsar de manera inmediata cuando lleguemos al Gobierno'),
    ('De forma inmediata', 'Acortar los ciclos de pago a proveedores de bienes y servicios',
     'ACORTAREMOS INMEDIATAMENTE LOS CICLOS DE PAGO A PROVEEDORES'),
    ('Desde el inicio de la legislatura', 'Bajada de impuestos para devolver capacidad económica',
     'DEVOLVEREMOS, desde el inicio de la legislatura, LA CAPACIDAD ECONÓMICA PERDIDA'),
    ('En los primeros 100 días', 'Cambiar el pliego del transporte sanitario urgente',
     'En los cien primeros días de gobierno, CAMBIAREMOS EL PLIEGO DEL TRANSPORTE SANITARIO URGENTE'),
    ('En el primer semestre', 'Protocolo entre residencias y la red sanitaria pública',
     'En el primer semestre de la legislatura, elaboraremos UN NUEVO PROTOCOLO'),
    ('En el primer año', 'Aprobar un Plan de Infraestructuras Sanitarias',
     'Durante el primer año de legislatura APROBAREMOS UN PLAN DE INFRAESTRUCTURAS SANITARIAS'),
    ('En el primer año', 'Elaborar un Plan Integral de Remodelación de Centros de Salud',
     'En los primeros doce meses de la legislatura, elaboraremos un PLAN INTEGRAL DE REMODELACIÓN'),
    ('En el primer año', 'Aprobar un Programa de Apoyo al Relevo Empresarial',
     'El primer año de legislatura aprobaremos un PROGRAMA DE APOYO AL RELEVO EMPRESARIAL'),
    ('Antes de finalizar 2024', 'Cobertura poblacional completa del cribado de cáncer colorrectal (y de cérvix antes de 2028)',
     'alcanzar la cobertura poblacional completa antes de finalizar 2024'),
    ('A lo largo de la legislatura', 'Reforzar e incrementar las líneas de apoyo a seguros agrarios',
     'APOYO A LA CONTRATACIÓN DE SEGUROS AGRARIOS A LO LARGO DE LA LEGISLATURA'),
    ('Horizonte 2030', 'Configurar un modelo propio de desarrollo cultural',
     'en el horizonte del 2030, un MODELO PROPIO DE DESARROLLO CULTURAL'),
]

ORDER_DEADLINES = [
    'De forma inmediata',
    'Desde el inicio de la legislatura',
    'En los primeros 100 días',
    'En el primer semestre',
    'En el primer año',
    'Antes de finalizar 2024',
    'A lo largo de la legislatura',
    'Horizonte 2030',
]

REPEALS = [
    ('EXIGIREMOS LA DEROGACIÓN DE AQUELLOS ARTÍCULOS DE LA LOMLOE', 'Artículos de la LOMLOE'),
    ('instando a la derogación de la actual Ley de Bienestar Animal', 'Ley de Bienestar Animal'),
]

METHOD_NOTE = (
    'El texto se extrae del PDF oficial del programa del PP de Aragón para las elecciones a las Cortes de Aragón '
    'del 28 de mayo de 2023 ({pdf}; la fecha es la de creación del archivo en sus metadatos). '
    'El documento abre con 27 reivindicaciones numeradas de la «Agenda Aragón» ante el Gobierno de España, sigue con un '
    'capítulo narrativo sin medidas numeradas («Grandes transiciones globales», cuya introducción se recoge en la presentación) '
    'y desarrolla 13 bloques temáticos con 1.041 medidas numeradas del 1 al 1.041. Aquí se numeran del 1 al {n} por orden de '
    'lectura (1 a 27 la Agenda Aragón y 28 a {n} los bloques temáticos); la primera frase de cada medida sirve como título. '
    'La categoría principal de cada medida sale de su apartado o bloque, con excepciones medida a medida en la Agenda Aragón. '
    'Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. '
    'Las cifras, los plazos y las derogaciones se han revisado a mano. El número de página es el del PDF.'
)


def title_case_heading(text):
    text = clean(text).rstrip('.')
    if not text:
        return text
    if text.isupper():
        low = text.lower()
        low = re.sub(r'(^|[.?!:]\s+)(\w)', lambda m: m.group(1) + m.group(2).upper(), low)
        for noun in PROPER:
            low = re.sub(r'\b' + re.escape(noun.lower()) + r'\b', noun, low)
        return low
    text = re.sub(r'\bsiglo xxi\b', 'siglo XXI', text)
    return text


def first_sentence(text):
    # Avoid splitting on abbreviations like art., núm., etc., p.ej.
    for m in re.finditer(r'[.;:](?:\s|$)', text):
        prefix = text[:m.start()]
        if re.search(r'\b(?:art|n[uú]m|p[aá]g|etc|avda|dpto|rd|dr|sr|sra)$', prefix, re.I):
            continue
        if m.end() < len(text):
            return text[:m.end()].strip(), text[m.end():].strip()
    return text.strip(), ''


def join_spans(spans):
    """Join spans on the same visual line, inserting a space when there is a visual gap."""
    parts = []
    prev_x1 = None
    for s in spans:
        t = s['text'].replace('\t', ' ').replace('\u00a0', ' ')
        if prev_x1 is not None:
            gap = s['x0'] - prev_x1
            if gap > 1.5 and parts and not parts[-1].endswith(' ') and not t.startswith(' '):
                parts.append(' ')
        parts.append(t)
        prev_x1 = s['x1']
    return clean(''.join(parts))


def page_columns(page):
    """Return (left_lines, right_lines) of a page, each line as a dict with text and first-span style."""
    left_spans, right_spans = [], []
    for b in page.get_text('dict')['blocks']:
        if b['type'] != 0:
            continue
        for l in b['lines']:
            for s in l['spans']:
                if not s['text'].strip():
                    continue
                x0, y0, x1, y1 = s['bbox']
                size = round(s['size'], 1)
                if size == 9.1 and y0 > 800:
                    continue  # page number
                if size in (39.3, 35.3):
                    continue  # PORTADILLA 1 and divider cover title
                item = {
                    'x0': x0, 'y0': y0, 'x1': x1, 'y1': y1,
                    'size': size, 'color': s['color'], 'font': s['font'], 'text': s['text'],
                }
                if x0 < COL_SPLIT_X:
                    left_spans.append(item)
                else:
                    right_spans.append(item)

    def to_lines(spans):
        spans.sort(key=lambda s: (s['y0'], s['x0']))
        grouped = []
        for s in spans:
            if grouped and abs(s['y0'] - grouped[-1][0]['y0']) < 5:
                grouped[-1].append(s)
            else:
                grouped.append([s])
        lines = []
        for grp in grouped:
            grp.sort(key=lambda s: s['x0'])
            text = join_spans(grp)
            if not text:
                continue
            first = grp[0]
            lines.append({
                'x': first['x0'], 'y': first['y0'],
                'size': first['size'], 'color': first['color'], 'font': first['font'],
                'text': text, 'spans': grp,
            })
        return lines

    return to_lines(left_spans), to_lines(right_spans)


def extract_presentation(doc):
    """Extract the opening narrative on page 9 («Grandes transiciones globales...»)."""
    pres = Text()
    l, r = page_columns(doc[8])  # page 9 (0-based 8)
    for col in (l, r):
        last_y = None
        for row in col:
            if row['size'] == 26.2:
                continue
            if last_y is not None and row['y'] - last_y > 16:
                pres.cut()
            pres.add(row['text'])
            last_y = row['y']
        pres.cut()
    return pres.value()


def parse_pdf(pdf_path):
    doc = fitz.open(pdf_path)
    presentation = extract_presentation(doc)

    blocks = []
    sections = []
    measures = []

    cur_block = None
    cur_section = None
    open_measure = None

    def close_measure():
        nonlocal open_measure
        open_measure = None

    def ensure_section(page_num):
        nonlocal cur_section
        if cur_section is None:
            cur_section = {
                'block': cur_block,
                'title': cur_block['title'],
                'intro': Text(),
                'page': page_num,
            }
            sections.append(cur_section)

    pages = list(range(6, 8)) + list(range(15, 86))
    for p in pages:
        left, right = page_columns(doc[p - 1])
        for col in (left, right):
            i = 0
            last_y = None
            while i < len(col):
                row = col[i]
                if row['size'] == 26.2:
                    close_measure()
                    parts = [row['text']]
                    while i + 1 < len(col) and col[i + 1]['size'] == 26.2:
                        i += 1
                        parts.append(col[i]['text'])
                    title = title_case_heading(' '.join(parts))
                    cur_block = {
                        'id': len(blocks) + 1,
                        'title': title,
                        'intro': Text(),
                        'page': p,
                    }
                    blocks.append(cur_block)
                    cur_section = None
                    last_y = None
                    i += 1
                    continue

                if row['size'] == 14.1:
                    m = re.match(r'^(\d+)\.\s*(.*)$', row['text'])
                    if m:
                        close_measure()
                        ensure_section(p)
                        body = Text()
                        rest = clean(m.group(2))
                        if rest:
                            body.add(rest)
                        open_measure = {
                            'pdf_n': int(m.group(1)),
                            'block': cur_block,
                            'section': cur_section,
                            'page': p,
                            'body': body,
                        }
                        measures.append(open_measure)
                        last_y = row['y']
                        i += 1
                        continue
                    else:
                        close_measure()
                        parts = [row['text']]
                        while i + 1 < len(col) and col[i + 1]['size'] == 14.1 and not re.match(r'^\d+\.', col[i + 1]['text']):
                            i += 1
                            parts.append(col[i]['text'])
                        sec_title = title_case_heading(' '.join(parts))
                        cur_section = {
                            'block': cur_block,
                            'title': sec_title,
                            'intro': Text(),
                            'page': p,
                        }
                        sections.append(cur_section)
                        last_y = None
                        i += 1
                        continue

                # Body line (10.1)
                if open_measure is not None:
                    if last_y is not None and row['y'] - last_y > 18:
                        open_measure['body'].cut()
                    open_measure['body'].add(row['text'])
                elif cur_section is not None:
                    if last_y is not None and row['y'] - last_y > 16:
                        cur_section['intro'].cut()
                    cur_section['intro'].add(row['text'])
                elif cur_block is not None:
                    if last_y is not None and row['y'] - last_y > 16:
                        cur_block['intro'].cut()
                    cur_block['intro'].add(row['text'])
                last_y = row['y']
                i += 1

    return doc, presentation, blocks, sections, measures


def category_of(n, block_title, section_title):
    if n in MEASURE_CATEGORY:
        return MEASURE_CATEGORY[n]
    for pattern, cat in SECTION_CATEGORY:
        if re.search(pattern, section_title, re.I):
            return cat
    for pattern, cat in BLOCK_CATEGORY.items():
        if re.search(pattern, block_title, re.I):
            return cat
    raise ValueError(f'No category for measure {n}: {block_title} / {section_title}')


def apply_commitments(measures):
    full = {m['n']: f"{m['titulo']} {m['texto']}" for m in measures}

    def number_of(quote):
        if isinstance(quote, tuple):
            n, text_quote = quote
            if text_quote not in full[n]:
                raise ValueError(f'Quote not found in measure {n}: {text_quote}')
            return n, text_quote
        found_in = [n for n, text in full.items() if quote in text]
        if len(found_in) != 1:
            raise ValueError(f'Quote found in {len(found_in)} measures: {quote}')
        return found_in[0], quote

    figures, deadlines = [], []
    for value, unit, what, raw_quote in FIGURES:
        n, quote = number_of(raw_quote)
        figures.append({'valor': value, 'unidad': unit, 'texto': what, 'contexto': quote, 'medida': n})
        sentence = next((x for x in re.split(r'(?<=[.;])\s+|\n+', full[n]) if quote in x), quote)
        if sentence.strip() not in measures[n - 1]['cifras']:
            measures[n - 1]['cifras'].append(sentence.strip())
    for deadline, what, raw_quote in DEADLINES:
        n, _ = number_of(raw_quote)
        deadlines.append({'plazo': deadline, 'texto': what, 'medida': n})
        measures[n - 1]['plazo'] = deadline
    for raw_quote, law in REPEALS:
        n, _ = number_of(raw_quote)
        measures[n - 1]['deroga'] = law
    return figures, deadlines


def build(pdf_path):
    doc, presentation, blocks, sections, raw = parse_pdf(pdf_path)
    if len(blocks) != TOTAL_BLOCKS:
        raise ValueError(f'Expected {TOTAL_BLOCKS} blocks, found {len(blocks)}')
    if len(raw) != TOTAL_MEASURES:
        raise ValueError(f'Expected {TOTAL_MEASURES} measures, found {len(raw)}')

    used_sections = [s for s in sections if any(m['section'] is s for m in raw)]
    renumber = {}
    per_block = {}
    for s in used_sections:
        bid = s['block']['id']
        per_block[bid] = per_block.get(bid, 0) + 1
        renumber[id(s)] = f'{bid}.{per_block[bid]}'

    out_blocks = [
        {
            'id': b['id'],
            'titulo': b['title'],
            'lema': '',
            'cita': '',
            'intro': b['intro'].value(),
            'pagina': b['page'],
        }
        for b in blocks
    ]
    out_sections = [
        {
            'id': renumber[id(s)],
            'bloque': s['block']['id'],
            'titulo': s['title'],
            'tituloFrase': short(s['title']),
            'intro': s['intro'].value(),
            'pagina': s['page'],
            'subapartados': [],
        }
        for s in used_sections
    ]

    out_measures = []
    for idx, item in enumerate(raw, 1):
        sec = item['section']
        body_text = item['body'].value()
        title, text = first_sentence(body_text)
        title = sentence_case(title).rstrip('.')
        full = f'{title} {text}'.strip()
        out_measures.append({
            'n': idx,
            'bloque': sec['block']['id'],
            'seccion': renumber[id(sec)],
            'pagina': item['page'],
            'subapartado': None,
            'titulo': title,
            'tituloFrase': short(title),
            'texto': text,
            'oculta': False,
            'categoria': category_of(idx, sec['block']['title'], sec['title']),
            'colectivos': found(TARGETS, full),
            'palancas': found(LEVERS, full),
            'territorios': found(TERRITORIES, full),
            'cifras': [],
            'plazo': None,
            'deroga': None,
        })

    figures, deadlines = apply_commitments(out_measures)

    return {
        'id': 'pp',
        'partido': 'Partido Popular de Aragón',
        'siglas': 'PP',
        'comunidad': 'Aragón',
        'color': '#1d84ce',
        'colorClaro': '#bfddf5',
        'programa': 'Aragón por encima de todo',
        'subtitulo': 'Programa electoral del PP de Aragón para las elecciones a las Cortes de Aragón del 28 de mayo de 2023',
        'elecciones': 'Elecciones autonómicas de Aragón · 28 de mayo de 2023',
        'pdf': '/programas/pp-aragon-por-encima-de-todo-2023.pdf',
        'fuentePdf': 'http://www.pparagon.es/sites/default/files/documentos/pp_aragon_programa_2023.pdf',
        'paginas': len(doc),
        'fechaPdf': '2023-05-19',
        'unidadMedida': 'medida',
        'unidadMedidas': 'medidas',
        'presentacion': {
            'titulo': 'Grandes transiciones globales en un mundo en transformación',
            'texto': presentation,
        },
        'notaMetodo': METHOD_NOTE,
        'observaciones': [
            'El documento abre con 27 reivindicaciones numeradas del 1 al 27 («Agenda Aragón ante el Gobierno de España, gobierne quien gobierne») y después reinicia la numeración del 1 al 1.041 en los 13 bloques temáticos. Aquí se numeran del 1 al 1.068 por orden de lectura.',
            'El capítulo «Grandes transiciones globales en un mundo en transformación» (páginas 8 a 13) es un texto introductorio sin medidas numeradas; su apertura se recoge en la presentación y no se cuenta como bloque.',
            'El programa no separa título y cuerpo en cada medida: la primera frase actúa como título.',
        ],
        'cifras': figures,
        'plazos': deadlines,
        'ordenPlazos': ORDER_DEADLINES,
        'verbos': [],
        'bloques': out_blocks,
        'secciones': out_sections,
        'medidas': out_measures,
    }


def main():
    args = sys.argv[1:]
    debug_path = None
    if '--depurar' in args:
        idx = args.index('--depurar')
        debug_path = args[idx + 1]
        args = args[:idx] + args[idx + 2:]
    pdf_path, out_path = args[0], args[1]
    program = build(pdf_path)
    write_program(program, out_path, debug_path)


if __name__ == '__main__':
    main()
