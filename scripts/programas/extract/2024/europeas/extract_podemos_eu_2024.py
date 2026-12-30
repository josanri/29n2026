"""Extrae «Por un futuro de paz y derechos», programa de Podemos para las elecciones europeas (9J 2024, 130 páginas).

Maquetación del PDF (Adobe InDesign, tipografía PP Neue Montreal):
- Páginas 5 a 8: introducción.
- Páginas 12 a 130: 21 capítulos (`PPNeueMontreal-SemiBold` 19 pt naranja `0xfb643b`: «Capítulo 1: ...» a «Capítulo 21: ...»)
  con 323 medidas encabezadas por punto morado (`●`, 16 pt `0x9169f4`) y texto en `PPNeueMontreal-SemiBold/Regular` 16 pt.
  Cabeceras (y < 60) y números de página (y > 790) se omiten.

Uso: python scripts/programas/extract_podemos_eu_2024.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

TOTAL = 323


def filas_pag(pagina):
    raw = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = sorted(l['spans'], key=lambda x: x['bbox'][0])
            txt = ''.join(x['text'] for x in s).replace('\xad', '').strip()
            if not txt or l['bbox'][1] < 60 or l['bbox'][1] > 790:
                continue
            raw.append((l['bbox'][1], l['bbox'][0], round(s[0]['size'], 1), s[0]['color'], s[0]['font'], txt))
    raw.sort(key=lambda r: r[0])
    grupos = []
    for r in raw:
        if grupos and abs(grupos[-1][0][0] - r[0]) < 4.0 and grupos[-1][0][2] == r[2]:
            grupos[-1].append(r)
        else:
            grupos.append([r])
    filas = []
    for g in grupos:
        g.sort(key=lambda r: r[1])
        es_bullet = any(r[5] == '●' and r[3] == 0x9169f4 for r in g)
        texto = ' '.join(r[5] for r in g if not (r[5] == '●' and r[3] == 0x9169f4)).strip()
        filas.append({
            'y': g[0][0], 'x': g[0][1], 'tamano': g[0][2], 'color': g[0][3],
            'fuente': g[0][4], 'es_bullet': es_bullet, 'texto': texto,
        })
    return filas


def presentacion(doc):
    piezas = []
    for numero in range(5, 9):
        for f in filas_pag(doc[numero - 1]):
            if f['tamano'] == 16.0 and f['color'] == 0x706f6f and f['texto']:
                piezas.append(f['texto'])
    return unir(piezas)


def parse(doc):
    apartados, puntos, actual = [], [], None
    for numero in range(9, len(doc) + 1):
        for f in filas_pag(doc[numero - 1]):
            t = f['texto']
            if f['tamano'] == 19.0 and f['color'] == 0xfb643b:
                if re.match(r'^Capítulo\s+\d+', t):
                    titulo = re.sub(r'^Capítulo\s+\d+\s*:\s*', '', t)
                    apartados.append({'titulo': titulo, 'pagina': numero, '_y': f['y']})
                elif apartados and apartados[-1]['pagina'] == numero and f['y'] - apartados[-1]['_y'] < 30:
                    apartados[-1]['titulo'] = unir([apartados[-1]['titulo'], t])
                    apartados[-1]['_y'] = f['y']
                actual = None
                continue
            if f['tamano'] == 16.0 and f['color'] == 0xfb643b:
                # Subtítulo de sección (5.1, 11.2, etc.)
                actual = None
                continue
            if f['tamano'] >= 20.0:
                actual = None
                continue
            if f['es_bullet'] and apartados:
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [t] if t else []}
                puntos.append(actual)
            elif actual is not None and f['tamano'] == 16.0 and f['color'] == 0x706f6f and t:
                if f['x'] < 80:
                    actual = None
                else:
                    actual['piezas'].append(t)

    for a in apartados:
        a.pop('_y', None)
    return apartados, puntos


CFG = {
    'id': 'podemos', 'partido': 'Podemos', 'siglas': 'Podemos',
    'color': '#7a2c85', 'claro': '#dec6e1',
    'programa': 'Por un futuro de paz y derechos',
    'subtitulo': 'Programa electoral de Podemos para las elecciones al Parlamento Europeo del 9 de junio de 2024',
    'elecciones': 'Elecciones al Parlamento Europeo · 9 de junio de 2024',
    'pdf': '/programas/podemos-europeas-2024.pdf', 'paginas': 130, 'fecha': '2024-05-20',
    'fuente': 'https://podemos.info/wp-content/uploads/2024/05/Programa-PODEMOS-elecciones-europeas-2024.pdf',
    'total': TOTAL, 'unidad': 'medida', 'presentacion': presentacion,
    'presentacion_titulo': 'Introducción',
    'retoques_titulos': {'ue': 'UE', 'lgbtiq+': 'LGBTIQ+', 'i+d+i': 'I+D+i'},
    'observaciones': [
        'Recoge las 323 medidas con viñeta «●» distribuidas en los 21 capítulos de los tres ejes del programa europeo 2024 de Podemos.',
    ],
    'categorias': {
        1: 'democracia', 2: 'democracia', 3: 'justicia', 4: 'social', 5: 'social',
        6: 'empleo', 7: 'identidad', 8: 'inmigracion', 9: 'empleo', 10: 'fiscalidad',
        11: 'energia', 12: 'energia', 13: 'innovacion', 14: 'rural', 15: 'infraestructuras',
        16: 'empleo', 17: 'exterior', 18: 'exterior', 19: 'exterior', 20: 'exterior', 21: 'exterior',
    },
    'excepciones': {},
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
