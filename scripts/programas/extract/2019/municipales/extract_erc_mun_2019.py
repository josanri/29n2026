"""Extrae el Programa marc Municipals 2019 de ERC (26M 2019, 142 páginas, en catalán).

Maquetación del PDF (tipografía Metric):
- Páginas 9 a 12: presentación («Programa marc Municipals 2019»).
- Páginas 13 a 142: 5 grandes bloques (`Metric-Bold` 24 pt: `1.` a `5.`) que agrupan propuestas encabezadas por
  guion semirraya (`–`, `Metric-Light` 11 pt). Los encabezados/pies de página (`7 pt`) se omiten.

Uso: python scripts/programas/extract_erc_mun_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
            if not txt or round(s[0]['size'], 1) < 9.0 or l['bbox'][1] < 60 or l['bbox'][1] > 780:
                continue
            raw.append((l['bbox'][1], l['bbox'][0], round(s[0]['size'], 1), s[0]['font'], txt))
    raw.sort(key=lambda r: r[0])
    grupos = []
    for r in raw:
        if grupos and abs(grupos[-1][0][0] - r[0]) < 3.5:
            grupos[-1].append(r)
        else:
            grupos.append([r])
    out = []
    for g in grupos:
        g.sort(key=lambda r: r[1])
        txt = ' '.join(r[4] for r in g).strip()
        out.append((g[0][0], g[0][1], g[0][2], g[0][3], txt))
    return out


def presentacion(doc):
    piezas = []
    for numero in range(9, 13):
        for _, _, sz, fn, t in filas_pag(doc[numero - 1]):
            if sz == 11.0 and 'Light' in fn:
                piezas.append(t)
    return unir(piezas)


def parse(doc):
    apartados, puntos, actual = [], [], None
    for numero in range(13, len(doc) + 1):
        for y, x, sz, fn, t in filas_pag(doc[numero - 1]):
            if sz >= 22.0 and 'Bold' in fn:
                m = re.match(r'^(\d+)\.\s*(.*)', t)
                if m:
                    apartados.append({'titulo': m.group(2).strip(), 'pagina': numero})
                elif apartados and apartados[-1]['pagina'] == numero:
                    apartados[-1]['titulo'] += ' ' + t
                actual = None
                continue
            if sz >= 13.5:
                actual = None
                continue
            if not apartados:
                continue
            if sz == 11.0 and t.startswith('–'):
                cuerpo = t.lstrip('– \t').strip()
                if cuerpo:
                    actual = {'apartado': len(apartados), 'pagina': numero, 'x_ini': x, 'piezas': [cuerpo]}
                    puntos.append(actual)
                continue
            if actual is not None and sz == 11.0:
                if x < actual['x_ini'] + 3 and not t[0].islower():
                    actual = None
                else:
                    actual['piezas'].append(t)

    return apartados, puntos


CFG = {
    'id': 'erc', 'partido': 'Esquerra Republicana de Catalunya', 'siglas': 'ERC',
    'color': '#ffb232', 'claro': '#ffdfa8',
    'programa': 'Programa marc Municipals 2019',
    'subtitulo': 'Programa marco municipal de Esquerra Republicana de Catalunya para las elecciones del 26 de mayo de 2019',
    'elecciones': 'Elecciones municipales · 26 de mayo de 2019',
    'pdf': '/programas/erc-programa-marc-municipals-2019.pdf', 'paginas': 142, 'fecha': '2019-05-01',
    'fuente': 'https://static.esquerra.cat/uploads/20200512/m2019_programa.pdf',
    'total': 991, 'unidad': 'medida', 'presentacion': presentacion,
    'presentacion_titulo': 'La República del bé comú',
    'retoques_titulos': {},
    'observaciones': [
        'Recoge las propuestas encabezadas por guion en los 5 bloques del Programa marc Municipals 2019 de ERC (en catalán, original).',
    ],
    'categorias': {
        1: 'democracia', 2: 'social', 3: 'empleo', 4: 'educacion', 5: 'territorio',
    },
    'excepciones': {},
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
