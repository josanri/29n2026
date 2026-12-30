"""Extrae el programa del PP para las elecciones al Parlamento Europeo (26M 2019, 58 páginas).

Maquetación del PDF (`NexaLight` / `NexaBlack`, formato apaisado a dos columnas):
- Página 1: portada. Páginas 2–3: índice. Páginas 4–5: portadilla «CENTRADOS EN TU FUTURO».
- Páginas 6–7: presentación («Una Unión Europea, pero ¿Qué Unión Europea?» y «Juntos frente a los retos comunes»).
- Páginas 9–56: 12 capítulos numerados (`01` a `12`) que agrupan exactamente 100 medidas numeradas (`1.` a `100.`).

Uso: python scripts/programas/extract_pp_eu_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

TOTAL = 100
CAPITULOS = [
    (1, 'Unión Económica y Monetaria y política económica', 9, []),
    (2, 'Mercado Único Digital', 13, []),
    (3, 'Política industrial y comercial', 17, [{'titulo': 'Política comercial', 'intro': ''}]),
    (4, 'Innovación, investigación, pymes y empleo', 21, []),
    (5, 'Educación y Cultura', 25, []),
    (6, 'Cambio climático, medioambiente y Unión de la Energía', 29, []),
    (7, 'Política Agraria Común (PAC), medio rural y pesca', 33, [{'titulo': 'Pesca', 'intro': ''}]),
    (8, 'Transporte', 39, []),
    (9, 'Inmigración', 43, []),
    (10, 'La Europa de la Defensa, política antiterrorista, euroorden y reconocimiento de sentencias judiciales penales', 47, [
        {'titulo': 'Política antiterrorista', 'intro': ''},
        {'titulo': 'Euroorden y reconocimiento de sentencias judiciales penales', 'intro': ''},
    ]),
    (11, 'Política exterior europea. Defensa de la libertad y la democracia en el exterior. Democracia y Estado de derecho', 51, []),
    (12, 'Gibraltar', 55, []),
]
PAGINA_A_CAP = {}
for idx_c in range(len(CAPITULOS)):
    ini = CAPITULOS[idx_c][2]
    fin = CAPITULOS[idx_c + 1][2] - 1 if idx_c + 1 < len(CAPITULOS) else 56
    for p in range(ini, fin + 1):
        PAGINA_A_CAP[p] = CAPITULOS[idx_c][0]

SUB_REGLAS = [
    ('Política comercial', 3, 0),
    ('Pesca', 7, 0),
    ('Política antiterrorista', 10, 0),
    ('Euroorden y reconocimiento sentencias judiciales penales', 10, 1),
]


def _filas_cols(pagina, y_min=115, y_max=545):
    rows = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            sp = sorted(l['spans'], key=lambda s: s['bbox'][0])
            txt = ''.join(s['text'] for s in sp).strip()
            if not txt or l['bbox'][1] < y_min or l['bbox'][1] > y_max:
                continue
            col = 0 if l['bbox'][0] < 400 else 1
            rows.append((col, l['bbox'][1], round(sp[0]['size'], 1), sp[0]['font'], sp[0]['color'], txt))
    rows.sort()
    return rows


def presentacion(doc):
    piezas = []
    for pno in (6, 7):
        for col, y, sz, fn, color, txt in _filas_cols(doc[pno - 1], y_min=120):
            if sz == 9.0 and 'NexaLight' in fn:
                piezas.append(txt)
    return unir(piezas)


def parse(doc):
    apartados = [
        {
            'titulo': tit,
            'pagina': pag,
            'intro': '',
            'secciones': [{'id': f'{cid}.1', 'titulo': tit, 'pagina': pag, 'intro': '', 'subapartados': subs}],
        }
        for cid, tit, pag, subs in CAPITULOS
    ]
    puntos = []
    intros = {cid: [] for cid in range(1, 13)}
    sub_actual = {cid: None for cid in range(1, 13)}
    actual = None

    for pno in range(9, 57):
        cid = PAGINA_A_CAP[pno]
        prev_col, prev_y = None, None
        for col, y, sz, fn, color, txt in _filas_cols(doc[pno - 1], y_min=120):
            if sz >= 15.0:
                for sub_txt, sub_cid, sub_idx in SUB_REGLAS:
                    if cid == sub_cid and txt == sub_txt:
                        sub_actual[cid] = sub_idx
                        actual = None
                continue
            if 'NexaLight' not in fn or sz > 9.5:
                continue
            dy = (y - prev_y) if prev_col == col else 99
            prev_col, prev_y = col, y

            m = re.match(r'^(\d{1,3})\.\s+(.*)', txt)
            if m and int(m.group(1)) == len(puntos) + 1:
                actual = {
                    'apartado': cid,
                    'seccion': f'{cid}.1',
                    'subapartado': sub_actual[cid],
                    'pagina': pno,
                    'piezas': [m.group(2)],
                }
                puntos.append(actual)
                continue

            if dy > 16:
                if actual is not None and txt.startswith('Hemos conseguido que el Parlamento Europeo'):
                    actual['piezas'].append(txt)
                    continue
                actual = None

            if actual is not None:
                actual['piezas'].append(txt)
            elif not any(p['apartado'] == cid for p in puntos):
                if txt not in ('Así:', 'Por todo ello:'):
                    intros[cid].append(txt)

    for cid, ap in enumerate(apartados, 1):
        if intros[cid]:
            t = unir(intros[cid])
            ap['intro'] = t
            ap['secciones'][0]['intro'] = t

    return apartados, puntos


CFG = {
    'id': 'pp',
    'partido': 'Partido Popular',
    'siglas': 'PP',
    'color': '#1d84ce',
    'claro': '#bfddf5',
    'programa': 'Manifiesto del Partido Popular ante las elecciones europeas de 2019',
    'subtitulo': 'Centrados en tu futuro. Cien propuestas para las elecciones europeas de 2019',
    'elecciones': 'Elecciones al Parlamento Europeo · 26 de mayo de 2019',
    'pdf': '/programas/pp-europeas-2019.pdf',
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/parlamento_europeo/2019/pp.pdf',
    'fuenteNoOficial': True,
    'paginas': 58,
    'fecha': '2019-05-08',
    'total': TOTAL,
    'unidad': 'medida',
    'presentacion': presentacion,
    'presentacion_titulo': 'Centrados en tu futuro',
    'observaciones': [
        'Copia conservada en el archivo electoral de la Generalitat Valenciana (Argos).',
        'Recoge las 100 medidas numeradas en los 12 capítulos del manifiesto europeo del Partido Popular para el 26M de 2019.',
    ],
    'categorias': {
        1: 'administracion',
        2: 'innovacion',
        3: 'innovacion',
        4: 'innovacion',
        5: 'educacion',
        6: 'energia',
        7: 'rural',
        8: 'infraestructuras',
        9: 'inmigracion',
        10: 'defensa',
        11: 'exterior',
        12: 'exterior',
    },
    'excepciones': {
        'fiscalidad': [5],
        'empleo': [10, 37],
        'energia': [13],
        'infraestructuras': [14],
        'administracion': [18],
        'rural': [24],
        'exterior': [25, 26, 27, 28, 77],
        'identidad': [46],
        'seguridad': [80, 81, 82, 85],
        'justicia': [83, 84],
    },
    'cifras': [
        {
            'valor': '120.000 M€',
            'unidad': 'dotación para el programa sucesor de Horizonte 2020 (2021–2027)',
            'texto': 'Presupuesto de investigación e innovación defendido para el nuevo marco financiero',
            'contexto': 'próxima a los 120.000 millones de euros',
        },
        {
            'valor': '30.000 M€',
            'unidad': 'para duplicar Erasmus+ y triplicar participantes (de 4 a 12 millones)',
            'texto': 'Duplicación de fondos del programa Erasmus+',
            'contexto': 'hasta los 30.000 millones de euros para triplicar',
        },
        {
            'valor': '700 M€',
            'unidad': 'para jóvenes de 18 años en la iniciativa Discover EU',
            'texto': 'Presupuesto específico de movilidad juvenil para visitar otro Estado miembro',
            'contexto': 'dedicaría 700 millones de euros a jóvenes',
        },
    ],
    'plazos': [
        {
            'plazo': '2050',
            'texto': 'Neutralidad de emisiones en la UE y objetivo Visión Cero en seguridad vial para 2050',
            'prueba': 'neutralidad de emisiones en el año 2050',
        },
    ],
    'orden_plazos': ['2050'],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
