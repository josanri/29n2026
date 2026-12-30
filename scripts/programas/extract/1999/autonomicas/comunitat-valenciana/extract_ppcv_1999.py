"""Extrae las propuestas del programa del Partido Popular de la Comunidad Valenciana (PP-CV) para las Corts Valencianes de 1999 (1.031 páginas).

Maquetación del PDF:
- Recopilación de 26 programas sectoriales publicados en ppcv.org (impresos en 2002) precedidos de portada de la Unitat de Documentació
  General de la Generalitat Valenciana.
- Se omiten portadas, índices, prólogos, presentaciones, agradecimientos, introducciones, diagnósticos, balances de gestión y resúmenes
  duplicados. Cada programa sectorial es un bloque y se extraen únicamente sus páginas programáticas / de propuestas o compromisos.
- Los marcadores varían según el documento sectorial: puntos numerados en negrita (`1.`, `1.-`, `1 `), apartados con letra (`a)`, `b)`),
  viñetas en Wingdings/Symbol o guiones (`- `). Los encabezados de sección (`Arial` >= 17 pt), pies de página (`Página N de M`, fecha,
  URL de `ppcv.org`) y portadillas se descartan.

Uso: python scripts/programas/extract_ppcv_1999.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

from prog_lib import ejecutar, unir

# (titulo, categoria, lista de rangos (p_inicio, p_fin) 1-indexed inclusivos, modo)
# modos: 'num' (numerados), 'num_space' (N Título en negrita), 'alpha' (a)..z)), 'wing' (viñetas Wingdings/Symbol),
#        'dash' (guiones), 'auto' (numerados si existen en negrita/12pt; si no, viñetas/guiones)
SECCIONES = [
    ('Tercera edad', 'social', [(16, 18)], 'num'),
    ('Administración local', 'administracion', [(26, 36)], 'num_space'),
    ('Agricultura, ganadería, pesca y alimentación', 'rural', [(47, 69)], 'auto'),
    ('Sociedad del bienestar y solidaridad', 'social', [(79, 92)], 'num_any'),
    ('Comercio', 'innovacion', [(110, 114)], 'wing_dash'),
    ('Cooperación al desarrollo', 'exterior', [(122, 124)], 'alpha'),
    ('Cultura', 'identidad', [(289, 306)], 'wing'),
    ('Deportes', 'identidad', [(325, 342)], 'wing'),
    ('Familia', 'familia', [(367, 384)], 'num'),
    ('Industria y energía', 'innovacion', [(403, 440)], 'auto'),
    ('Infraestructuras', 'infraestructuras', [(453, 484)], 'wing'),
    ('Política institucional', 'democracia', [(518, 528)], 'auto'),
    ('Justicia', 'justicia', [(539, 543)], 'auto'),
    ('Medio ambiente', 'energia', [(551, 562)], 'wing'),
    ('Política lingüística', 'identidad', [(583, 584)], 'wing'),
    ('Las pymes', 'innovacion', [(608, 647)], 'wing'),
    ('Sanidad', 'sanidad', [(659, 690)], 'auto'),
    ('Universidad', 'educacion', [(759, 763)], 'num'),
    ('Urbanismo', 'vivienda', [(770, 773)], 'num_or_wing'),
    ('Vivienda', 'vivienda', [(794, 812)], 'auto'),
    ('Empleo', 'empleo', [(820, 839)], 'auto'),
    ('Consumo', 'innovacion', [(853, 862)], 'num'),
    ('Drogodependencias', 'sanidad', [(874, 878), (881, 889), (892, 897), (903, 904)], 'wing'),
    ('Economía', 'administracion', [(919, 955)], 'auto'),
    ('Educación', 'educacion', [(974, 1006)], 'num'),
    ('Turismo', 'innovacion', [(1015, 1031)], 'auto'),
]

PIE_RE = re.compile(
    r'^(?:Página\s+\d+\s+de\s+\d+|\d{1,2}/\d{2}/\d{2,4}|https?://\S+)$',
    re.I,
)
NUM_RE = re.compile(r'^(\d{1,3})\s*[.\-–—)\u00ba]\s*[-–—]?\s*(.+)$')
NUM_SPACE_RE = re.compile(r'^(\d{1,2})\s+([A-ZÁÉÍÓÚÑÀÈÒÇ].+)$')
ALPHA_RE = re.compile(r'^([a-zñ])\)\s+(.+)$')
DASH_RE = re.compile(r'^[-–—•·]\s+(.+)$')
BULLET_GLYPHS = {'l', 'n', 'q', 'u', 'v', 'Ø', '¡', '§', '·', '•', 'o', '¨', '\uf0b7', '\uf06c', '\uf0a7', '\uf076', '\uf0d8'}


def lineas_pagina(pagina):
    salida = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = l.get('spans', [])
            if not spans:
                continue
            bruto = ''.join(s['text'] for s in spans).replace('\xa0', ' ')
            txt = re.sub(r'\s+', ' ', bruto).strip()
            if not txt:
                continue
            y0 = l['bbox'][1]
            if y0 < 28 or y0 > 800:
                continue
            if PIE_RE.match(txt):
                continue
            sp0 = spans[0]
            # Detectar viñeta en Wingdings/Symbol al inicio de línea
            es_wing = False
            texto_sin_vineta = txt
            if ('Wingdings' in sp0['font'] or 'Symbol' in sp0['font']) and len(sp0['text'].strip()) <= 2:
                resto = re.sub(r'\s+', ' ', ''.join(s['text'] for s in spans[1:]).replace('\xa0', ' ')).strip()
                if resto:
                    es_wing = True
                    texto_sin_vineta = resto
                else:
                    continue
            elif sp0['size'] < 8.5 and txt[:1] in BULLET_GLYPHS and len(txt) > 2 and txt[1] == ' ':
                es_wing = True
                texto_sin_vineta = txt[2:].strip()
            if len(texto_sin_vineta) < 2:
                continue
            es_bold = any('Bold' in s['font'] for s in spans[:2] if s['text'].strip())
            salida.append({
                'x': l['bbox'][0],
                'y': y0,
                'texto': texto_sin_vineta,
                'bruto': txt,
                'fuente': sp0['font'],
                'tam': sp0['size'],
                'bold': es_bold,
                'wing': es_wing,
            })
    salida.sort(key=lambda r: (r['y'], r['x']))
    return salida


def es_cabecera_grande(r):
    return r['tam'] >= 16.5 and ('Arial' in r['fuente'] or 'Helvetica' in r['fuente'])


def es_inicio(r, modo):
    t = r['texto']
    # Ignorar cabeceras de página / título grande
    if es_cabecera_grande(r):
        return None
    if modo == 'num':
        m = NUM_RE.match(t)
        if m and (r['bold'] or r['tam'] >= 11.0):
            # Evitar años tipo "1999. ..." o fechas
            if int(m.group(1)) <= 200:
                return m.group(2).strip()
        return None
    if modo == 'num_space':
        m = re.match(r'^(\d{1,2})\.?\s+([A-ZÁÉÍÓÚÑÀÈÒÇ].+)$', t)
        if m and r['bold'] and int(m.group(1)) <= 50 and len(m.group(2).strip()) >= 12:
            return m.group(2).strip()
        return None
    if modo == 'num_any':
        m = NUM_RE.match(t)
        if m and r['tam'] >= 11.0 and int(m.group(1)) <= 200 and len(m.group(2).strip()) >= 12:
            return m.group(2).strip()
        return None
    if modo == 'num_or_wing':
        m = NUM_RE.match(t)
        if m and r['tam'] >= 11.0 and int(m.group(1)) <= 200 and len(m.group(2).strip()) >= 12:
            return m.group(2).strip()
        if r['wing']:
            return t
        return None
    if modo == 'alpha':
        m = ALPHA_RE.match(t)
        if m:
            return m.group(2).strip()
        return None
    if modo == 'wing':
        if r['wing']:
            return t
        return None
    if modo == 'dash':
        m = DASH_RE.match(t)
        if m and r['x'] < 135:
            return m.group(1).strip()
        return None
    if modo == 'wing_dash':
        if r['wing']:
            return t
        m = DASH_RE.match(t)
        if m and r['x'] < 135:
            return m.group(1).strip()
        return None
    # 'auto': priorizar numerados en negrita; luego viñetas Wingdings; luego guiones
    m = NUM_RE.match(t)
    if m and r['bold'] and int(m.group(1)) <= 200 and len(m.group(2).strip()) >= 8:
        return m.group(2).strip()
    if r['wing']:
        return t
    return None


def limpiar_texto_medida(texto):
    texto = re.sub(r'\s+', ' ', texto).strip()
    texto = re.sub(r'\s+([.,;:!?])', r'\1', texto)
    # Quitar artefacto común de guión suave o carácter l de Wingdings pegado
    texto = re.sub(r'\s+l\s+', ' ', texto)
    texto = texto.replace('\uf0b7', '').replace('\uf06c', '').replace('\uf0a7', '')
    return texto.strip()


def extraer_seccion(doc, bloque_id, rangos, modo):
    items = []
    actual = None
    for p_ini, p_fin in rangos:
        for pno in range(p_ini, p_fin + 1):
            for r in lineas_pagina(doc[pno - 1]):
                if es_cabecera_grande(r):
                    # Un título grande en Arial >=17pt cierra la medida anterior si ya empezó
                    if actual and len(unir(actual['piezas'])) >= 25:
                        actual = None
                    continue
                if re.match(r'^(?:BALANCE DE GESTI[OÓ]N|DECLARACI[OÓ]N PROGRAM[AÁ]TICA|CONCLUSIONES|AGRADECIMIENTOS)\b', r['texto'], re.I) and r['bold']:
                    actual = None
                    continue
                if modo in ('num', 'num_any') and r['tam'] < 10.5 and not r['wing']:
                    continue
                inicio = es_inicio(r, modo)
                if inicio is not None:
                    # En modo 'num' o 'auto', si el inicio es muy corto y solo parece un epígrafe sin texto, aún lo abrimos
                    actual = {'apartado': bloque_id, 'pagina': pno, 'piezas': [inicio]}
                    items.append(actual)
                elif actual is not None:
                    # Si es una viñeta secundaria dentro de una propuesta numerada, añadirla con guion
                    prefijo = '— ' if (r['wing'] and modo in ('num', 'num_space', 'alpha')) else ''
                    # Limitar longitud de bloques gigantes de prosa pegada al final
                    if sum(len(p) for p in actual['piezas']) > 2500:
                        continue
                    actual['piezas'].append(prefijo + r['texto'])
    puntos = []
    for it in items:
        texto = limpiar_texto_medida(unir(it['piezas']))
        if len(texto) < 25:
            continue
        # Ignorar entradas que sean solo índices/títulos con puntos suspensivos o números/años sueltos
        if re.search(r'\.{5,}', texto) or re.fullmatch(r'[\d\s.,\-–—/]+', texto):
            continue
        titulo = re.split(r'(?<=[a-záéíóúñàèòç0-9)])[.:]\s+', texto, maxsplit=1)[0].rstrip('.:')
        if len(titulo) < 12 or re.fullmatch(r'[\d\s.,\-–—/]+', titulo):
            continue
        if len(titulo) > 120:
            titulo = titulo[:117].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
            cuerpo = texto
        elif len(titulo) < len(texto):
            cuerpo = texto
        else:
            cuerpo = ''
        puntos.append({
            'apartado': it['apartado'],
            'pagina': it['pagina'],
            'titulo': titulo,
            'texto': cuerpo,
        })
    return puntos


def parse(doc):
    apartados = []
    puntos = []
    for i, (titulo, _cat, rangos, modo) in enumerate(SECCIONES, 1):
        apartados.append({'titulo': titulo, 'pagina': rangos[0][0]})
        puntos.extend(extraer_seccion(doc, i, rangos, modo))
    return apartados, puntos


CFG = {
    'id': 'pp',
    'partido': 'Partido Popular de la Comunidad Valenciana (PP-CV)',
    'siglas': 'PP-CV',
    'comunidad': 'Comunitat Valenciana',
    'color': '#0056a3',
    'claro': '#a8c8e6',
    'programa': 'Programa electoral 1999',
    'subtitulo': 'Recopilación de 26 programas sectoriales del PP-CV para las elecciones a las Corts Valencianes del 13 de junio de 1999',
    'elecciones': 'Elecciones a las Corts Valencianes · 13 de junio de 1999',
    'pdf': '/programas/pp-corts-1999.pdf',
    'paginas': 1031,
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/corts_valencianes/1999/ppcv1999.pdf',
    'unidad': 'propuesta',
    'presentacion': (
        'Recopilación de los 26 programas sectoriales del Partido Popular de la Comunidad Valenciana (PP-CV) '
        'para las elecciones autonómicas del 13 de junio de 1999, publicada originalmente en ppcv.org y '
        'conservada por la Biblioteca de la Generalitat Valenciana.'
    ),
    'presentacion_titulo': 'Programa electoral',
    'observaciones': [
        'El PDF (1.031 páginas) procede de la Biblioteca de la Generalitat Valenciana y agrupa 26 programas sectoriales publicados originalmente en ppcv.org.',
        'Se extraen únicamente los apartados programáticos de propuestas y compromisos; se excluyen portadas, índices, presentaciones, introducciones, diagnósticos, balances de gestión de 1995-1999 y resúmenes duplicados.',
        'Algunas secciones (como Política lingüística) están redactadas en valenciano y el resto en castellano.',
    ],
    'categorias': {i: cat for i, (_t, cat, _r, _m) in enumerate(SECCIONES, 1)},
    'excepciones': {},
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

NOTA = (
    'El texto se extrae del PDF recopilatorio del programa del PP-CV de 1999 ({pdf}, 1.031 páginas). '
    'Cada uno de los 26 programas sectoriales constituye un bloque y se extraen {n} propuestas de sus apartados '
    'programáticos (excluyendo presentaciones, diagnósticos y balances de gestión). La categoría es la del bloque. '
    'Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. '
    'El número de página es el del PDF.'
)

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA.replace('{pdf}', CFG['pdf']).replace('{n}', str(len(datos['medidas'])))
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
