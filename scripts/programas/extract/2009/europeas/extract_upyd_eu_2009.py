"""Extrae el programa de UPyD para las elecciones europeas (7J 2009, 23 páginas).

Maquetación del PDF (Helvetica-Bold 16 pt para capítulos, Times-Roman/Bold 12 pt para medidas):
- Página 3: introducción («Una España fuerte en una Europa unida»).
- Páginas 4–23: 17 bloques numerados (1. a 17.) con medidas numeradas (`1.`, `2.`, …) en su interior.

Uso: python scripts/programas/extract_upyd_eu_2009.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
from prog_lib import ejecutar, unir

BLOQUES = [
    (4, 'Una UE más unida con competencias soberanas'),
    (5, 'Justicia, ciudadanía europea, inmigración y sanidad'),
    (8, 'Presupuesto de la Unión Europea y gasto responsable'),
    (9, 'Banco Central Europeo y política monetaria'),
    (11, 'Agricultura y pesca europeas'),
    (13, 'Inversiones, infraestructuras y transportes'),
    (13, 'Ciudadanía europea, cultura y educación'),
    (15, 'Mercado interior, energía y medio ambiente'),
    (17, 'Política exterior común'),
    (18, 'Política de defensa común'),
    (19, 'Seguridad interior en la UE'),
    (19, 'Gestión de la economía europea'),
    (19, 'Potencial del euro'),
    (20, 'Investigación, desarrollo e innovación (I+D+i)'),
    (21, 'Cooperación y convergencia tecnológica'),
    (21, 'Cooperación internacional y desarrollo'),
    (23, 'Derechos sociolaborales de los trabajadores'),
]


def presentacion(doc):
    piezas = []
    for b in doc[2].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            sp = sorted(l['spans'], key=lambda x: x['bbox'][0])
            if not sp:
                continue
            t = ''.join(x['text'] for x in sp).strip()
            if not t or 'Helvetica-Bold' in sp[0]['font'] or re.fullmatch(r'\d{1,2}', t):
                continue
            piezas.append(t)
    return unir(piezas)


def parse(doc):
    apartados = [{'titulo': tit, 'pagina': pag} for pag, tit in BLOQUES]
    puntos = []
    b_actual = 0
    actual = None
    for numero in range(4, len(doc) + 1):
        pg = doc[numero - 1]
        for b in pg.get_text('dict')['blocks']:
            if b.get('type') != 0:
                continue
            for l in b.get('lines', []):
                sp = sorted(l['spans'], key=lambda x: x['bbox'][0])
                if not sp:
                    continue
                t = ''.join(x['text'] for x in sp).strip()
                if not t or re.fullmatch(r'\d{1,2}', t):
                    continue
                fn = sp[0]['font']
                if 'Helvetica-Bold' in fn:
                    m_cap = re.match(r'^(\d{1,2})\.\s*', t)
                    if m_cap:
                        idx = int(m_cap.group(1))
                        if 1 <= idx <= 17:
                            b_actual = idx
                            actual = None
                    continue
                if b_actual == 0:
                    continue
                m_med = re.match(r'^(\d{1,2})\.\s+(.+)$', t)
                if m_med and ('Bold' in fn or int(m_med.group(1)) >= 1):
                    # Comprobar si empieza un número de medida en negrita
                    if 'Bold' in fn or (sp[0]['text'].strip().endswith('.') and 'Bold' in fn):
                        actual = {'apartado': b_actual, 'pagina': numero, 'piezas': [m_med.group(2)]}
                        puntos.append(actual)
                        continue
                if actual is not None:
                    actual['piezas'].append(t)
                elif len(t) > 25:
                    actual = {'apartado': b_actual, 'pagina': numero, 'piezas': [t]}
                    puntos.append(actual)

    usados = sorted({p['apartado'] for p in puntos})
    mapa = {viejo: nuevo for nuevo, viejo in enumerate(usados, 1)}
    apartados = [apartados[v - 1] for v in usados]
    for p in puntos:
        p['apartado'] = mapa[p['apartado']]
    return apartados, puntos


CFG = {
    'id': 'upyd', 'partido': 'Unión Progreso y Democracia', 'siglas': 'UPyD',
    'color': '#e6007e', 'claro': '#f7b3d8',
    'programa': 'Una España fuerte en una Europa unida',
    'subtitulo': 'Programa electoral de UPyD para las elecciones al Parlamento Europeo del 7 de junio de 2009',
    'elecciones': 'Elecciones al Parlamento Europeo · 7 de junio de 2009',
    'pdf': '/programas/upyd-europeas-2009.pdf', 'paginas': 23, 'fecha': '2009-04-25',
    'fuente': 'https://web.archive.org/web/20090529113424id_/http://www.upyd.es/servlets/VerFichero?id=21524',
    'unidad': 'medida', 'presentacion': presentacion,
    'presentacion_titulo': 'Una España fuerte en una Europa unida',
    'observaciones': [
        'Programa aprobado por el Consejo Político de UPyD el 25 de abril de 2009 en Madrid (copia de Wayback Machine).',
        'Recoge las medidas numeradas dentro de los 17 capítulos del programa.',
    ],
    'categorias': {
        1: 'democracia', 2: 'justicia', 3: 'administracion', 4: 'fiscalidad',
        5: 'rural', 6: 'infraestructuras', 7: 'educacion', 8: 'energia',
        9: 'exterior', 10: 'defensa', 11: 'seguridad', 12: 'empleo',
        13: 'fiscalidad', 14: 'innovacion', 15: 'innovacion', 16: 'exterior',
        17: 'empleo',
    },
    'excepciones': {},
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
