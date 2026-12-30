"""Extrae «Cuidar para cambiar», el programa de Por Un Mundo Más Justo (M+J) para Extremadura (21D 2025, 9 páginas).

Maquetación (Word convertido a PDF):
- Página 1: portada y presentación (`Aptos` 11 pt desde y > 280).
- Páginas 2 a 9: 6 ejes numerados («1.» a «6.» en mayúsculas) con 117 medidas numeradas («1.1.» a «6.13.»).
- Cabecera fija en todas las páginas (y < 130): fuera.

Uso: python scripts/programas/extract_mundo_mas_justo_extremadura_2025.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

TOTAL = 117


def filas_visuales(pagina):
    brutas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                if not s['text'].strip() or l['bbox'][1] < 130:
                    continue
                brutas.append((s['bbox'][1], s['bbox'][0], round(s['size'], 1), s['text']))
    brutas.sort(key=lambda r: (round(r[0] / 3), r[1]))
    lineas = []
    for y, x, sz, txt in brutas:
        if lineas and abs(y - lineas[-1]['y']) < 3.5:
            lineas[-1]['spans'].append((x, txt))
        else:
            lineas.append({'y': y, 'x': x, 'sz': sz, 'spans': [(x, txt)]})
    out = []
    for ln in lineas:
        ln['spans'].sort(key=lambda r: r[0])
        t = ' '.join(s.strip() for _, s in ln['spans']).strip()
        if t:
            out.append({'x': ln['x'], 'y': ln['y'], 'sz': ln['sz'], 'texto': t})
    return out


def presentacion(doc):
    return unir([f['texto'] for f in filas_visuales(doc[0]) if f['sz'] == 11.0 and f['y'] > 280])


def parse(doc):
    apartados, puntos, actual = [], [], None
    for numero in range(2, len(doc) + 1):
        for f in filas_visuales(doc[numero - 1]):
            t = f['texto']
            if re.match(r'^\d+\.\s+[A-ZÁÉÍÓÚÑ]', t) and f['x'] < 95:
                apartados.append({'titulo': re.sub(r'^\d+\.\s+', '', t).rstrip('.'), 'pagina': numero})
                actual = None
                continue
            if actual is None and apartados and f['x'] < 125 and t.isupper() and not t.startswith('OBJETIVO'):
                apartados[-1]['titulo'] += ' ' + t.rstrip('.')
                continue
            if t.startswith('Objetivo:') or (actual is None and f['x'] < 95):
                continue
            m = re.match(r'^(\d+\.\d+)\.?\s*(.*)$', t)
            if m and f['x'] < 120:
                resto = m.group(2).strip()
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [resto] if resto else []}
                puntos.append(actual)
            elif actual is not None:
                actual['piezas'].append(t)
    return apartados, puntos


CFG = {
    'id': 'mundo-mas-justo', 'partido': 'Por un Mundo Más Justo', 'siglas': 'M+J', 'comunidad': 'Extremadura',
    'color': '#0ea5e9', 'claro': '#c7ecfc',
    'programa': 'Cuidar para cambiar',
    'subtitulo': 'Programa electoral de Por un Mundo Más Justo para las elecciones de Extremadura de diciembre de 2025',
    'elecciones': 'Elecciones autonómicas de Extremadura · 21 de diciembre de 2025',
    'pdf': '/programas/mundo-mas-justo-cuidar-para-cambiar-2025.pdf', 'paginas': 9, 'fecha': '2025-12-07',
    'fuente': 'https://www.porunmundomasjusto.es/wp-content/uploads/2025/12/PROGRAMA-ELECTORAL-MJ-EXTREMADURA-2025-Definitivo-1.pdf',
    'total': TOTAL, 'unidad': 'medida', 'presentacion': presentacion, 'presentacion_titulo': 'Cuidar para cambiar',
    'retoques_titulos': {'extremadura': 'Extremadura', 'convicencia': 'convivencia'},
    'observaciones': [
        'El PDF numera sus medidas por eje («1.1» a «6.13»); aquí llevan numeración correlativa del 1 al 117.',
        'No se incluyen los encabezados de objetivo general de cada eje.',
    ],
    'categorias': {
        1: 'social', 2: 'democracia', 3: 'empleo', 4: 'sanidad', 5: 'energia', 6: 'vivienda',
    },
    'excepciones': {
        'administracion': [3, 44, 65],
        'sanidad': [4],
        'familia': [5, 9, 10, 11, 13],
        'inmigracion': [8, 17, 18, 20, 21, 22, 23, 104],
        'infraestructuras': [16, 93, 100],
        'social': [19, 24, 34, 40, 68, 77],
        'educacion': [25, 32, 80, 81, 82, 83, 84, 85, 86, 97],
        'empleo': [26, 27, 28, 29],
        'exterior': [30, 31],
        'energia': [33, 64],
        'seguridad': [39],
        'innovacion': [43, 50, 63, 67],
        'fiscalidad': [66, 102],
        'rural': [69, 70, 90, 92, 94],
        'democracia': [71],
        'identidad': [103],
    },
    'cifras': [
        {'valor': '14', 'unidad': 'años', 'texto': 'edad hasta la que dar ayudas para guardería y cuidado de menores',
         'contexto': 'cuidado de menores hasta los 14 años'},
        {'valor': '0,7 %', 'unidad': 'del presupuesto', 'texto': 'compromiso de Cooperación Internacional en el presupuesto regional',
         'contexto': '0,7% del presupuesto regional'},
        {'valor': '20', 'unidad': 'minutos', 'texto': 'Ley de «Servicios a 20 minutos» para garantizar servicios básicos en núcleos rurales',
         'contexto': 'Servicios a 20 minutos'},
    ],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
