"""Extrae el programa de Contigo Somos Democracia para las elecciones al Parlamento Europeo (26M 2019, 7 páginas).

Maquetación del PDF (`Calibri`, 7 páginas):
- Página 1: portada («Diez Propuestas a destacar del Programa de CONTIGO EUROPA»).
- Páginas 2 a 7: 10 bloques numerados (`1- AGRICULTURA Y AGUAS` a `10-DIPLOMACIA`) en `Calibri-Bold` 14 pt blanco
  sobre banda azul.

Uso: python scripts/programas/extract_contigo_eu_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

HEADING_RE = re.compile(r'^(\d{1,2})\s*-\s*(.+)$')
TITULOS = {
    1: 'Agricultura y aguas',
    2: 'Deporte y mujer',
    3: 'Economía e industria',
    4: 'Instituciones e integración europea',
    5: 'Descentralización gubernamental',
    6: 'Políticas sociales',
    7: 'Educación',
    8: 'Cultura',
    9: 'Defensa',
    10: 'Diplomacia',
}


def parse(doc):
    apartados = []
    bloques_texto = {}

    for pno in range(2, len(doc) + 1):
        page = doc[pno - 1]
        # Agrupar líneas por y para no partir «CONTIGO pretende | el surgimiento de...»
        raw = []
        for b in page.get_text('dict')['blocks']:
            for l in b.get('lines', []):
                sp = sorted(l['spans'], key=lambda s: s['bbox'][0])
                txt = ''.join(s['text'] for s in sp).strip()
                if not txt or l['bbox'][1] < 130 or l['bbox'][1] > 760:
                    continue
                raw.append((l['bbox'][1], l['bbox'][0], round(sp[0]['size'], 1), sp[0]['color'], txt))
        raw.sort()
        filas = []
        for r in raw:
            if filas and abs(filas[-1][0][0] - r[0]) < 4.0:
                filas[-1].append(r)
            else:
                filas.append([r])
        for g in filas:
            g.sort(key=lambda r: r[1])
            y, sz, col = g[0][0], g[0][2], g[0][3]
            txt = ' '.join(r[4] for r in g)
            m = HEADING_RE.match(txt)
            if m and sz == 14.0 and col == 0xffffff:
                idx = int(m.group(1))
                apartados.append({'titulo': TITULOS[idx], 'pagina': pno})
                bloques_texto[idx] = []
                continue
            if sz == 14.0 and col == 0xffffff:
                # Segunda línea de cabecera del bloque 3 en el PDF
                continue
            if apartados:
                bloques_texto[len(apartados)].append((pno, y, txt))

    # Construir propuestas agrupando párrafos contiguos por temática dentro de cada bloque
    puntos = []
    for idx in range(1, len(apartados) + 1):
        items = bloques_texto[idx]
        parrafos = []
        cur = []
        prev_y = None
        cur_pno = items[0][0]
        for pno, y, t in items:
            if prev_y is not None and (pno != cur_pno or y - prev_y > 19):
                if pno != cur_pno and cur and not cur[-1].endswith('.'):
                    # El párrafo continúa en la página siguiente
                    cur.append(t)
                    cur_pno = pno
                    prev_y = y
                    continue
                parrafos.append((cur_pno, unir(cur)))
                cur = [t]
                cur_pno = pno
            else:
                cur.append(t)
            prev_y = y
        if cur:
            parrafos.append((cur_pno, unir(cur)))

        # Unir párrafos puramente explicativos/introductorios con su propuesta concreta
        if idx == 1:
            grupos = [
                (parrafos[0][0], [p[1] for p in parrafos[:3]]),
                (parrafos[3][0], [p[1] for p in parrafos[3:7]]),
                (parrafos[7][0], [parrafos[7][1]]),
                (parrafos[8][0], [parrafos[8][1]]),
                (parrafos[9][0], [p[1] for p in parrafos[9:]]),
            ]
        elif idx == 3:
            grupos = [
                (parrafos[0][0], [p[1] for p in parrafos[:2]]),
                (parrafos[2][0], [parrafos[2][1]]),
                (parrafos[3][0], [parrafos[3][1]]),
            ]
        elif idx == 6:
            grupos = [
                (parrafos[0][0], [p[1] for p in parrafos[:3]]),
                (parrafos[3][0], [parrafos[3][1]]),
            ]
        elif idx == 7:
            grupos = [
                (parrafos[0][0], [p[1] for p in parrafos[:3]]),
                (parrafos[3][0], [parrafos[3][1]]),
            ]
        elif idx == 9:
            grupos = [
                (parrafos[0][0], [p[1] for p in parrafos[:3]]),
                (parrafos[3][0], [p[1] for p in parrafos[3:]]),
            ]
        else:
            grupos = [(parrafos[0][0], [p[1] for p in parrafos])]

        for pg, textos in grupos:
            puntos.append({'apartado': idx, 'pagina': pg, 'piezas': textos})

    return apartados, puntos


CFG = {
    'id': 'contigo',
    'partido': 'Contigo Somos Democracia',
    'siglas': 'Contigo',
    'color': '#16a34a',
    'claro': '#dcfce7',
    'programa': 'Diez Propuestas a destacar del Programa de CONTIGO EUROPA',
    'subtitulo': 'Parte destacada del programa electoral de Contigo Somos Democracia para las elecciones europeas de 2019',
    'elecciones': 'Elecciones al Parlamento Europeo · 26 de mayo de 2019',
    'pdf': '/programas/contigo-europeas-2019.pdf',
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/parlamento_europeo/2019/contigo.pdf',
    'fuenteNoOficial': True,
    'paginas': 7,
    'fecha': '2019-05-01',
    'total': None,
    'unidad': 'propuesta',
    'presentacion': (
        'Diez propuestas destacadas del programa electoral de Contigo Somos Democracia (CONTIGO EUROPA) '
        'para las elecciones al Parlamento Europeo de 2019.'
    ),
    'presentacion_titulo': 'Presentación',
    'observaciones': [
        'Copia conservada en el archivo electoral de la Generalitat Valenciana (Argos).',
        'Recoge las propuestas desarrolladas dentro de los 10 bloques del documento («Diez Propuestas a destacar del Programa de CONTIGO EUROPA»).',
    ],
    'categorias': {
        1: 'rural',
        2: 'identidad',
        3: 'innovacion',
        4: 'democracia',
        5: 'territorio',
        6: 'social',
        7: 'educacion',
        8: 'fiscalidad',
        9: 'defensa',
        10: 'exterior',
    },
    'excepciones': {
        'infraestructuras': [1, 2, 7],
        'exterior': [8],
    },
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
