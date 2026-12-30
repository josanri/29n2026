"""Extrae el programa de PACMA para las elecciones al Parlamento Europeo de 2009 (7 páginas).

Maquetación del PDF (impresión web de pacma.es/programapolitico.php archivada por GVA Argos):
- Páginas 1–2: introducción y lista de 12 propuestas en viñetas (`<!--[if !supportLists]-->• <!--[endif]-->`).
- Páginas 3–7: 9 apartados temáticos de desarrollo («Granjas industriales» a «Abandono de animales»).
- Nota técnica: la captura original de 2009 recorta el borde derecho de algunas líneas en el propio flujo PDF.

Uso: python scripts/programas/extract_pacma_eu_2009.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

HTML_RE = re.compile(r'<!--\[if !supportLists\]-->\s*•\s*<!--\[endif\]-->')
PIE_RE = re.compile(
    r'^(?:Página \d+ de \d+|PACMA - Partido Antitaurino.*|25/05/2009|http://www\.pacma\.es/.*|'
    r'Contacto · Notas legales.*|PACMA 2009 - Partido Antitaurino.*|Aptdo\. Correos:.*)$'
)
CABECERA_RE = re.compile(r'^(?:Programa político|PARTIDO ANTITAURINO CONTRA EL MALTRATO ANIMAL.*|PROGRAMA ELECCIONES EUROPEAS 2009)$')

SECCIONES_P3_7 = {
    'Granjas industriales',
    'El caso de las corridas de toros',
    'Animales en otros espectáculos',
    'Experimentación Animal',
    'Organismos modificados genéticamente',
    'Granjas peleteras',
    'Espacios naturales',
    'Mares y animales marinos',
    'Abandono de animales',
}


def limpiar_linea(linea):
    t = HTML_RE.sub('', linea)
    return limpiar(t)


def presentacion(doc):
    piezas = []
    for numero in (1, 2):
        for raw in doc[numero - 1].get_text('text').splitlines():
            t = limpiar_linea(raw)
            if not t or PIE_RE.match(t) or CABECERA_RE.match(t):
                continue
            if t == 'Nuestro programa se articula en las siguientes propuestas':
                return unir(piezas)
            piezas.append(t)
    return unir(piezas)


def parse(doc):
    apartados = [{'titulo': 'Propuestas generales', 'pagina': 1}]
    puntos = []
    en_bullets = False
    actual = None

    for numero in (1, 2):
        for raw in doc[numero - 1].get_text('text').splitlines():
            es_bullet = '<!--[if !supportLists]-->' in raw
            t = limpiar_linea(raw)
            if not t or PIE_RE.match(t) or CABECERA_RE.match(t):
                continue
            if t == 'Nuestro programa se articula en las siguientes propuestas':
                en_bullets = True
                continue
            if not en_bullets:
                continue
            if es_bullet:
                actual = {'apartado': 1, 'pagina': numero, 'piezas': [t]}
                puntos.append(actual)
            elif actual is not None:
                actual['piezas'].append(t)

    # Páginas 3 a 7: 9 apartados temáticos desarrollados
    actual_sec = None
    parrafos = []
    par_actual = []
    for numero in range(3, len(doc) + 1):
        for raw in doc[numero - 1].get_text('text').splitlines():
            t = limpiar_linea(raw)
            if PIE_RE.match(t) or CABECERA_RE.match(t):
                continue
            if not t:
                if par_actual and actual_sec is not None:
                    parrafos.append(unir(par_actual))
                    par_actual = []
                continue
            if t in SECCIONES_P3_7:
                if par_actual and actual_sec is not None:
                    parrafos.append(unir(par_actual))
                    par_actual = []
                if actual_sec is not None and parrafos:
                    puntos.append({
                        'apartado': actual_sec['id'],
                        'pagina': actual_sec['pagina'],
                        'titulo': actual_sec['titulo'],
                        'texto': '\n\n'.join(parrafos),
                    })
                apartados.append({'titulo': t, 'pagina': numero})
                actual_sec = {'id': len(apartados), 'titulo': t, 'pagina': numero}
                parrafos = []
                continue
            if actual_sec is not None:
                par_actual.append(t)

    if par_actual and actual_sec is not None:
        parrafos.append(unir(par_actual))
    if actual_sec is not None and parrafos:
        puntos.append({
            'apartado': actual_sec['id'],
            'pagina': actual_sec['pagina'],
            'titulo': actual_sec['titulo'],
            'texto': '\n\n'.join(parrafos),
        })

    return apartados, puntos


CFG = {
    'id': 'pacma',
    'partido': 'Partido Antitaurino Contra el Maltrato Animal',
    'siglas': 'PACMA',
    'color': '#a5be1e',
    'claro': '#e8f0bf',
    'programa': 'Programa Elecciones Europeas 2009',
    'subtitulo': 'Programa político del Partido Antitaurino Contra el Maltrato Animal para las elecciones al Parlamento Europeo del 7 de junio de 2009',
    'elecciones': 'Elecciones al Parlamento Europeo · 7 de junio de 2009',
    'pdf': '/programas/pacma-europeas-2009.pdf',
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/parlamento_europeo/2009/pacma_europeas2009.pdf',
    'fuenteNoOficial': True,
    'paginas': 7,
    'fecha': '2009-05-25',
    'total': 21,
    'unidad': 'propuesta',
    'presentacion': presentacion,
    'presentacion_titulo': 'Presentación',
    'observaciones': [
        'Copia conservada en el archivo electoral de la Generalitat Valenciana (Argos), capturada de la web de PACMA el 25 de mayo de 2009.',
        'La impresión original a PDF de 2009 recorta ligeramente el margen derecho de varias líneas en el propio archivo.',
        'La taxonomía común no incluye una categoría específica de protección animal; cada propuesta se asigna a la categoría más cercana (agricultura, ganadería, caza y pesca en Campo, mar y mundo rural; tauromaquia y espectáculos en Lengua, cultura y memoria; investigación en Productividad e innovación; clima y residuos en Energía y clima).',
    ],
    'notaMetodo': (
        'El texto se extrae de la copia conservada en el archivo electoral de la Generalitat Valenciana (Argos, {pdf}): '
        'las 12 propuestas enumeradas en viñetas (páginas 1 y 2) más los 9 apartados temáticos desarrollados (páginas 3 a 7; '
        '{n} entradas en total). En el PDF original de 2009 algunas líneas están recortadas por el margen derecho. '
        'La categoría principal es una asignación editorial.'
    ),
    'categorias': {
        1: 'rural',
        2: 'rural',
        3: 'identidad',
        4: 'identidad',
        5: 'innovacion',
        6: 'rural',
        7: 'rural',
        8: 'rural',
        9: 'rural',
        10: 'rural',
    },
    'excepciones': {
        'sanidad': [2, 4],
        'identidad': [5, 6],
        'innovacion': [7],
    },
    'cifras': [
        {
            'valor': '40 %',
            'unidad': 'del presupuesto de la UE destinado a subsidios agrarios y ganaderos',
            'texto': 'Peso de las subvenciones agrarias y ganaderas en el presupuesto comunitario',
            'contexto': '40% del total del presupuesto',
        },
        {
            'valor': '18 %',
            'unidad': 'de los gases de efecto invernadero procedentes de la ganadería (FAO)',
            'texto': 'Impacto climático de la ganadería industrial citado en el programa',
            'contexto': '18% de los gases de efecto invernadero',
        },
    ],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
