"""Extrae el Programa marc electoral Eleccions Municipals 2007 d'ERC (27M 2007, 46 páginas, catalán).

Maquetación del PDF (FranklinGothic):
- Página 6: «Presentació» (Eduard López, Secretari de Política Municipal); páginas 8-11: «Introducció general».
- Páginas 14 a 46: 4 grandes ejes (`17 pt`: `COHESIÓ`, `CIVISME`, `IDENTITAT`, `SOSTENIBILITAT`), cada uno con una
  «Introducció» y un bloque de «Propostes programàtiques» dividido en apartados en negrita (`FranklinGothic-Demi`
  `10 pt`, p. ej. `BENESTAR. L’eix de l’acció política...`) y propuestas encabezadas por raya (`—`).

Uso: python scripts/programas/extract_erc_municipales_2007.py [pdf] [salida.json] [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pymupdf  # noqa: E402
from cat_common import clasificar_titulo, ejecutar_programa, frase_titulo, unir_lineas  # noqa: E402

BLOQUES_DEF = [
    (1, 14, 'Cohesió'),
    (2, 22, 'Civisme'),
    (3, 32, 'Identitat'),
    (4, 38, 'Sostenibilitat'),
]

BLOQUE_INICIO = {14: 1, 22: 2, 32: 3, 38: 4}

CAT_SECCION = {
    'Benestar': 'social',
    'Igualtat': 'social',
    'Proximitat': 'administracion',
    'Qualitat de vida': 'sanidad',
    'Convivència': 'social',
    'Conciliació': 'familia',
    'Coneixement': 'innovacion',
    'Educació': 'educacion',
    'Habitatge': 'vivienda',
    'Xarxes socials': 'democracia',
    'Llibertat': 'democracia',
    'Bé comú': 'democracia',
    'Responsabilitat compartida': 'energia',
    'Ciutadania': 'democracia',
    'Compliment de la llei': 'seguridad',
    'Servei a la ciutadania': 'administracion',
    'Transparència': 'administracion',
    'Participació': 'democracia',
    'Educar en valors': 'educacion',
    'Futur': 'educacion',
    'Identitat local': 'identidad',
    'Espai de trobada': 'territorio',
    'Identitat nacional': 'identidad',
    'Integració': 'inmigracion',
    'Llengua': 'identidad',
    'Cultura i memòria col·lectiva': 'identidad',
    'Patrimoni i paisatge': 'identidad',
    'Promoció turística': 'innovacion',
    'Economia local': 'empleo',
    'Municipi mediterrani': 'vivienda',
    'Municipi equilibrat': 'energia',
    'Desenvolupament sostenible': 'energia',
    'Municipi compacte': 'vivienda',
    'Espai públic': 'vivienda',
    'Rehabilitació i habitatge': 'vivienda',
    'Mobilitat': 'infraestructuras',
    'Innovació i qualitat ambiental': 'energia',
    'Ús de recursos': 'energia',
    'Dinamització econòmica': 'empleo',
    'Economia del coneixement': 'innovacion',
}


def filas_pagina(pagina):
    items = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = sorted(l['spans'], key=lambda s: s['bbox'][0])
            txt = ''.join(s['text'] for s in spans).strip()
            if not txt:
                continue
            y = l['bbox'][1]
            if y < 60 or y > 785:
                continue
            sz = round(spans[0]['size'], 1)
            fn = spans[0]['font']
            items.append((y, l['bbox'][0], sz, fn, txt))

    items.sort(key=lambda r: (round(r[0] / 2.5), r[1]))
    grupos = []
    for it in items:
        if grupos and abs(grupos[-1][0][0] - it[0]) < 3.0:
            grupos[-1].append(it)
        else:
            grupos.append([it])

    out = []
    for g in grupos:
        g.sort(key=lambda r: r[1])
        texto = ' '.join(r[4] for r in g).strip()
        out.append({
            'x': g[0][1],
            'y': g[0][0],
            'sz': g[0][2],
            'fn': g[0][3],
            'demi': any('Demi' in r[3] for r in g),
            'texto': texto,
        })
    return out


def presentacion(doc):
    piezas = []
    for f in filas_pagina(doc[5]):  # p. 6
        if f['sz'] == 10.0 and not f['demi'] and f['y'] < 720:
            piezas.append(f['texto'])
    return unir_lineas(piezas)


def parse(doc):
    bloques = [{'id': bid, 'titulo': tit, 'pagina': pno, 'intro': ''} for bid, pno, tit in BLOQUES_DEF]
    blk_map = {b['id']: b for b in bloques}
    secciones = []
    medidas = []

    cur_blk = 0
    sec_num = 0
    cur_sec = None
    modo = None  # 'intro' | 'propostes'
    blk_intro = []
    pend_sec = []
    actual = None

    def cerrar_medida():
        nonlocal actual
        if actual and actual['piezas']:
            medidas.append({
                'bloque': actual['bloque'],
                'seccion': actual['seccion'],
                'subapartado': None,
                'pagina': actual['pagina'],
                'piezas': actual['piezas'],
            })
        actual = None

    def cerrar_pend_sec(pno):
        nonlocal pend_sec, sec_num, cur_sec
        if not pend_sec:
            return
        completo = unir_lineas(pend_sec)
        pend_sec.clear()
        m = re.match(r'^([A-ZÀ-ÚÇÏÜ·\s]+?)\.\s+(.+)$', completo)
        if m:
            tit = frase_titulo(m.group(1).strip())
            intro = m.group(2).strip()
        else:
            tit = frase_titulo(completo)
            intro = ''
        sec_num += 1
        sid = f'{cur_blk}.{sec_num}'
        cur_sec = {
            'id': sid,
            'bloque': cur_blk,
            'titulo': tit,
            'pagina': pno,
            'categoria': CAT_SECCION.get(tit, clasificar_titulo(tit)),
            'subapartados': [],
            'intro': intro,
        }
        secciones.append(cur_sec)

    for pno in range(14, len(doc) + 1):
        if pno in BLOQUE_INICIO:
            cerrar_medida()
            cerrar_pend_sec(pno)
            if cur_blk and blk_intro:
                blk_map[cur_blk]['intro'] = unir_lineas(blk_intro)
                blk_intro.clear()
            cur_blk = BLOQUE_INICIO[pno]
            sec_num = 0
            cur_sec = None
            modo = None

        for f in filas_pagina(doc[pno - 1]):
            t = f['texto']
            if f['sz'] == 17.0:
                cerrar_medida()
                cerrar_pend_sec(pno)
                if t == 'INTRODUCCIÓ':
                    modo = 'intro'
                elif t == 'PROPOSTES PROGRAMÀTIQUES':
                    modo = 'propostes'
                continue

            if modo == 'intro' and f['sz'] == 10.0:
                blk_intro.append(t)
                continue

            if modo != 'propostes':
                continue

            if f['sz'] == 10.0 and f['demi']:
                cerrar_medida()
                pend_sec.append(t)
                continue

            if pend_sec:
                cerrar_pend_sec(pno)

            if not cur_sec:
                continue

            if t.startswith('—'):
                cerrar_medida()
                cuerpo = t.lstrip('— \t').strip()
                actual = {
                    'bloque': cur_blk,
                    'seccion': cur_sec['id'],
                    'pagina': pno,
                    'piezas': [cuerpo] if cuerpo else [],
                }
            elif actual is not None and f['sz'] == 10.0:
                actual['piezas'].append(t)

        if pend_sec:
            cerrar_pend_sec(pno)

    cerrar_medida()
    if cur_blk and blk_intro:
        blk_map[cur_blk]['intro'] = unir_lineas(blk_intro)

    return bloques, secciones, medidas


CFG = {
    'id': 'erc',
    'partido': 'Esquerra Republicana de Catalunya',
    'siglas': 'ERC',
    'comunidad': 'Cataluña',
    'color': '#ffb232',
    'claro': '#ffefc7',
    'programa': 'Programa marc electoral. Eleccions Municipals 2007',
    'subtitulo': 'Programa marc d’Esquerra Republicana de Catalunya per a les eleccions municipals del 27 de maig de 2007',
    'elecciones': 'Elecciones municipales · 27 de mayo de 2007',
    'pdf': '/programas/erc-municipales-2007.pdf',
    'fuente': 'https://wayback.padicat.cat/wayback/20140513180953id_/http://www.esquerra.cat/partit/programes/m2007_programa.pdf',
    'paginas': 46,
    'fecha': '2007-05-21',
    'unidad': 'propuesta',
    'unidades': 'propuestas',
    'presentacion_titulo': 'Presentació (Eduard López, Secretari de Política Municipal)',
    'presentacion': presentacion,
    'observaciones': [
        'Programa marc oficial d’Esquerra Republicana de Catalunya per a les eleccions municipals del 27 de maig de 2007 (46 pàgines, en català, arxivat a PADICAT).',
        'S’organitza en quatre grans eixos programàtics —Cohesió, Civisme, Identitat i Sostenibilitat— i recull totes les propostes amb guió («—») de cada àmbit.',
    ],
    'cifras': [
        {
            'valor': '20.000',
            'unidad': 'habitants',
            'texto': 'Constituir el Consell Municipal de Serveis Socials en municipis de més de 20.000 habitants',
            'contexto': 'municipis de més de 20.000 habitants que tenen competència directa',
        },
        {
            'valor': '0,7 %',
            'unidad': 'dels recursos propis',
            'texto': 'Destinar un mínim del 0,7 % dels recursos propis de l’ajuntament a cooperació',
            'contexto': 'mínim del 0,7% dels recursos propis de l’ajuntament a cooperació',
        },
        {
            'valor': '50.000',
            'unidad': 'habitants',
            'texto': 'Crear una regidoria de drets civils en municipis de més de 50.000 habitants',
            'contexto': 'municipis de més de 50.000 habitants, com a potenciació de polítiques',
        },
    ],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
    'excepciones': {},
}


if __name__ == '__main__':
    ejecutar_programa(CFG, parse)
