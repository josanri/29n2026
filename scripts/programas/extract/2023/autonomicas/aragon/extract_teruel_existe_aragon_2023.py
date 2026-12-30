"""Extrae el programa de Teruel Existe - Aragón Existe para las autonómicas de Aragón (28M 2023, 72 páginas).

Maquetación del PDF (Pages / macOS, tipografía ArchivoRoman y BigCaslon):
- Páginas 5 y 6: presentación «Un tiempo nuevo va a llegar».
- Páginas 7 a 69: 17 bloques temáticos con portadilla (título en `ArchivoRoman-Bold` 36 pt blanco sobre verde).
  Dentro de cada bloque hay un párrafo introductorio con capitular (58,9 pt) seguido de medidas numeradas
  (`1.`, `2.`, … en `ArchivoRoman-Regular` 12 pt negro, con reinicio en cada capítulo; el punto 5 del bloque 7
  aparece sin numeral en la página 33). Las citas destacadas (22 pt verde) y pies de página (7-8 pt) se omiten.
- El texto del documento presenta 327 medidas numeradas en sus 17 capítulos (la introducción habla de 332).

Uso: python scripts/programas/extract_teruel_existe_aragon_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

TOTAL = 327
LIGADURAS = str.maketrans({'\ufb01': 'fi', '\ufb02': 'fl'})


def filas_pag(pagina):
    raw = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = sorted(l['spans'], key=lambda x: x['bbox'][0])
            txt = ''.join(x['text'] for x in s).strip().translate(LIGADURAS)
            if not txt:
                continue
            sz = round(s[0]['size'], 1)
            col = s[0]['color']
            y = l['bbox'][1]
            x = l['bbox'][0]
            if y > 790 or sz < 9.5 or sz == 58.9:
                continue
            raw.append((y, x, sz, col, s[0]['font'], txt))
    raw.sort(key=lambda r: r[0])
    grupos = []
    for r in raw:
        if grupos and abs(grupos[-1][0][0] - r[0]) < 3.5 and grupos[-1][0][2] == r[2]:
            grupos[-1].append(r)
        else:
            grupos.append([r])
    filas = []
    for g in grupos:
        g.sort(key=lambda r: r[1])
        filas.append({
            'y': g[0][0], 'x': g[0][1], 'tamano': g[0][2], 'color': g[0][3],
            'fuente': g[0][4], 'texto': ' '.join(r[5] for r in g),
        })
    return filas


def presentacion(doc):
    piezas = []
    for numero in (5, 6):
        for f in filas_pag(doc[numero - 1]):
            if f['tamano'] == 12.0 and f['color'] == 0x0:
                piezas.append(f['texto'])
    return unir(piezas)


def parse(doc):
    apartados, puntos = [], []
    for numero in range(7, 70):
        for f in filas_pag(doc[numero - 1]):
            t = f['texto']
            if f['tamano'] == 36.0 and f['color'] == 0xffffff:
                m = re.match(r'^(\d+)\.\s*(.*)', t)
                if m:
                    apartados.append({'titulo': m.group(2), 'pagina': numero})
                elif apartados and apartados[-1]['pagina'] == numero:
                    apartados[-1]['titulo'] += ' ' + t
            elif f['tamano'] in (11.0, 12.0) and f['color'] == 0x0:
                m = re.match(r'^(\d+)\s*\.\s*(.*)', t)
                if m and f['x'] < 90:
                    puntos.append({'apartado': len(apartados), 'pagina': numero, 'piezas': [m.group(2)]})
                elif f['tamano'] == 11.0 and 90 < f['x'] < 105 and numero == 33 and t.startswith('Desarrollaremos'):
                    puntos.append({'apartado': len(apartados), 'pagina': numero, 'piezas': [t]})
                elif puntos and puntos[-1]['apartado'] == len(apartados) and f['x'] >= 88:
                    puntos[-1]['piezas'].append(t)

    return apartados, puntos


CFG = {
    'id': 'teruel-existe', 'partido': 'Teruel Existe', 'siglas': 'Existe', 'comunidad': 'Aragón',
    'color': '#1f7a54', 'claro': '#bfe0d1',
    'programa': 'Programa electoral Teruel Existe - Aragón Existe',
    'subtitulo': 'Programa electoral de Teruel Existe - Aragón Existe para las elecciones a las Cortes de Aragón del 28 de mayo de 2023',
    'elecciones': 'Elecciones autonómicas de Aragón · 28 de mayo de 2023',
    'pdf': '/programas/teruel-existe-programa-aragon-2023.pdf', 'paginas': 72, 'fecha': '2023-05-14',
    'fuente': 'https://teruelexiste.info/wp-content/uploads/2023/05/PROGRAMA-ELECTORAL-TE-AE-Mayo-2023.pdf',
    'total': TOTAL, 'unidad': 'medida', 'presentacion': presentacion,
    'presentacion_titulo': 'Un tiempo nuevo va a llegar',
    'retoques_titulos': {'teruel': 'Teruel', 'aragón': 'Aragón'},
    'observaciones': [
        'La introducción anuncia 332 medidas, pero el cuerpo numerado de los 17 capítulos recoge 327 propuestas (con la medida 5 del bloque 7 sin numeral en la página 33).',
        'El PDF reinicia la numeración dentro de cada bloque temático; aquí se numeran correlativamente del 1 al 327.',
        'Las introducciones con letra capitular y los recuadros de cita de cada capítulo no se cuentan como medidas.',
    ],
    'categorias': {
        1: 'sanidad', 2: 'educacion', 3: 'educacion', 4: 'empleo', 5: 'administracion',
        6: 'energia', 7: 'energia', 8: 'territorio', 9: 'innovacion', 10: 'rural',
        11: 'social', 12: 'identidad', 13: 'empleo', 14: 'identidad', 15: 'infraestructuras',
        16: 'vivienda', 17: 'seguridad',
    },
    'excepciones': {
        'emergencias': [11, 12, 13, 14, 128, 323, 324, 325],
        'innovacion': [57, 58, 59, 60, 62],
        'territorio': [68, 69, 70, 90, 91, 92, 100, 102, 104, 105, 106],
        'fiscalidad': [73, 74, 75, 103],
        'infraestructuras': [129, 130, 131, 132, 133],
        'rural': [127, 134, 135, 136],
        'familia': [223, 224, 225, 226, 227, 228, 229, 230, 231, 232, 233],
    },
    'cifras': [
        {'valor': '18 % / 25 %', 'unidad': 'presupuesto sanitario',
         'texto': 'destinar en tres años hasta el 18 % del presupuesto de sanidad a Atención Primaria hasta alcanzar el 25 %',
         'contexto': 'hasta el 18% del presupuesto total de sanidad'},
        {'valor': '100 M€', 'unidad': 'FITE anual',
         'texto': 'incrementar en 40 millones anuales el Fondo de Inversiones de Teruel hasta alcanzar 100 millones de euros',
         'contexto': 'cuantía de 100 millones de euros'},
        {'valor': '24 h / 365 d', 'unidad': 'transporte urgente',
         'texto': 'empresa pública Transporte Salud con servicio de transporte sanitario urgente 24 horas al día todo el año',
         'contexto': '24 horas al día y 365 días al año'},
        {'valor': '5 años', 'unidad': 'docentes rurales',
         'texto': 'facilitar la consolidación de plaza en cinco años para docentes que trabajen en zonas rurales',
         'contexto': 'consolidación de plaza en 5 años'},
    ],
    'plazos': [
        {'plazo': 'En 3 años', 'texto': 'Llevar Atención Primaria hasta el 18 % del presupuesto total de sanidad',
         'prueba': 'destinando en tres años hasta el 18%'},
    ],
    'orden_plazos': ['En 3 años'],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
