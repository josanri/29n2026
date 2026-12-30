"""Extrae «Vuelve Extremadura», el programa de Ciudadanos para las autonómicas de Extremadura (21D 2025, 12 páginas).

Maquetación muy limpia:
- Página 1: portada y presentación (`Circular-Book/Bold` 13 pt).
- Páginas 2 a 11: 7 bloques numerados («1.» a «7.» en `Circular-Bold` 18 pt naranja), con subtítulo en gris (18 pt).
  Cada medida tiene título propio en `Circular-Bold` 14 pt naranja y cuerpo en `Circular-Book` 12 pt negro.
- Página 12: texto de cierre. Cabeceras (9 pt) y números de página (9 pt): fuera.

Uso: python scripts/programas/extract_cs_extremadura_2025.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

TOTAL = 52


def lineas_pag(pagina):
    filas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = sorted(l['spans'], key=lambda x: x['bbox'][0])
            t = ''.join(x['text'] for x in s).strip()
            if not t or l['bbox'][1] < 65 or l['bbox'][1] > 780:
                continue
            filas.append({
                'x': l['bbox'][0], 'y': l['bbox'][1],
                'fuente': s[0]['font'], 'tamano': round(s[0]['size'], 1),
                'color': s[0]['color'], 'texto': t,
            })
    filas.sort(key=lambda f: (round(f['y'] / 2), f['x']))
    return filas


def presentacion(doc):
    return unir([f['texto'] for f in lineas_pag(doc[0]) if f['tamano'] == 13.0])


def parse(doc):
    apartados, puntos, actual = [], [], None
    for numero in range(2, 12):
        for f in lineas_pag(doc[numero - 1]):
            t = f['texto']
            if f['tamano'] == 18.0 and f['color'] in (0xff5000, 0xe65100):
                if re.match(r'^\d+\.\s', t):
                    apartados.append({'titulo': re.sub(r'^\d+\.\s*', '', t), 'pagina': numero})
                elif apartados:
                    apartados[-1]['titulo'] += ' ' + t
                actual = None
            elif f['tamano'] == 14.0 and f['color'] == 0xff5000:
                if actual is not None and not actual['texto_piezas']:
                    actual['titulo'] += ' ' + t
                else:
                    actual = {'apartado': len(apartados), 'pagina': numero, 'titulo': t, 'texto_piezas': []}
                    puntos.append(actual)
            elif f['tamano'] == 12.0 and actual is not None:
                actual['texto_piezas'].append(t)

    limpios = []
    for p in puntos:
        limpios.append({
            'apartado': p['apartado'], 'pagina': p['pagina'],
            'titulo': p['titulo'], 'texto': unir(p['texto_piezas']),
        })
    return apartados, limpios


CFG = {
    'id': 'cs', 'partido': 'Ciudadanos Extremadura', 'siglas': 'Cs', 'comunidad': 'Extremadura',
    'color': '#f48f1d', 'claro': '#fce3c6',
    'programa': 'Vuelve Extremadura',
    'subtitulo': 'Programa electoral de Ciudadanos Extremadura para las elecciones autonómicas de diciembre de 2025',
    'elecciones': 'Elecciones autonómicas de Extremadura · 21 de diciembre de 2025',
    'pdf': '/programas/cs-vuelve-extremadura-2025.pdf', 'paginas': 12, 'fecha': '2025-12-02',
    'fuente': 'https://www.ciudadanos-cs.org/var/public/sections/page-programa-electoral-2025-extremadura/programa-cs-extremadura-2025.pdf?_v=2',
    'total': TOTAL, 'unidad': 'medida', 'presentacion': presentacion, 'presentacion_titulo': 'Vuelve Extremadura',
    'retoques_titulos': {'portugal': 'Portugal'},
    'observaciones': [
        'Cada medida conserva el título propio destacado en naranja y su texto íntegro en los siete bloques del programa.',
        'No se incluye el manifiesto de cierre de la página 12.',
    ],
    'categorias': {
        1: 'empleo', 2: 'empleo', 3: 'rural', 4: 'vivienda', 5: 'infraestructuras', 6: 'sanidad', 7: 'democracia',
    },
    'excepciones': {
        'educacion': [1, 4, 5, 6, 34],
        'democracia': [7],
        'administracion': [10, 11, 47, 49, 51],
        'fiscalidad': [12],
        'innovacion': [13, 15, 32],
        'infraestructuras': [16, 38],
        'emergencias': [18, 35, 37],
        'identidad': [19, 52],
        'energia': [20, 21, 22, 33],
        'seguridad': [23],
        'social': [39, 40, 41],
        'territorio': [42, 48],
    },
    'cifras': [
        {'valor': '100 %', 'unidad': 'cuota autónomos', 'texto': 'bonificación durante 3 años en municipios de menos de 5.000 habitantes',
         'contexto': 'bonificación del 100% de tus cuotas durante los tres primeros años'},
        {'valor': '150.000 €', 'unidad': 'Plan VIVE', 'texto': 'precio máximo de primera vivienda y edad de acceso ampliada de 35 a 40 años',
         'contexto': 'primera vivienda a 150.000 euros'},
        {'valor': '20.000', 'unidad': 'hectáreas al año', 'texto': 'de intervención preventiva anual contra incendios forestales',
         'contexto': '20.000 hectáreas estratégicas'},
    ],
    'plazos': [
        {'plazo': 'Antes de 2029', 'texto': 'Completar la autovía Cáceres-Badajoz',
         'prueba': 'Autovía Cáceres-Badajoz completa antes de 2029'},
    ],
    'orden_plazos': ['Antes de 2029'],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
