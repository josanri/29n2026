"""Extrae el Programa Marco Municipal 2023 de Izquierda Unida (28M 2023, 58 páginas).

Maquetación del PDF (Word / macOS Quartz, tipografía IBM Plex Sans / Tiempos / Calibri):
- Páginas 3 y 4: presentación.
- Páginas 5 a 58: 16 bloques con portadilla (`IBMPlexSans` 40,1 pt: «Bloque 1.» a «Bloque 16.»).
- Las propuestas aparecen bajo encabezados `PROPONEMOS:` precedidas por raya (`—` o `–`, x < 100);
  las subviñetas (`o`) que desarrollan una medida se conservan dentro de su propuesta principal.
  Los pies de página (y > 770) se omiten.

Uso: python scripts/programas/extract_iu_municipales_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

TOTAL = 232


def lineas_pag(pagina):
    filas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = sorted(l['spans'], key=lambda x: x['bbox'][0])
            txt = ''.join(x['text'] for x in s).replace('\xad', '').strip()
            if not txt or l['bbox'][1] > 770:
                continue
            filas.append({
                'y': l['bbox'][1], 'x': l['bbox'][0],
                'tamano': round(s[0]['size'], 1), 'fuente': s[0]['font'], 'texto': txt,
            })
    filas.sort(key=lambda f: (round(f['y'] / 2), f['x']))
    return filas


def presentacion(doc):
    piezas = []
    for numero in (3, 4):
        for f in lineas_pag(doc[numero - 1]):
            if f['tamano'] == 11.0 and f['y'] < 710:
                piezas.append(f['texto'])
    return unir(piezas)


def parse(doc):
    apartados, puntos, actual = [], [], None
    for numero in range(5, len(doc) + 1):
        for f in lineas_pag(doc[numero - 1]):
            t = f['texto']
            if f['tamano'] == 40.1:
                if t.startswith('Bloque '):
                    titulo = re.sub(r'^Bloque\s+\d+\.\s*', '', t)
                    apartados.append({'titulo': titulo, 'pagina': numero})
                elif apartados and apartados[-1]['pagina'] == numero:
                    apartados[-1]['titulo'] = (apartados[-1]['titulo'] + ' ' + t).strip()
                actual = None
                continue
            if not apartados:
                continue
            if t.upper() in ('PROPONEMOS:', 'PROPONEMOS'):
                actual = None
                continue
            if t.startswith(('—', '–')) and f['x'] < 100:
                cuerpo = re.sub(r'^[—–]\s*', '', t)
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [cuerpo]}
                puntos.append(actual)
            elif actual is not None and f['x'] >= 98:
                actual['piezas'].append(t)
            elif actual is not None and f['x'] < 95 and f['tamano'] == 11.0:
                # Nuevo párrafo narrativo de transición fuera de la lista
                actual = None

    return apartados, puntos


CFG = {
    'id': 'iu', 'partido': 'Izquierda Unida', 'siglas': 'IU',
    'color': '#a91e22', 'claro': '#e8c4c5',
    'programa': 'Programa Marco Municipales 2023',
    'subtitulo': 'Programa marco de Izquierda Unida para las elecciones municipales de mayo de 2023',
    'elecciones': 'Elecciones municipales · 28 de mayo de 2023',
    'pdf': '/programas/iu-programa-marco-municipales-2023.pdf', 'paginas': 58, 'fecha': '2022-12-09',
    'fuente': 'https://izquierdaunida.org/wp-content/uploads/2022/12/Programa-IU-Municipales-2023.pdf',
    'total': TOTAL, 'unidad': 'medida', 'presentacion': presentacion,
    'presentacion_titulo': 'Presentación',
    'retoques_titulos': {'agua': 'Agua', 'lgtbiqa+': 'LGTBIQA+'},
    'observaciones': [
        'Programa marco estatal de Izquierda Unida para las elecciones municipales del 28 de mayo de 2023.',
        'Cada punto encabezado por raya («—») bajo los apartados «PROPONEMOS:» cuenta como una medida; las subviñetas («o») se conservan dentro de su propuesta principal.',
    ],
    'categorias': {
        1: 'fiscalidad', 2: 'democracia', 3: 'empleo', 4: 'administracion',
        5: 'infraestructuras', 6: 'social', 7: 'familia', 8: 'social',
        9: 'vivienda', 10: 'identidad', 11: 'energia', 12: 'social',
        13: 'social', 14: 'social', 15: 'inmigracion', 16: 'exterior',
    },
    'excepciones': {
        'territorio': [1, 2, 3, 5],
        'administracion': [4],
    },
    'cifras': [
        {'valor': '2,5 % PIB', 'unidad': 'PIE municipal',
         'texto': 'elevar la participación municipal en los ingresos del Estado al 2,5 % del PIB (+8.000 M€ al año)',
         'contexto': 'alcanzar el 2,5% del PIB en la próxima legislatura'},
        {'valor': '1 % PIB', 'unidad': 'PICAs autonómicas',
         'texto': 'implantar participaciones municipales incondicionadas en recursos autonómicos hasta el 1 % del PIB',
         'contexto': 'alcanzar el 1% del PIB en la próxima legislatura'},
        {'valor': '1 M€', 'unidad': 'tasa Amazon / IAE',
         'texto': 'eliminar bonificaciones del IAE y crear una tasa municipal de entregas online para operadores que facturen más de 1 millón de euros',
         'contexto': 'facturado más de 1 millón de euros'},
    ],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {
        'Derogación de la ley de Racionalización y Sostenibilidad': 'LRSAL (Ley de Racionalización y Sostenibilidad Local)',
        'Derogación de la Ley Orgánica de Estabilidad Presupuestaria': 'LOEPSF (Ley de Estabilidad Presupuestaria)',
    },
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
