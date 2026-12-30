"""Extrae «Euskadi Hazi Arazi», programa municipal y foral de EAJ-PNV (24M 2015, 42 páginas).

Maquetación del PDF (BrooklynSamuels + Myriad Pro):
- Páginas 3 a 12: «EAJ-PNV, un partido que cree en el valor de la acción local» (presentación).
- Páginas 22 a 40 («3. Nuestros compromisos»): 4 bloques (`BrooklynSamuelsThree-Med` 18 pt blanco:
  `1. La creación de empleo...`, `2. Desarrollo social...`, `3. Transparencia...`, `4. Gestión eficaz...`) con
  líneas de actuación señaladas en verde negrita (`MyriadPro-Bold` 10,5 pt `0x983a`: `• Título ➪` + cuerpo en
  `MyriadPro-Regular` 10,5 pt).

Uso: python scripts/programas/extract_pnv_mun_2015.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
    filas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = sorted(l['spans'], key=lambda x: x['bbox'][0])
            txt = ''.join(x['text'] for x in s).replace('\x07', '').strip()
            if not txt or l['bbox'][0] < 110:
                continue
            filas.append((l['bbox'][1], l['bbox'][0], round(s[0]['size'], 1), s[0]['color'], s[0]['font'], txt, s))
    filas.sort(key=lambda r: (r[0], r[1]))
    return filas


def presentacion(doc):
    piezas = []
    for numero in range(4, 10):
        for _, _, sz, col, fn, t, _ in filas_pag(doc[numero - 1]):
            if sz == 10.5 and col == 0x0 and 'Myriad' in fn:
                piezas.append(t)
    return unir(piezas)


def parse(doc):
    apartados, puntos, actual = [], [], None
    for numero in range(22, 41):
        for y, x, sz, col, fn, t, spans in filas_pag(doc[numero - 1]):
            if sz == 18.0 and col == 0xffffff and 'BrooklynSamuels' in fn:
                tit = re.sub(r'^\d+\.\s*', '', t).strip()
                apartados.append({'titulo': tit, 'pagina': numero})
                actual = None
                continue
            if not apartados:
                continue
            if sz == 12.0 and 'BrooklynSamuelsFive-Fat' in fn:
                # Sub-eje intermedio
                actual = None
                continue
            # Línea de compromiso: empieza por `•` en verde `0x983a` (`MyriadPro-Bold` 10.5pt)
            if sz == 10.5 and col == 0x983a and 'Bold' in fn and t.startswith('•'):
                # Separar título (antes de ➪ o en spans verdes) del comienzo del texto
                if '➪' in t:
                    tit, resto = t.split('➪', 1)
                else:
                    tit = ''.join(sp['text'] for sp in spans if sp['color'] == 0x983a)
                    resto = ''.join(sp['text'] for sp in spans if sp['color'] != 0x983a)
                tit = tit.lstrip('• \t\x07').strip().rstrip('.')
                resto = resto.strip()
                actual = {'apartado': len(apartados), 'pagina': numero, 'titulo': tit, 'piezas': [resto] if resto else []}
                puntos.append(actual)
                continue
            if actual is not None and sz == 10.5 and 'MyriadPro' in fn and col == 0x0:
                actual['piezas'].append(t)

    limpios = [
        {'apartado': p['apartado'], 'pagina': p['pagina'], 'titulo': p['titulo'], 'texto': unir(p['piezas'])}
        for p in puntos
    ]
    return apartados, limpios


CFG = {
    'id': 'pnv', 'partido': 'EAJ-PNV', 'siglas': 'EAJ-PNV',
    'color': '#00833e', 'claro': '#a6dfc0',
    'programa': 'Euskadi Hazi Arazi · Elecciones Municipales y Forales 2015',
    'subtitulo': 'Programa electoral de EAJ-PNV para las elecciones municipales y forales del 24 de mayo de 2015',
    'elecciones': 'Elecciones municipales · 24 de mayo de 2015',
    'pdf': '/programas/pnv-euskadi-hazi-arazi-2015.pdf', 'paginas': 42, 'fecha': '2015-05-01',
    'fuente': 'https://www.eaj-pnv.eus/adjuntos/pnvDocumentos/Programa_Electoral_Castellano.pdf',
    'total': 58, 'unidad': 'compromiso', 'presentacion': presentacion,
    'presentacion_titulo': 'EAJ-PNV, un partido que cree en el valor de la acción local',
    'retoques_titulos': {},
    'observaciones': [
        'Recoge las líneas de compromiso de los 4 bloques de «Nuestros compromisos» del programa municipal y foral de EAJ-PNV para el 24M de 2015.',
    ],
    'categorias': {
        1: 'empleo', 2: 'social', 3: 'democracia', 4: 'democracia',
    },
    'excepciones': {},
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
