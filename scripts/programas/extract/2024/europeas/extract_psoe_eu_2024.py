"""Extrae «Más Europa», el programa del PSOE para las elecciones al Parlamento Europeo (9J 2024, 104 páginas).

Maquetación del PDF (Word / Acrobat PDFMaker, tipografía Arial):
- Páginas 4 a 12: introducción («9J. Unas Elecciones decisivas para Europa» … «Nuestro compromiso es MÁS EUROPA»).
- Páginas 13 a 104: 20 capítulos temáticos (`ArialMT` 13 pt negro + «IV. Avanzar hacia una Europa más federal» en
  `Calibri-Light` 16,1 pt rojo) que agrupan 394 medidas encabezadas por viñeta (`SymbolMT`). Los números de página
  al pie (y > 780) se omiten.

Uso: python scripts/programas/extract_psoe_eu_2024.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
            if not txt or l['bbox'][1] > 780:
                continue
            raw.append((l['bbox'][1], l['bbox'][0], round(s[0]['size'], 1), s[0]['color'], s[0]['font'], txt))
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
        filas.append({
            'y': g[0][0], 'x': g[0][1], 'tamano': g[0][2], 'color': g[0][3],
            'fuente': g[0][4], 'es_bullet': g[0][4] == 'SymbolMT',
            'texto': ' '.join(r[5] for r in g if r[4] != 'SymbolMT').strip(),
        })
    return filas


def presentacion(doc):
    piezas = []
    for numero in range(4, 13):
        for f in filas_pag(doc[numero - 1]):
            if f['tamano'] == 11.0 and f['texto']:
                piezas.append(f['texto'])
    return unir(piezas)


def parse(doc):
    apartados, puntos, actual = [], [], None
    for numero in range(13, len(doc) + 1):
        for f in filas_pag(doc[numero - 1]):
            t = f['texto']
            if not t:
                continue
            if f['tamano'] == 13.0 and f['color'] == 0x0 and 'Arial' in f['fuente']:
                if apartados and apartados[-1]['pagina'] == numero and not any(p['apartado'] == len(apartados) for p in puntos):
                    apartados[-1]['titulo'] += ' ' + t
                else:
                    apartados.append({'titulo': t, 'pagina': numero})
                actual = None
                continue
            if f['tamano'] == 16.1 and f['color'] == 0xff0000:
                if t.startswith('IV.'):
                    apartados.append({'titulo': re.sub(r'^IV\.\s*', '', t), 'pagina': numero})
                actual = None
                continue
            if f['tamano'] == 12.0 and f['color'] == 0xff0000:
                # Subtítulo temático interno (cierra la viñeta anterior si la había)
                actual = None
                continue
            if f['es_bullet'] and apartados:
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [t]}
                puntos.append(actual)
            elif actual is not None and 10.5 <= f['tamano'] <= 12.5 and f['color'] != 0xff0000:
                if f['x'] < 100 and len(actual['piezas']) > 0:
                    # Párrafo narrativo a margen izquierdo fuera de la lista con sangría
                    actual = None
                else:
                    actual['piezas'].append(t)

    return apartados, puntos


CFG = {
    'id': 'psoe', 'partido': 'Partido Socialista Obrero Español', 'siglas': 'PSOE',
    'color': '#e30613', 'claro': '#f7b4b8',
    'programa': 'Más Europa',
    'subtitulo': 'Programa electoral del PSOE para las elecciones al Parlamento Europeo del 9 de junio de 2024',
    'elecciones': 'Elecciones al Parlamento Europeo · 9 de junio de 2024',
    'pdf': '/programas/psoe-mas-europa-2024.pdf', 'paginas': 104, 'fecha': '2024-05-17',
    'fuente': 'https://www.psoe.es/media-content/2024/05/PROG_PSOE_MAS_EU.pdf',
    'total': 394, 'unidad': 'medida', 'presentacion': presentacion,
    'presentacion_titulo': '9J. Unas elecciones decisivas para Europa',
    'retoques_titulos': {'(ia)': '(IA)', 'europa': 'Europa', 'De ': 'de '},
    'observaciones': [
        'Recoge las propuestas encabezadas por viñeta en los 20 capítulos temáticos del programa «Más Europa» del PSOE para el 9J de 2024.',
    ],
    'categorias': {
        1: 'empleo', 2: 'fiscalidad', 3: 'empleo', 4: 'energia', 5: 'rural',
        6: 'energia', 7: 'territorio', 8: 'infraestructuras', 9: 'social',
        10: 'democracia', 11: 'seguridad', 12: 'social', 13: 'social', 14: 'familia',
        15: 'innovacion', 16: 'inmigracion', 17: 'exterior', 18: 'exterior', 19: 'exterior',
        20: 'democracia',
    },
    'excepciones': {},
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
