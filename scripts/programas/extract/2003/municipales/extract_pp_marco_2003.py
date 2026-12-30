"""Extrae el Programa Marco Elecciones Autonómicas y Municipales 2003 del Partido Popular (25M 2003, 113 páginas).

Maquetación del PDF (Arial, Arial Bold, TimesNewRoman para viñetas):
- Página 1: portada («El compromiso del centro. Programa Marco Elecciones Autonómicas y Municipales 2003»).
- Página 2: índice general (capítulos I a XI).
- Capítulos I y II (páginas 3-10): contrato con los ciudadanos y principios generales (presentación).
- Capítulos III a XI (páginas 11-113): 9 bloques temáticos divididos en secciones numeradas (`III. 2.` .. `XI. 3.`).
  Los apartados de balance previo (`III. 1. Avances logrados`) y diagnóstico (`V. 1. 1.`, `V. 1. 2.`, `IX. 1.`,
  `X. 1.`) no se cuentan como medidas; se extraen las propuestas bajo `Nuestras propuestas:` (y las listas
  equivalentes de `IV. 5.` Seguridad vial y `IX. 4.` Municipios y democracia).
  En las secciones con epígrafes temáticos en negrita (`IV. 1. 3.`, `IV. 2. 1.`, `IV. 3.`, `IV. 6.`, `X. 2.`),
  cada epígrafe `-` pasa a subapartado y sus viñetas `·` son medidas individuales; en el resto, cada viñeta `-`
  (integrando sus subviñetas `·`) constituye una medida.

Uso: python scripts/programas/extract_pp_marco_2003.py [pdf] [salida.json] [--depurar <volcado.txt>]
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
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pymupdf  # noqa: E402
from prog_lib import (  # noqa: E402
    COLECTIVOS,
    PALANCAS,
    TERRITORIOS,
    coincidencias,
    frase_con,
    frase_titulo,
    limpiar,
    titulo_y_texto,
    unir,
)

RAIZ = Path(__file__).resolve().parents[5]
DEFAULT_PDF = RAIZ / 'public/2003/municipales/programas/pp-marco-2003.pdf'
DEFAULT_OUT = RAIZ / 'src/data/2003/municipales/programas/pp.json'
TAXONOMIA = json.loads((RAIZ / 'src/data/taxonomia.json').read_text(encoding='utf-8'))
CATEGORIAS_VALIDAS = {c['id'] for c in TAXONOMIA['categorias']}

# Capítulos III..XI -> bloques 1..9
BLOQUES_DEF = [
    (1, 11, 'Políticas al servicio de las personas'),
    (2, 32, 'Políticas de progreso de la sociedad'),
    (3, 62, 'Ciudades seguras y con calidad de vida'),
    (4, 80, 'Nuestro compromiso con el desarrollo del mundo rural'),
    (5, 85, 'Inmigración: legalidad e integración en una sociedad de derechos y deberes'),
    (6, 90, 'Impulso y consolidación del Estado de las Autonomías'),
    (7, 94, 'La segunda descentralización y la potenciación de los entes locales'),
    (8, 102, 'Un sistema moderno de financiación con menos impuestos'),
    (9, 109, 'Una Administración pública moderna en el Estado de las Autonomías'),
]

# Marcadores de sección en el cuerpo -> (sid, bloque, titulo_limpio, cat_defecto, tiene_grupos_sub)
# Nota: el PDF tiene dos erratas de numeración: «II. 2.» (p. 15, es III.2) y doble «III. 9.» (p. 31, es III.10).
SECCIONES_POR_PAGINA = {
    15: ('1.1', 1, 'Un renovado compromiso con la familia', 'familia', False),
    18: ('1.2', 1, 'Más atención a las personas mayores', 'social', False),
    19: ('1.3', 1, 'Mayor integración de las personas discapacitadas', 'social', False),
    21: ('1.4', 1, 'Más protagonismo de los jóvenes', 'familia', False),
    23: ('1.5', 1, 'Promover la igualdad de oportunidades de la mujer', 'social', False),
    24: ('1.6', 1, 'Protección a los consumidores', 'administracion', False),
    25: ('1.7', 1, 'Sanidad y atención sociosanitaria', 'sanidad', False),
    29: ('1.8', 1, 'Drogas', 'sanidad', False),
    31: ('1.9', 1, 'Deporte saludable y al alcance de todos', 'identidad', False),
    36: ('2.1', 2, 'Hacia la sociedad del pleno empleo', 'empleo', True),
    40: ('2.2', 2, 'Impulsar las reformas a favor de la calidad educativa', 'educacion', True),
    43: ('2.3', 2, 'Una Universidad abierta a Europa', 'educacion', False),
    44: ('2.4', 2, 'Innovación y sociedad de la información', 'innovacion', True),
    46: ('2.5', 2, 'Cohesión territorial: ordenación del territorio e infraestructuras', 'infraestructuras', False),
    49: ('2.6', 2, 'Mejorar la seguridad vial', 'infraestructuras', False),
    50: ('2.7', 2, 'El medio ambiente y la conservación de la naturaleza', 'energia', True),
    57: ('2.8', 2, 'Turismo', 'innovacion', False),
    59: ('2.9', 2, 'Comercio', 'innovacion', False),
    61: ('2.10', 2, 'Artesanía', 'innovacion', False),
    66: ('3.1', 3, 'Actuaciones de seguridad en los ámbitos autonómico y local', 'seguridad', False),
    69: ('3.2', 3, 'Mejorar la protección civil', 'emergencias', False),
    70: ('3.3', 3, 'La vivienda como factor de bienestar y cohesión social', 'vivienda', False),
    72: ('3.4', 3, 'Los barrios como protagonistas de la ciudad', 'vivienda', False),
    74: ('3.5', 3, 'Los espacios públicos como expresión de las ciudades', 'infraestructuras', False),
    75: ('3.6', 3, 'Los equipamientos públicos como ámbitos de convivencia', 'infraestructuras', False),
    76: ('3.7', 3, 'La movilidad urbana como objetivo de vertebración territorial', 'infraestructuras', False),
    78: ('3.8', 3, 'La cultura como expresión del dinamismo social', 'identidad', False),
    80: ('4.1', 4, 'Nuestro compromiso con el desarrollo del mundo rural', 'rural', False),
    85: ('5.1', 5, 'Inmigración: legalidad e integración en una sociedad de derechos y deberes', 'inmigracion', False),
    90: ('6.1', 6, 'Impulso y consolidación del Estado de las Autonomías', 'territorio', False),
    95: ('7.1', 7, 'El Pacto Local', 'territorio', False),
    97: ('7.2', 7, 'Un compromiso renovado con el municipalismo', 'territorio', False),
    98: ('7.3', 7, 'Municipios y democracia', 'democracia', False),
    100: ('7.4', 7, 'Participación y protagonismo de la sociedad', 'democracia', False),
    105: ('8.1', 8, 'Gestión eficaz del gasto con menos impuestos', 'fiscalidad', True),
    110: ('9.1', 9, 'Comunicación de la Administración con los ciudadanos', 'administracion', False),
    111: ('9.2', 9, 'Innovar la política de recursos humanos', 'administracion', False),
}

# Categorías específicas por subapartado (en secciones con subapartados temáticos)
CAT_SUBAPARTADO = {
    'Conservación de nuestra riqueza forestal y natural': 'rural',
    'Aguas': 'infraestructuras',
}

# Patrones para afinar categoría cuando una medida puntual pertenece a otro ámbito
REGLAS_MEDIDA = [
    ('1.1', r'\bIRPF\b|Impuesto de Bienes Inmuebles|Impuesto de Sucesiones|beneficios fiscales', 'fiscalidad'),
    ('1.1', r'educación infantil|guarderías|libros escolares|material escolar', 'educacion'),
    ('1.1', r'violencia doméstica', 'seguridad'),
    ('1.1', r'drogas', 'sanidad'),
    ('1.3', r'\bvivienda\b', 'vivienda'),
    ('1.3', r'bono-taxi', 'infraestructuras'),
    ('1.3', r'paraolímpicos', 'identidad'),
    ('1.3', r'\balumnos\b', 'educacion'),
    ('1.3', r'asociaciones empresariales', 'empleo'),
    ('1.4', r'\bvivienda', 'vivienda'),
    ('1.4', r'jóvenes emprendedores|fomento del empleo|primer empleo', 'empleo'),
    ('1.4', r'equipos informáticos', 'innovacion'),
    ('1.5', r'violencia de género|violencia doméstica|Policías Locales', 'seguridad'),
    ('1.5', r'mercado de trabajo', 'empleo'),
    ('1.5', r'medio rural', 'rural'),
    ('1.7', r'Atención Socio-Sanitaria|dependientes|servicios sociales|residencias|centros de día', 'social'),
    ('3.1', r'Modernización de la Justicia|Oficina Judicial', 'justicia'),
    ('3.4', r'servicios de proximidad|personas mayores que viven solas', 'social'),
    ('3.4', r'planes verdes', 'energia'),
]


def filas_pagina(pagina):
    """Agrupa los spans de una página por coordenada y, ordenados por x."""
    raw = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = sorted(l['spans'], key=lambda s: s['bbox'][0])
            txt = ''.join(s['text'] for s in spans).strip()
            if not txt:
                continue
            raw.append((l['bbox'][1], l['bbox'][0], round(spans[0]['size'], 1), spans[0]['font'], txt))
    raw.sort(key=lambda r: (r[0], r[1]))
    grupos = []
    for r in raw:
        if grupos and abs(grupos[-1][0][0] - r[0]) < 3.5:
            grupos[-1].append(r)
        else:
            grupos.append([r])

    out = []
    for g in grupos:
        g.sort(key=lambda r: r[1])
        txt = ' '.join(r[4] for r in g)
        y0, x0 = g[0][0], g[0][1]
        if y0 > 750 or (y0 < 55 and txt.isdigit()) or (x0 > 470 and txt.isdigit()):
            continue
        es_bold = all('Bold' in r[3] for r in g if r[4] not in ('-', '·', '•'))
        out.append({
            'y': y0,
            'x': x0,
            'sz': max(r[2] for r in g),
            'bold': es_bold,
            'texto': re.sub(r'\s+', ' ', txt).strip(),
        })
    return out


def presentacion(doc):
    """Extrae el capítulo I «Un contrato con los ciudadanos» (pp. 3-5) como presentación."""
    piezas = []
    for pno in (3, 4, 5):
        for f in filas_pagina(doc[pno - 1]):
            t = f['texto']
            if pno == 3 and f['y'] < 200:
                continue
            piezas.append(t)
    return unir(piezas)


def detectar_inicio_propuestas(t):
    """True si la línea abre el bloque de propuestas de la sección actual."""
    if re.match(r'^Nuestras\s+propuestas\s*:?$', t, re.I):
        return True
    if 'Nuestras propuestas:' in t:
        return True
    return False


def es_cabecera_seccion(f, pno):
    """Detecta cabeceras de sección numeradas o capítulos sin subsecciones."""
    t = f['texto']
    if f['sz'] >= 13.5:
        if pno in (80, 85, 90) and re.match(r'^(VI|VII|VIII)\.\s+', t):
            return True
        return False
    if f['bold'] and f['x'] < 92:
        if re.match(r'^(III|II|IV|V|IX|X|XI)\s*\.\s*\d+(?:\s*\.\s*\d+)?\.?\s+', t):
            return True
    return False


def parse(doc):
    bloques = [
        {'id': bid, 'titulo': tit, 'lema': '', 'cita': '', 'intro': '', 'pagina': pno}
        for bid, pno, tit in BLOQUES_DEF
    ]
    secciones = []
    medidas_raw = []

    sec_por_inicio = {}
    for pno, info in SECCIONES_POR_PAGINA.items():
        sec_por_inicio.setdefault(pno, []).append(info)

    cur_sec = None
    in_props = False
    cur_sub_idx = None
    cur_sub_tit = None
    cur_item = None
    cur_sub_item_pend = None  # para detectar subviñetas · dentro de un item -
    in_intro_prose = False
    intro_lines = []
    last_x = 0.0

    def cerrar_item():
        nonlocal cur_item, cur_sub_item_pend
        if cur_sub_item_pend and cur_item is not None:
            cur_item['sub_bullets'].append(cur_sub_item_pend)
            cur_sub_item_pend = None
        if cur_item and cur_item['piezas']:
            medidas_raw.append(cur_item)
        cur_item = None

    def cerrar_intro():
        nonlocal intro_lines
        if cur_sec and intro_lines and not cur_sec['intro']:
            cur_sec['intro'] = unir(intro_lines)
        intro_lines = []

    # Mapa exacto de marcas de sección por página + prefijo
    # Para páginas que empiezan una sección nueva en cierto patrón:
    SECCION_PATRON = [
        (15, r'^II\.\s*2\.', ('1.1', 1, 'Un renovado compromiso con la familia', 'familia', False)),
        (18, r'^III\.\s*3\.', ('1.2', 1, 'Más atención a las personas mayores', 'social', False)),
        (19, r'^III\s*\.4\.', ('1.3', 1, 'Mayor integración de las personas discapacitadas', 'social', False)),
        (21, r'^III\s*\.5\.', ('1.4', 1, 'Más protagonismo de los jóvenes', 'familia', False)),
        (23, r'^III\.\s*6\.', ('1.5', 1, 'Promover la igualdad de oportunidades de la mujer', 'social', False)),
        (24, r'^III\.\s*7\.', ('1.6', 1, 'Protección a los consumidores', 'administracion', False)),
        (25, r'^III\.\s*8\.', ('1.7', 1, 'Sanidad y atención sociosanitaria', 'sanidad', False)),
        (29, r'^III\.\s*9\.\s*DROGAS', ('1.8', 1, 'Drogas', 'sanidad', False)),
        (31, r'^III\.\s*9\.\s*DEPORTE', ('1.9', 1, 'Deporte saludable y al alcance de todos', 'identidad', False)),
        (32, r'^IV\.\s*1\.\s*HACIA', ('2.1', 2, 'Hacia la sociedad del pleno empleo', 'empleo', True)),
        (39, r'^IV\s*\.2\.', ('2.2', 2, 'Mejorar la calidad de la educación', 'educacion', True)),
        (43, r'^IV\.\s*2\.\s*2\.', ('2.3', 2, 'Una Universidad abierta a Europa', 'educacion', False)),
        (44, r'^IV\.\s*3\.', ('2.4', 2, 'Innovación y sociedad de la información', 'innovacion', True)),
        (46, r'^IV\.\s*4\.', ('2.5', 2, 'Cohesión territorial: ordenación del territorio e infraestructuras', 'infraestructuras', False)),
        (49, r'^IV\.\s*5\.', ('2.6', 2, 'Mejorar la seguridad vial', 'infraestructuras', False)),
        (50, r'^IV\.\s*6\.', ('2.7', 2, 'El medio ambiente y la conservación de la naturaleza', 'energia', True)),
        (57, r'^IV\.\s*7\.', ('2.8', 2, 'Turismo', 'innovacion', False)),
        (59, r'^IV\.\s*8\.', ('2.9', 2, 'Comercio', 'innovacion', False)),
        (61, r'^IV\.\s*9\.', ('2.10', 2, 'Artesanía', 'innovacion', False)),
        (66, r'^V\.\s*1\.\s*3\.', ('3.1', 3, 'Actuaciones de seguridad en los ámbitos autonómico y local', 'seguridad', False)),
        (69, r'^V\.\s*1\.\s*4\.', ('3.2', 3, 'Mejorar la protección civil', 'emergencias', False)),
        (70, r'^V\.\s*2\.\s*1\.', ('3.3', 3, 'La vivienda como factor de bienestar y cohesión social', 'vivienda', False)),
        (72, r'^V\.\s*2\.\s*2\.', ('3.4', 3, 'Los barrios como protagonistas de la ciudad', 'vivienda', False)),
        (74, r'^V\.\s*2\.\s*3\.', ('3.5', 3, 'Los espacios públicos como expresión de las ciudades', 'infraestructuras', False)),
        (75, r'^V\.\s*2\.\s*4\.', ('3.6', 3, 'Los equipamientos públicos como ámbitos de convivencia', 'infraestructuras', False)),
        (76, r'^V\.\s*2\.\s*5\.', ('3.7', 3, 'La movilidad urbana como objetivo de vertebración territorial', 'infraestructuras', False)),
        (78, r'^V\.\s*2\.\s*6\.', ('3.8', 3, 'La cultura como expresión del dinamismo social', 'identidad', False)),
        (80, r'^VI\.\s+', ('4.1', 4, 'Nuestro compromiso con el desarrollo del mundo rural', 'rural', False)),
        (85, r'^VII\.\s+', ('5.1', 5, 'Inmigración: legalidad e integración en una sociedad de derechos y deberes', 'inmigracion', False)),
        (90, r'^VIII\.\s+', ('6.1', 6, 'Impulso y consolidación del Estado de las Autonomías', 'territorio', False)),
        (95, r'^IX\.\s*2\.', ('7.1', 7, 'El Pacto Local', 'territorio', False)),
        (97, r'^IX\.\s*3\.', ('7.2', 7, 'Un compromiso renovado con el municipalismo', 'territorio', False)),
        (98, r'^IX\.\s*4\.', ('7.3', 7, 'Municipios y democracia', 'democracia', False)),
        (100, r'^IX\.\s*5\.', ('7.4', 7, 'Participación y protagonismo de la sociedad', 'democracia', False)),
        (105, r'^X\.\s*2\.', ('8.1', 8, 'Gestión eficaz del gasto con menos impuestos', 'fiscalidad', True)),
        (110, r'^XI\.\s*2\.', ('9.1', 9, 'Comunicación de la Administración con los ciudadanos', 'administracion', False)),
        (111, r'^XI\.\s*3\.', ('9.2', 9, 'Innovar la política de recursos humanos', 'administracion', False)),
    ]

    def buscar_sec(pno, t):
        for p, pat, info in SECCION_PATRON:
            if p == pno and re.match(pat, t):
                return info
        return None

    cur_info = None
    skip_until_sec = False  # Para omitir IV.1.1/IV.1.2 (logros previos) antes de IV.1.3 Nuestras propuestas
    skip_header_cont = False  # Para omitir la línea de continuación de un título de sección partido en 2 líneas

    for pno in range(11, len(doc) + 1):
        for f in filas_pagina(doc[pno - 1]):
            t = f['texto']

            info = buscar_sec(pno, t)
            if info is not None:
                cerrar_item()
                cerrar_intro()
                sid, bid, tit, cat, has_groups = info
                cur_sec = {
                    'id': sid,
                    'bloque': bid,
                    'titulo': tit,
                    'tituloFrase': tit,
                    'intro': '',
                    'pagina': pno,
                    'subapartados': [],
                    '_cat': cat,
                    '_has_groups': has_groups,
                }
                secciones.append(cur_sec)
                cur_info = info
                in_props = False
                cur_sub_idx = None
                cur_sub_tit = None
                skip_until_sec = (sid == '2.1')  # IV.1.1 y IV.1.2 son logros previos hasta IV.1.3
                skip_header_cont = f['bold'] and not t.endswith(('FAMILIA', 'MAYORES', 'DISCAPACITADAS', 'JOVENES', 'MUJER', 'CONSUMIDORES', 'SOCIOSANITARIA', 'DROGAS', 'TODOS', 'EMPLEO', 'EDUCACION', 'INFORMACIÓN', 'EUROPA', 'VIAL', 'NATURALEZA', 'TURISMO', 'COMERCIO', 'ARTESANÍA', 'LOCAL', 'MUNICIPALISMO', 'DEMOCRACIA.', 'IMPUESTOS', 'CIUDADANOS', 'HUMANOS'))
                continue

            # Nuevo capítulo principal o sub-bloque (V.1, V.2, III..XI): cerrar estado previo
            if f['sz'] >= 13.5 and re.match(r'^(III|IV|V|VI|VII|VIII|IX|X|XI)\.\s*', t):
                cerrar_item()
                cerrar_intro()
                in_props = False
                skip_header_cont = True
                continue
            if f['bold'] and f['x'] < 92 and re.match(r'^V\.\s*[12]\.\s+[A-ZÁÉÍÓÚÑ]+', t):
                cerrar_item()
                cerrar_intro()
                in_props = False
                skip_header_cont = False
                continue

            if skip_header_cont:
                skip_header_cont = False
                if f['bold'] and len(t.split()) <= 4:
                    continue

            if cur_sec is None:
                continue

            # Ignorar sub-cabeceras narrativas previas de IV.1.1, IV.1.2, V.1.1, V.1.2, IX.1, X.1, XI.1
            if cur_sec['id'] == '2.1' and re.match(r'^IV\.\s*1\.\s*3\.', t):
                skip_until_sec = False
                skip_header_cont = True
                continue
            if skip_until_sec:
                continue

            # Detectar comienzo de propuestas en cada sección
            if detectar_inicio_propuestas(t):
                cerrar_item()
                cerrar_intro()
                in_props = True
                continue
            if cur_sec['id'] == '2.6' and 'Plan Estratégico Básico de Seguridad Vial' in t:
                in_props = False  # espera a la línea con «en:»
                intro_lines.append(t)
                continue
            if cur_sec['id'] == '2.6' and t.endswith('en:') and not in_props:
                intro_lines.append(t)
                cerrar_intro()
                in_props = True
                continue
            if cur_sec['id'] == '7.3' and 'tres grandes líneas de actuación:' in t:
                intro_lines.append(t)
                cerrar_intro()
                in_props = True
                continue
            if cur_sec['id'] == '4.1' and 'formulamos los siguientes compromisos:' in t:
                intro_lines.append(t)
                cerrar_intro()
                in_props = True
                continue

            if not in_props:
                # Saltar líneas de cabecera en mayúsculas de capítulo (segunda línea del título 13.8pt o sub-cabecera bold)
                if f['sz'] >= 13.5 or (f['bold'] and re.match(r'^(IV\.1\.|IV\.\s*2\.1\.|Los avances|AUTONOMIAS\.?$|La segunda|POTENCIACIÓN)', t, re.I)):
                    continue
                intro_lines.append(t)
                continue

            # --- Dentro de propuestas ---
            sid = cur_sec['id']
            has_groups = cur_sec['_has_groups']

            # Sub-secciones internas «a) ...» / «b) ...» (p. ej. III.8, III.9 Drogas, V.2.1, VI)
            if re.match(r'^[ab]\)\s+', t) and f['x'] < 105 and (
                sid in ('1.7', '1.8', '3.3', '4.1')
            ):
                cerrar_item()
                sub_t = re.sub(r'^[ab]\)\s+', '', t).rstrip('.:').strip()
                if sid == '1.7' and sub_t.startswith('En este nuevo marco'):
                    sub_t = 'Comunidades Autónomas (Sanidad)'
                elif sid == '1.7' and 'Corporaciones Locales' in sub_t:
                    sub_t = 'Corporaciones Locales' + (' (Atención sociosanitaria)' if len(cur_sec['subapartados']) >= 2 else ' (Sanidad)')
                elif sid == '1.7' and 'Comunidades Autónomas' in sub_t:
                    sub_t = 'Comunidades Autónomas (Atención sociosanitaria)'
                elif sid == '1.8' and sub_t.startswith('Los Planes Autonómicos'):
                    sub_t = 'Planes Autonómicos sobre drogas'
                elif sid == '1.8' and 'Municipal' in sub_t:
                    sub_t = 'Ámbito municipal'
                cur_sub_idx = len(cur_sec['subapartados'])
                cur_sub_tit = frase_titulo(sub_t)
                cur_sec['subapartados'].append({'titulo': cur_sub_tit, 'intro': ''})
                # En III.9 Drogas, el punto «a) Los Planes Autonómicos... tres objetivos básicos:» introduce las 3 viñetas siguientes
                if sid == '1.8' and sub_t == 'Planes Autonómicos sobre drogas':
                    cur_sec['subapartados'][cur_sub_idx]['intro'] = t
                continue

            # En III.6 (p.23) «a) Comunidades Autónomas:» y «b) Corporaciones Locales:» dentro de violencia de género
            if sid == '1.5' and cur_item is not None and re.match(r'^[ab]\)\s+', t) and f['bold']:
                if cur_sub_item_pend:
                    cur_item['sub_bullets'].append(cur_sub_item_pend)
                    cur_sub_item_pend = None
                continue

            # En III.8 (Sanidad p.28), pausa narrativa entre Sanidad y Atención Sociosanitaria
            if sid == '1.7' and f['bold'] and f['x'] < 105 and 'Atención Socio-Sanitaria' in t:
                cerrar_item()
                in_props = False
                intro_lines = [t]
                continue

            # En IX.2 (p.97) y VIII (p.93) y XI.3 (p.112-113): prosa de cierre tras las viñetas
            if sid in ('6.1', '7.1', '7.2', '8.1', '9.2') and f['x'] < 105 and not t.startswith(('-', '·', '•')):
                # En X.2 p.106 hay un párrafo introductorio justo bajo «Nuestras propuestas:» antes de la primera viñeta
                if sid == '8.1' and not cur_item and not cur_sec['subapartados']:
                    cur_sec['intro'] = (cur_sec['intro'] + ' ' + t).strip()
                    continue
                # En VII p.88 también hay un párrafo introductorio bajo «Nuestras propuestas:»
                if not cur_item:
                    continue
                # En XI.3 p.112-113: párrafo final con compromiso de planes de pensiones
                if cur_item is not None and f['y'] > 0:
                    cerrar_item()
                    if sid in ('6.1', '7.1', '7.2', '9.2'):
                        in_props = False
                    continue

            if sid == '5.1' and not cur_item and f['x'] < 105 and not t.startswith(('-', '·', '•')):
                cur_sec['intro'] = (cur_sec['intro'] + ' ' + t).strip()
                continue

            # En IV.6 (p.52-54), X.2 (p.106): frases introductorias bajo un subapartado antes de sus viñetas
            if has_groups and f['x'] < 105 and not t.startswith(('-', '·', '•')):
                if cur_sub_idx is not None and cur_item is None:
                    cur_sec['subapartados'][cur_sub_idx]['intro'] = (
                        cur_sec['subapartados'][cur_sub_idx]['intro'] + ' ' + t
                    ).strip()
                    continue

            # Detectar viñetas `-`, `·`, `•`
            m_bul = re.match(r'^([-·•])\s*(.*)$', t)
            if m_bul:
                simb, resto = m_bul.group(1), m_bul.group(2).strip()
                x = f['x']

                if has_groups:
                    # En secciones con grupos (`IV.1.3`, `IV.2.1`, `IV.3`, `IV.6`, `X.2`):
                    # - Un `-` en negrita a x <= 105 es un subapartado temático (ej. `- Impulso al diálogo social`).
                    #   En X.2, `- Medidas a favor de...` es grupo, y `- En el Impuesto sobre Actividades Económicas.` (x=113.4) es sub-grupo.
                    if simb == '-' and x <= 105 and f['bold']:
                        cerrar_item()
                        sub_t = frase_titulo(resto.rstrip('.:'))
                        cur_sub_idx = len(cur_sec['subapartados'])
                        cur_sub_tit = sub_t
                        cur_sec['subapartados'].append({'titulo': sub_t, 'intro': ''})
                        continue
                    if sid == '8.1' and simb == '-' and x > 105 and f['bold'] and 'Actividades Económicas' in resto:
                        # Sub-encabezado en X.2 («- En el Impuesto sobre Actividades Económicas.»)
                        cerrar_item()
                        continue
                    # En X.2, viñetas `•` a x >= 125 son sub-viñetas del punto IRPF
                    if simb == '•' and x >= 125 and cur_item is not None:
                        if cur_sub_item_pend:
                            cur_item['sub_bullets'].append(cur_sub_item_pend)
                        cur_sub_item_pend = [resto] if resto else []
                        continue
                    # En X.2 p.107, `· Inicio de actividad.` / `· Creación de empleo.` a x>=125 son propuestas bajo IAE
                    if sid == '8.1' and x >= 125 and simb == '·':
                        cerrar_item()
                        cur_item = {
                            'pagina': pno, 'sec': cur_sec, 'sub_idx': cur_sub_idx, 'sub_tit': cur_sub_tit,
                            'piezas': ['En el Impuesto sobre Actividades Económicas (' + resto.rstrip('.') + ').'] if resto else [],
                            'sub_bullets': [],
                        }
                        continue
                    # En IV.6 p.56, 3 medidas bajo Aguas usan `-` a x=112.2 igual que `·`
                    if (simb == '·' and x >= 108) or (sid == '2.7' and simb == '-' and x >= 108):
                        cerrar_item()
                        cur_item = {
                            'pagina': pno, 'sec': cur_sec, 'sub_idx': cur_sub_idx, 'sub_tit': cur_sub_tit,
                            'piezas': [resto] if resto else [],
                            'sub_bullets': [],
                        }
                        continue
                else:
                    # En IX.2 p.97, «- Empleo» y «- Protección Civil.» a x=113.4 continúan la lista «·» de competencias
                    if sid == '7.1' and simb == '-' and x >= 110 and cur_item is not None:
                        if cur_sub_item_pend:
                            cur_item['sub_bullets'].append(cur_sub_item_pend)
                        cur_sub_item_pend = [resto] if resto else []
                        continue
                    # Secciones planas: `-` a x <= 116 es una medida; `·` a x >= 110 es sub-viñeta de esa medida
                    if simb == '-' and x <= 116:
                        cerrar_item()
                        cur_item = {
                            'pagina': pno, 'sec': cur_sec, 'sub_idx': cur_sub_idx, 'sub_tit': cur_sub_tit,
                            'piezas': [resto] if resto else [],
                            'sub_bullets': [],
                        }
                        continue
                    if simb == '·' and cur_item is not None and x >= 110:
                        if cur_sub_item_pend:
                            cur_item['sub_bullets'].append(cur_sub_item_pend)
                        cur_sub_item_pend = [resto] if resto else []
                        continue

            # Continuación de línea de un item o sub-item activo
            if cur_sub_item_pend is not None:
                # En III.2 p.17 tras las subviñetas · del IRPF siguen dos párrafos dentro de la misma medida
                if f['x'] >= 120:
                    cur_sub_item_pend.append(t)
                    continue
                cur_item['sub_bullets'].append(cur_sub_item_pend)
                cur_sub_item_pend = None

            if cur_item is not None:
                # En X.2 p.106, tras «• Acogimiento...» sigue «Todo ello se realizará...» a x=130.2
                cur_item['piezas'].append(t)

    cerrar_item()
    cerrar_intro()

    # Limpiar claves internas de secciones y construir medidas finales
    medidas = []
    for item in medidas_raw:
        sec = item['sec']
        sid = sec['id']
        completo = unir(item['piezas'])
        if item['sub_bullets']:
            subs = [unir(sb) for sb in item['sub_bullets'] if sb]
            # Si la última subviñeta de III.2 p.17 absorbed «Además se establecerá...», separarla limpiamente
            if subs:
                completo = completo.rstrip() + '\n\n' + '\n\n'.join('– ' + s for s in subs)
        # Limpiar separador de sub-viñetas si hay frase suelta detrás (caso p.17)
        completo = re.sub(r'\s*Además se establecerá una deducción', '\n\nAdemás se establecerá una deducción', completo)
        completo = re.sub(r'\s*Todo ello se realizará atendiendo', '\n\nTodo ello se realizará atendiendo', completo)

        titulo, sigue = titulo_y_texto(completo)
        titulo = titulo.rstrip(' .:')
        if len(titulo) > 125:
            titulo = titulo[:122].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
            texto = completo
        else:
            texto = sigue

        cat = CAT_SUBAPARTADO.get(item['sub_tit'], sec['_cat'])
        for r_sid, pat, r_cat in REGLAS_MEDIDA:
            if sid == r_sid and re.search(pat, completo, re.I):
                cat = r_cat
                break
        assert cat in CATEGORIAS_VALIDAS, f'Categoría inválida: {cat}'

        medidas.append({
            'n': len(medidas) + 1,
            'bloque': sec['bloque'],
            'seccion': sid,
            'pagina': item['pagina'],
            'subapartado': item['sub_idx'],
            'titulo': titulo,
            'tituloFrase': titulo,
            'texto': texto,
            'oculta': False,
            'categoria': cat,
            'colectivos': coincidencias(completo, COLECTIVOS),
            'palancas': coincidencias(completo, PALANCAS),
            'territorios': coincidencias(completo, TERRITORIOS),
            'cifras': [],
            'plazo': None,
            'deroga': None,
            '_completo': completo,
        })

    for s in secciones:
        del s['_cat']
        del s['_has_groups']

    # Comprobar que cada bloque y sección tiene medidas
    usadas_sec = {m['seccion'] for m in medidas}
    vacias = [s['id'] for s in secciones if s['id'] not in usadas_sec]
    assert not vacias, f'Secciones sin medidas: {vacias}'

    return bloques, secciones, medidas


CIFRAS_CFG = [
    {
        'valor': '400.000',
        'unidad': 'plazas de preescolar y guarderías',
        'texto': 'Creación en 4 años de 400.000 nuevas plazas de centros de preescolar y guarderías para menores de 3 años',
        'contexto': '400.000 nuevas plazas',
    },
    {
        'valor': '90 %',
        'unidad': 'bonificación del IBI',
        'texto': 'Bonificación de hasta el 90 % en el IBI de la vivienda habitual para familias numerosas',
        'contexto': 'hasta el 90% de la cuota íntegra',
    },
    {
        'valor': '20.000',
        'unidad': 'nuevas plazas policiales',
        'texto': 'Aumento de 20.000 nuevas plazas en los Cuerpos y Fuerzas de Seguridad del Estado',
        'contexto': '20.000 nuevas plazas',
    },
    {
        'valor': '50 %',
        'unidad': 'bonificación del IAE',
        'texto': 'Bonificación de hasta el 50 % en el IAE para nuevas empresas, creación de empleo indefinido y energías renovables',
        'contexto': 'energías renovables o sistemas de cogeneración',
    },
    {
        'valor': '75 %',
        'unidad': 'bonificación IVTM ecológico',
        'texto': 'Incremento de la bonificación ecológica en el Impuesto sobre Vehículos de Tracción Mecánica hasta el 75 %',
        'contexto': 'hasta el 75 por ciento',
    },
    {
        'valor': '95 %',
        'unidad': 'bonificación del ICIO solar',
        'texto': 'Bonificación de hasta el 95 % en el ICIO para obras que incorporen energía solar para autoconsumo',
        'contexto': 'energía solar para autoconsumo',
    },
]

PLAZOS_CFG = [
    {
        'plazo': '4 años',
        'texto': 'Creación de 400.000 nuevas plazas de centros de preescolar y guarderías en 4 años',
        'prueba': 'crearán en 4 años 400.000 nuevas plazas',
    },
    {
        'plazo': '2002-2005',
        'texto': 'Ejecución del Plan de Vivienda 2002-2005 en alquiler, rehabilitación y patrimonio público de suelo',
        'prueba': 'Plan de Vivienda 2002-2005',
    },
    {
        'plazo': '5 años',
        'texto': 'Bonificación de hasta el 50 % en el IAE durante cinco años para quienes inicien actividad empresarial',
        'prueba': 'durante los cinco años de actividad siguientes',
    },
    {
        'plazo': 'Legislatura',
        'texto': 'Supresión progresiva del Impuesto sobre Sucesiones para hijos y cónyuges durante la legislatura autonómica',
        'prueba': 'próxima legislatura autonómica',
    },
]


def main():
    args = sys.argv[1:]
    pdf_path = Path(args[0]) if len(args) >= 1 and not args[0].startswith('--') else DEFAULT_PDF
    out_path = Path(args[1]) if len(args) >= 2 and not args[1].startswith('--') else DEFAULT_OUT

    with pymupdf.open(pdf_path) as doc:
        assert len(doc) == 113, f'Esperadas 113 páginas, hay {len(doc)}'
        bloques, secciones, medidas = parse(doc)
        texto_pres = presentacion(doc)

    def buscar(prueba):
        halladas = [m for m in medidas if prueba in m['_completo']]
        assert len(halladas) == 1, f'«{prueba}» está en {len(halladas)} medidas'
        return halladas[0]

    cifras = []
    for c in CIFRAS_CFG:
        m = buscar(c['contexto'])
        frag = frase_con(m['_completo'], c['contexto'])
        if frag not in m['cifras']:
            m['cifras'].append(frag)
        cifras.append({**c, 'medida': m['n']})

    plazos = []
    for p in PLAZOS_CFG:
        m = buscar(p['prueba'])
        assert not m['plazo'], f"La medida {m['n']} ya tiene plazo"
        m['plazo'] = p['plazo']
        plazos.append({'plazo': p['plazo'], 'texto': p['texto'], 'medida': m['n']})

    for m in medidas:
        del m['_completo']

    programa = {
        'id': 'pp',
        'partido': 'Partido Popular',
        'siglas': 'PP',
        'color': '#1d84ce',
        'colorClaro': '#bfddf5',
        'vacio': False,
        'programa': 'El compromiso del centro. Programa Marco Elecciones Autonómicas y Municipales 2003',
        'subtitulo': 'Programa marco autonómico y municipal del Partido Popular para las elecciones del 25 de mayo de 2003',
        'elecciones': 'Elecciones municipales · 25 de mayo de 2003',
        'pdf': '/programas/pp-marco-2003.pdf',
        'fuentePdf': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/pp2003.pdf',
        'paginas': 113,
        'fechaPdf': '2003-05-01',
        'unidadMedida': 'medida',
        'unidadMedidas': 'medidas',
        'observaciones': [
            'Programa marco estatal del Partido Popular para las elecciones autonómicas y municipales del 25 de mayo de 2003 (113 páginas PDF).',
            'Se extraen las propuestas programáticas de los capítulos III a XI (epígrafes «Nuestras propuestas» y listados de compromisos de seguridad vial y democracia local); los capítulos introductorios I-II y los balances previos de gestión no se cuentan como medidas.',
        ],
        'notaMetodo': 'Extracción automática del PDF original ({pdf}) por bloques, capítulos y listas de propuestas ({n} medidas). Las categorías, colectivos y palancas se asignan por reglas y palabras clave.',
        'presentacion': {
            'titulo': 'I. Un contrato con los ciudadanos',
            'texto': texto_pres,
        },
        'cifras': cifras,
        'plazos': plazos,
        'ordenPlazos': ['Legislatura', '4 años', '5 años', '2002-2005'],
        'verbos': [],
        'bloques': bloques,
        'secciones': secciones,
        'medidas': medidas,
    }

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(programa, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')

    if '--depurar' in args:
        dep_path = Path(args[args.index('--depurar') + 1])
        with dep_path.open('w', encoding='utf-8') as v:
            v.write(f"PRESENTACIÓN\n{texto_pres}\n")
            for b in bloques:
                v.write(f"\n######## BLOQUE {b['id']} {b['titulo']}\n")
                for s in (x for x in secciones if x['bloque'] == b['id']):
                    v.write(f"\n  == SECCIÓN {s['id']} {s['titulo']} (subs={len(s['subapartados'])})\n")
                    if s['intro']:
                        v.write(f"  INTRO: {s['intro'][:250]}...\n")
                    for m in (x for x in medidas if x['seccion'] == s['id']):
                        v.write(f"    #{m['n']} p{m['pagina']} sub={m['subapartado']} [{m['categoria']}] {m['titulo']}\n    {m['texto']}\n")

    print(f'pp-marco-2003: {len(medidas)} medidas, {len(secciones)} secciones, {len(bloques)} bloques, cifras={len(cifras)}, plazos={len(plazos)}')


if __name__ == '__main__':
    main()
