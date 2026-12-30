"""Extrae el Programa marc Eleccions Municipals 1995 d'Esquerra Republicana de Catalunya (28M 1995, 58 pp., catalán OCR).

Maquetación del PDF (doble columna en páginas 7 a 56):
- Página 3: «Presentació» (Àngel Colom, Secretari general).
- Páginas 4 a 6: «Índex».
- Página 7: «1. Introducció».
- Páginas 8 a 17: «2. Programa municipal general» (incluye «2.3 Quinze propostes de canvi» y «2.4 Un estil de fer política»).
- Páginas 18 a 56: «3. Programa municipal sectorial» (`3.1 Organització municipal` .. `3.15 Sector agrari i pesquer`).
  En las secciones con viñetas («•» / OCR «o ») se extrae cada propuesta; en las secciones expositivas por
  subapartados (`2.3.1`..`2.3.15`, `3.2`, `3.10`, etc.) se recoge cada subapartado programático.

Uso: python scripts/programas/extract_erc_municipales_1995.py [pdf] [salida.json] [--depurar <volcado.txt>]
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
from cat_common import clasificar_titulo, ejecutar_programa, unir_lineas  # noqa: E402

BLOQUES_DEF = [
    (1, 8, 'Programa municipal general'),
    (2, 18, 'Programa municipal sectorial'),
]

SECCIONES_DEF = [
    ('1.1', 1, 'Quinze propostes de canvi', 'territorio', 9),
    ('1.2', 1, 'Un estil de fer política', 'democracia', 14),
    ('2.1', 2, 'Organització municipal', 'administracion', 18),
    ('2.2', 2, 'Governació i protecció civil', 'seguridad', 20),
    ('2.3', 2, 'Hisenda', 'fiscalidad', 22),
    ('2.4', 2, 'Solidaritat: serveis socials i cooperació', 'social', 24),
    ('2.5', 2, 'Política ambiental', 'energia', 27),
    ('2.6', 2, 'Urbanisme', 'vivienda', 31),
    ('2.7', 2, 'Política d’habitatge i del sòl', 'vivienda', 35),
    ('2.8', 2, 'Cultura i festes', 'identidad', 36),
    ('2.9', 2, 'Sanitat i salubritat pública', 'sanidad', 39),
    ('2.10', 2, 'Joventut', 'familia', 40),
    ('2.11', 2, 'Promoció econòmica', 'empleo', 48),
    ('2.12', 2, 'Via pública', 'infraestructuras', 51),
    ('2.13', 2, 'Ensenyament', 'educacion', 53),
    ('2.14', 2, 'Esports', 'identidad', 54),
    ('2.15', 2, 'Sector agrari i pesquer', 'rural', 56),
]

# Marcadores de inicio de sección en el cuerpo (código en 16-22 pt)
SEC_CODE_MAP = {
    '2.3': '1.1',
    '2.4': '1.2',
    '3.1': '2.1',
    '3.2': '2.2',
    '3.3': '2.3',
    '3.4': '2.4',
    '3.5': '2.5',
    '3.6': '2.6',
    '3.7': '2.7',
    '3.8': '2.8',
    '3.9': '2.9',
    '3.10': '2.10',
    '3.11': '2.11',
    '3.12': '2.12',
    '3.13': '2.13',
    '3.14': '2.14',
    '3.15': '2.15',
}


def norm_code(txt):
    t = re.sub(r'(\d)\s+([0O])\b', lambda m: m.group(1) + '0', txt)
    t = re.sub(r'(\d)\s*\.\s*(\d)', r'\1.\2', t)
    t = re.sub(r'(\d)\s*\.\s*(\d)', r'\1.\2', t)
    return t


def filas_pagina(pagina):
    cols = [[], []]
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = sorted(l['spans'], key=lambda s: s['bbox'][0])
            txt = ''.join(s['text'] for s in spans).strip()
            if not txt:
                continue
            y = l['bbox'][1]
            if y < 48 or y > 785:
                continue
            if txt in ('PROGRAMA', 'MUNICIPAL', 'PROGRAMA MUNICIPAL'):
                continue
            x = l['bbox'][0]
            sz = round(spans[0]['size'], 1)
            fn = spans[0]['font']
            c = 0 if x < 288 else 1
            cols[c].append((y, x, sz, fn, txt))

    out = []
    for c_idx, items in enumerate(cols):
        items.sort(key=lambda r: (round(r[0] / 3.0), r[1]))
        grupos = []
        for it in items:
            if grupos and abs(grupos[-1][0][0] - it[0]) < 4.0:
                grupos[-1].append(it)
            else:
                grupos.append([it])
        for g in grupos:
            g.sort(key=lambda r: r[1])
            texto = ' '.join(r[4] for r in g).strip()
            if not texto or texto in (',', '.'):
                continue
            out.append({
                'col': c_idx,
                'x': g[0][1],
                'y': g[0][0],
                'sz': max(r[2] for r in g),
                'bold': any('Bold' in r[3] for r in g),
                'texto': texto,
            })
    return out


def presentacion(doc):
    piezas = []
    for f in filas_pagina(doc[2]):  # p. 3
        if f['col'] == 0 and f['y'] > 320 and f['y'] < 735 and f['sz'] < 15.0:
            piezas.append(f['texto'])
    return unir_lineas(piezas)


def parse(doc):
    bloques = [{'id': bid, 'titulo': tit, 'pagina': pno, 'intro': ''} for bid, pno, tit in BLOQUES_DEF]
    secciones = [
        {
            'id': sid,
            'bloque': bid,
            'titulo': tit,
            'pagina': pno,
            'categoria': cat,
            'subapartados': [],
            'intro': '',
        }
        for sid, bid, tit, cat, pno in SECCIONES_DEF
    ]
    sec_map = {s['id']: s for s in secciones}

    # Recoger eventos de cabeceras (sec, sub) y contenido (bullet, text) por sección
    eventos_sec = {s['id']: [] for s in secciones}
    cur_sid = None
    pend_head = None
    prev_y = None
    prev_col = None

    def cerrar_head():
        nonlocal pend_head, cur_sid
        if not pend_head:
            return
        code = pend_head['code']
        tit = unir_lineas(pend_head['piezas'])
        tit = re.sub(r'^\d+(?:\.\d+){1,2}\.?\s*', '', tit).strip()
        if code in SEC_CODE_MAP:
            cur_sid = SEC_CODE_MAP[code]
        elif cur_sid and code.count('.') == 2:
            eventos_sec[cur_sid].append(('sub', pend_head['pagina'], code, tit))
        pend_head = None

    for pno in range(8, 57):
        prev_y = None
        prev_col = None
        for f in filas_pagina(doc[pno - 1]):
            t = norm_code(f['texto'])

            if t.startswith('2.1 ') or t.startswith('2.2 '):
                cerrar_head()
                cur_sid = None
                continue
            if re.match(r'^3\.?\s+Programa municipal sectorial', t, re.I):
                cerrar_head()
                continue

            m_code = re.match(r'^([23]\.\d+(?:\.\d+)?)\.?(?:\s+(.*))?$', t)
            # Evitar falsos positivos como '3.500' o años en texto corrido
            if m_code and (f['sz'] >= 13.0 or f['bold']):
                code = m_code.group(1)
                if code in SEC_CODE_MAP or (code.count('.') == 2 and (code.startswith('2.3.') or code.startswith('2.4.') or code.startswith('3.'))):
                    cerrar_head()
                    pend_head = {'code': code, 'pagina': pno, 'pagina_y': f['y'], 'col': f['col'], 'sz': f['sz'], 'piezas': [t]}
                    prev_y, prev_col = f['y'], f['col']
                    continue

            if pend_head is not None:
                if (f['sz'] >= 13.0 or f['bold']) and f['col'] == pend_head['col'] and abs(f['y'] - pend_head['pagina_y']) < 24:
                    pend_head['piezas'].append(t)
                    pend_head['pagina_y'] = f['y']
                    prev_y, prev_col = f['y'], f['col']
                    continue
                cerrar_head()

            if not cur_sid:
                prev_y, prev_col = f['y'], f['col']
                continue

            # Detectar viñeta '•' o OCR 'o ' al principio de una línea
            if t.startswith('•') or re.match(r'^o\s+[A-ZÀ-Ú]', t):
                cuerpo = re.sub(r'^(?:•|o)\s*', '', t).strip()
                eventos_sec[cur_sid].append(('bullet', pno, f['col'], f['y'], cuerpo))
            else:
                eventos_sec[cur_sid].append(('line', pno, f['col'], f['y'], f['bold'], f['sz'], t))

            prev_y, prev_col = f['y'], f['col']

        cerrar_head()

    medidas = []
    for sid, _, _, _, _ in SECCIONES_DEF:
        sec_obj = sec_map[sid]
        evs = eventos_sec[sid]
        tiene_bullets = any(e[0] == 'bullet' for e in evs)

        if tiene_bullets:
            # Emitir cada viñeta; si hay subapartados sin viñetas (p. ej. 2.5.5..2.5.11 o 2.8.1..2.8.6) también recogerlos
            sub_evs = []
            cur_sub_code = None
            cur_sub_tit = None
            cur_sub_page = sec_obj['pagina']
            cur_sub_idx = None
            grupos_sub = []  # (sub_idx, sub_code, sub_tit, sub_page, items)
            items = []

            for e in evs:
                if e[0] == 'sub':
                    if items or (cur_sub_tit and sub_evs):
                        grupos_sub.append((cur_sub_idx, cur_sub_code, cur_sub_tit, cur_sub_page, items, sub_evs))
                    cur_sub_code, cur_sub_tit, cur_sub_page = e[2], e[3], e[1]
                    if not re.match(r'^(?:Introducció|Marc legislatiu|Àmbit competencial)\b', cur_sub_tit, re.I):
                        cur_sub_idx = len(sec_obj['subapartados'])
                        sec_obj['subapartados'].append({'titulo': cur_sub_tit, 'intro': ''})
                    else:
                        cur_sub_idx = None
                    items = []
                    sub_evs = []
                elif e[0] == 'bullet':
                    items.append({'pagina': e[1], 'col': e[2], 'y': e[3], 'piezas': [e[4]] if e[4] else []})
                elif e[0] == 'line':
                    if items:
                        last = items[-1]
                        if last['col'] == e[2] and e[3] - last['y'] > 20 and not e[4]:
                            # Nuevo párrafo narrativo tras bullet
                            sub_evs.append((e[1], e[6]))
                        else:
                            last['piezas'].append(e[6])
                            last['y'] = e[3]
                            last['col'] = e[2]
                    else:
                        sub_evs.append((e[1], e[6]))

            if items or (cur_sub_tit and sub_evs):
                grupos_sub.append((cur_sub_idx, cur_sub_code, cur_sub_tit, cur_sub_page, items, sub_evs))

            for s_idx, s_code, s_tit, s_page, b_items, txt_lines in grupos_sub:
                if b_items:
                    for bi in b_items:
                        completo = unir_lineas(bi['piezas'])
                        if len(completo) >= 12:
                            medidas.append({
                                'bloque': sec_obj['bloque'],
                                'seccion': sid,
                                'subapartado': s_idx,
                                'pagina': bi['pagina'],
                                'completo': completo,
                            })
                    if txt_lines and s_idx is not None and not sec_obj['subapartados'][s_idx]['intro']:
                        sec_obj['subapartados'][s_idx]['intro'] = unir_lineas([x[1] for x in txt_lines])
                elif s_tit and txt_lines and s_idx is not None:
                    cuerpo = unir_lineas([x[1] for x in txt_lines])
                    if len(cuerpo) >= 40:
                        medidas.append({
                            'bloque': sec_obj['bloque'],
                            'seccion': sid,
                            'subapartado': s_idx,
                            'pagina': s_page,
                            'titulo': s_tit,
                            'texto': cuerpo,
                        })
        else:
            # Secciones estructuradas por subapartados (2.3.1..2.3.15, 3.2, 3.10, 3.13)
            cur_sub_tit = None
            cur_sub_page = sec_obj['pagina']
            cur_lines = []
            for e in evs:
                if e[0] == 'sub':
                    if cur_sub_tit and cur_lines:
                        cuerpo = unir_lineas(cur_lines)
                        if len(cuerpo) >= 40:
                            s_idx = len(sec_obj['subapartados'])
                            sec_obj['subapartados'].append({'titulo': cur_sub_tit, 'intro': ''})
                            medidas.append({
                                'bloque': sec_obj['bloque'],
                                'seccion': sid,
                                'subapartado': s_idx,
                                'pagina': cur_sub_page,
                                'titulo': cur_sub_tit,
                                'texto': cuerpo,
                            })
                    cur_sub_tit, cur_sub_page = e[3], e[1]
                    cur_lines = []
                elif e[0] == 'line':
                    if cur_sub_tit is None:
                        cur_lines.append(e[6])
                    else:
                        cur_lines.append(e[6])
            if cur_sub_tit and cur_lines:
                cuerpo = unir_lineas(cur_lines)
                if len(cuerpo) >= 40:
                    s_idx = len(sec_obj['subapartados'])
                    sec_obj['subapartados'].append({'titulo': cur_sub_tit, 'intro': ''})
                    medidas.append({
                        'bloque': sec_obj['bloque'],
                        'seccion': sid,
                        'subapartado': s_idx,
                        'pagina': cur_sub_page,
                        'titulo': cur_sub_tit,
                        'texto': cuerpo,
                    })

    return bloques, secciones, medidas


CFG = {
    'id': 'erc',
    'partido': 'Esquerra Republicana de Catalunya',
    'siglas': 'ERC',
    'comunidad': 'Cataluña',
    'color': '#ffb232',
    'claro': '#ffefc7',
    'programa': 'Programa Electoral. Eleccions Municipals 1995',
    'subtitulo': 'Programa marc d’Esquerra Republicana de Catalunya per a les eleccions municipals del 28 de maig de 1995',
    'elecciones': 'Elecciones municipales · 28 de mayo de 1995',
    'pdf': '/programas/erc-municipales-1995.pdf',
    'fuente': 'https://wayback.padicat.cat/wayback/20140513180639id_/http://www.esquerra.cat/partit/programes/m1995_programaLR.pdf',
    'paginas': 58,
    'fecha': '1995-02-01',
    'unidad': 'propuesta',
    'unidades': 'propuestas',
    'presentacion_titulo': 'Presentació (Àngel Colom, Secretari general)',
    'presentacion': presentacion,
    'observaciones': [
        'Digitalització de la Biblioteca Fundació Josep Irla arxivada a PADICAT (58 pàgines, en català, amb capa de text OCR que pot contenir errates menors de reconeixement).',
        'Recull les propostes amb pic («•») dels apartats sectorials i els subapartats programàtics de les quinze propostes de canvi i les seccions expositives.',
    ],
    'cifras': [
        {
            'valor': '6,28 %',
            'unidad': 'de l’IRPF recaptat',
            'texto': 'Cessió del 6,28 % de l’IRPF recaptat per finançar els ens locals del Principat',
            'contexto': 'un índex del 6,28%',
        },
        {
            'valor': '10 %',
            'unidad': 'de ciutadans',
            'texto': 'Llindar orientatiu de signatures per sol·licitar consultes o iniciatives municipals',
            'contexto': 'entorn del10%',
        },
    ],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
    'excepciones': {},
}


if __name__ == '__main__':
    ejecutar_programa(CFG, parse)
