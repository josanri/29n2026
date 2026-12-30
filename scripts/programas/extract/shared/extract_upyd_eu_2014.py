"""Extrae el programa de UPyD para las elecciones al Parlamento Europeo de 2014 (52 páginas).

Maquetación del PDF:
- Página 1: portada en blanco/imagen. Páginas 2–3: «Contenido» (4 capítulos principales y secciones).
- Páginas 4–52: 4 bloques («1 – LA CONSTRUCCIÓN DEMOCRÁTICA DE EUROPA» a «4 – LA EUROPA SOCIAL...») con
  secciones (`1.1`, `1.2`, ..., `4.5`), subapartados (`1.2.1`, ..., `4.5.1`) y 141 puntos numerados (`1 -` a `141 -`).
  El punto 58 incluye una sublista numerada interna del `1 -` al `10 -` («Diez propuestas para la unión monetaria»).

Uso: python scripts/programas/extract_upyd_eu_2014.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
from prog_lib import ejecutar, limpiar, unir

TOTAL = 141
BLOQUE_RE = re.compile(r'^([1-4])\s*[–-]\s*(.+)$')
SUBSEC_RE = re.compile(r'^(\d+\.\d+\.\d+)\s*[–-]\s*(.+)$')
SEC_RE = re.compile(r'^(\d+\.\d+)\.?\s*[–-]\s*(.+)$')
PUNTO_RE = re.compile(r'^(\d{1,3})\s*[–-]\s*(.+)$')


def parse(doc):
    apartados = []
    puntos = []
    bloque_actual = 0
    seccion_actual = None
    subap_idx = None
    en_cabecera = None  # ('bloque'|'sec'|'sub', ref)
    actual_punto = None
    en_diez = False

    def asegurar_sec_inicial(blk_id, tit, pag):
        nonlocal seccion_actual
        blk = apartados[blk_id - 1]
        if not blk['secciones']:
            sid = f'{blk_id}.0'
            blk['secciones'].append({'id': sid, 'titulo': tit, 'pagina': pag, 'subapartados': []})
            seccion_actual = sid

    for numero in range(4, len(doc) + 1):
        for b in doc[numero - 1].get_text('dict')['blocks']:
            for l in b.get('lines', []):
                sp = sorted(l['spans'], key=lambda x: x['bbox'][0])
                t = limpiar(''.join(x['text'] for x in sp))
                if not t:
                    continue
                fn = sp[0]['font']
                sz = round(sp[0]['size'], 1)
                col = sp[0]['color']
                y = l['bbox'][1]

                # Número de página en pie (y > 760) o Calibri
                if (fn == 'Calibri' or y > 760) and re.fullmatch(r'\d{1,2}', t):
                    continue

                is_heading = (
                    ('Bold' in fn and col in (0x365f91, 0x4f81bd))
                    or (SEC_RE.match(t) and len(t) < 90)
                    or (SUBSEC_RE.match(t) and len(t) < 90)
                )

                if is_heading:
                    m_sub = SUBSEC_RE.match(t)
                    m_sec = SEC_RE.match(t)
                    m_blk = BLOQUE_RE.match(t)

                    if m_sub:
                        subap_tit = m_sub.group(2)
                        secs = apartados[bloque_actual - 1]['secciones']
                        if not secs:
                            asegurar_sec_inicial(bloque_actual, apartados[bloque_actual - 1]['titulo'], numero)
                        secs[-1]['subapartados'].append({'titulo': subap_tit, 'intro': ''})
                        subap_idx = len(secs[-1]['subapartados']) - 1
                        en_cabecera = ('sub', secs[-1]['subapartados'][-1])
                        actual_punto = None
                        en_diez = False
                        continue

                    if m_sec:
                        sid = m_sec.group(1)
                        tit = m_sec.group(2)
                        apartados[bloque_actual - 1]['secciones'].append({
                            'id': sid, 'titulo': tit, 'pagina': numero, 'subapartados': [],
                        })
                        seccion_actual = sid
                        subap_idx = None
                        en_cabecera = ('sec', apartados[bloque_actual - 1]['secciones'][-1])
                        actual_punto = None
                        en_diez = (sid == '3.2')
                        continue

                    if m_blk:
                        bloque_actual = int(m_blk.group(1))
                        apartados.append({'titulo': m_blk.group(2), 'pagina': numero, 'secciones': []})
                        seccion_actual = None
                        subap_idx = None
                        en_cabecera = ('bloque', apartados[-1])
                        actual_punto = None
                        en_diez = False
                        continue

                    if en_cabecera is not None:
                        _, obj = en_cabecera
                        obj['titulo'] = unir([obj['titulo'], t])
                        continue

                en_cabecera = None
                if bloque_actual == 0:
                    continue

                m_p = PUNTO_RE.match(t)
                if m_p:
                    num = int(m_p.group(1))
                    if num == len(puntos) + 1:
                        en_diez = False
                        if seccion_actual is None:
                            asegurar_sec_inicial(bloque_actual, apartados[bloque_actual - 1]['titulo'], numero)
                        actual_punto = {
                            'apartado': bloque_actual,
                            'seccion': seccion_actual,
                            'subapartado': subap_idx,
                            'pagina': numero,
                            'piezas': [m_p.group(2)],
                        }
                        puntos.append(actual_punto)
                        continue
                    elif en_diez and 1 <= num <= 10 and actual_punto is not None:
                        actual_punto['piezas'].append(f'{num}) {m_p.group(2)}')
                        continue

                if actual_punto is not None:
                    actual_punto['piezas'].append(t)

    return apartados, puntos


CFG = {
    'id': 'upyd',
    'partido': 'Unión Progreso y Democracia',
    'siglas': 'UPyD',
    'color': '#e11d74',
    'claro': '#fbcfe8',
    'programa': 'Programa Electoral Elecciones Europeas 2014',
    'subtitulo': 'Propuestas de UPyD para las elecciones al Parlamento Europeo del 25 de mayo de 2014',
    'elecciones': 'Elecciones al Parlamento Europeo · 25 de mayo de 2014',
    'pdf': '/programas/upyd-europeas-2014.pdf',
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/parlamento_europeo/2014/upyd_europeas2014.pdf',
    'fuenteNoOficial': True,
    'paginas': 52,
    'fecha': '2014-05-01',
    'total': TOTAL,
    'unidad': 'medida',
    'presentacion': 'Programa electoral de Unión Progreso y Democracia para las elecciones al Parlamento Europeo del 25 de mayo de 2014, estructurado en cuatro grandes capítulos: la construcción democrática de Europa, la unión política, la integración económica y fiscal, y la Europa social.',
    'presentacion_titulo': 'Presentación',
    'observaciones': [
        'Copia conservada en el archivo electoral de la Generalitat Valenciana (Argos).',
        'Recoge los 141 puntos numerados (1 a 141) en los 4 capítulos y sus secciones; la sublista numerada 1–10 del epígrafe 3.2 («Diez propuestas para la unión monetaria») se integra dentro del punto 58.',
    ],
    'notaMetodo': (
        'El texto se extrae de la copia conservada en el archivo electoral de la Generalitat Valenciana (Argos, {pdf}): '
        '{n} puntos numerados (1 a 141) agrupados en los 4 capítulos y {sections} secciones del índice. '
        'La categoría principal es una asignación editorial.'
    ),
    'categorias': {
        1: 'democracia',
        2: 'democracia',
        3: 'innovacion',
        4: 'empleo',
    },
    'categorias_seccion': {
        '1.0': 'democracia', '1.1': 'democracia', '1.2': 'democracia',
        '2.1': 'democracia', '2.2': 'democracia', '2.3': 'exterior',
        '3.1': 'fiscalidad', '3.2': 'fiscalidad', '3.3': 'energia', '3.4': 'innovacion',
        '4.0': 'social', '4.1': 'empleo', '4.2': 'sanidad', '4.3': 'educacion', '4.4': 'identidad', '4.5': 'social',
    },
    'excepciones': {
        'justicia': [33, 36, 37],
        'defensa': [42, 43, 44, 45, 46, 47],
        'inmigracion': [48, 49, 50],
        'rural': [73, 74, 75, 76, 77, 78, 79, 80, 81],
        'innovacion': [105, 106, 107, 108, 109, 115, 116, 117],
        'seguridad': [124, 128],
        'familia': [125],
        'mayores': [],
    },
    'cifras': [
        {
            'valor': '3 %',
            'unidad': 'del PIB en inversión en I+D como objetivo del Tratado de Lisboa',
            'texto': 'Objetivo europeo de inversión en investigación y desarrollo',
            'contexto': 'objetivo de un 3% del PIB en inversión en I+D',
        },
        {
            'valor': '80 millones',
            'unidad': 'de ciudadanos de la UE con discapacidad',
            'texto': 'Población afectada por discapacidad recogida en el programa',
            'contexto': 'Casi 80 millones de ciudadanos de la UE',
        },
    ],
    'plazos': [
        {
            'plazo': '2015',
            'texto': 'Consecución de un mercado único digital europeo en 2015',
            'prueba': 'digital europeo en el 2015',
        },
    ],
    'orden_plazos': ['2015'],
    'deroga': {},
}
# Limpiar clave vacía no válida en excepciones
CFG['excepciones'].pop('mayores', None)

if __name__ == '__main__':
    ejecutar(CFG, parse)
