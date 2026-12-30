"""Extrae el manifiesto-programa del PSOE para las elecciones europeas (7J 2009, 19 páginas).

Maquetación del PDF (TimesNewRomanPSMT 12 pt en prosa; nota de prensa federal):
- Se omiten las cabeceras «Información» y los pies «OFICINA DE PRENSA FEDERAL» / «Ferraz, 70».
- 3 grandes bloques: I (p. 1), II (p. 7), III (p. 13).
- Propuestas: al no tener viñetas ni numeración correlativa, cada párrafo programático de compromiso
  (tras el encabezamiento de cada sección) se recoge como una propuesta.

Uso: python scripts/programas/extract_psoe_eu_2009.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

BLOQUES = [
    (1, 'Una Europa competitiva y profundamente social'),
    (7, 'Una Europa de ciudadanía: libertad, igualdad y seguridad'),
    (13, 'Europa fuerte para un mundo en paz y solidario'),
]

VERBOS_COMPROMISO = re.compile(
    r'\b(proponemos|defendemos|impulsaremos|apoyaremos|promoveremos|reforzaremos|trabajaremos|'
    r'abogamos|necesitamos|exige|prioridad|crearemos|garantizaremos|lucharemos|avanzaremos|'
    r'apostamos|reclamamos|estaremos|desarrollaremos|fomentaremos|aseguraremos|sostenemos)\b',
    re.I,
)


def parrafos_de(doc):
    """Agrupa líneas consecutivas por bloque y separa cuando hay salto vertical (> 1.4x paso normal)."""
    res = []
    for numero in range(1, len(doc) + 1):
        pg = doc[numero - 1]
        lineas_raw = []
        for b in pg.get_text('dict')['blocks']:
            if b.get('type') != 0:
                continue
            for l in b.get('lines', []):
                sp = sorted(l['spans'], key=lambda x: x['bbox'][0])
                if not sp:
                    continue
                t = ''.join(x['text'] for x in sp).strip()
                if not t:
                    continue
                if t in ('Información', 'OFICINA DE PRENSA FEDERAL') or 'Ferraz, 70' in t or re.fullmatch(r'\d{1,2}', t):
                    continue
                if 'MANIFIESTO-PROGRAMA' in t:
                    continue
                es_bold = all('Bold' in x['font'] for x in sp if x['text'].strip())
                lineas_raw.append((l['bbox'][1], l['bbox'][3], t, es_bold))
        lineas_raw.sort(key=lambda r: r[0])
        actual = []
        prev_y2 = None
        for y1, y2, t, eb in lineas_raw:
            if actual and prev_y2 is not None and (y1 - prev_y2) > 6.5:
                texto = unir([x[0] for x in actual])
                todo_bold = all(x[1] for x in actual)
                res.append((numero, texto, todo_bold))
                actual = []
            elif actual and eb and not actual[-1][1] and len(t) < 85:
                texto = unir([x[0] for x in actual])
                todo_bold = all(x[1] for x in actual)
                res.append((numero, texto, todo_bold))
                actual = []
            actual.append((t, eb))
            prev_y2 = y2
        if actual:
            texto = unir([x[0] for x in actual])
            todo_bold = all(x[1] for x in actual)
            res.append((numero, texto, todo_bold))
    return res


def bloque_de(pagina, texto):
    if pagina == 7 and 'II. UNA EUROPA DE CIUDADANÍA' in texto:
        return 2
    if pagina == 13 and 'III.' in texto:
        return 3
    if pagina < 7:
        return 1
    if pagina < 13:
        return 2
    return 3


def presentacion(doc):
    partes = []
    for p, t, bold in parrafos_de(doc):
        if p == 1 and not bold and not re.match(r'^I\.', t):
            partes.append(t)
    return ' '.join(partes[:4])


def parse(doc):
    apartados = [{'titulo': tit, 'pagina': pag} for pag, tit in BLOQUES]
    puntos = []
    bloque_actual = 1
    for p, t, bold in parrafos_de(doc):
        if re.match(r'^II\.\s*UNA EUROPA', t):
            bloque_actual = 2
            continue
        if re.match(r'^III\.\s*EUROPA FUERTE', t):
            bloque_actual = 3
            continue
        if re.match(r'^I\.\s*UNA EUROPA', t):
            bloque_actual = 1
            continue
        if bold and len(t) < 120:
            continue
        if p == 1:
            # La página 1 se usa como presentación
            continue
        if len(t) < 90:
            continue
        if VERBOS_COMPROMISO.search(t):
            puntos.append({'apartado': bloque_actual, 'pagina': p, 'piezas': [t]})
    usados = sorted({pt['apartado'] for pt in puntos})
    mapa = {viejo: nuevo for nuevo, viejo in enumerate(usados, 1)}
    apartados = [apartados[v - 1] for v in usados]
    for pt in puntos:
        pt['apartado'] = mapa[pt['apartado']]
    return apartados, puntos


CFG = {
    'id': 'psoe', 'partido': 'Partido Socialista Obrero Español', 'siglas': 'PSOE',
    'color': '#e30613', 'claro': '#f4a3a8',
    'programa': 'Manifiesto-Programa Europeas 2009',
    'subtitulo': 'Manifiesto-programa electoral del PSOE para las elecciones al Parlamento Europeo del 7 de junio de 2009',
    'elecciones': 'Elecciones al Parlamento Europeo · 7 de junio de 2009',
    'pdf': '/programas/psoe-europeas-2009.pdf', 'paginas': 19, 'fecha': '2009-04-18',
    'fuente': 'https://web.archive.org/web/20090519180002id_/http://www.psoe.es/download.do?id=206896',
    'unidad': 'propuesta', 'presentacion': presentacion,
    'presentacion_titulo': 'Presentación',
    'observaciones': [
        'El documento es un manifiesto-programa en prosa de 19 páginas difundido por la Oficina de Prensa Federal (copia de Wayback Machine).',
        'Al no tener medidas numeradas ni viñetas, se extraen los párrafos con compromisos programáticos explícitos en los 3 capítulos del manifiesto.',
    ],
    'categorias': {
        1: 'empleo', 2: 'social', 3: 'exterior',
    },
    'excepciones': {},
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
