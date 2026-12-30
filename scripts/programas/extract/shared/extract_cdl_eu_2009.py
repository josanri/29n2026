"""Extrae el programa de Centro Democrático Liberal (Manifiesto ELDR) para las europeas 2009 (4 páginas).

Maquetación del PDF:
- Página 1: título («MANIFIESTO DEL ELDR PARA LAS ELECCIONES EUROPEAS DE 2009») y presentación.
- Páginas 1–4: 4 bloques temáticos («Libertades civiles», «Mercado único de la UE, crecimiento y empleo»,
  «Política medioambiental y energética», «Política de ampliación, exterior, seguridad y defensa») con
  introducción propia y 15 puntos numerados («1.» a «15.»).

Uso: python scripts/programas/extract_cdl_eu_2009.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

TOTAL = 15
BLOQUES_TITULOS = {
    'Libertades civiles',
    'Mercado único de la UE, crecimiento y empleo',
    'Política medioambiental y energética',
    'Política de ampliación, exterior, seguridad y defensa',
}
PUNTO_RE = re.compile(r'^(\d{1,2})\.\s*(.+)$')


def presentacion(doc):
    piezas = []
    for raw in doc[0].get_text('text').splitlines():
        t = limpiar(raw)
        if not t:
            continue
        if t in ('MANIFIESTO DEL ELDR PARA LAS ELECCIONES EUROPEAS', 'DE 2009',
                 'Adoptado en el congreso de Estocolmo el 31 de octubre de 2008',
                 'LOS 15 PUNTOS DE LOS LIBERALES EUROPEOS PARA LAS',
                 'ELECCIONES AL PARLAMENTO EUROPEO'):
            continue
        if t == 'Libertades civiles':
            break
        piezas.append(t)
    return unir(piezas)


def parse(doc):
    apartados, puntos = [], []
    en_cuerpo = False
    en_intro_bloque = False
    intro_piezas = []
    actual = None

    for numero in range(1, len(doc) + 1):
        for raw in doc[numero - 1].get_text('text').splitlines():
            t = limpiar(raw)
            if not t:
                continue
            if t in BLOQUES_TITULOS:
                en_cuerpo = True
                en_intro_bloque = True
                intro_piezas = []
                apartados.append({'titulo': t, 'pagina': numero, 'intro': ''})
                actual = None
                continue
            if not en_cuerpo:
                continue
            m = PUNTO_RE.match(t)
            if m and int(m.group(1)) == len(puntos) + 1:
                if en_intro_bloque and intro_piezas:
                    apartados[-1]['intro'] = unir(intro_piezas)
                en_intro_bloque = False
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [m.group(2)]}
                puntos.append(actual)
                continue
            if en_intro_bloque:
                intro_piezas.append(t)
            elif actual is not None:
                actual['piezas'].append(t)

    return apartados, puntos


CFG = {
    'id': 'cdl',
    'partido': 'Centro Democrático Liberal',
    'siglas': 'CDL',
    'color': '#0284c7',
    'claro': '#bae6fd',
    'programa': 'Manifiesto del ELDR para las Elecciones Europeas de 2009',
    'subtitulo': 'Los 15 puntos de los liberales europeos adoptados por Centro Democrático Liberal para el 7 de junio de 2009',
    'elecciones': 'Elecciones al Parlamento Europeo · 7 de junio de 2009',
    'pdf': '/programas/cdl-europeas-2009.pdf',
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/parlamento_europeo/2009/cdl_europeas2009.pdf',
    'fuenteNoOficial': True,
    'paginas': 4,
    'fecha': '2009-06-01',
    'total': TOTAL,
    'unidad': 'medida',
    'presentacion': presentacion,
    'presentacion_titulo': 'Manifiesto del ELDR (Estocolmo, 2008)',
    'observaciones': [
        'Copia conservada en el archivo electoral de la Generalitat Valenciana (Argos).',
        'CDL asumió como programa europeo el Manifiesto del Partido Europeo Liberal, Demócrata y Reformista (ELDR) aprobado en Estocolmo el 31 de octubre de 2008.',
        'Recoge los 15 puntos numerados distribuidos en 4 bloques temáticos.',
    ],
    'notaMetodo': (
        'El texto se extrae de la copia conservada en el archivo electoral de la Generalitat Valenciana (Argos, {pdf}): '
        '{n} puntos numerados en 4 bloques temáticos. La categoría principal de cada punto es una asignación editorial. '
        'Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación.'
    ),
    'categorias': {
        1: 'democracia',
        2: 'innovacion',
        3: 'energia',
        4: 'exterior',
    },
    'excepciones': {
        'justicia': [2],
        'inmigracion': [7],
        'rural': [10],
        'defensa': [12],
    },
    'cifras': [],
    'plazos': [
        {
            'plazo': 'Después de 2013',
            'texto': 'Reducción sostenida del presupuesto de la PAC después de 2013',
            'prueba': 'después de 2013',
        },
    ],
    'orden_plazos': ['Después de 2013'],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
