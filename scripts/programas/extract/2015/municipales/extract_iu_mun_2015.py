"""Extrae el Programa Marco Municipales y Autonómicas 2015 de Izquierda Unida (24M 2015, 54 páginas).

Maquetación del PDF (TradeGothic + Symbol):
- Páginas 4 a 54: 5 bloques principales (`TradeGothic-Bold` 30 pt: `DEMOCRACIA`, `ECONOMÍA`, `SERVICIOS PÚBLICOS`,
  `MEDIO AMBIENTE`, `IGUALDAD`) con propuestas encabezadas por viñeta (`Symbol` `−`, ~314 propuestas).

Uso: python scripts/programas/extract_iu_mun_2015.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

from prog_lib import ejecutar


def filas_pag(pagina):
    raw = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = sorted(l['spans'], key=lambda x: x['bbox'][0])
            txt = ''.join(x['text'] for x in s).strip()
            if not txt or l['bbox'][1] < 45 or l['bbox'][1] > 790:
                continue
            es_bullet = s[0]['font'] == 'Symbol' or txt.startswith('−')
            limpio = txt.lstrip('−- \t') if es_bullet else txt
            if not limpio:
                continue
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
        texto = ' '.join(r[4] for r in g if r[4]).strip()
        x_txt = min((r[1] for r in g if not r[5]), default=g[0][1])
        filas.append({'y': g[0][0], 'x': x_txt, 'tamano': g[0][2], 'fuente': g[0][3], 'es_bullet': es_bullet, 'texto': texto})
    return filas


def parse(doc):
    apartados, puntos, actual = [], [], None
    for numero in range(4, len(doc) + 1):
        for f in filas_pag(doc[numero - 1]):
            t = f['texto']
            if not t:
                continue
            if f['tamano'] >= 28.0 and 'Bold' in f['fuente']:
                if apartados and apartados[-1]['pagina'] == numero:
                    apartados[-1]['titulo'] += ' ' + t
                else:
                    apartados.append({'titulo': t, 'pagina': numero})
                actual = None
                continue
            if f['tamano'] >= 14.0:
                actual = None
                continue
            if not apartados:
                continue
            if f['es_bullet']:
                actual = {'apartado': len(apartados), 'pagina': numero, 'x_ini': f['x'], 'piezas': [t]}
                puntos.append(actual)
            elif actual is not None and 9.5 <= f['tamano'] <= 11.5:
                if f['x'] < 64:
                    actual = None
                else:
                    actual['piezas'].append(t)

    return apartados, puntos


CFG = {
    'id': 'iu', 'partido': 'Izquierda Unida', 'siglas': 'IU',
    'color': '#d81e28', 'claro': '#f4b7ba',
    'programa': 'Programa Marco Municipales y Autonómicas 2015',
    'subtitulo': 'Programa marco municipal y autonómico de Izquierda Unida para las elecciones del 24 de mayo de 2015',
    'elecciones': 'Elecciones municipales · 24 de mayo de 2015',
    'pdf': '/programas/iu-programa-marco-municipales-2015.pdf', 'paginas': 54, 'fecha': '2015-05-01',
    'fuente': 'https://izquierdaunida.org/descargar-adjunto/zTIqbCrR5CbFczsr1Zf_xg,,',
    'total': 314, 'unidad': 'medida', 'presentacion': lambda _d: '',
    'presentacion_titulo': 'Programa Marco Municipales y Autonómicas 2015',
    'retoques_titulos': {},
    'observaciones': [
        'Recoge las propuestas encabezadas por viñeta en los 5 bloques del Programa Marco Municipales y Autonómicas 2015 de Izquierda Unida.',
    ],
    'categorias': {
        1: 'democracia', 2: 'empleo', 3: 'social', 4: 'energia', 5: 'social',
    },
    'excepciones': {},
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
