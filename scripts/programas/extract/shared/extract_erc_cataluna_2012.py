"""Extrae el programa electoral de Esquerra Republicana de Catalunya (ERC) para las elecciones al Parlament de Catalunya del 25 de noviembre de 2012 (183 páginas, catalán).

Uso: python scripts/programas/extract_erc_cataluna_2012.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
                if y < 60 or y > 785:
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
        if not texto or texto == 'Esquerra Republicana' or texto.isdigit():
            continue
        vineta = (
            (fn0 == 'OpenSymbol' and texto.startswith(('-', '–', '•', '\uf02d')))
            or (x0 < 125 and texto.startswith(('- ', '– ')))
        )
        limpio = re.sub(r'^[\-–•\uf02d]\s*', '', texto).strip() if vineta else texto
        out.append({
            'x': x0,
            'y': g['y'],
            'sz': round(sz0, 1),
            'fn': fn0,
            'col': col0,
            'bold': any('Bold' in sp[2] for sp in g['spans']),
            'vineta': vineta,
            'texto': texto,
            'limpio': limpio,
        })
    return out


def presentacion(doc):
    parrafos, cur = [], []
    for pno in range(5, 12):
        for f in filas_pagina(doc[pno - 1]):
            if f['sz'] >= 13.0 or (f['bold'] and f['texto'].isupper() and len(f['texto']) < 90):
                if cur:
                    parrafos.append(unir_lineas(cur, desguionar=False))
                    cur = []
                if f['texto'] not in ('PRESENTACIÓ',):
                    parrafos.append(f['texto'])
            else:
                cur.append(f['texto'])
        if cur:
            parrafos.append(unir_lineas(cur, desguionar=False))
            cur = []
    return '\n\n'.join(p for p in parrafos if p)


def parse(doc):
    bloques, secciones, medidas = [], [], []
    blk_id = 0
    sec_num = 0
    sec_id = None
    modo = None  # 'transicio', 'republica', None
    actual = None
    sub_actual = None
    pend_blk = []
    pend_sec = []
    vx = None

    def cerrar_medida():
        nonlocal actual, sub_actual, vx
        if actual:
            if sub_actual:
                actual['subs'].append(unir_lineas(sub_actual, desguionar=False))
                sub_actual = None
            txt = unir_lineas(actual['piezas'], desguionar=False)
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
            vx = None

    def abrir_bloque(tit, pno):
        nonlocal blk_id, sec_num, sec_id, modo
        tit = re.sub(r'^\d+\.\s*', '', tit).strip()
        blk_id += 1
        sec_num = 0
        sec_id = None
        modo = None
        bloques.append({'id': blk_id, 'titulo': tit, 'pagina': pno, 'intro': ''})

    def abrir_seccion(tit, pno):
        nonlocal sec_num, sec_id, modo
        sec_num += 1
        sec_id = f'{blk_id}.{sec_num}'
        modo = None
        cat_blk = clasificar_titulo(bloques[-1]['titulo'])
        secciones.append({
            'id': sec_id,
            'bloque': blk_id,
            'titulo': tit,
            'pagina': pno,
            'categoria': clasificar_titulo(tit, cat_blk),
            'subapartados': [],
        })

    for pno in range(12, len(doc) + 1):
        for f in filas_pagina(doc[pno - 1]):
            t = f['texto']
            # Capítulos 1..5 (14-18 pt Bold)
            if f['sz'] >= 13.5 and f['bold'] and (pend_blk or re.match(r'^[1-5]\.\s+', t)):
                cerrar_medida()
                pend_blk.append(t)
                continue
            if pend_blk:
                abrir_bloque(unir_lineas(pend_blk, desguionar=False), pno)
                pend_blk.clear()

            # Secciones (12 pt Bold o 10 pt Bold en mayúsculas en bloque 1)
            if f['bold'] and f['col'] == 0 and (
                11.5 <= f['sz'] <= 12.8
                or (f['sz'] == 10.0 and t.isupper() and len(t) >= 5 and not t.endswith(':') and not re.match(r'^[A-Z]\s*[–-]', t))
            ):
                cerrar_medida()
                pend_sec.append(t)
                continue
            if pend_sec:
                abrir_seccion(unir_lineas(pend_sec, desguionar=False), pno)
                pend_sec.clear()

            if not sec_id:
                continue

            if f['bold'] and f['col'] == 0x808080:
                cerrar_medida()
                tl = t.lower()
                if 'autonomia' in tl:
                    modo = None
                elif 'transició' in tl:
                    modo = 'transicio'
                elif 'república' in tl:
                    modo = 'republica'
                continue

            # En Política exterior (p. 170), los guiones aparecen directamente tras «L'autonomia que tenim»
            if modo is None and f['vineta'] and blk_id == 5 and pno >= 170:
                modo = 'transicio'

            if modo not in ('transicio', 'republica'):
                continue

            if f['vineta'] and f['limpio']:
                if actual is not None and vx is not None and f['x'] > vx + 10:
                    if sub_actual:
                        actual['subs'].append(unir_lineas(sub_actual, desguionar=False))
                    sub_actual = [f['limpio']]
                else:
                    cerrar_medida()
                    actual = {
                        'bloque': blk_id,
                        'seccion': sec_id,
                        'pagina': pno,
                        'piezas': [f['limpio']],
                        'subs': [],
                    }
                    vx = f['x']
            elif actual is not None:
                if f['bold'] and re.match(r'^[A-Z]\s*[–-]', t):
                    cerrar_medida()
                elif sub_actual is not None:
                    sub_actual.append(t)
                else:
                    actual['piezas'].append(t)

        if pend_blk:
            abrir_bloque(unir_lineas(pend_blk, desguionar=False), pno)
            pend_blk.clear()
        if pend_sec:
            abrir_seccion(unir_lineas(pend_sec, desguionar=False), pno)
            pend_sec.clear()

    cerrar_medida()
    return bloques, secciones, medidas


CFG = {
    'id': 'erc',
    'partido': 'Esquerra Republicana de Catalunya - Catalunya Sí',
    'siglas': 'ERC',
    'resultados': ['ERC-Cat Sí', 'ERC'],
    'coalicion': True,
    'comunidad': 'Cataluña',
    'color': '#ffb232',
    'claro': '#ffefc7',
    'programa': 'Un nou país per a tothom',
    'subtitulo': 'Programa electoral d’ERC-Catalunya Sí para las elecciones al Parlament de Catalunya del 25 de noviembre de 2012',
    'elecciones': 'Elecciones al Parlament de Catalunya · 25 de noviembre de 2012',
    'pdf': '/2012/autonomicas/cataluna/programas/erc-catalunya-2012.pdf',
    'fuente': 'https://wayback.padicat.cat/wayback/20140513180429id_/http://www.esquerra.cat/partit/programes/c2012_programa.pdf',
    'paginas': 183,
    'fecha': '2012-11-12',
    'unidad': 'propuesta',
    'unidades': 'propuestas',
    'desguionar': False,
    'presentacion_titulo': 'Presentació i full de ruta 2013-2014',
    'presentacion': presentacion,
    'observaciones': [
        'Edición oficial archivada en PADICAT (183 páginas).',
        'El programa está en catalán y se reproduce en su idioma original.',
        'La presentación y el «Full de ruta 2013-2014» pasan a presentación; en cada sección se extraen las propuestas de «La transició que farem» y «La República que volem», dejando fuera el diagnóstico inicial («L’autonomia que tenim»).',
    ],
    'cifras': [
        {
            'valor': '500.000 €',
            'unidad': 'mínimo exento en Patrimonio',
            'texto': 'Rebaja del mínimo exento en el Impuesto sobre el Patrimonio',
            'contexto': 'rebaixant el mínim exempt i fixant-lo en 500.000 euros',
        },
        {
            'valor': '3,5 %',
            'unidad': 'del PIB',
            'texto': 'Objetivo de inversión en investigación, desarrollo e innovación (RDI)',
            'contexto': 'destinar un 3,5 % del PIB a les polítiques de recerca i innovació',
        },
        {
            'valor': '100 %',
            'unidad': 'de la ciudadanía',
            'texto': 'Extensión del catalán como lengua de uso pleno con herramientas de Estado propio',
            'contexto': 'llengua d’ús per al 100 % de la ciutadania',
        },
    ],
    'plazos': [
        {
            'plazo': '2014',
            'texto': 'Asunción total de competencias tributarias por la Agència Tributària de Catalunya',
            'prueba': 'única agencia tributaria de Catalunya a partir del 2014',
        },
    ],
    'orden_plazos': ['2014'],
    'deroga': {
        'Derogació de la Llei 3/2011, de 8 de juny': 'Llei 3/2011 (Impost sobre Successions i Donacions)',
        'derogació de l’article 12.a) de la Llei 8/1972': 'Art. 12.a) de la Llei 8/1972 (concessions d’autopistes)',
        'Derogació de la modificació de la llei de la CCMA': 'Modificació de la llei de la CCMA',
    },
    'excepciones': {},
}


if __name__ == '__main__':
    ejecutar_programa(CFG, parse)
