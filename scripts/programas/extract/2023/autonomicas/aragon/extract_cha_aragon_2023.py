"""Extrae el programa de Chunta Aragonesista para las elecciones a las Cortes de Aragón (28M 2023, 154 páginas).

Maquetación del PDF (Adobe InDesign, tipografía Borna):
- Páginas 5 a 11: presentación «Más poder político aragonés...» (`Borna-Regular` 15 pt).
- Páginas 12 a 152: cuatro grandes bloques con portadillas blancas (40 pt) divididos en 28 capítulos temáticos
  con medidas (`Borna-Bold` 30 pt negro; la página 61 «Por un futuro sostenible para Aragón» es una introducción
  sin viñetas y no se cuenta como bloque).
- Cada medida comienza con una viñeta `•` en `Borna-Regular` 13 pt; los subapartados (`Borna-SemiBold` 20 pt)
  se usan para estructurar el documento y los guiones secundarios (`–`) se anexan a la medida principal que
  los encabeza. Los números de página en rojo (14 pt, y > 775) se omiten.

Uso: python scripts/programas/extract_cha_aragon_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

TOTAL = 1173


def lineas_pag(pagina):
    filas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = sorted(l['spans'], key=lambda x: x['bbox'][0])
            txt = ''.join(x['text'] for x in s).replace('\xad', '').strip()
            if not txt:
                continue
            y = l['bbox'][1]
            sz = round(s[0]['size'], 1)
            col = s[0]['color']
            if y > 775 and col in (0xa11f23, 0xac152f):
                continue
            filas.append({
                'y': y, 'x': l['bbox'][0], 'tamano': sz,
                'color': col, 'fuente': s[0]['font'], 'texto': txt,
            })
    filas.sort(key=lambda f: (round(f['y'] / 2), f['x']))
    return filas


def presentacion(doc):
    piezas = []
    for numero in range(5, 12):
        for f in lineas_pag(doc[numero - 1]):
            if f['tamano'] == 15.0 and f['color'] == 0x231f20:
                piezas.append(f['texto'])
    return unir(piezas)


def parse(doc):
    apartados, puntos, actual = [], [], None
    en_intro_bloque3 = False
    for numero in range(12, 153):
        for f in lineas_pag(doc[numero - 1]):
            t = f['texto']
            if f['tamano'] >= 38.0:
                actual = None
                continue
            if f['tamano'] == 30.0 and f['color'] == 0x231f20:
                if numero == 61:
                    en_intro_bloque3 = True
                    actual = None
                    continue
                en_intro_bloque3 = False
                if apartados and apartados[-1]['pagina'] == numero and not any(p['apartado'] == len(apartados) for p in puntos):
                    apartados[-1]['titulo'] += ' ' + t
                else:
                    apartados.append({'titulo': t, 'pagina': numero})
                actual = None
                continue
            if en_intro_bloque3:
                continue
            if f['tamano'] == 20.0:
                actual = None
                continue
            if 12.0 <= f['tamano'] <= 13.5 and f['color'] == 0x231f20 and apartados:
                if t.startswith('•'):
                    cuerpo = re.sub(r'^•\s*', '', t)
                    actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [cuerpo]}
                    puntos.append(actual)
                elif actual is not None:
                    actual['piezas'].append(t)

    return apartados, puntos


CFG = {
    'id': 'cha', 'partido': 'Chunta Aragonesista', 'siglas': 'CHA', 'comunidad': 'Aragón',
    'color': '#ad0017', 'claro': '#f2c9ce',
    'programa': 'Más poder político aragonés',
    'subtitulo': 'Programa electoral de Chunta Aragonesista para las elecciones a las Cortes de Aragón del 28 de mayo de 2023',
    'elecciones': 'Elecciones autonómicas de Aragón · 28 de mayo de 2023',
    'pdf': '/programas/cha-programa-aragon-2023.pdf', 'paginas': 154, 'fecha': '2023-05-08',
    'fuente': 'https://www.chunta.org/wp-content/uploads/2023/05/PROGRAMA_ELECTORAL_CHA_2023_ARAGON.pdf',
    'total': TOTAL, 'unidad': 'medida', 'presentacion': presentacion,
    'presentacion_titulo': 'Más poder político aragonés',
    'retoques_titulos': {'aragón': 'Aragón', 'país': 'País', 'lgtbi': 'LGTBI', 'agua': 'Agua'},
    'observaciones': [
        'El PDF organiza sus propuestas en cuatro grandes ejes divididos en 28 capítulos temáticos con medidas (la página 61 introduce el tercer bloque sin viñetas y no se cuenta como bloque).',
        'Cada punto encabezado por una viñeta «•» cuenta como una medida; los subguiones «–» que desarrollan una propuesta se conservan dentro de su medida principal.',
    ],
    'categorias': {
        1: 'territorio', 2: 'territorio', 3: 'democracia',
        4: 'sanidad', 5: 'educacion', 6: 'educacion', 7: 'social', 8: 'vivienda', 9: 'identidad', 10: 'identidad',
        11: 'energia', 12: 'infraestructuras', 13: 'energia', 14: 'infraestructuras', 15: 'exterior',
        16: 'innovacion', 17: 'empleo', 18: 'rural', 19: 'empleo', 20: 'fiscalidad',
        21: 'social', 22: 'rural', 23: 'social', 24: 'familia', 25: 'social',
        26: 'identidad', 27: 'identidad', 28: 'social',
    },
    'excepciones': {},
    'cifras': [
        {'valor': '18 h / 23 h', 'unidad': 'horas lectivas',
         'texto': 'recuperar las 18 horas lectivas en secundaria y reducir de 25 a 23 en el cuerpo de maestros',
         'contexto': '18 horas lectivas en secundaria'},
        {'valor': '45 años', 'unidad': 'cribado mama',
         'texto': 'ampliar el programa de cribado de cáncer de mama a mujeres a partir de 45 años',
         'contexto': 'cáncer de mama a mujeres a partir de 45 años'},
        {'valor': '16 años', 'unidad': 'sufragio',
         'texto': 'ampliar el derecho de sufragio activo y pasivo a las personas mayores de 16 años',
         'contexto': 'sufragio activo y pasivo a las personas mayores de 16 años'},
        {'valor': '> 20 MW', 'unidad': 'renovables',
         'texto': 'frenar megaproyectos eólicos y fotovoltaicos a gran escala de más de 20 MW concebidos como producto financiero',
         'contexto': 'proyectos de más de 20MW'},
    ],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {
        'derogación del Pacto de estabilidad': 'Pacto de Estabilidad',
        'derogación inmediata de los Concordatos': 'Concordatos con la Iglesia Católica',
    },
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
