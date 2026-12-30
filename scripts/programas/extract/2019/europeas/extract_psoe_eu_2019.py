"""Extrae el programa del PSOE para las elecciones al Parlamento Europeo (26M 2019, 52 páginas).

Maquetación del PDF (Word 2013, tipografía Arial 12 pt):
- Páginas 5 y 6: introducción.
- Páginas 7 a 42: 11 capítulos (`1. Defender Europa...`, `2.1` a `2.8`, `3. Instituciones...`, `4. Tomar
  conciencia de Europa...`) con propuestas marcadas con viñeta de verificación (`Wingdings-Regular` `\uf0fc`)
  y subviñetas ocasionales (`SymbolMT`). Las páginas 43 a 52 son anexos (Agenda 2030 y principios S&D).

Uso: python scripts/programas/extract_psoe_eu_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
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


def filas_pag(pagina):
    raw = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = sorted(l['spans'], key=lambda x: x['bbox'][0])
            txt = ''.join(x['text'] for x in s).strip()
            if not txt or l['bbox'][1] < 55 or l['bbox'][1] > 750:
                continue
            es_check = s[0]['font'] == 'Wingdings-Regular' or txt.startswith('\uf0fc')
            es_sub = s[0]['font'] == 'SymbolMT' or txt.startswith(('\uf0b7', '\uf02d'))
            limpio = txt.lstrip('\uf0fc\uf0b7\uf02d \t')
            if not limpio:
                continue
            raw.append((l['bbox'][1], l['bbox'][0], round(s[0]['size'], 1), s[0]['color'], s[0]['font'], limpio, es_check, es_sub))
    raw.sort(key=lambda r: r[0])
    grupos = []
    for r in raw:
        if grupos and abs(grupos[-1][0][0] - r[0]) < 3.5:
            grupos[-1].append(r)
        else:
            grupos.append([r])
    filas = []
    for g in grupos:
        g.sort(key=lambda r: r[1])
        es_check = any(r[6] for r in g)
        es_sub = any(r[7] for r in g)
        texto = ' '.join(r[5] for r in g if r[5]).strip()
        filas.append({
            'y': g[0][0], 'x': g[0][1], 'tamano': g[0][2], 'color': g[0][3],
            'fuente': g[0][4], 'es_check': es_check, 'es_sub': es_sub, 'texto': texto,
        })
    return filas


def presentacion(doc):
    piezas = []
    for numero in (5, 6):
        for f in filas_pag(doc[numero - 1]):
            if f['tamano'] == 12.0 and f['texto'] and f['texto'] != 'INTRODUCCIÓN':
                piezas.append(f['texto'])
    return unir(piezas)


def limpiar_titulo_bloque(t):
    t = re.sub(r'^\d+(?:\.\d+)?\.?\s*', '', t)
    t = re.sub(r'\s*\((?:TODOS LOS )?ODS[^)]*\)?', '', t, flags=re.I)
    return t.strip(' .:')


def parse(doc):
    apartados, puntos, actual = [], [], None
    en_titulo_bloque = False
    for numero in range(7, 43):
        for f in filas_pag(doc[numero - 1]):
            t = f['texto']
            if not t:
                continue
            # Cabeceras rojas de capítulos 1, 2, 3, 4
            if f['color'] == 0xff0000 and 'Bold' in f['fuente']:
                if re.match(r'^2\.\s', t):
                    # «2. UNA AGENDA SOCIALISTA...» introduce los apartados 2.1..2.8
                    en_titulo_bloque = False
                    actual = None
                    continue
                if re.match(r'^[134]\.\s', t):
                    apartados.append({'titulo': limpiar_titulo_bloque(t), 'pagina': numero})
                    en_titulo_bloque = True
                    actual = None
                    continue
                if en_titulo_bloque and apartados:
                    apartados[-1]['titulo'] = limpiar_titulo_bloque(apartados[-1]['titulo'] + ' ' + t)
                    continue
            # Cabeceras 2.1 .. 2.8 en negro negrita a x < 115
            if f['color'] == 0x0 and 'Bold' in f['fuente'] and f['x'] < 115 and re.match(r'^2\.[1-8]\.\s', t):
                apartados.append({'titulo': limpiar_titulo_bloque(t), 'pagina': numero})
                en_titulo_bloque = True
                actual = None
                continue
            if en_titulo_bloque and f['color'] == 0x0 and 'Bold' in f['fuente'] and not f['es_check'] and f['x'] > 100 and len(apartados) > 0:
                if not any(p['apartado'] == len(apartados) for p in puntos):
                    apartados[-1]['titulo'] = limpiar_titulo_bloque(apartados[-1]['titulo'] + ' ' + t)
                    continue
            en_titulo_bloque = False

            if f['es_check'] and apartados:
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [t]}
                puntos.append(actual)
            elif f['es_sub'] and actual is not None:
                actual['piezas'].append('— ' + t)
            elif actual is not None and 10.5 <= f['tamano'] <= 12.5 and f['color'] == 0x0:
                if f['x'] < 100:
                    actual = None
                else:
                    actual['piezas'].append(t)

    return apartados, puntos


CFG = {
    'id': 'psoe', 'partido': 'Partido Socialista Obrero Español', 'siglas': 'PSOE',
    'color': '#e30613', 'claro': '#f7b4b8',
    'programa': 'Programa Electoral Elecciones Europeas 26M 2019',
    'subtitulo': 'Programa electoral del PSOE para las elecciones al Parlamento Europeo del 26 de mayo de 2019',
    'elecciones': 'Elecciones al Parlamento Europeo · 26 de mayo de 2019',
    'pdf': '/programas/psoe-europeas-2019.pdf', 'paginas': 52, 'fecha': '2019-04-30',
    'fuente': 'https://www.psoe.es/media-content/2019/05/20190506-Programa-PSOE-elecciones-europeas-26M.pdf',
    'total': 145, 'unidad': 'medida', 'presentacion': presentacion,
    'presentacion_titulo': 'Introducción',
    'retoques_titulos': {'europa': 'Europa', 'perpeccionamiento': 'perfeccionamiento', 'Perpeccionamiento': 'Perfeccionamiento'},
    'observaciones': [
        'Recoge las propuestas señaladas con viñeta de verificación en los 11 capítulos del programa europeo del PSOE del 26M de 2019 (los anexos de Agenda 2030 y principios S&D quedan en el PDF).',
    ],
    'categorias': {
        1: 'democracia', 2: 'empleo', 3: 'social', 4: 'social', 5: 'energia',
        6: 'exterior', 7: 'seguridad', 8: 'inmigracion', 9: 'exterior', 10: 'democracia',
        11: 'democracia',
    },
    'excepciones': {},
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
