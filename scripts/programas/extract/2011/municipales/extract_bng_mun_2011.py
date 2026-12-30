"""Extrae el Programa Marco Eleccións Municipais 2011 do BNG (22M 2011, 66 páginas, en gallego).

Maquetación del PDF (ArialUnicodeMS / Symbol 12 pt):
- Páginas 3 y 4: «Limiar» (presentación).
- Páginas 5 a 66: 11 bloques romanos (`I.` a `XI.` en `Arial-BoldMT` 16 pt) con propuestas encabezadas por
  viñeta (`Symbol` `−` o `-` a x~90). La sombra gris de subtítulos (`0xc0c0c0`) y la cabecera/pie se omiten.

Uso: python scripts/programas/extract_bng_mun_2011.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
            if not txt or l['bbox'][1] < 100 or l['bbox'][1] > 760:
                continue
            if s[0]['color'] in (0xc0c0c0, 0x999999, 0x808080):
                continue
            es_bullet = s[0]['font'] == 'Symbol' or txt in ('−', '-') or txt.startswith(('−', '-'))
            limpio = '' if txt in ('−', '-') else (txt.lstrip('−- \t') if es_bullet else txt)
            raw.append((l['bbox'][1], l['bbox'][0], round(s[0]['size'], 1), s[0]['font'], limpio, es_bullet))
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
        es_bullet = any(r[5] for r in g)
        x_bul = min((r[1] for r in g if r[5]), default=g[0][1])
        x_txt = min((r[1] for r in g if not r[5]), default=g[0][1])
        texto = ' '.join(r[4] for r in g if r[4]).strip()
        filas.append({'y': g[0][0], 'x_bul': x_bul, 'x_txt': x_txt, 'tamano': g[0][2], 'fuente': g[0][3], 'es_bullet': es_bullet, 'texto': texto})
    return filas


def presentacion(doc):
    piezas = []
    for numero in (3, 4):
        for f in filas_pag(doc[numero - 1]):
            if f['tamano'] == 12.0 and f['texto'] != 'LIMIAR':
                piezas.append(f['texto'])
    return unir(piezas)


def parse(doc):
    apartados, puntos, actual = [], [], None
    for numero in range(5, len(doc) + 1):
        for f in filas_pag(doc[numero - 1]):
            t = f['texto']
            if not t:
                continue
            if f['tamano'] >= 15.0 and 'Bold' in f['fuente']:
                m = re.match(r'^([IVX]+)\.\s*(.*)', t)
                if m:
                    apartados.append({'titulo': m.group(2).strip(), 'pagina': numero})
                elif apartados and apartados[-1]['pagina'] == numero:
                    apartados[-1]['titulo'] += ' ' + t
                actual = None
                continue
            if not apartados:
                continue
            # Subtítulos en mayúsculas (I.1., II.2., etc.) cierran la viñeta activa
            if re.match(r'^[IVX]+\.\s*\d+\.', t):
                actual = None
                continue
            if f['es_bullet']:
                if f['x_bul'] <= 135 or actual is None:
                    actual = {'apartado': len(apartados), 'pagina': numero, 'x_ini': f['x_bul'], 'piezas': [t]}
                    puntos.append(actual)
                else:
                    actual['piezas'].append('— ' + t)
                continue
            if actual is not None and f['tamano'] == 12.0:
                if f['x_txt'] < actual['x_ini'] - 2 or (f['x_txt'] < 98 and actual['x_ini'] > 110):
                    actual = None
                else:
                    actual['piezas'].append(t)

    return apartados, puntos


CFG = {
    'id': 'bng', 'partido': 'Bloque Nacionalista Galego', 'siglas': 'BNG',
    'color': '#5bb5e6', 'claro': '#cce8f8',
    'programa': 'Programa Marco Eleccións Municipais 2011',
    'subtitulo': 'Programa marco municipal do BNG para as eleccións locais do 22 de maio de 2011',
    'elecciones': 'Elecciones municipales · 22 de mayo de 2011',
    'pdf': '/programas/bng-programa-marco-municipais-2011.pdf', 'paginas': 66, 'fecha': '2011-05-01',
    'fuente': 'https://www.bng.gal/media//bnggaliza/files/2015/05/29//PROGRAMA_MARCO_ELECCIONS_MUNICIPAIS_2011.pdf',
    'total': 282, 'unidad': 'medida', 'presentacion': presentacion,
    'presentacion_titulo': 'Limiar',
    'retoques_titulos': {'administracion': 'administración', 'Ordenacion': 'Ordenación'},
    'observaciones': [
        'Recoge las propuestas encabezadas por viñeta en los 11 bloques del Programa Marco Eleccións Municipais 2011 del BNG (en gallego, original).',
    ],
    'categorias': {
        1: 'empleo', 2: 'territorio', 3: 'democracia', 4: 'identidad', 5: 'identidad',
        6: 'social', 7: 'territorio', 8: 'energia', 9: 'social', 10: 'familia', 11: 'social',
    },
    'excepciones': {},
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
