"""Extrae el programa de Adelante Andalucía para las elecciones municipales de Málaga 2023 (28M 2023, 52 páginas).

Maquetación del PDF (Word, Arial 12 pt; las palabras sueltas se unen por la altura `y`):
- Páginas 2 y 3: introducción y ejes. Desde la página 4, 12 capítulos: encabezado en negrita
  `N. TÍTULO EN MAYÚSCULAS` (puede seguir en una segunda línea en negrita), con un texto introductorio a x = 85.
- Cada medida empieza por `n.` (la numeración se reinicia en cada capítulo y es correlativa) a x = 103 o 121;
  las líneas siguientes son su continuación. Los pies (y > 760) se omiten.

Uso: python scripts/programas/extract_adelante_malaga_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
from prog_lib import ejecutar, limpiar

TOTAL = None


def filas(pagina):
    brutas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = sorted(l['spans'], key=lambda x: x['bbox'][0])
            t = ''.join(x['text'] for x in s)
            if t.strip() and l['bbox'][1] < 760:
                brutas.append((l['bbox'][1], l['bbox'][0], t.strip(), s[0]['font']))
    brutas.sort()
    grupos = []
    for y, x, t, f in brutas:
        for g in grupos:
            if abs(g['y'] - y) < 3:
                g['p'].append((x, t, f))
                break
        else:
            grupos.append({'y': y, 'p': [(x, t, f)]})
    res = []
    for g in grupos:
        ps = sorted(g['p'])
        res.append({'y': g['y'], 'x': ps[0][0], 'texto': ' '.join(p[1] for p in ps), 'negrita': 'Bold' in ps[0][2]})
    return res


def parse(doc):
    apartados, puntos = [], []
    actual, esperado, titulando = None, 1, False
    for numero in range(4, len(doc) + 1):
        for f in filas(doc[numero - 1]):
            t = f['texto']
            m = re.match(r'^(\d+)\.\s*(.*)$', t)
            if f['negrita'] and m and int(m.group(1)) == len(apartados) + 1 and m.group(2)[:1].isupper() and f['x'] < 110:
                apartados.append({'titulo': m.group(2), 'pagina': numero})
                actual, esperado, titulando = None, 1, True
                continue
            if titulando and f['negrita'] and not re.match(r'^\d+\.', t):
                apartados[-1]['titulo'] += ' ' + t
                continue
            titulando = False
            if not apartados:
                continue
            if m and int(m.group(1)) == esperado and f['x'] < 125:
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [m.group(2)]}
                puntos.append(actual)
                esperado += 1
            elif actual is not None and f['x'] >= 125:
                actual['piezas'].append(t)
    for a in apartados:
        a['titulo'] = limpiar(a['titulo'])
    return apartados, puntos


CFG = {
    'id': 'adelante', 'partido': 'Adelante Andalucía (Málaga)', 'siglas': 'Adelante Andalucía',
    'comunidad': 'Andalucía', 'resultados': ['adelante-andalucia'],
    'color': '#004242', 'claro': '#24c87f',
    'programa': 'Programa electoral Málaga 2023',
    'subtitulo': 'Programa de Adelante Andalucía para las elecciones municipales de Málaga de mayo de 2023',
    'elecciones': 'Elecciones municipales · 28 de mayo de 2023',
    'pdf': '/programas/adelante-andalucia-malaga-programa-municipales-2023.pdf', 'paginas': 52,
    'fuente': 'https://adelanteandalucia.org/wp-content/uploads/2023/05/Final-PROGRAMA-MALAGA.docx.pdf',
    'total': TOTAL, 'unidad': 'medida',
    'presentacion': ('El programa electoral de Adelante Andalucía, nuestra hoja de ruta para los próximos cuatro años de '
                     'legislatura, está basado en el respeto a la vida humana y a la biodiversidad, en la asunción de lo '
                     'finito de los recursos de este planeta, y de estar dispuestas a responder a los retos que se nos '
                     'presentan.'),
    'presentacion_titulo': 'Introducción',
    'observaciones': [
        'Programa de Adelante Andalucía solo para el municipio de Málaga (candidatura municipal del 28 de mayo de 2023).',
        'Cada punto numerado de un capítulo cuenta como una medida; la numeración del PDF se reinicia en cada capítulo.',
    ],
    'categorias': {1: 'democracia', 2: 'administracion', 3: 'energia', 4: 'empleo', 5: 'vivienda', 6: 'social',
                   7: 'familia', 8: 'social', 9: 'educacion', 10: 'identidad', 11: 'fiscalidad', 12: 'administracion'},
    'excepciones': {'infraestructuras': [43, 44, 45, 46, 47, 48, 50, 51, 52, 53, 54, 55, 56, 57, 58, 68, 80, 84, 85], 'seguridad': [298, 299]},
    'cifras': [
        {'valor': '3 %', 'unidad': 'presupuesto', 'texto': 'destinar el 3 % del presupuesto municipal a presupuestos participativos',
         'contexto': 'Destinar un 3% del presupuesto del'},
        {'valor': '80 km', 'unidad': 'carril bici', 'texto': 'ampliar la red de carriles bici hasta 80 km',
         'contexto': 'alcanzar el objetivo de 80 km de carriles'},
        {'valor': '2 %', 'unidad': 'presupuesto', 'texto': 'dotar el Plan Integral de la juventud con al menos el 2 % del presupuesto municipal',
         'contexto': 'dotación presupuestaria mínima del 2% del total del presupuesto municipal'},
        {'valor': '10 %', 'unidad': 'presupuesto', 'texto': 'destinar el 10 % del presupuesto municipal a servicios sociales',
         'contexto': 'Destinar un 10% del presupuesto municipal a los servicios sociales'},
        {'valor': '1 por 1.700', 'unidad': 'habitantes', 'texto': 'una persona trabajadora social por cada 1.700 habitantes',
         'contexto': '1 trabajador social por cada 1700 habitantes'},
        {'valor': '95 %', 'unidad': 'IBI', 'texto': 'bonificar el 95 % del IBI de las viviendas protegidas de alquiler',
         'contexto': 'bonificación del 95% del IBI'},
        {'valor': '50 %', 'unidad': 'promoción pública', 'texto': 'destinar al menos el 50 % de la promoción pública de vivienda al alquiler',
         'contexto': 'Destinar al menos el 50% de la promoción pública de vivienda'},
    ],
    'plazos': [
        {'prueba': 'Paralización inmediata las talas masivas', 'plazo': 'Inmediato', 'texto': 'paralizar las talas masivas y podas'},
        {'prueba': 'Alcanzar al término de la legislatura el ratio', 'plazo': 'Fin de la legislatura',
         'texto': 'alcanzar un trabajador social por cada 1.700 habitantes'},
    ],
    'orden_plazos': ['Inmediato', 'Fin de la legislatura'],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
