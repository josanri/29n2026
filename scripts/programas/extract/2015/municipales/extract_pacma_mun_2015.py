"""Extrae «Su voz, tu voto», programa municipal de PACMA (24M 2015, 33 páginas).

Maquetación del PDF (Adobe InDesign, dos columnas x < 295 y x >= 295, tipografías Gobold y Myriad Pro):
- Página 2: «0 / INTRODUCCIÓN» (presentación).
- Páginas 7 a 33: 6 bloques (`Gobold` 24 pt: `1 / POR LA DEFENSA DE LOS ANIMALES` a `6 / URBANISMO Y MEDIO AMBIENTE`)
  con propuestas numeradas (`1.1`, `1.2`, ..., `6.7` en `Gobold` 12 pt verde `0xafbc21` + negro `0x231f20`).

Uso: python scripts/programas/extract_pacma_mun_2015.py <pdf> <salida.json> [--depurar <volcado.txt>]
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


def filas_2col(pagina):
    raw = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = sorted(l['spans'], key=lambda x: x['bbox'][0])
            txt = ''.join(x['text'] for x in s).strip()
            if not txt or l['bbox'][1] < 65 or l['bbox'][1] > 785:
                continue
            col_idx = 0 if l['bbox'][0] < 295 else 1
            raw.append((col_idx, l['bbox'][1], l['bbox'][0], round(s[0]['size'], 1), s[0]['color'], s[0]['font'], txt))
    raw.sort(key=lambda r: (r[0], r[1], r[2]))
    # Fusionar spans de la misma fila dentro de la misma columna
    grupos = []
    for r in raw:
        if grupos and grupos[-1][0][0] == r[0] and abs(grupos[-1][0][1] - r[1]) < 3.5:
            grupos[-1].append(r)
        else:
            grupos.append([r])
    filas = []
    for g in grupos:
        g.sort(key=lambda r: r[2])
        filas.append({
            'col': g[0][0], 'y': g[0][1], 'x': g[0][2], 'sz': g[0][3],
            'color': g[0][4], 'fn': g[0][5], 'texto': ' '.join(r[6] for r in g).strip(),
        })
    return filas


def presentacion(doc):
    piezas = []
    for f in filas_2col(doc[1]):
        if 'Myriad' in f['fn'] and f['sz'] == 11.0:
            piezas.append(f['texto'])
    return unir(piezas)


def parse(doc):
    apartados, puntos, actual = [], [], None
    for numero in range(7, len(doc) + 1):
        for f in filas_2col(doc[numero - 1]):
            t = f['texto']
            if f['fn'] == 'Gobold' and f['sz'] >= 22.0:
                m = re.match(r'^(\d)\s*/\s*(.*)', t)
                if m:
                    apartados.append({'titulo': m.group(2).strip(), 'pagina': numero})
                elif apartados and apartados[-1]['pagina'] == numero:
                    apartados[-1]['titulo'] += ' ' + t
                actual = None
                continue
            if not apartados:
                continue
            if f['fn'] == 'Gobold' and f['sz'] == 12.0 and f['color'] != 0xffffff:
                m = re.match(r'^(\d+\.\d+)\s+(.*)', t)
                if m:
                    tit = m.group(2).strip()
                    actual = {'apartado': len(apartados), 'pagina': numero, 'titulo': tit, 'piezas': []}
                    puntos.append(actual)
                elif actual is not None and not actual['piezas']:
                    actual['titulo'] += ' ' + t
                continue
            if actual is not None and 'Myriad' in f['fn'] and f['sz'] == 11.0:
                actual['piezas'].append(t)

    limpios = []
    for p in puntos:
        tit = p['titulo'].strip()
        tit = tit[:1].upper() + tit[1:].lower()
        for sig, ok in (('zec', 'ZEC'), ('ibi', 'IBI'), ('cer', 'CER')):
            tit = re.sub(rf'\b{sig}\b', ok, tit)
        limpios.append({
            'apartado': p['apartado'], 'pagina': p['pagina'],
            'titulo': tit, 'texto': unir(p['piezas']),
        })
    return apartados, limpios


CFG = {
    'id': 'pacma', 'partido': 'PACMA', 'siglas': 'PACMA',
    'color': '#0BEC52', 'claro': '#91F6B1',
    'programa': 'Su voz, tu voto · Elecciones Municipales 2015',
    'subtitulo': 'Programa electoral del Partido Animalista (PACMA) para las elecciones municipales del 24 de mayo de 2015',
    'elecciones': 'Elecciones municipales · 24 de mayo de 2015',
    'pdf': '/programas/pacma-municipales-2015.pdf', 'paginas': 33, 'fecha': '2015-05-01',
    'fuente': 'https://pacma.es/wp-content/uploads/2023/03/2015-05-Elecciones-municipales.pdf',
    'total': 52, 'unidad': 'propuesta', 'presentacion': presentacion,
    'presentacion_titulo': 'Introducción',
    'retoques_titulos': {},
    'observaciones': [
        'Recoge las propuestas numeradas de los 6 bloques del programa marco municipal de PACMA para el 24M de 2015.',
    ],
    'categorias': {
        1: 'justicia', 2: 'empleo', 3: 'identidad', 4: 'social', 5: 'democracia', 6: 'energia',
    },
    'excepciones': {},
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
