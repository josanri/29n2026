"""Extrae las «65 medidas» del PCTE para las generales del 28 de abril de 2019.

El PDF (15 páginas, InDesign) numera sus medidas con un número rojo de 37,1 puntos (x=85 o 103) y pone el texto al lado,
en Gotham-Light de 13 puntos gris (0x666665), en x=142. Sin apartados: una sola lista de 65 medidas, páginas 5 a 12.
Cada línea de texto pertenece a la medida cuyo número está más cerca por encima (o a su misma altura, con 12 puntos
de margen). Las páginas 13 a 15 (la cuestión territorial y el cierre) no son medidas.

Uso: python scripts/programas/extract_pcte_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

from prog_lib import ejecutar, fitz, limpiar, unir

DESDE, HASTA = 5, 12


def parse(doc):
    puntos = []
    for numero in range(DESDE, HASTA + 1):
        nums, textos = [], []
        for b in doc[numero - 1].get_text('dict')['blocks']:
            for l in b.get('lines', []):
                s = l['spans'][0]
                t = ''.join(x['text'] for x in l['spans']).strip()
                if abs(s['size'] - 37.1) < 0.2 and t.isdigit():
                    nums.append((l['bbox'][1], int(t)))
                elif abs(s['size'] - 13.0) < 0.2 and s['color'] == 0x666665 and l['bbox'][0] > 120:
                    textos.append((l['bbox'][1], t))
        nums.sort()
        grupos = {n: [] for _, n in nums}
        for y, t in sorted(textos):
            dueno = [n for ny, n in nums if ny - 12 <= y]
            if dueno:
                grupos[dueno[-1]].append(t)
        for _, n in nums:
            puntos.append({'n': n, 'apartado': 1, 'pagina': numero, 'piezas': grupos[n]})
    puntos.sort(key=lambda p: p['n'])
    assert [p['n'] for p in puntos] == list(range(1, 66)), [p['n'] for p in puntos]
    return [{'titulo': 'Medidas para empezar a construir un país para la clase obrera', 'pagina': DESDE}], puntos


CFG = {
    'id': 'pcte', 'partido': 'Partido Comunista de los Trabajadores de España', 'siglas': 'PCTE', 'color': '#e3061a',
    'claro': '#f8c1c6', 'programa': 'Por un país para la clase obrera',
    'subtitulo': 'Programa del PCTE para las elecciones generales de abril de 2019',
    'elecciones': 'Elecciones generales · 28 de abril de 2019',
    'pdf': '/programas/pcte-programa-28a-2019.pdf', 'paginas': 15, 'fecha': '2019-04-10',
    'fuente': 'https://pcte.es/wp-content/uploads/2019/04/PCTE_PROGRAMA-ELECTORAL-INTEGRO_CASTELLANO.pdf',
    'total': 65, 'unidad': 'medida',
    'presentacion': 'Queremos un país para la clase obrera. ¿Nos acompañas?',
    'presentacion_titulo': 'Por un país para la clase obrera',
    'observaciones': [
        'Las 65 medidas llevan la numeración del PDF. El programa no las agrupa en apartados: todas van en un solo '
        'bloque. Las páginas 13 a 15 (la cuestión territorial y el cierre) no contienen medidas.',
    ],
    'categorias': {1: 'empleo'},
    'excepciones': {
        'administracion': [4, 5, 43, 44, 45],
        'innovacion': [6, 7, 10, 11, 61, 62],
        'sanidad': list(range(15, 24)) + [63],
        'educacion': list(range(24, 33)),
        'social': [33, 34, 35],
        'vivienda': [36, 37, 38],
        'fiscalidad': [39],
        'infraestructuras': [40, 41, 42],
        'rural': [46, 47, 48, 49, 50],
        'energia': [51, 52],
        'inmigracion': [53],
        'democracia': [54],
        'exterior': [55, 56, 58, 64],
        'defensa': [57, 59, 60, 65],
    },
    'cifras': [
        {'valor': '45', 'unidad': 'días por año', 'texto': 'de indemnización por despido, en todos los casos',
         'contexto': 'indemnización por despido de 45 días'},
        {'valor': '2 %', 'unidad': 'del SMI', 'texto': 'como máximo, el precio de los abonos de transporte',
         'contexto': 'no supere el 2% del SMI'},
    ],
    'plazos': [
        {'plazo': 'Inmediato', 'texto': 'Derogar las reformas laborales de 2011 y 2012', 'prueba': 'con carácter inmediato las de 2011 y 2012'},
        {'plazo': 'Inmediato', 'texto': 'Nacionalizar el sector energético', 'prueba': 'Nacionalización inmediata del sector energético'},
        {'plazo': 'Inmediato', 'texto': 'Nacionalizar el sector bancario y de seguros', 'prueba': 'Nacionalización inmediata del sector bancario'},
        {'plazo': 'Inmediato', 'texto': 'Nacionalizar las instalaciones de las empresas que deslocalicen', 'prueba': 'Nacionalización inmediata de las instalaciones'},
        {'plazo': 'Inmediato', 'texto': 'Crear un Ente Público de Servicios', 'prueba': 'Creación inmediata de un Ente Público'},
        {'plazo': 'Inmediato', 'texto': 'Retirar los tratados de libre comercio', 'prueba': 'Retirada inmediata de todos los tratados'},
        {'plazo': 'Inmediato', 'texto': 'Romper el concordato con el Vaticano', 'prueba': 'Ruptura inmediata del concordato'},
        {'plazo': 'Inmediato', 'texto': 'Cerrar las bases militares extranjeras', 'prueba': 'Cierre inmediato de todas las base'},
    ],
    'orden_plazos': ['Inmediato'],
    'deroga': {
        'Derogación de todas las contrarreformas laborales': 'Contrarreformas laborales',
        'Derogación de todo tipo de conciertos sanitarios': 'Conciertos sanitarios',
        'Derogación de la Ley Mordaza': 'Ley Mordaza',
    },
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
