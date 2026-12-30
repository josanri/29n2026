"""Extrae el Programa Insular de Coalición Canaria en Tenerife para las elecciones locales de 2023 (68 páginas).

Maquetación del PDF (Word):
- Páginas 1-10: portada, presentación y capítulos 1 y 2 introductorios.
- Páginas 11-68: 4 grandes bloques programáticos (capítulos 3 a 6) con 125 propuestas marcadas como `Propuesta N)`.
- La cabecera repetida («Programa Insular de Tenerife elecciones locales 2023») y el número de página se omiten.

Uso: python scripts/programas/extract_cc_tenerife_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import json
import re
import sys
from prog_lib import ejecutar, unir

BLOQUES = [
    (11, 29, 'Cohesión económica y social: inclusión e igualdad', 'social'),
    (30, 37, 'Una isla que genera empleo para todos y para todas', 'empleo'),
    (38, 59, 'Potenciar las oportunidades de Tenerife', 'infraestructuras'),
    (60, 68, 'La revolución sostenible', 'energia'),
]

PROP_RE = re.compile(r'^Propuesta\s+(\d+)\)\s*(.*)$', re.I)
STOP_RE = re.compile(r'^(?:\d+\.\d*\.?$|[A-ZÁÉÍÓÚÑ\s]{12,}$)')
HDR_RE = re.compile(r'^Programa Insular de Tenerife elecciones locales 2023$', re.I)


def bloque_de_pagina(pno):
    for idx, (sp, ep, _, _) in enumerate(BLOQUES, 1):
        if sp <= pno <= ep:
            return idx
    return len(BLOQUES)


def parse(doc):
    apartados = [{'titulo': tit, 'pagina': sp} for sp, _, tit, _ in BLOQUES]
    puntos = []
    cur = None

    def flush():
        nonlocal cur
        if cur:
            completo = unir(cur['piezas'])
            if len(completo) >= 20:
                puntos.append({
                    'apartado': cur['apartado'],
                    'pagina': cur['pagina'],
                    'piezas': cur['piezas'],
                })
        cur = None

    for pno in range(11, len(doc) + 1):
        ap = bloque_de_pagina(pno)
        if cur is not None and cur['apartado'] != ap:
            flush()
        page = doc[pno - 1]
        lines = []
        for b in page.get_text('dict')['blocks']:
            if b['type'] != 0:
                continue
            for l in b['lines']:
                spans = [s for s in l['spans'] if s['text'].strip()]
                if not spans:
                    continue
                x0, y0, x1, y1 = l['bbox']
                if y0 < 55 or y0 > 795:
                    continue
                sz = max(round(s['size'], 1) for s in spans)
                txt = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
                if not txt or txt.isdigit() or HDR_RE.match(txt):
                    continue
                lines.append((y0, x0, sz, txt))

        lines.sort(key=lambda t: (round(t[0] / 3.0), t[1]))
        for y0, x0, sz, txt in lines:
            pm = PROP_RE.match(txt)
            if pm:
                flush()
                rest = pm.group(2).strip()
                cur = {'apartado': ap, 'pagina': pno, 'piezas': [rest] if rest else []}
                continue
            if STOP_RE.match(txt):
                flush()
                continue
            if cur is not None:
                cur['piezas'].append(txt)

    flush()
    return apartados, puntos


CFG = {
    'id': 'cc-tenerife',
    'partido': 'Coalición Canaria (Cabildo de Tenerife)',
    'siglas': 'CC',
    'color': '#ffd200',
    'claro': '#fff4b8',
    'comunidad': 'Canarias',
    'programa': 'Programa Insular de Tenerife 2023',
    'subtitulo': 'Elecciones locales 2023 · Cabildo de Tenerife (28M)',
    'elecciones': 'Elecciones municipales e insulares (28 de mayo de 2023)',
    'pdf': '/2023/municipales/programas/cc-tenerife-2023.pdf',
    'fuente': 'https://coalicioncanaria.org/wp-content/uploads/cc-pdf/programas-electorales-insulares/00_Programa%20Electoral%20Tenerife.pdf',
    'paginas': 68,
    'fecha': '2023-04-27',
    'unidad': 'propuesta',
    'presentacion': '',
    'presentacion_titulo': 'Presentación',
    'observaciones': [
        'Programa Insular de Coalición Canaria para el Cabildo de Tenerife en las elecciones locales del 28 de mayo de 2023 (68 páginas).',
        'Cada apartado marcado como «Propuesta N)» en los capítulos 3 a 6 (páginas 11 a 68) cuenta como una propuesta; los capítulos 1 y 2 introductorios (páginas 3 a 10) no se cuentan.',
    ],
    'categorias': {i: cat for i, (_, _, _, cat) in enumerate(BLOQUES, 1)},
    'excepciones': {},
    'retoques_titulos': {},
    'cifras': [
        {
            'valor': '6 %',
            'unidad': 'de los presupuestos locales para cultura, como mínimo',
            'texto': 'Dedicar a la cultura más del 6 % de los presupuestos del Cabildo y los ayuntamientos',
            'contexto': 'serán siempre superiores al 6% del total de los presupuestos',
        },
        {
            'valor': '100 %',
            'unidad': 'de conexión por fibra óptica',
            'texto': 'Llevar la fibra óptica a toda la isla',
            'contexto': 'Buscaremos el 100% de conexión en fibra óptica',
        },
    ],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

NOTA = (
    'El texto se extrae del PDF oficial de Coalición Canaria para el Cabildo de Tenerife de 2023 ({pdf}). '
    'Los cuatro capítulos programáticos (páginas 11 a 68) forman los bloques y cada apartado «Propuesta N)» cuenta como una propuesta ({n} en total); '
    'los capítulos 1 y 2 introductorios (páginas 3 a 10) no se cuentan. '
    'La categoría es la del bloque. El número de página es el del PDF.'
)

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA.replace('{pdf}', CFG['pdf']).replace('{n}', str(len(datos['medidas'])))
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
