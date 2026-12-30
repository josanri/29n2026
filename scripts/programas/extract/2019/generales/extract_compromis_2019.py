"""Extrae «Imparables», el programa de Compromís para las generales del 28 de abril de 2019 (150 medidas).

El PDF (22 páginas apaisadas, dos columnas de documento por página: x<390 y x>=390) agrupa las propuestas en 14 temas:
- Tema: AkkuratPro-Bold de 18 puntos en la primera columna (x=57). Aparece en las páginas 3 a 21.
- Propuesta: número «N.» en AkkuratPro-Bold de 14 (x=85 o 478), con el texto en AkkuratPro-Regular de 8,3 a su derecha
  (x=113 o 506). La numeración reinicia en cada tema. Una propuesta sigue en la columna o la página siguiente si no
  empieza por un número.
- Fuera: diagnóstico del tema (9 puntos), «Propuestas» (12), cabeceras de 9 en gris.

Uso: python scripts/programas/extract_compromis_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
from prog_lib import ejecutar, columnas

TOTAL = 150


def parse(doc):
    apartados, puntos, actual = [], [], None
    for numero in range(3, 22):
        for f in columnas(doc[numero - 1], [0, 390]):
            t = f['texto']
            if not t or f['tamano'] < 8 or f['color'] == 0x808285:
                continue
            if abs(f['tamano'] - 18) < 0.2 and 'Bold' in f['fuente']:
                apartados.append({'titulo': t, 'pagina': numero})
                actual = None
            elif 'Bold' in f['fuente'] and f['tamano'] > 12 and re.match(r'^\d+\.(\s|$)', t) and apartados:
                # El número puede llevar el texto en la misma línea.
                resto = re.sub(r'^\d+\.\s*', '', t)
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [resto] if resto else []}
                puntos.append(actual)
            elif abs(f['tamano'] - 8.3) < 0.2 and actual is not None:
                actual['piezas'].append(t)
            elif f['tamano'] >= 8.9 and f['tamano'] < 9.5:
                actual = None
    return apartados, puntos


CFG = {
    'id': 'compromis', 'partido': 'Compromís', 'siglas': 'Compromís', 'comunidad': 'Comunidad Valenciana',
    'color': '#f0861e', 'claro': '#fbe1c7', 'programa': 'Imparables',
    'subtitulo': 'Programa de Compromís para las elecciones generales de abril de 2019',
    'elecciones': 'Elecciones generales · 28 de abril de 2019',
    'pdf': '/programas/compromis-imparables-28a-2019.pdf', 'paginas': 22, 'fecha': '2019-04-16',
    'fuente': 'https://imparables.compromis.net/docs/programa150_CAS.pdf',
    'total': TOTAL, 'unidad': 'medida', 'presentacion': '', 'presentacion_titulo': 'Imparables',
    'observaciones': [
        'El PDF numera sus propuestas de nuevo en cada tema; aquí llevan un número correlativo en todo el programa.',
        'No se recogen la portada, el índice ni los diagnósticos que abren cada tema.',
        'La taxonomía común no tiene una categoría de protección animal. Cada propuesta va a la categoría más cercana: el marco legal a «Justicia» y los impuestos a «Impuestos».',
    ],
    'categorias': {
        1: 'fiscalidad', 2: 'social', 3: 'sanidad', 4: 'educacion', 5: 'identidad', 6: 'empleo',
        7: 'energia', 8: 'territorio', 9: 'empleo', 10: 'rural', 11: 'democracia', 12: 'social', 13: 'familia',
    },
    'excepciones': {
        'administracion': [5, 6, 71],
        'vivienda': [14, 15],
        'infraestructuras': [64, 65, 76, 77, 78, 79, 80, 81],
        'innovacion': [82, 84, 85, 86],
        'territorio': [1, 2, 3, 4, 133],
        'rural': [72, 73, 74],
        'justicia': [118, 119, 120],
        'inmigracion': [128, 129],
        'identidad': [132, 121],
        'democracia': [111, 112, 113, 114, 115, 116, 117, 123, 124, 125],
        'energia': [62, 69, 75],
        'justicia': [66],
        'empleo': [16, 48, 49, 50, 51, 52, 53, 54, 55, 56, 138],
        'familia': [126, 127],
        'educacion': [141, 144, 150, 36],
        'social': [9, 11, 13, 137, 139],
        'sanidad': [28, 29],
        'fiscalidad': [88, 67],
    },
    'cifras': [
        {'valor': '32', 'unidad': 'horas semanales', 'texto': 'jornada laboral que propone a nivel estatal',
         'contexto': 'jornada laboral de 32 horas'},
        {'valor': '24', 'unidad': 'semanas', 'texto': 'de permiso igual e intransferible para cada progenitor',
         'contexto': 'hasta las 24 semanas'},
        {'valor': '16', 'unidad': 'años', 'texto': 'edad para votar', 'contexto': 'derecho a voto en los 16 años'},
    ],
    'plazos': [
        {'plazo': 'Durante la legislatura', 'texto': 'Comedores escolares gratuitos', 'prueba': 'Haremos gratuitos los comedores escolares'},
        {'plazo': 'En tres años', 'texto': 'Permisos iguales e intransferibles por nacimiento', 'prueba': 'en tres años de forma progresiva'},
        {'plazo': 'Inmediato', 'texto': 'Cierre de los CIE', 'prueba': 'cierre inmediato de los CIE'},
    ],
    'orden_plazos': ['Inmediato', 'En tres años', 'Durante la legislatura'],
    'deroga': {
        'Derogaremos las reformas laborales': 'Reformas laborales del PP y del PSOE',
        'Derogaremos la Ley de Protección de la Seguridad Ciudadana': 'Ley Mordaza',
    },
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
