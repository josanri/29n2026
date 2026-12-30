"""Extrae «Principis de govern municipal» d'Esquerra Republicana de Catalunya (10J 1987, 90 pp., catalán OCR).

Maquetación del PDF (una columna en páginas 3 a 89; p. 90 ficha de biblioteca):
- Página 3: «PRESENTACIÓ» (Joan Hortalà i Arau, Secretari General, Maig 1987).
- Página 4: «ÍNDEX» (21 capítulos).
- Páginas 5 a 7: «1. NOTA PRÈVIA» (contexto general de la campaña municipal).
- Páginas 8 a 89: capítulos 2 a 21 (`2. Introducció i punts bàsics` .. `21. Els ajuntaments per la pau`),
  cada uno con cabecera superior `C.P.` y subapartados numerados, puntos con guion (`-`), letras (`a)`..`n)`),
  ordinales (`1r.`..`8è.`) o párrafos programáticos separados por hueco vertical (`dy >= 22 pt`).

Uso: python scripts/programas/extract_erc_municipales_1987.py [pdf] [salida.json] [--depurar <volcado.txt>]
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
from cat_common import clasificar_titulo, ejecutar_programa, unir_lineas  # noqa: E402

CAPITULOS_DEF = [
    (2, 'Introducció i punts bàsics', 'democracia', 8, 12),
    (3, 'L’organització comarcal', 'territorio', 13, 16),
    (4, 'Hisenda', 'fiscalidad', 17, 22),
    (5, 'Urbanisme, obra pública i habitatge', 'vivienda', 23, 28),
    (6, 'Serveis municipals', 'infraestructuras', 29, 37),
    (7, 'Cultura i normalització lingüística', 'identidad', 38, 43),
    (8, 'Ensenyament', 'educacion', 44, 46),
    (9, 'Joventut', 'familia', 47, 53),
    (10, 'Esports', 'identidad', 54, 58),
    (11, 'Jocs Olímpics', 'identidad', 59, 61),
    (12, 'Medi ambient', 'energia', 62, 63),
    (13, 'Sanitat i salut', 'sanidad', 64, 66),
    (14, 'El problema de la droga', 'seguridad', 67, 67),
    (15, 'Serveis socials', 'social', 68, 68),
    (16, 'Seguretat ciutadana', 'seguridad', 69, 69),
    (17, 'Política de treball', 'empleo', 70, 72),
    (18, 'Comerç i mercats', 'empleo', 73, 78),
    (19, 'Agricultura', 'rural', 79, 81),
    (20, 'Activitat econòmica i industrial', 'empleo', 82, 85),
    (21, 'Els ajuntaments per la pau', 'exterior', 86, 89),
]

OCR_REEMPLAZOS = [
    ('col.lec', 'col·lec'),
    ('Col.lec', 'Col·lec'),
    ('col.lab', 'col·lab'),
    ('Col.lab', 'Col·lab'),
    ('instal.lac', 'instal·lac'),
    ('Instal.lac', 'Instal·lac'),
    ('medul.lar', 'medul·lar'),
    ('intel.lect', 'intel·lect'),
    ('parcel.l', 'parcel·l'),
    ('paral.lel', 'paral·lel'),
    ('ap1.lic', 'aplic'),
    ('mancomuni tats', 'mancomunitats'),
    ('igual tat', 'igualtat'),
    ('quali tat', 'qualitat'),
    ('total i tat', 'totalitat'),
    ('actual i tat', 'actualitat'),
    ('real i tat', 'realitat'),
    ('vol untat', 'voluntat'),
    ('sacio-política', 'socio-política'),
    ('regl amentació', 'reglamentació'),
    ('regl aments', 'reglaments'),
    ('avacuació', 'evacuació'),
    ('infraccions', 'infraccions'),
    ('OBRA POBLICA', 'OBRA PÚBLICA'),
    ('POBLIC', 'PÚBLIC'),
    ('POBLIQUES', 'PÚBLIQUES'),
    ('INDEPENDE:NCIA', 'INDEPENDÈNCIA'),
    ('JOCS OLIMP ICS', 'JOCS OLÍMPICS'),
    ('SCL INDUSTRIAL', 'SÒL INDUSTRIAL'),
    ('1 1 administració', 'l’administració'),
    ("l' '", 'l’'),
    ('Genera li tat', 'Generalitat'),
    ('General i tat', 'Generalitat'),
    ('dínclusió', 'd’inclusió'),
    ('lO de juny', '10 de juny'),
    ('l’auto bús', 'l’autobús'),
    ("l'auto bús", "l'autobús"),
    ('auto bús', 'autobús'),
    ('2n.', '2n.'),
    ('lr.', '1r.'),
]


def corregir_ocr(txt):
    for a, b in OCR_REEMPLAZOS:
        txt = txt.replace(a, b)
    return re.sub(r'\s{2,}', ' ', txt).strip()


def filas_pagina(pagina, y_min=75):
    items = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = sorted(l['spans'], key=lambda s: s['bbox'][0])
            txt = ''.join(s['text'] for s in spans).strip()
            if not txt:
                continue
            y = l['bbox'][1]
            # Saltar número de capítulo/página en cabecera ('2.1.', '18 . 5.')
            if y < y_min or (y < 90 and re.match(r'^\d{1,2}\s*\.\s*\d{1,2}\s*\.?$', txt)):
                continue
            if re.match(r'^[\s._\-~·•,;:\'"]+$', txt) and txt != '-':
                continue
            x = l['bbox'][0]
            sz = max(round(s['size'], 1) for s in spans)
            bold = any('Bold' in s['font'] for s in spans)
            items.append((y, x, sz, bold, txt))

    items.sort(key=lambda r: (round(r[0] / 3.0), r[1]))
    grupos = []
    for it in items:
        if grupos and abs(grupos[-1][0][0] - it[0]) < 6.0:
            grupos[-1].append(it)
        else:
            grupos.append([it])

    out = []
    for g in grupos:
        g.sort(key=lambda r: r[1])
        texto = ' '.join(r[4] for r in g).strip()
        if not texto or (re.match(r'^[\s._\-~·•,;:\'"]+$', texto) and texto != '-'):
            continue
        out.append({
            'x': g[0][1],
            'y': g[0][0],
            'sz': max(r[2] for r in g),
            'bold': any(r[3] for r in g),
            'texto': corregir_ocr(texto),
        })
    return out


def unir_limpio(piezas):
    return corregir_ocr(unir_lineas(piezas))


def presentacion(doc):
    filas = [
        f
        for f in filas_pagina(doc[2], y_min=35)
        if 35 <= f['y'] < 585
    ]
    piezas = []
    for f in filas:
        t = f['texto']
        if t.startswith('- '):
            piezas.append('\n• ' + t[2:])
        else:
            piezas.append(t)
    txt = unir_limpio(piezas)
    return f'{txt}\n\nJoan Hortalà i Arau, Secretari General (Maig, 1987).'


def parse(doc):
    nota_previa = unir_limpio(
        [
            f['texto']
            for pno in (5, 6, 7)
            for f in filas_pagina(doc[pno - 1])
            if not (pno == 5 and f['texto'] == 'NOTA PREVIA')
        ]
    )
    bloques = [
        {
            'id': 1,
            'titulo': 'Principis de govern municipal',
            'pagina': 5,
            'intro': nota_previa,
        }
    ]
    secciones = []
    medidas = []

    for cap_idx, (cap_num, cap_tit, cat, p_ini, p_fin) in enumerate(CAPITULOS_DEF, 1):
        sid = f'1.{cap_idx}'
        sec = {
            'id': sid,
            'bloque': 1,
            'titulo': cap_tit,
            'pagina': p_ini,
            'categoria': cat or clasificar_titulo(cap_tit),
            'subapartados': [],
            'intro': '',
        }
        secciones.append(sec)

        # Recoger filas de las páginas del capítulo, quitando título de capítulo en p_ini
        filas = []
        for pno in range(p_ini, p_fin + 1):
            for f in filas_pagina(doc[pno - 1]):
                t = f['texto']
                if pno == p_ini and f['y'] < 135 and (
                    t.upper() == cap_tit.upper()
                    or re.match(r'^(?:INTRODUCCIO|L.ORGANITZACIO|HISENDA|URBANISME|SERVEIS|CULTURA|ENSENYAMENT|JOVENTUT|ESPORTS|MEDI|SANITAT|EL PROBLEMA|SEGURETAT|POLITICA|COMERÇ|AGRICULTURA|ACTIVITAT|ELS AJUNTAMENTS)', t, re.I)
                ):
                    continue
                filas.append((pno, f))

        # Agrupar en eventos: subapartado numerado ('1. ...', '2. ...'), punto ('a)', '1r.', '-', '3.1.'), o párrafo por salto vertical
        sub_idx = None
        cur_para = None
        prev_y = None
        items_cap = []  # (sub_idx_or_None, es_intro_sub, tipo, pno, texto)

        def flush_para():
            nonlocal cur_para
            if cur_para and cur_para['piezas']:
                items_cap.append((cur_para['sub'], cur_para['intro_sub'], cur_para['tipo'], cur_para['pagina'], unir_limpio(cur_para['piezas'])))
            cur_para = None

        in_intro_sub = False
        for pno, f in filas:
            t = f['texto']
            # Detectar cabecera de subapartado numerado: '1. PROBLEMATICA...', '2.L'OBRA PUBLICA', '4 .. COMUNICACIONS', etc.
            m_sub = re.match(r'^(\d{1,2})\s*\.\.?\s*([A-ZÀ-Ú][A-ZÀ-Ú\s.,’\':/-]{3,})$', t)
            if m_sub and int(m_sub.group(1)) <= 12 and not t.startswith(('198', '199')):
                flush_para()
                sub_tit = re.sub(r'^\d{1,2}\s*\.\.?\s*', '', t).strip().capitalize()
                # Corregir mayúsculas de siglas conocidas en títulos
                sub_tit = sub_tit.replace('munpal', 'MUNPAL')
                in_intro_sub = bool(re.search(r'\b(?:introducci[óo]|problem[àa]tica)\b', sub_tit, re.I))
                if not in_intro_sub:
                    sub_idx = len(sec['subapartados'])
                    sec['subapartados'].append({'titulo': sub_tit, 'intro': ''})
                else:
                    sub_idx = None
                prev_y = f['y']
                continue

            # Detectar inicio de ítem con guion '-', letra 'a)'..'n)', ordinal '1r.'..'8è.', o subnum '3.1.' / '1.' (en cap 11)
            es_bullet = t == '-' or bool(re.match(r'^-\s*[A-Za-zÀ-ÿ0-9]', t))
            es_letra = bool(re.match(r'^[a-n]\)\s+[A-ZÀ-Ú]', t))
            es_ord = bool(re.match(r'^(?:[1-8](?:r|n|t|è)\.|1r\.)\s+[A-ZÀ-Ú]', t))
            es_subnum = bool(re.match(r'^(?:\d\.\d\.|\d\.\s+[A-ZÀ-Úa-z])', t)) and cap_num in (11,)

            if es_bullet:
                flush_para()
                cuerpo = re.sub(r'^-\s*', '', t).strip()
                cur_para = {'sub': sub_idx, 'intro_sub': False, 'tipo': 'bullet', 'pagina': pno, 'piezas': [cuerpo] if cuerpo else []}
            elif es_letra or es_ord or es_subnum:
                flush_para()
                cuerpo = re.sub(r'^(?:[a-n]\)|[1-8](?:r|n|t|è)\.|1r\.|\d+(?:\.\d+)?\.)\s*', '', t).strip()
                cur_para = {'sub': sub_idx, 'intro_sub': False, 'tipo': 'item', 'pagina': pno, 'piezas': [cuerpo] if cuerpo else []}
            else:
                salto = cur_para is None or (prev_y is not None and f['y'] - prev_y > 21.5)
                if salto:
                    flush_para()
                    cur_para = {'sub': sub_idx, 'intro_sub': in_intro_sub, 'tipo': 'para', 'pagina': pno, 'piezas': [t]}
                else:
                    cur_para['piezas'].append(t)
            prev_y = f['y']

        flush_para()

        # Clasificar los párrafos de cada capítulo en intro vs medidas
        # Regla: si un capítulo o subapartado tiene bullets/items explícitos, el párrafo introductorio acabado en ':' es intro;
        # los párrafos declarativos previos al primer subapartado o en 'INTRODUCCIO' van a intro salvo que contengan mandato explícito.
        intro_sec_piezas = []
        for idx_it, (s_idx, is_intro_sub, tipo, pno, txt) in enumerate(items_cap):
            min_len = 7 if tipo in ('bullet', 'item') else 25
            if len(txt) < min_len:
                continue
            es_prescriptivo = bool(
                re.search(
                    r"\b(?:cal|caldrà|calen|caldria|convé|és necessària|es imprescindible|és imprescindible|es pot forçar|l'ordre públic|ERC\s+(?:considera|proposa|defensa|exigeix|vetllarà|promourà|impulsarà|reclama|reivindica|es compromet|és partidària|treballaran|tindrà|establirà)|s['’]ha d|s['’]han d|han d['’]|ha d['’]|exigim|proposem|apostem|evitar|garantir|impulsar|potenciar|afavorir|fomentar)\b",
                    txt,
                    re.I,
                )
            )
            if tipo == 'para' and s_idx is None and not is_intro_sub and not es_prescriptivo:
                intro_sec_piezas.append(txt)
                continue
            if tipo == 'para' and is_intro_sub and not es_prescriptivo:
                intro_sec_piezas.append(txt)
                continue
            if tipo == 'para' and txt.endswith(':'):
                if s_idx is not None and not sec['subapartados'][s_idx]['intro']:
                    sec['subapartados'][s_idx]['intro'] = txt
                elif s_idx is None:
                    intro_sec_piezas.append(txt)
                continue
            # Emitir medida
            medidas.append({
                'bloque': 1,
                'seccion': sid,
                'subapartado': s_idx,
                'pagina': pno,
                'completo': txt,
            })

        if intro_sec_piezas:
            sec['intro'] = '\n\n'.join(intro_sec_piezas)

    return bloques, secciones, medidas


CFG = {
    'id': 'erc',
    'partido': 'Esquerra Republicana de Catalunya',
    'siglas': 'ERC',
    'comunidad': 'Cataluña',
    'color': '#ffb232',
    'claro': '#ffefc7',
    'programa': 'Principis de govern municipal. Eleccions Municipals 1987',
    'subtitulo': 'Programa marc d’Esquerra Republicana de Catalunya per a les eleccions municipals del 10 de juny de 1987',
    'elecciones': 'Elecciones municipales · 10 de junio de 1987',
    'pdf': '/programas/erc-municipales-1987.pdf',
    'fuente': 'https://wayback.padicat.cat/wayback/20140513181541id_/http://www.esquerra.cat/partit/programes/m1987_programa.pdf',
    'paginas': 90,
    'fecha': '1987-05-01',
    'unidad': 'propuesta',
    'unidades': 'propuestas',
    'presentacion_titulo': 'Presentació (Joan Hortalà i Arau, Secretari General)',
    'presentacion': presentacion,
    'observaciones': [
        'Digitalització de la Biblioteca Fundació Josep Irla arxivada a PADICAT (90 pàgines, en català, amb capa de text OCR que pot contenir errates menors de reconeixement).',
        'Recull les propostes programàtiques dels capítols 2 a 21 del programa marc municipal de 1987; el capítol 1 («Nota prèvia», pàgines 5-7) figura com a introducció del bloc.',
    ],
    'cifras': [
        {
            'valor': '50 %',
            'unidad': 'reducció contribució urbana',
            'texto': 'Reducció d’un 50 % de les bases de la contribució urbana per a edificis de caràcter històric o valor artístic',
            'contexto': "reducció d'un 50% d'aquelles bases que corresponguin a edificis de caràcter històric",
        },
        {
            'valor': '8 min / 12 min',
            'unidad': 'freqüència màxima de pas',
            'texto': 'Freqüència màxima de pas de 8 minuts per al metro i de 12 minuts per a l’autobús entre les 7 i les 22 h',
            'contexto': "interval màxim de pas de 8 minuts per al metro, de 12 minuts per a l'autobús",
        },
        {
            'valor': '15.000',
            'unidad': 'habitants',
            'texto': 'Elaborar plans d’ordenació esportiva municipal en totes les poblacions de més de 15.000 habitants',
            'contexto': 'poblacions de més de 15.000 habitants',
        },
    ],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
    'excepciones': {},
}


if __name__ == '__main__':
    ejecutar_programa(CFG, parse)
