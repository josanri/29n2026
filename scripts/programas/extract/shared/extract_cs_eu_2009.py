"""Extrae el programa de Ciudadanos (coalición Libertas-Ciudadanos de España) para las europeas 2009 (12 páginas).

Maquetación del PDF:
- Página 1: portada («Ciudadanos - Partido de la Ciudadanía / Programa Electoral / Elecciones Europeas 2009»).
- Páginas 2–3: presentación introductoria.
- Páginas 4–12: 6 bloques con numeración romana («I.» a «VI.») y 33 medidas numeradas («1.» a «33.»).

Uso: python scripts/programas/extract_cs_eu_2009.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

TOTAL = 33
ROMANO_RE = re.compile(r'^(I|II|III|IV|V|VI)\.\s*(.+)$')
MEDIDA_RE = re.compile(r'^(\d{1,2})\.\s*(.+)$')
PIE_RE = re.compile(r'^(?:Ciudadanos - Partido de la Ciudadanía|Programa Electoral|Elecciones Europeas 2009|página:\s*\d+\s*de\s*\d+)$')


def lineas_limpias(doc, pag_ini, pag_fin):
    for numero in range(pag_ini, pag_fin + 1):
        for linea in doc[numero - 1].get_text('text').splitlines():
            t = limpiar(linea)
            if not t or PIE_RE.match(t):
                continue
            yield numero, t


def presentacion(doc):
    return unir([t for _, t in lineas_limpias(doc, 2, 3)])


def parse(doc):
    apartados, puntos = [], []
    actual_bloque = None
    actual_medida = None

    for numero, t in lineas_limpias(doc, 4, len(doc)):
        m_b = ROMANO_RE.match(t)
        if m_b:
            apartados.append({'titulo': m_b.group(2), 'pagina': numero, '_piezas_tit': [m_b.group(2)]})
            actual_bloque = apartados[-1]
            actual_medida = None
            continue

        m_m = MEDIDA_RE.match(t)
        if m_m and int(m_m.group(1)) == len(puntos) + 1:
            actual_bloque = None
            actual_medida = {'apartado': len(apartados), 'pagina': numero, 'piezas': [m_m.group(2)]}
            puntos.append(actual_medida)
            continue

        if actual_bloque is not None:
            actual_bloque['_piezas_tit'].append(t)
            actual_bloque['titulo'] = unir(actual_bloque['_piezas_tit'])
        elif actual_medida is not None:
            actual_medida['piezas'].append(t)

    for p in puntos:
        p['piezas'] = [x.replace('Libertas-', 'Libertas-').replace('Ciudadanos', 'Ciudadanos') for x in p['piezas']]
        # Evitar espacio tras guion de compuesto («Libertas- Ciudadanos»)
        joined = unir(p['piezas']).replace('Libertas- Ciudadanos', 'Libertas-Ciudadanos')
        p['piezas'] = [joined]

    for a in apartados:
        a.pop('_piezas_tit', None)
    return apartados, puntos


CFG = {
    'id': 'cs',
    'partido': 'Ciudadanos',
    'siglas': 'Cs',
    'coalicion': True,
    'color': '#eb6109',
    'claro': '#fbd5bc',
    'programa': 'Programa Electoral Elecciones Europeas 2009',
    'subtitulo': 'Propuestas de Libertas-Ciudadanos de España para las elecciones al Parlamento Europeo del 7 de junio de 2009',
    'elecciones': 'Elecciones al Parlamento Europeo · 7 de junio de 2009',
    'pdf': '/programas/cs-europeas-2009.pdf',
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/parlamento_europeo/2009/ciudadanos_europeas2009.pdf',
    'fuenteNoOficial': True,
    'paginas': 12,
    'fecha': '2009-06-01',
    'total': TOTAL,
    'unidad': 'medida',
    'presentacion': presentacion,
    'presentacion_titulo': 'Presentación',
    'retoques_titulos': {
        'autentico': 'auténtico',
    },
    'observaciones': [
        'Copia conservada en el archivo electoral de la Generalitat Valenciana (Argos).',
        'Ciudadanos concurrió a las elecciones europeas de 2009 dentro de la coalición Libertas-Ciudadanos de España.',
        'Recoge las 33 medidas numeradas agrupadas en los 6 bloques temáticos del programa (páginas 4 a 12 del PDF).',
    ],
    'notaMetodo': (
        'El texto se extrae de la copia del programa conservada en el archivo electoral de la Generalitat Valenciana '
        '(Argos, {pdf}): {n} medidas numeradas agrupadas en 6 bloques romanos. La categoría principal de cada medida '
        'es una asignación editorial. Los colectivos, las palancas y los territorios se detectan con palabras clave, '
        'por eso son una aproximación. El número de página es el del PDF.'
    ),
    'categorias': {
        1: 'democracia',
        2: 'innovacion',
        3: 'seguridad',
        4: 'educacion',
        5: 'energia',
        6: 'exterior',
    },
    'excepciones': {
        'justicia': [6, 16],
        'exterior': [8],
        'fiscalidad': [13],
        'empleo': [14],
        'administracion': [15],
        'inmigracion': [21],
        'innovacion': [23],
        'familia': [25],
        'identidad': [26, 27],
        'infraestructuras': [29, 30],
        'vivienda': [31],
    },
    'cifras': [
        {
            'valor': '0-6 años',
            'unidad': 'enseñanza universal, voluntaria y gratuita en la UE',
            'texto': 'Universalización y gratuidad de la educación infantil',
            'contexto': '0 a 6 años sea universal',
        },
        {
            'valor': '5 lenguas',
            'unidad': 'máximo para el debate político e inglés como lengua interna',
            'texto': 'Racionalidad de costes y diversidad lingüística en la UE',
            'contexto': 'máximo de cinco lenguas',
        },
        {
            'valor': '0,70 %',
            'unidad': 'del PIB para Ayuda Oficial al Desarrollo en 2015 (UE-15)',
            'texto': 'Calendario vinculante de AOD (0,56 % global; 0,33 % para los 12 nuevos Estados)',
            'contexto': '0,70% para los 15 restantes',
        },
    ],
    'plazos': [
        {
            'plazo': '2015',
            'texto': 'Cumplimiento del 0,70 % del PIB en Ayuda Oficial al Desarrollo para los 15 Estados (0,33 % los 12 nuevos)',
            'prueba': 'cumplimiento en 2015 del 0,33%',
        },
    ],
    'orden_plazos': ['2015'],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
