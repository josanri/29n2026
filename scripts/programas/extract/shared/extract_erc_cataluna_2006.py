"""Extrae el programa electoral de Esquerra Republicana de Catalunya (ERC) para las elecciones al Parlament de Catalunya del 1 de noviembre de 2006 (355 páginas, catalán).

El PDF reúne los 5 cuadernos del programa:
1. Un país compromès amb la millora de la qualitat de vida de les persones (pp. 3-91)
2. Una societat moderna per a un país lliure i integrador (pp. 92-170)
3. La proposta educativa d'Esquerra (pp. 171-231)
4. Un país de gent emprenedora amb treball per a tothom (pp. 232-296)
5. Un territori viu per un país de futur (pp. 297-355)

Uso: python scripts/programas/extract_erc_cataluna_2006.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

BOOKLETS = [
    (1, 3, 91, 'Un país compromès amb la millora de la qualitat de vida de les persones'),
    (2, 92, 170, 'Una societat moderna per a un país lliure i integrador'),
    (3, 171, 231, 'La proposta educativa d’Esquerra'),
    (4, 232, 296, 'Un país de gent emprenedora amb treball per a tothom'),
    (5, 297, 355, 'Un territori viu per un país de futur'),
]

SECCIONES_SALTAR = {
    'ÍNDEX',
    'LA CATALUNYA QUE VOLEM FER',
    'HORITZÓ NACIONAL, GARANTIA SOCIAL,',
    'AVALUACIÓ DE L’OBRA DE GOVERN',
    'PRÒLEG',
    'L’OBRA DE GOVERN REALITZADA I ELS REPTES DE FUTUR',
    'L’ASSOLIMENT DEL PACTE NACIONAL PER A L’EDUCACIÓ',
    'LA LOE I EL NOU ESTATUT D’AUTONOMIA DE CATALUNYA',
}


def filas_pagina(pagina):
    spans = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                if not s['text'].strip():
                    continue
                y = s['bbox'][1]
                if y < 70 or y > 780:
                    continue
                spans.append((y, s['bbox'][0], s['size'], s['font'], s['text']))
    spans.sort(key=lambda r: (round(r[0] / 3.0), r[1]))
    grupos = []
    for y, x, sz, fn, txt in spans:
        if grupos and abs(y - grupos[-1]['y']) < 3.0:
            grupos[-1]['spans'].append((x, sz, fn, txt))
        else:
            grupos.append({'y': y, 'spans': [(x, sz, fn, txt)]})
    out = []
    for g in grupos:
        g['spans'].sort(key=lambda r: r[0])
        x0, sz0, fn0, _ = g['spans'][0]
        texto = ' '.join(t.strip() for _, _, _, t in g['spans'] if t.strip())
        texto = re.sub(r'\s+', ' ', texto).strip()
        if not texto or texto.isdigit():
            continue
        out.append({
            'x': x0,
            'y': g['y'],
            'sz': round(sz0, 1),
            'fn': fn0,
            'bd': any('BdCn' in sp[2] for sp in g['spans']),
            'md': any('MdCn' in sp[2] for sp in g['spans']),
            'texto': texto,
        })
    return out


def presentacion(doc):
    parrafos, cur = [], []
    for pno in range(5, 11):
        for f in filas_pagina(doc[pno - 1]):
            if f['sz'] >= 15.0 or f['bd']:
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
    bloques = [{'id': bid, 'titulo': tit, 'pagina': p_ini, 'intro': ''} for bid, p_ini, _, tit in BOOKLETS]
    secciones, medidas = [], []

    for bid, p_ini, p_fin, b_tit in BOOKLETS:
        sec_num = 0
        sec_id = None
        skip_sec = True
        in_prop = False
        actual = None
        sub_actual = None
        pend_sec = []
        cat_blk = clasificar_titulo(b_tit, 'social')
        ch_tit = ''

        def cerrar_medida():
            nonlocal actual, sub_actual
            if actual:
                if sub_actual:
                    actual['subs'].append(unir_lineas(sub_actual))
                    sub_actual = None
                txt = unir_lineas(actual['piezas'])
                if actual['subs']:
                    txt = txt + '\n\n' + '\n\n'.join('– ' + s for s in actual['subs'])
                if len(txt) >= 15:
                    medidas.append({
                        'bloque': bid,
                        'seccion': actual['seccion'],
                        'pagina': actual['pagina'],
                        'completo': txt,
                    })
                actual = None

        def abrir_seccion(tit, pno):
            nonlocal sec_num, sec_id, skip_sec, in_prop
            tu = tit.upper().strip()
            if tu in SECCIONES_SALTAR or tu.startswith(('AVALUACIÓ', 'L’OBRA DE GOVERN', 'HORITZÓ NACIONAL')):
                skip_sec = True
                in_prop = False
                return
            skip_sec = False
            in_prop = (bid == 3 and pno >= 191)
            sec_num += 1
            sec_id = f'{bid}.{sec_num}'
            secciones.append({
                'id': sec_id,
                'bloque': bid,
                'titulo': tit,
                'pagina': pno,
                'categoria': clasificar_titulo(tit, clasificar_titulo(ch_tit, cat_blk)),
                'subapartados': [],
            })

        for pno in range(p_ini, p_fin + 1):
            for f in filas_pagina(doc[pno - 1]):
                t = f['texto']
                if f['sz'] >= 16.0 and f['bd']:
                    cerrar_medida()
                    pend_sec.append(t)
                    continue
                if pend_sec:
                    tit = unir_lineas(pend_sec)
                    pend_sec.clear()
                    tu = tit.upper()
                    if tu == 'ÍNDEX':
                        skip_sec = True
                        in_prop = False
                        continue
                    if tu.startswith(('LA CATALUNYA QUE VOLEM', 'PRÒLEG', 'L’OBRA DE GOVERN', 'L’ASSOLIMENT', 'LA LOE')):
                        skip_sec = True
                        in_prop = False
                        continue
                    ch_tit = tit
                    if bid == 3 and pno == 189:
                        skip_sec = False
                        in_prop = False
                    elif not sec_id or sec_id.split('.')[0] != str(bid):
                        abrir_seccion(tit, pno)
                    else:
                        abrir_seccion(tit, pno)
                    continue

                if f['sz'] >= 11.5 and f['bd']:
                    cerrar_medida()
                    if bid == 3 and pno < 191:
                        skip_sec = True
                        continue
                    abrir_seccion(t, pno)
                    continue

                if skip_sec or not sec_id:
                    continue

                if f['md'] and t in ('Propostes', 'Propostes:'):
                    cerrar_medida()
                    in_prop = True
                    continue

                if re.match(r'^Aquests són els reptes\b|^Per tal d’aconseguir-ho, impulsarem', t):
                    cerrar_medida()
                    in_prop = True
                    continue

                if not in_prop and bid != 3:
                    continue

                if t.startswith('–'):
                    cerrar_medida()
                    limpio = t[1:].strip()
                    actual = {
                        'seccion': sec_id,
                        'pagina': pno,
                        'piezas': [limpio] if limpio else [],
                        'subs': [],
                    }
                elif t.startswith('·') and actual is not None:
                    if sub_actual:
                        actual['subs'].append(unir_lineas(sub_actual))
                    limpio = t[1:].strip()
                    sub_actual = [limpio] if limpio else []
                elif actual is not None:
                    if f['md'] and len(t) < 90 and not actual['piezas'] and not t.endswith('.'):
                        # Subtítulo corto antes de viñeta
                        actual['piezas'].append(t)
                    elif sub_actual is not None:
                        sub_actual.append(t)
                    else:
                        actual['piezas'].append(t)

            if pend_sec:
                tit = unir_lineas(pend_sec)
                pend_sec.clear()
                if tit.upper() != 'ÍNDEX':
                    ch_tit = tit
                    abrir_seccion(tit, pno)
        cerrar_medida()

    return bloques, secciones, medidas


CFG = {
    'id': 'erc',
    'partido': 'Esquerra Republicana de Catalunya',
    'siglas': 'ERC',
    'comunidad': 'Cataluña',
    'color': '#ffb232',
    'claro': '#ffefc7',
    'programa': 'La Catalunya que volem fer',
    'subtitulo': 'Programa electoral d’ERC para las elecciones al Parlament de Catalunya del 1 de noviembre de 2006',
    'elecciones': 'Elecciones al Parlament de Catalunya · 1 de noviembre de 2006',
    'pdf': '/2006/autonomicas/cataluna/programas/erc-catalunya-2006.pdf',
    'fuente': 'https://wayback.padicat.cat/wayback/20140513180444id_/http://www.esquerra.cat/partit/programes/c2006_programa.pdf',
    'paginas': 355,
    'fecha': '2006-09-21',
    'unidad': 'propuesta',
    'unidades': 'propuestas',
    'presentacion_titulo': 'La Catalunya que volem fer',
    'presentacion': presentacion,
    'observaciones': [
        'Edición oficial archivada en PADICAT (355 páginas en 5 cuadernos: bienestar y calidad de vida, sociedad moderna e identidad, propuesta educativa, economía y empresa, y territorio y sostenibilidad).',
        'El programa está en catalán y se reproduce en su idioma original.',
        'Se extraen las viñetas («–») bajo «Propostes» y en la propuesta educativa; los apartados iniciales de balance de gobierno («Avaluació de l’obra de govern» y «L’obra de govern realitzada») quedan fuera.',
    ],
    'cifras': [
        {
            'valor': '1,5 %',
            'unidad': 'del PIB',
            'texto': 'Gasto del Departament de Benestar i Família',
            'contexto': 'Departament de Benestar i Família de l’1,5 % del PIB',
        },
        {
            'valor': '50 %',
            'unidad': 'en 4 años',
            'texto': 'Participación de la Generalitat en la financiación de servicios sociales locales',
            'contexto': 'almenys el 50%, en 4 anys, la participació econòmica',
        },
        {
            'valor': '80 %',
            'unidad': 'del coste de plazas escolares',
            'texto': 'Ayudas para familias monoparentales en escuelas infantiles públicas y concertadas',
            'contexto': 'sufraguin fins al 80% del cost de les places públiques',
        },
        {
            'valor': '30 %',
            'unidad': 'mínimo del parque residencial',
            'texto': 'Converger hacia la media europea en el mercado de alquiler',
            'contexto': 'mitjanes europees de lloguer del 30% mínim',
        },
    ],
    'plazos': [
        {
            'plazo': '4 meses',
            'texto': 'Establecer un modelo único de evaluación de protección social',
            'prueba': 'en un termini màxim de 4 mesos, de protecció',
        },
        {
            'plazo': 'Durante la legislatura',
            'texto': 'Aprobar el Pla sectorial de l’habitatge a Catalunya',
            'prueba': 'Aprovarem durant la legislatura el Pla sectorial de l’habitatge',
        },
        {
            'plazo': 'Horizonte 2015',
            'texto': 'Planificación dinámica de las necesidades educativas',
            'prueba': 'necessitats educatives amb l’horitzó 2015',
        },
    ],
    'orden_plazos': ['4 meses', 'Durante la legislatura', 'Horizonte 2015'],
    'deroga': {
        'Proposarem la derogació de la LOU': 'Ley Orgánica de Universidades (LOU)',
    },
    'excepciones': {},
}


if __name__ == '__main__':
    ejecutar_programa(CFG, parse)
