"""Extrae el programa de Compromís para las elecciones al Parlamento Europeo (26M 2019, 61 páginas).

Maquetación del PDF (`AkkuratPro`, apaisado a dos columnas):
- Página 1: portada. Páginas 2–3: índice (3 ejes y 23 capítulos). Página 61: contraportada.
- Páginas 4–5: «Introducción» y «Qué estructura de Europa queremos».
- Páginas 6–60: 3 bloques («Cuidamos de la gente», «Protegemos la Tierra», «Garantizamos derechos») con
  23 capítulos, cada uno con portadilla (`sz=26.0`), prosa introductoria y propuestas numeradas (`1.`, `2.`, ...
  en `AkkuratPro-Bold` 14 pt).

Uso: python scripts/programas/extract_compromis_eu_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
from clasificacion import completar
from gva_common import clasificar_medida
from prog_lib import ejecutar, unir

BLOQUES = [
    (1, 'Cuidamos de la gente', 6, 'social'),
    (2, 'Protegemos la Tierra', 23, 'energia'),
    (3, 'Garantizamos derechos', 40, 'democracia'),
]

SECCIONES_META = [
    (1, 1, '1.1', 'Políticas inclusivas', 6, 'social'),
    (2, 1, '1.2', 'Educación', 8, 'educacion'),
    (3, 1, '1.3', 'Cultura', 11, 'identidad'),
    (4, 1, '1.4', 'Salud', 13, 'sanidad'),
    (5, 1, '1.5', 'Deporte', 16, 'identidad'),
    (6, 1, '1.6', 'Empleo', 18, 'empleo'),
    (7, 1, '1.7', 'Vivienda', 21, 'vivienda'),
    (8, 2, '2.1', 'Cambio climático', 23, 'energia'),
    (9, 2, '2.2', 'Medio ambiente', 26, 'energia'),
    (10, 2, '2.3', 'Bienestar animal', 29, 'rural'),
    (11, 2, '2.4', 'Agricultura', 31, 'rural'),
    (12, 2, '2.5', 'Territorio', 33, 'territorio'),
    (13, 2, '2.6', 'Economía sostenible', 35, 'innovacion'),
    (14, 2, '2.7', 'Desarrollo local', 38, 'rural'),
    (15, 3, '3.1', 'Jóvenes', 40, 'familia'),
    (16, 3, '3.2', 'Por una Europa feminista', 43, 'social'),
    (17, 3, '3.3', 'Derechos LGTBI', 46, 'social'),
    (18, 3, '3.4', 'Participación y transparencia', 48, 'democracia'),
    (19, 3, '3.5', 'El derecho a migrar como derecho humano', 50, 'inmigracion'),
    (20, 3, '3.6', 'Seguridad', 52, 'seguridad'),
    (21, 3, '3.7', 'Ciudadanía, libertad y paz', 54, 'exterior'),
    (22, 3, '3.8', 'Relaciones con otros territorios', 56, 'exterior'),
    (23, 3, '3.9', 'Política lingüística en Europa', 58, 'identidad'),
]

PAG_A_SEC = {}
for idx_s in range(len(SECCIONES_META)):
    ini = SECCIONES_META[idx_s][4]
    fin = SECCIONES_META[idx_s + 1][4] - 1 if idx_s + 1 < len(SECCIONES_META) else 60
    for p in range(ini, fin + 1):
        PAG_A_SEC[p] = SECCIONES_META[idx_s]


def _filas_cols(pagina):
    raw = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            sp = sorted(l['spans'], key=lambda s: s['bbox'][0])
            txt = ''.join(s['text'] for s in sp).strip()
            if not txt:
                continue
            y = l['bbox'][1]
            x = l['bbox'][0]
            if y < 50 or y > 535 or (x > 700 and y < 50):
                continue
            col = 0 if x < 440 else 1
            raw.append((col, y, x, round(sp[0]['size'], 1), sp[0]['font'], txt))
    raw.sort()
    # Agrupar líneas que comparten la misma y dentro de la misma columna (p. ej. número «1.» y su texto)
    filas = []
    for r in raw:
        if filas and filas[-1][0][0] == r[0] and abs(filas[-1][0][1] - r[1]) < 4.5:
            filas[-1].append(r)
        else:
            filas.append([r])
    out = []
    for g in filas:
        g.sort(key=lambda r: r[2])
        txt = ' '.join(r[5] for r in g)
        # Limpiar separador numérico de página o cabecera residual
        if txt == 'Programa 2019':
            continue
        out.append({
            'col': g[0][0], 'y': g[0][1], 'x': g[0][2],
            'sz': g[0][3], 'fn': g[0][4], 'txt': txt,
        })
    return out


def presentacion(doc):
    piezas = []
    for f in _filas_cols(doc[4]):  # página 5
        if f['sz'] >= 15.0:
            continue
        piezas.append(f['txt'])
    return unir(piezas)


def parse(doc):
    apartados = [
        {'titulo': tit, 'pagina': pag, 'secciones': []}
        for _, tit, pag, _ in BLOQUES
    ]
    for _, bid, sid, tit, pag, _ in SECCIONES_META:
        apartados[bid - 1]['secciones'].append({
            'id': sid, 'titulo': tit, 'pagina': pag, 'intro': '', 'subapartados': [],
        })

    sec_map = {s['id']: s for ap in apartados for s in ap['secciones']}
    intros = {s[2]: [] for s in SECCIONES_META}
    puntos = []
    actual = None
    en_subdot = False

    for pno in range(6, 61):
        num_s, bid, sid, tit, pag_ini, cat_def = PAG_A_SEC[pno]
        # La página de portadilla de cada sección tiene `sz >= 22.0`
        if pno == pag_ini:
            continue
        for f in _filas_cols(doc[pno - 1]):
            t = f['txt']
            if f['sz'] >= 16.0:
                actual = None
                continue
            # Número de propuesta («1.» o «10. Texto...») en 14 pt Bold
            m = re.match(r'^(\d{1,2})\.\s*(.*)$', t)
            if f['sz'] == 14.0 and m:
                en_subdot = False
                resto = re.sub(r'^\d{1,2}\.\s*', '', m.group(2).strip())
                actual = {
                    'apartado': bid,
                    'seccion': sid,
                    'pagina': pno,
                    'piezas': [resto] if resto else [],
                }
                puntos.append(actual)
                continue
            # Sub-viñeta «.» en Educación medida 5
            if f['sz'] == 14.0 and t.startswith('.'):
                en_subdot = True
                resto = t[1:].strip()
                if actual is not None and resto:
                    actual['piezas'].append('— ' + resto)
                continue
            if actual is not None:
                actual['piezas'].append(t)
            else:
                if not re.match(r'^Por todo ello', t):
                    intros[sid].append(t)

    for sid, piezas in intros.items():
        if piezas:
            sec_map[sid]['intro'] = unir(piezas)

    return apartados, puntos


CFG = {
    'id': 'compromis',
    'partido': 'Compromís',
    'siglas': 'Compromís',
    'color': '#eb6118',
    'claro': '#fde0cc',
    'programa': 'Programa electoral para las Elecciones al Parlamento Europeo 2019',
    'subtitulo': 'Cuidamos de la gente, protegemos la Tierra, garantizamos derechos',
    'elecciones': 'Elecciones al Parlamento Europeo · 26 de mayo de 2019',
    'pdf': '/programas/compromis-europeas-2019.pdf',
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/parlamento_europeo/2019/compromis.pdf',
    'fuenteNoOficial': True,
    'paginas': 61,
    'fecha': '2019-05-09',
    'total': None,
    'unidad': 'propuesta',
    'presentacion': presentacion,
    'presentacion_titulo': 'Introducción',
    'observaciones': [
        'Copia conservada en el archivo electoral de la Generalitat Valenciana (Argos).',
        'Recoge las propuestas numeradas en los 23 capítulos agrupados en los 3 bloques del programa europeo de Compromís para el 26M de 2019.',
    ],
    'categorias': {1: 'social', 2: 'energia', 3: 'democracia'},
    'categorias_seccion': {s[2]: s[5] for s in SECCIONES_META},
    'excepciones': {},
    'cifras': [
        {
            'valor': '3 %',
            'unidad': 'del PIB en I+D+i en los Estados miembros',
            'texto': 'Objetivo de inversión estatal en investigación, desarrollo e innovación',
            'contexto': 'inviertan un 3% del Producto Interior Bruto en materia de I+D+i',
        },
        {
            'valor': '20 %',
            'unidad': 'del PIB en industria',
            'texto': 'Plan de reindustrialización europeo para alcanzar el 20 % del PIB industrial',
            'contexto': 'la industria llegue a un 20% del PIB',
        },
        {
            'valor': '99 %',
            'unidad': 'de las empresas de la UE son pymes',
            'texto': 'Defensa de las pequeñas y medianas empresas y del comercio local',
            'contexto': 'son el 99% de las empresas de la UE',
        },
    ],
    'plazos': [
        {
            'plazo': '2030',
            'texto': 'Integración transversal de los 17 ODS de la Agenda 2030 en la política exterior europea',
            'prueba': 'horizonte de sostenibilidad ambiental, social, económica y cultural para 2030',
        },
    ],
    'orden_plazos': ['2030'],
    'deroga': {
        'derogación del derecho de veto': 'Derecho de veto en el Consejo de Seguridad de Naciones Unidas',
    },
}

if __name__ == '__main__':
    import json, sys, fitz
    _doc = fitz.open(sys.argv[1])
    _ap, _pts = parse(_doc)
    sec_cats = CFG['categorias_seccion']
    exc = {}
    for idx_m, p in enumerate(_pts, 1):
        txt = unir(p['piezas'])
        def_cat = sec_cats[p['seccion']]
        cat = clasificar_medida(txt, def_cat)
        if cat != def_cat:
            exc.setdefault(cat, []).append(idx_m)
    CFG['excepciones'] = exc
    ejecutar(CFG, parse)
    ruta = sys.argv[2]
    data = json.loads(open(ruta, encoding='utf-8').read())
    for m in data['medidas']:
        completar(m)
    open(ruta, 'w', encoding='utf-8', newline='\n').write(json.dumps(data, ensure_ascii=False, indent=1) + '\n')
