"""Extrae el programa de gobierno del PSOE de Castilla y León para las elecciones autonómicas del 13 de febrero de 2022 (286 páginas).

Maquetación del PDF (Word):
- Páginas 1-9: portada, índice (págs. 3-4) y presentación de Luis Tudanca (págs. 5-9).
- Páginas 10-11: «Mis 10 primeras decisiones» (`1.-` a `10.-`).
- Páginas 12-286: 5 áreas divididas en 23 secciones temáticas (`1.1.` a `5.4.`).
- Las propuestas aparecen como ítems con viñeta (`•`, `\uf0b7`, `▪`, `●`) o numerados (`1.-` a `10.-` en el primer bloque).
- Las viñetas de diagnóstico puramente descriptivas en las introducciones se evitan donde hay epígrafe de medidas; los números de página sueltos y cabeceras se omiten.

Uso: python scripts/programas/extract_psoe_cyl_2022.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

BLOQUES = [
    (10, 11, 'Mis 10 primeras decisiones', 'democracia'),
    (13, 32, 'Lucha contra la despoblación', 'rural'),
    (33, 39, 'Ordenación del territorio', 'territorio'),
    (40, 46, 'Desarrollo rural', 'rural'),
    (47, 57, 'Medio ambiente', 'energia'),
    (58, 64, 'Infraestructuras y transporte', 'infraestructuras'),
    (66, 104, 'Economía, empleo e industria', 'empleo'),
    (105, 112, 'Agricultura y ganadería', 'rural'),
    (114, 140, 'Sanidad', 'sanidad'),
    (141, 163, 'Educación y ciencia', 'educacion'),
    (164, 186, 'Derechos sociales y política social', 'social'),
    (187, 192, 'Hacer realidad el derecho a la vivienda', 'vivienda'),
    (193, 203, 'Mujer e igualdad', 'social'),
    (204, 214, 'Juventud', 'social'),
    (215, 217, 'LGTBI+', 'social'),
    (218, 224, 'Memoria histórica', 'identidad'),
    (226, 239, 'Cultura', 'identidad'),
    (240, 248, 'Patrimonio cultural', 'identidad'),
    (249, 254, 'Turismo', 'innovacion'),
    (255, 260, 'Deporte', 'identidad'),
    (262, 267, 'Buen gobierno y buena administración', 'democracia'),
    (268, 271, 'Administración autonómica', 'administracion'),
    (272, 278, 'Función pública', 'administracion'),
    (279, 286, 'Política municipal', 'administracion'),
]

NUM10_RE = re.compile(r'^(\d{1,2})\.-\s*(.+)$')
BULLET_CHARS = ('•', '\uf0b7', '▪', '●', '', '', '', '')
BULLET_RE = re.compile(r'^[•\uf0b7▪●]\s*(.+)$')
SEC_HDR_RE = re.compile(r'^(?:[1-5]\.\d+\.?|[1-5]\.-?\s+[A-ZÁÉÍÓÚÑ])')


def bloque_de_pagina(pno):
    for idx, (sp, ep, _, _) in enumerate(BLOQUES, 1):
        if sp <= pno <= ep:
            return idx
    return None


def parse(doc):
    apartados = [{'titulo': tit, 'pagina': sp} for sp, _, tit, _ in BLOQUES]
    puntos = []
    cur = None

    def flush():
        nonlocal cur
        if cur:
            completo = unir(cur['piezas'])
            if len(completo) >= 20:
                puntos.append({
                    'apartado': cur['apartado'],
                    'pagina': cur['pagina'],
                    'piezas': cur['piezas'],
                })
        cur = None

    for pno in range(10, len(doc) + 1):
        ap = bloque_de_pagina(pno)
        if ap is None:
            flush()
            continue
        if cur is not None and cur['apartado'] != ap:
            flush()
        page = doc[pno - 1]
        raw = []
        for b in page.get_text('dict')['blocks']:
            if b['type'] != 0:
                continue
            for l in b['lines']:
                spans = [s for s in l['spans'] if s['text'].strip()]
                if not spans:
                    continue
                x0, y0, x1, y1 = l['bbox']
                if y0 < 45 or y0 > 785:
                    continue
                sz = max(round(s['size'], 1) for s in spans)
                txt = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
                if not txt or txt.isdigit():
                    continue
                raw.append((y0, x0, sz, txt))

        raw.sort(key=lambda t: (round(t[0] / 3.0), t[1]))
        lines = []
        i = 0
        while i < len(raw):
            y0, x0, sz, txt = raw[i]
            if txt in BULLET_CHARS and i + 1 < len(raw) and abs(raw[i + 1][0] - y0) < 5.0:
                ny0, nx0, nsz, ntxt = raw[i + 1]
                lines.append((y0, nx0, nsz, True, ntxt))
                i += 2
            else:
                bm = BULLET_RE.match(txt)
                if bm:
                    lines.append((y0, x0, sz, True, bm.group(1).strip()))
                elif txt in BULLET_CHARS:
                    pass
                else:
                    lines.append((y0, x0, sz, False, txt))
                i += 1

        prev_y = None
        for y0, x0, sz, is_bullet, txt in lines:
            if not is_bullet and (sz >= 15.5 or SEC_HDR_RE.match(txt)):
                if ap == 1 and NUM10_RE.match(txt):
                    pass
                else:
                    flush()
                    prev_y = y0
                    continue

            if ap == 1:
                m10 = NUM10_RE.match(txt)
                if m10:
                    flush()
                    cur = {'apartado': ap, 'pagina': pno, 'piezas': [m10.group(2).strip()], 'min_x': x0}
                    prev_y = y0
                    continue
                if cur is not None:
                    cur['piezas'].append(txt)
                prev_y = y0
                continue

            if is_bullet:
                flush()
                cur = {'apartado': ap, 'pagina': pno, 'piezas': [txt], 'min_x': x0}
                prev_y = y0
                continue

            if cur is not None:
                gap = (y0 - prev_y) if prev_y is not None else 0.0
                if gap < 22.0 and x0 >= cur['min_x'] - 15.0:
                    cur['piezas'].append(txt)
                else:
                    flush()
            prev_y = y0

    flush()
    return apartados, puntos


CFG = {
    'id': 'psoe',
    'partido': 'PSOE de Castilla y León',
    'siglas': 'PSOE',
    'color': '#e30613',
    'claro': '#f7b4b8',
    'comunidad': 'Castilla y León',
    'programa': 'Programa de Gobierno 2022',
    'subtitulo': 'Elecciones a las Cortes de Castilla y León (13F)',
    'elecciones': 'Elecciones a las Cortes de Castilla y León (13 de febrero de 2022)',
    'pdf': '/2022/autonomicas/castilla-y-leon/programas/psoe-programa-cyl-2022.pdf',
    'fuente': 'https://www.psoecyl.com/8w/wp-content/uploads/2022/01/Programa-electoral-psoecyl-2022_DEF.pdf',
    'paginas': 286,
    'fecha': '2022-01-25',
    'unidad': 'propuesta',
    'presentacion': '',
    'presentacion_titulo': 'Presentación',
    'observaciones': [
        'Programa de Gobierno completo del PSOE de Castilla y León para las elecciones autonómicas del 13 de febrero de 2022 (286 páginas).',
        'Incluye el bloque «Mis 10 primeras decisiones» y los 23 apartados temáticos del índice; cada punto numerado o con viñeta cuenta como una propuesta y la presentación (páginas 5 a 9) y los diagnósticos en prosa no se cuentan.',
    ],
    'categorias': {i: cat for i, (_, _, _, cat) in enumerate(BLOQUES, 1)},
    'excepciones': {},
    'retoques_titulos': {'Lgtbi+': 'LGTBI+'},
    'cifras': [
        {
            'valor': '48',
            'unidad': 'horas',
            'texto': 'Garantizar asistencia en atención primaria con una espera máxima de 48 horas',
            'contexto': 'espera máxima de 48 horas',
        },
        {
            'valor': '163 M€',
            'unidad': 'ayudas directas',
            'texto': 'Habilitar una partida inmediata de 163 millones de euros en ayudas directas para sectores afectados',
            'contexto': 'partida de 163 millones de euros de ayudas directas',
        },
        {
            'valor': '25%',
            'unidad': 'fondos europeos',
            'texto': 'Captar el 25 % de los fondos del Plan de Recuperación con orientación al reto demográfico',
            'contexto': 'captar el 25% de los fondos del plan de recuperación',
        },
        {
            'valor': '100',
            'unidad': 'Mbps',
            'texto': 'Cobertura universal de acceso a internet a 100 Mbps en Castilla y León',
            'contexto': 'acceso a internet, a 100 mbps',
        },
        {
            'valor': '35',
            'unidad': 'horas/semana',
            'texto': 'Aplicar de forma inmediata la jornada laboral de 35 horas a empleados públicos',
            'contexto': 'jornada laboral de 35 horas',
        },
    ],
    'plazos': [
        {
            'plazo': 'Inmediato',
            'texto': 'Abrir todos los consultorios médicos con atención presencial y espera máxima de 48 horas',
            'prueba': 'apertura inmediata de todos los consultorios médicos',
        },
        {
            'plazo': 'Inmediato',
            'texto': 'Habilitar 163 millones de euros en ayudas directas para los sectores más afectados',
            'prueba': 'Habilitaremos con carácter inmediato una partida de 163 millones',
        },
        {
            'plazo': 'Inmediato',
            'texto': 'Presentar un proyecto de ley de gratuidad de libros de texto y material escolar',
            'prueba': 'Presentaremos con carácter inmediato un proyecto de ley para asegurar la gratuidad',
        },
        {
            'plazo': 'Inmediato',
            'texto': 'Aplicar la jornada laboral de 35 horas en la Función Pública',
            'prueba': 'Aplicación inmediata de la jornada laboral de 35 horas',
        },
        {
            'plazo': 'Primer mes',
            'texto': 'Convocar la Conferencia de Titulares de Alcaldías y Presidencias de Diputación',
            'prueba': 'En el plazo de un mes desde la toma de posesión convocaremos la conferencia',
        },
        {
            'plazo': 'Primer año',
            'texto': 'Definir con consenso político y territorial el mapa de servicios frente a la despoblación',
            'prueba': 'Definiremos en el primer año de legislatura, con criterios de consenso',
        },
    ],
    'orden_plazos': ['Inmediato', 'Primer mes', 'Primer año'],
    'deroga': {},
}

NOTA = (
    'El texto se extrae del PDF oficial del PSOE de Castilla y León para el 13F de 2022 ({pdf}). '
    '«Mis 10 primeras decisiones» y los 23 apartados temáticos del índice forman los bloques, y cada punto numerado o con viñeta '
    'cuenta como una propuesta ({n} en total); la presentación (páginas 5 a 9) y los párrafos de diagnóstico en prosa no se cuentan. '
    'La categoría es la del bloque. Los colectivos, las palancas y los territorios se detectan con palabras clave. '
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
