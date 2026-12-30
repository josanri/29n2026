"""Extrae el programa del Partido Humanista para las elecciones al Parlamento Europeo de 2009 (5 páginas).

Maquetación del PDF (captura web de partidohumanista.es archivada por GVA Argos):
- Página 1: introducción («Propuesta para Europa»).
- Páginas 1–5: bajo «PROPUESTAS», 7 bloques encabezados por «SÍ ...» con 45 propuestas numeradas (`1)` a `12)`).

Uso: python scripts/programas/extract_ph_eu_2009.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

TOTAL = 45
PIE_RE = re.compile(
    r'^(?:Página \d+ de \d+|Partido Humanista de España - Propuesta para Europa|25/05/2009|http://www\.partidohumanista\.es/.*)$'
)
BLOQUE_RE = re.compile(r'^S[ÍI]\s+.+$')
ITEM_RE = re.compile(r'^(\d{1,2})\)\s*(.+)$')


def presentacion(doc):
    piezas = []
    for raw in doc[0].get_text('text').splitlines():
        t = limpiar(raw)
        if not t or t == 'Propuesta para Europa' or PIE_RE.match(t):
            continue
        if t == 'PROPUESTAS':
            break
        piezas.append(t)
    return unir(piezas)


def parse(doc):
    apartados, puntos = [], []
    en_propuestas = False
    actual = None
    en_bloque_tit = False

    for numero in range(1, len(doc) + 1):
        for raw in doc[numero - 1].get_text('text').splitlines():
            t = limpiar(raw)
            if not t or PIE_RE.match(t):
                continue
            if t == 'PROPUESTAS':
                en_propuestas = True
                continue
            if not en_propuestas:
                continue

            if BLOQUE_RE.match(t):
                apartados.append({'titulo': t, 'pagina': numero})
                en_bloque_tit = True
                actual = None
                continue

            m_item = ITEM_RE.match(t)
            if m_item:
                en_bloque_tit = False
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [m_item.group(2)]}
                puntos.append(actual)
                continue

            if en_bloque_tit and apartados:
                apartados[-1]['titulo'] = unir([apartados[-1]['titulo'], t])
            elif actual is not None:
                actual['piezas'].append(t)

    return apartados, puntos


CFG = {
    'id': 'ph',
    'partido': 'Partido Humanista',
    'siglas': 'PH',
    'color': '#f97316',
    'claro': '#fed7aa',
    'programa': 'Propuesta para Europa',
    'subtitulo': 'Programa electoral del Partido Humanista para las elecciones al Parlamento Europeo del 7 de junio de 2009',
    'elecciones': 'Elecciones al Parlamento Europeo · 7 de junio de 2009',
    'pdf': '/programas/ph-europeas-2009.pdf',
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/parlamento_europeo/2009/ph_europeas2009.pdf',
    'fuenteNoOficial': True,
    'paginas': 5,
    'fecha': '2009-05-25',
    'total': TOTAL,
    'unidad': 'propuesta',
    'presentacion': presentacion,
    'presentacion_titulo': 'Propuesta para Europa',
    'retoques_titulos': {
        'SÍ ': 'Sí ',
        'DESARROLLO de una ECONOMÍA al SERVICIO de la HUMANIDAD': 'desarrollo de una economía al servicio de la humanidad',
    },
    'observaciones': [
        'Copia conservada en el archivo electoral de la Generalitat Valenciana (Argos), capturada de la web del Partido Humanista el 25 de mayo de 2009.',
        'Recoge las 45 propuestas numeradas dentro de los 7 bloques temáticos encabezados por «SÍ...».',
    ],
    'notaMetodo': (
        'El texto se extrae de la copia conservada en el archivo electoral de la Generalitat Valenciana (Argos, {pdf}): '
        '{n} propuestas numeradas repartidas en 7 bloques temáticos. La categoría principal es una asignación editorial. '
        'Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación.'
    ),
    'categorias': {
        1: 'defensa',
        2: 'energia',
        3: 'inmigracion',
        4: 'democracia',
        5: 'educacion',
        6: 'sanidad',
        7: 'empleo',
    },
    'excepciones': {
        'rural': [11, 12, 13],
        'social': [24, 25, 26],
        'exterior': [31, 32, 44],
        'administracion': [43, 45],
    },
    'cifras': [
        {
            'valor': '1 °C',
            'unidad': 'límite máximo de calentamiento global para las emisiones de GEI',
            'texto': 'Objetivo de contención del calentamiento climático sin energía nuclear',
            'contexto': 'bajo la barra de 1°C',
        },
        {
            'valor': '1 %',
            'unidad': 'del PIB europeo destinado a cooperación internacional',
            'texto': 'Condenación de la deuda externa y dotación del 1 % del PIB a cooperación',
            'contexto': '1% del producto interior bruto europeo',
        },
    ],
    'plazos': [
        {
            'plazo': '2009-2010',
            'texto': 'Apoyo a la primera Marcha Mundial para la Paz y la No violencia (02/10/2009 al 02/01/2010)',
            'prueba': '02/10/2009 al 02/01/2010',
        },
    ],
    'orden_plazos': ['2009-2010'],
    'deroga': {
        'Derogación del Tratado de Schengen': 'Tratado de Schengen y Directiva de retorno',
    },
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
