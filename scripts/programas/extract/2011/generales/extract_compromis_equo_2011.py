"""Extrae el programa de Compromís-Equo para las elecciones generales (20N 2011, 129 páginas).

Maquetación del PDF (macOS Pages, Helvetica / Akkurat, una columna):
- Página 1: portada.
- Páginas 2–3: presentación.
- Páginas 4–5: índice.
- Páginas 6–129: 3 ejes coloreados (El espacio 0x7cbc53, La persona 0x6a6397, La sociedad 0xe47e2c)
  con 29 encabezados `Helvetica-Bold` 26 pt y propuestas marcadas con viñeta `•`.
- Nota: el archivo normaliza las ligaduras typográficas de Pages (`ﬁ` → `fi`, `ﬂ` → `fl`).

Uso: python scripts/programas/extract_compromis_equo_2011.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
import unicodedata
from prog_lib import ejecutar, unir

BLOQUES = [
    (6, 'Energía limpia y lucha contra el cambio climático'),
    (11, 'La gestión de los residuos'),
    (12, 'El agua'),
    (15, 'Vehículos y medio ambiente'),
    (16, 'El mundo rural, la agricultura y la ganadería'),
    (28, 'Protección del paisaje y los ecosistemas singulares'),
    (29, 'Producción limpia, atmósfera limpia'),
    (30, 'Prevención de daños ambientales y protección de los recursos naturales'),
    (32, 'Urbanismo y ordenación del territorio'),
    (33, 'La vivienda'),
    (35, 'El turismo'),
    (43, 'Respeto y trato digno a los animales'),
    (45, 'Igualdad hombre-mujer'),
    (48, 'El movimiento LGTB y la diversidad sexual'),
    (55, 'El derecho a emigrar, un derecho humano'),
    (58, 'Participación ciudadana y democratización de los asuntos públicos'),
    (69, 'Economía'),
    (76, 'El empleo'),
    (94, 'Educación'),
    (96, 'El comercio'),
    (97, 'Comunicaciones'),
    (101, 'Bienestar general'),
    (113, 'Justicia fiscal'),
    (117, 'Administraciones públicas eficientes'),
    (119, 'Descentralización definitiva del Estado'),
    (120, 'Paz y seguridad'),
    (122, 'Ayuda a los países en vías de desarrollo'),
    (126, 'Normalización de las relaciones con la iglesia católica'),
    (127, 'Modificación de los presupuestos de la Casa Real'),
]


def norm(txt):
    return (unicodedata.normalize('NFKC', txt)
            .replace('\u00a0', ' ')
            .replace('ﬁ', 'fi')
            .replace('ﬂ', 'fl')
            .strip())


def filas_pag(pagina):
    crudas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            sp = sorted(l['spans'], key=lambda x: x['bbox'][0])
            if not sp:
                continue
            partes = []
            prev_x1 = None
            for s in sp:
                t = norm(s['text'])
                if not t:
                    continue
                if prev_x1 is not None and (s['bbox'][0] - prev_x1) > 2.5 and not t.startswith((',', '.', ';', ':', ')', ']', '%')):
                    partes.append(' ')
                partes.append(t)
                prev_x1 = s['bbox'][2]
            txt = ''.join(partes).strip()
            if not txt:
                continue
            crudas.append((l['bbox'][1], l['bbox'][0], round(sp[0]['size'], 1), sp[0]['font'], sp[0]['color'], txt))
    crudas.sort(key=lambda r: (r[0], r[1]))
    # Unir piezas que están a la misma altura (la viñeta • a veces va en span o línea separada)
    grupos = []
    for y, x, sz, fn, col, txt in crudas:
        if grupos and abs(y - grupos[-1]['y']) <= 3.5:
            grupos[-1]['items'].append((x, sz, fn, col, txt))
        else:
            grupos.append({'y': y, 'items': [(x, sz, fn, col, txt)]})
    filas = []
    for g in grupos:
        items = sorted(g['items'], key=lambda r: r[0])
        primero = items[0]
        if primero[4] == '•':
            rest = items[1:]
            if not rest:
                continue
            txt = ' '.join(r[4] for r in rest).strip()
            sz, fn, col = rest[0][1], rest[0][2], rest[0][3]
            es_bullet = True
        else:
            txt = ' '.join(r[4] for r in items).strip()
            es_bullet = txt.startswith('• ')
            if es_bullet:
                txt = txt[2:].strip()
            sz, fn, col = primero[1], primero[2], primero[3]
        if not txt or re.fullmatch(r'\d{1,3}', txt):
            continue
        if col == 0xffffff:
            continue
        filas.append((g['y'], sz, fn, col, txt, es_bullet))
    return filas


def presentacion(doc):
    piezas = []
    for pi in (2, 3):
        for _, sz, fn, col, t, _ in filas_pag(doc[pi - 1]):
            if sz <= 14.5:
                piezas.append(t)
    return norm(unir(piezas))


def bloque_de(pagina):
    b_idx = 1
    for i, (pag_ini, _) in enumerate(BLOQUES, 1):
        if pagina >= pag_ini:
            b_idx = i
    return b_idx


def parse(doc):
    apartados = [{'titulo': tit, 'pagina': pag} for pag, tit in BLOQUES]
    puntos = []
    actual = None
    for numero in range(6, len(doc) + 1):
        b_idx = bloque_de(numero)
        if actual and actual['apartado'] != b_idx:
            actual = None
        for _, sz, fn, col, t, es_bullet in filas_pag(doc[numero - 1]):
            if sz >= 24.0 and 'Bold' in fn:
                actual = None
                continue
            if sz >= 16.5 and 'Bold' in fn and not es_bullet:
                actual = None
                continue
            if es_bullet:
                actual = {'apartado': b_idx, 'pagina': numero, 'piezas': [t]}
                puntos.append(actual)
            elif actual is not None and sz <= 14.5:
                actual['piezas'].append(t)

    # Limpieza y poda de bloques sin viñetas
    limpios = []
    for p in puntos:
        txt = norm(unir(p['piezas']))
        if len(txt) < 10:
            continue
        limpios.append({'apartado': p['apartado'], 'pagina': p['pagina'], 'piezas': [txt]})

    usados = sorted({p['apartado'] for p in limpios})
    mapa = {viejo: nuevo for nuevo, viejo in enumerate(usados, 1)}
    apartados = [apartados[v - 1] for v in usados]
    for p in limpios:
        p['apartado'] = mapa[p['apartado']]
    return apartados, limpios


CFG = {
    'id': 'compromis', 'partido': 'Compromís-Q (Compromís-Equo)', 'siglas': 'Compromís',
    'color': '#f0861e', 'claro': '#fbd8b4',
    'resultados': ['compromis'],
    'programa': 'Programa elecciones generales 2011',
    'subtitulo': 'Programa electoral de la coalición Compromís-Equo para las elecciones generales del 20 de noviembre de 2011',
    'elecciones': 'Elecciones generales · 20 de noviembre de 2011',
    'pdf': '/programas/compromis-equo-programa-20n-2011.pdf', 'paginas': 129, 'fecha': '2011-11-05',
    'fuente': 'https://web.archive.org/web/20111207062036/http://joanbaldovi.com/programa/Programa_Compromis-Q_ES.pdf',
    'unidad': 'propuesta', 'presentacion': presentacion,
    'presentacion_titulo': 'Presentación',
    'observaciones': [
        'Edición oficial en castellano de la coalición valenciana Compromís-Equo (Compromís-Q) para las generales del 20N de 2011, recuperada de Wayback Machine (129 páginas numeradas del 1 al 129).',
        'Distinto del programa estatal de EQUO (56 páginas, alojado en ABC). Recoge las propuestas con viñeta dentro de los 3 ejes (El espacio, La persona y La sociedad).',
    ],
    'categorias': {
        1: 'energia', 2: 'energia', 3: 'infraestructuras', 4: 'energia',
        5: 'rural', 6: 'energia', 7: 'energia', 8: 'energia',
        9: 'vivienda', 10: 'vivienda', 11: 'innovacion', 12: 'rural',
        13: 'social', 14: 'social', 15: 'inmigracion', 16: 'democracia',
        17: 'empleo', 18: 'educacion', 19: 'innovacion', 20: 'infraestructuras',
        21: 'social', 22: 'fiscalidad', 23: 'administracion', 24: 'territorio',
        25: 'defensa', 26: 'exterior', 27: 'democracia',
    },
    'excepciones': {},
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {
        'derogación del Concordato de 1953': 'Concordato de 1953',
        'derogación de la Ley de Extranjería': 'Ley de Extranjería',
        'derogación inmediata del D. 6/2000': 'Decreto 6/2000',
    },
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
