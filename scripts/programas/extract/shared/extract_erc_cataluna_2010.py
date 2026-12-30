"""Extrae el programa electoral de Esquerra Republicana de Catalunya (ERC) para las elecciones al Parlament de Catalunya del 28 de noviembre de 2010 (236 páginas, catalán).

Uso: python scripts/programas/extract_erc_cataluna_2010.py <pdf> <salida.json> [--depurar <volcado.txt>]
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


def filas_pagina(pagina):
    spans = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                if not s['text'].strip():
                    continue
                y = s['bbox'][1]
                if y < 58 or y > 780:
                    continue
                spans.append((y, s['bbox'][0], s['size'], s['font'], s['color'], s['text']))
    spans.sort(key=lambda r: (round(r[0] / 3.0), r[1]))
    grupos = []
    for y, x, sz, fn, col, txt in spans:
        if grupos and abs(y - grupos[-1]['y']) < 3.0:
            grupos[-1]['spans'].append((x, sz, fn, col, txt))
        else:
            grupos.append({'y': y, 'spans': [(x, sz, fn, col, txt)]})
    out = []
    for g in grupos:
        g['spans'].sort(key=lambda r: r[0])
        x0, sz0, fn0, col0, _ = g['spans'][0]
        texto = ' '.join(t.strip() for _, _, _, _, t in g['spans'] if t.strip())
        texto = re.sub(r'\s+', ' ', texto).strip()
        if not texto or texto.isdigit() or re.match(r'^Parlament de [Cc]atalunya 2010$', texto):
            continue
        out.append({
            'x': x0,
            'y': g['y'],
            'sz': round(sz0, 1),
            'fn': fn0,
            'col': col0,
            'din': 'DINNext' in fn0,
            'bold': any('Bold' in sp[2] for sp in g['spans']),
            'texto': texto,
        })
    return out


def presentacion(doc):
    parrafos, cur = [], []
    for pno in range(7, 13):
        for f in filas_pagina(doc[pno - 1]):
            if f['sz'] >= 20.0 or (f['din'] and f['bold']):
                if cur:
                    parrafos.append(unir_lineas(cur))
                    cur = []
                continue
            cur.append(f['texto'])
        if cur:
            parrafos.append(unir_lineas(cur))
            cur = []
    return '\n\n'.join(p for p in parrafos if p)


def parse(doc):
    bloques, secciones, medidas = [], [], []
    blk_id = 0
    sec_num = 0
    sec_id = None
    in_prop = False
    actual = None
    sub_actual = None
    pend_blk = []
    pend_sec = []
    parent_x = None

    def cerrar_medida():
        nonlocal actual, sub_actual, parent_x
        if actual:
            if sub_actual:
                actual['subs'].append(unir_lineas(sub_actual))
                sub_actual = None
            txt = unir_lineas(actual['piezas'])
            if actual['subs']:
                txt = txt + '\n\n' + '\n\n'.join('– ' + s for s in actual['subs'])
            if len(txt) >= 15:
                medidas.append({
                    'bloque': actual['bloque'],
                    'seccion': actual['seccion'],
                    'pagina': actual['pagina'],
                    'completo': txt,
                })
            actual = None
            parent_x = None

    def abrir_bloque(tit, pno):
        nonlocal blk_id, sec_num, sec_id, in_prop
        tit = re.sub(r'^Bloc\s+\d+\.\s*', '', tit, flags=re.I).strip()
        blk_id += 1
        sec_num = 0
        sec_id = None
        in_prop = False
        bloques.append({'id': blk_id, 'titulo': tit, 'pagina': pno, 'intro': ''})

    def abrir_seccion(tit, pno):
        nonlocal sec_num, sec_id, in_prop
        sec_num += 1
        sec_id = f'{blk_id}.{sec_num}'
        in_prop = False
        cat_blk = clasificar_titulo(bloques[-1]['titulo'])
        secciones.append({
            'id': sec_id,
            'bloque': blk_id,
            'titulo': tit,
            'pagina': pno,
            'categoria': clasificar_titulo(tit, cat_blk),
            'subapartados': [],
        })

    for pno in range(13, len(doc) + 1):
        for f in filas_pagina(doc[pno - 1]):
            t = f['texto']
            # Portadillas de bloque (28 pt Light)
            if f['sz'] >= 24.0 and f['col'] == 0:
                cerrar_medida()
                pend_blk.append(t)
                continue
            if pend_blk:
                abrir_bloque(unir_lineas(pend_blk), pno)
                pend_blk.clear()

            # Títulos de sección (14 pt Bold)
            if 13.5 <= f['sz'] <= 15.5 and f['din'] and f['bold']:
                cerrar_medida()
                pend_sec.append(t)
                continue
            if pend_sec:
                abrir_seccion(unir_lineas(pend_sec), pno)
                pend_sec.clear()

            if not sec_id:
                continue

            # Subtítulos en DINNext Bold (Diagnosi / Objectius / Propostes / subapartados)
            if f['din'] and f['bold'] and f['sz'] >= 10.0:
                cerrar_medida()
                if t in ('Diagnosi', 'Objectius'):
                    in_prop = False
                elif t in ('Propostes', 'Una estratègia de Diplomàcia Pública'):
                    in_prop = True
                elif f['sz'] >= 11.5 and f['col'] == 0x818084:
                    # Subtítulo gris de sección (p. ej. "Dret a decidir...", "Relacions Internacionals")
                    pass
                continue

            if not in_prop:
                continue

            # Elemento de propuesta: a., b., c. o —
            m_alpha = re.match(r'^([a-z]{1,2})\.\s+(.+)$', t)
            m_dash = re.match(r'^—\s*(.*)$', t)
            m_num = re.match(r'^(\d{1,2})\.\s+(.+)$', t)

            if m_alpha and f['x'] < 105:
                cerrar_medida()
                actual = {
                    'bloque': blk_id,
                    'seccion': sec_id,
                    'pagina': pno,
                    'piezas': [m_alpha.group(2).strip()],
                    'subs': [],
                }
                parent_x = f['x']
            elif m_dash and f['x'] < 105:
                cerrar_medida()
                actual = {
                    'bloque': blk_id,
                    'seccion': sec_id,
                    'pagina': pno,
                    'piezas': [m_dash.group(1).strip()] if m_dash.group(1).strip() else [],
                    'subs': [],
                }
                parent_x = f['x']
            elif m_num:
                if actual is not None and parent_x is not None and f['x'] > parent_x + 15:
                    if sub_actual:
                        actual['subs'].append(unir_lineas(sub_actual))
                    sub_actual = [m_num.group(2).strip()]
                else:
                    # Numeración superior de bloque (ej. "2. Aplicarem els principis..." seguido de a., b., c.)
                    cerrar_medida()
            elif actual is not None:
                if sub_actual is not None:
                    sub_actual.append(t)
                else:
                    actual['piezas'].append(t)

        if pend_blk:
            abrir_bloque(unir_lineas(pend_blk), pno)
            pend_blk.clear()
        if pend_sec:
            abrir_seccion(unir_lineas(pend_sec), pno)
            pend_sec.clear()

    cerrar_medida()
    return bloques, secciones, medidas


CFG = {
    'id': 'erc',
    'partido': 'Esquerra Republicana de Catalunya',
    'siglas': 'ERC',
    'comunidad': 'Cataluña',
    'color': '#ffb232',
    'claro': '#ffefc7',
    'programa': 'Gent valenta per a un país valent',
    'subtitulo': 'Programa electoral d’ERC para las elecciones al Parlament de Catalunya del 28 de noviembre de 2010',
    'elecciones': 'Elecciones al Parlament de Catalunya · 28 de noviembre de 2010',
    'pdf': '/2010/autonomicas/cataluna/programas/erc-catalunya-2010.pdf',
    'fuente': 'https://wayback.padicat.cat/wayback/20140513180505id_/http://www.esquerra.cat/partit/programes/c2010_programa.pdf',
    'paginas': 236,
    'fecha': '2010-10-05',
    'unidad': 'propuesta',
    'unidades': 'propuestas',
    'presentacion_titulo': 'Introducció: cap a l’Estat propi',
    'presentacion': presentacion,
    'observaciones': [
        'Edición oficial archivada en PADICAT (236 páginas en 5 bloques: crisis económica, políticas sociales, territorio y red, valores y republicanismo, y juventud).',
        'El programa está en catalán y se reproduce en su idioma original.',
        'Solo se extraen los puntos bajo «Propostes» (letras «a.», «b.»... y guiones «—»); los apartados de «Diagnosi» y «Objectius» quedan fuera.',
    ],
    'cifras': [
        {
            'valor': '25 %',
            'unidad': 'del gasto público total',
            'texto': 'Participación de los entes locales en la gestión del gasto público en Cataluña',
            'contexto': 'gestionin fins al 25% de la despesa pública total',
        },
        {
            'valor': '220 M€',
            'unidad': 'período 2011-2015',
            'texto': 'Inversión mínima de AVANÇSA en proyectos empresariales estratégicos',
            'contexto': 'mínim de 220 M€ en el període 2011-2015',
        },
        {
            'valor': '2,4 %',
            'unidad': 'del PIB en 2013',
            'texto': 'Objetivo de inversión en políticas de investigación e innovación',
            'contexto': 'destinar un 2,4% del PIB a les polítiques de recerca i innovació l’any 2013',
        },
    ],
    'plazos': [
        {
            'plazo': '2010-2011',
            'texto': 'Reducir el pago a proveedores de la Generalitat a 60 días (2010) y 30 días (2011)',
            'prueba': 'a partir de l’any 2010, i a 30 dies a l’any 2011',
        },
        {
            'plazo': '2013',
            'texto': 'Establecer el modelo de concierto económico en el nuevo sistema de financiación',
            'prueba': 'haurà d’entrar en vigor el 2013, establirem per a Catalunya el model de concert econòmic',
        },
    ],
    'orden_plazos': ['2010-2011', '2013'],
    'deroga': {},
    'excepciones': {},
}


if __name__ == '__main__':
    ejecutar_programa(CFG, parse)
