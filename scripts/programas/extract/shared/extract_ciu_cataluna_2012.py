"""Extrae el programa electoral de Convergència i Unió (CiU) para las elecciones al Parlament de Catalunya del 25 de noviembre de 2012 (150 páginas, catalán).

Uso: python scripts/programas/extract_ciu_cataluna_2012.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
                if y < 72 or y > 780:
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
        if not texto:
            continue
        out.append({
            'x': x0,
            'y': g['y'],
            'sz': round(sz0, 1),
            'fn': fn0,
            'bold': any('Bold' in sp[2] for sp in g['spans']),
            'italic': any('Italic' in sp[2] for sp in g['spans']),
            'wing': any('Wingdings' in sp[2] for sp in g['spans']),
            'texto': texto,
        })
    return out


def presentacion(doc):
    parrafos, cur = [], []
    for pno in range(10, 23):
        for f in filas_pagina(doc[pno - 1]):
            if f['sz'] >= 20.0:
                continue
            if f['sz'] >= 11.5 and f['bold']:
                if cur:
                    parrafos.append(unir_lineas(cur, desguionar=False))
                    cur = []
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
    actual = None
    sub_actual = None
    pend_blk = []
    pend_sec = []

    def cerrar_medida():
        nonlocal actual, sub_actual
        if actual:
            if sub_actual:
                actual['subs'].append(unir_lineas(sub_actual, desguionar=False))
                sub_actual = None
            txt = unir_lineas(actual['piezas'], desguionar=False)
            if actual['subs']:
                txt = txt + '\n\n' + '\n\n'.join('– ' + s for s in actual['subs'])
            if len(txt) >= 12:
                medidas.append({
                    'bloque': actual['bloque'],
                    'seccion': actual['seccion'],
                    'pagina': actual['pagina'],
                    'completo': txt,
                })
            actual = None

    def abrir_bloque(tit, pno):
        nonlocal blk_id, sec_num, sec_id
        tit = re.sub(r'^\d{1,2}\.\s*', '', tit).rstrip(' :.')
        blk_id += 1
        sec_num = 0
        sec_id = None
        bloques.append({'id': blk_id, 'titulo': tit, 'pagina': pno, 'intro': ''})

    def abrir_seccion(tit, pno):
        nonlocal sec_num, sec_id
        tit = re.sub(r'^\d+(?:\.\d+)*\s*\.?-?\s*', '', tit).strip()
        sec_num += 1
        sec_id = f'{blk_id}.{sec_num}'
        cat_blk = clasificar_titulo(bloques[-1]['titulo'])
        secciones.append({
            'id': sec_id,
            'bloque': blk_id,
            'titulo': tit,
            'pagina': pno,
            'categoria': clasificar_titulo(tit, cat_blk),
            'subapartados': [],
        })

    for pno in range(32, 150):
        for f in filas_pagina(doc[pno - 1]):
            t = f['texto']
            # Capítulos 1..11 (14 pt Bold)
            if f['sz'] >= 13.5 and f['bold'] and (pend_blk or re.match(r'^\d{1,2}\.\s+', t)):
                cerrar_medida()
                pend_blk.append(t)
                continue
            if pend_blk:
                abrir_bloque(unir_lineas(pend_blk, desguionar=False), pno)
                pend_blk.clear()

            # Subcapítulos 1.1..11.3 (11.5-13 pt Bold)
            if 11.5 <= f['sz'] <= 13.0 and f['bold'] and (pend_sec or re.match(r'^\d+\.\d+', t)):
                cerrar_medida()
                pend_sec.append(t)
                continue
            if pend_sec:
                abrir_seccion(unir_lineas(pend_sec, desguionar=False), pno)
                pend_sec.clear()

            if not blk_id:
                continue

            if 10.5 <= f['sz'] <= 11.5 and f['bold'] and re.match(r'^\d+\.\d+\.\d+\.?\s*-', t):
                # Subsecciones 2.2.1.- ... también cierran la medida anterior
                cerrar_medida()
                abrir_seccion(t, pno)
                continue

            if not sec_id:
                abrir_seccion(bloques[-1]['titulo'], pno)

            m_num = re.match(r'^(\d{1,3})\.\s+(.+)$', t)
            if m_num and not f['bold'] and not f['wing'] and f['x'] < 130:
                cerrar_medida()
                actual = {
                    'bloque': blk_id,
                    'seccion': sec_id,
                    'pagina': pno,
                    'piezas': [m_num.group(2).strip()],
                    'subs': [],
                }
                continue

            if f['wing'] and actual is not None:
                if sub_actual:
                    actual['subs'].append(unir_lineas(sub_actual, desguionar=False))
                limpio = re.sub(r'^[^\wÀ-ÿ(]+', '', t).strip()
                sub_actual = [limpio] if limpio else []
                continue

            if actual is not None:
                if (f['bold'] or f['italic']) and f['x'] < 95 and len(t) < 95:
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
    'id': 'ciu',
    'partido': 'Convergència i Unió',
    'siglas': 'CiU',
    'coalicion': True,
    'comunidad': 'Cataluña',
    'color': '#0033a9',
    'claro': '#c7d7f5',
    'programa': 'Catalunya 2020',
    'subtitulo': 'Programa electoral de CiU para las elecciones al Parlament de Catalunya del 25 de noviembre de 2012',
    'elecciones': 'Elecciones al Parlament de Catalunya · 25 de noviembre de 2012',
    'pdf': '/2012/autonomicas/cataluna/programas/ciu-catalunya-2012.pdf',
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/ciu2012.pdf',
    'paginas': 150,
    'fecha': '2012-10-29',
    'unidad': 'propuesta',
    'unidades': 'propuestas',
    'desguionar': False,
    'presentacion_titulo': 'La transició nacional i els valors',
    'presentacion': presentacion,
    'observaciones': [
        'Copia archivada por la Biblioteca de la Generalitat Valenciana (150 páginas).',
        'El programa está en catalán y se reproduce en su idioma original.',
        'Los capítulos iniciales («La transició nacional» y «Els valors») pasan a presentación; el cuerpo recoge todas las propuestas numeradas de «Catalunya 2020. Propostes» en sus 11 bloques.',
    ],
    'cifras': [
        {
            'valor': '640 M€',
            'unidad': 'ahorro en trámites',
            'texto': 'Supresión de 60 trámites y simplificación de más de 100 con la Finestreta Única Empresarial',
            'contexto': 'tràmits a les empreses per import de 640 milions d’euros',
        },
        {
            'valor': '25 %',
            'unidad': 'de los mayores ingresos de matrícula',
            'texto': 'Recursos destinados a las Becas Equitat universitarias',
            'contexto': 'destinant un 25% dels majors ingressos de matriculació',
        },
        {
            'valor': '4 %',
            'unidad': 'IVA superreducido',
            'texto': 'Rebaja del IVA para servicios de atención a la dependencia sostenidos con fondos públicos',
            'contexto': 'IVA superreduït (4%) per a tots els serveis d’atenció a la dependència',
        },
        {
            'valor': '0,7 %',
            'unidad': 'del IRPF recaudado en Cataluña',
            'texto': 'Asignación tributaria destinada a entidades sociales catalanas',
            'contexto': '0,7 % de l’IRPF que es recapta a Catalunya destinat a finalitats socials',
        },
        {
            'valor': '20 %',
            'unidad': 'objetivos UE 20-20-20',
            'texto': 'Reducción de emisiones de CO₂ y cuota de renovables en el horizonte 2020',
            'contexto': 'objectius que marca la Unió Europea del “20-20-20”',
        },
    ],
    'plazos': [
        {
            'plazo': '2013-2020',
            'texto': 'Plan de investigación, innovación y transferencia agroalimentaria y rural',
            'prueba': 'sector Agroalimentari i Rural per al període 2013-2020',
        },
        {
            'plazo': '2014-2020',
            'texto': 'Pla Nacional per la Recerca i la Innovació',
            'prueba': 'Pla Nacional per la Recerca i la Innovació 2014-2020',
        },
    ],
    'orden_plazos': ['2013-2020', '2014-2020'],
    'deroga': {},
    'excepciones': {},
}


if __name__ == '__main__':
    ejecutar_programa(CFG, parse)
