"""Extrae el programa electoral de Convergència i Unió (CiU) para las elecciones al Parlament de Catalunya del 16 de noviembre de 2003 (95 páginas, catalán).

Uso: python scripts/programas/extract_ciu_cataluna_2003.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
    """Agrupa spans por línea visual (misma y) ordenados de izquierda a derecha."""
    spans = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                if not s['text'].strip():
                    continue
                y = s['bbox'][1]
                if y < 95 or y > 760:
                    continue
                spans.append((y, s['bbox'][0], s['size'], s['font'], s['text']))
    spans.sort(key=lambda r: (round(r[0] / 3.0), r[1]))
    filas = []
    for y, x, sz, fn, txt in spans:
        if filas and abs(y - filas[-1]['y']) < 3.0:
            filas[-1]['spans'].append((x, sz, fn, txt))
        else:
            filas.append({'y': y, 'x': x, 'spans': [(x, sz, fn, txt)]})
    out = []
    for fl in filas:
        fl['spans'].sort(key=lambda r: r[0])
        x0, sz0, fn0, _ = fl['spans'][0]
        texto = ' '.join(t.strip() for _, _, _, t in fl['spans'] if t.strip()).strip()
        if not texto or texto.isdigit():
            continue
        es_vineta = (
            (fn0.startswith('Symbol') and texto.startswith(('−', '-', '•')))
            or (x0 < 105 and (texto == '-' or texto.startswith(('- ', '− '))))
        )
        limpio = re.sub(r'^[−\-•]\s*', '', texto).strip() if es_vineta else texto
        out.append({
            'x': x0,
            'y': fl['y'],
            'sz': round(sz0, 1),
            'fn': fn0,
            'bold': all('Bold' in sp[2] for sp in fl['spans']),
            'vineta': es_vineta,
            'texto': texto,
            'limpio': limpio,
        })
    return out


def presentacion(doc):
    parrafos = []
    actual = []
    for pno in range(4, 14):
        for f in filas_pagina(doc[pno - 1]):
            if pno == 4 and f['y'] < 690:
                continue
            if pno == 13 and f['sz'] >= 15.0:
                break
            if f['sz'] >= 12.5 and f['bold']:
                if actual:
                    parrafos.append(unir_lineas(actual, desguionar=False))
                    actual = []
                parrafos.append(f['texto'])
            elif re.match(r'^\d+\.\s*-', f['texto']):
                if actual:
                    parrafos.append(unir_lineas(actual, desguionar=False))
                actual = [re.sub(r'^(\d+\.)\s*-', r'\1 ', f['texto'])]
            else:
                actual.append(f['texto'])
        if actual and pno in (10, 13):
            parrafos.append(unir_lineas(actual, desguionar=False))
            actual = []
    if actual:
        parrafos.append(unir_lineas(actual, desguionar=False))
    return '\n\n'.join(p for p in parrafos if p)


def parse(doc):
    bloques, secciones, medidas = [], [], []
    blk_id = 0
    sec_num = 0
    sec_id = None
    modo = None  # 'intro_blk', 'marc', 'propostes', None
    intro_blk = []
    intro_sec = []
    actual = None
    prev_y = None

    def cerrar_medida():
        nonlocal actual
        if actual:
            medidas.append(actual)
            actual = None

    def cerrar_intros():
        if intro_blk and bloques:
            bloques[-1]['intro'] = unir_lineas(intro_blk, desguionar=False)
            intro_blk.clear()
        if intro_sec and secciones:
            secciones[-1]['intro'] = unir_lineas(intro_sec, desguionar=False)
            intro_sec.clear()

    for pno in range(13, 95):
        for f in filas_pagina(doc[pno - 1]):
            t = f['texto']
            if f['sz'] >= 15.0 and f['bold']:
                cerrar_medida()
                cerrar_intros()
                blk_id += 1
                sec_num = 0
                sec_id = None
                modo = None
                bloques.append({'id': blk_id, 'titulo': t, 'pagina': pno, 'intro': ''})
                continue

            if 12.8 <= f['sz'] <= 13.6 and f['bold']:
                if t == 'Índex':
                    cerrar_medida()
                    modo = None
                    continue
                if t == 'Introducció':
                    cerrar_medida()
                    modo = 'intro_blk'
                    continue
                cerrar_medida()
                cerrar_intros()
                sec_num += 1
                sec_id = f'{blk_id}.{sec_num}'
                modo = None
                secciones.append({
                    'id': sec_id,
                    'bloque': blk_id,
                    'titulo': t.rstrip('* '),
                    'pagina': pno,
                    'categoria': clasificar_titulo(t, clasificar_titulo(bloques[-1]['titulo'])),
                    'subapartados': [],
                })
                continue

            if t == 'Plantejament marc:':
                cerrar_medida()
                modo = 'marc'
                continue
            if t == 'Propostes:':
                cerrar_medida()
                cerrar_intros()
                modo = 'propostes'
                prev_y = f['y']
                continue

            if modo == 'intro_blk':
                intro_blk.append(t)
            elif modo == 'marc':
                intro_sec.append(t)
            elif modo == 'propostes' and sec_id:
                if f['vineta'] and f['limpio']:
                    cerrar_medida()
                    actual = {
                        'bloque': blk_id,
                        'seccion': sec_id,
                        'pagina': pno,
                        'piezas': [f['limpio']],
                        'vx': f['x'],
                    }
                    prev_y = f['y']
                elif actual is not None:
                    if re.match(r'^\d+\.-', t):
                        actual['piezas'].append(t)
                    elif prev_y is not None and f['y'] - prev_y > 30 and f['x'] < 75:
                        cerrar_medida()
                    else:
                        actual['piezas'].append(t)
                    prev_y = f['y']

    cerrar_medida()
    cerrar_intros()
    return bloques, secciones, medidas


CFG = {
    'id': 'ciu',
    'partido': 'Convergència i Unió',
    'siglas': 'CiU',
    'coalicion': True,
    'comunidad': 'Cataluña',
    'color': '#0033a9',
    'claro': '#c7d7f5',
    'programa': 'Il·lusió, futur, projecte de país. Tu ets primer',
    'subtitulo': 'Programa electoral de CiU para las elecciones al Parlament de Catalunya del 16 de noviembre de 2003 (Versió 29/09/03)',
    'elecciones': 'Elecciones al Parlament de Catalunya · 16 de noviembre de 2003',
    'pdf': '/2003/autonomicas/cataluna/programas/ciu-catalunya-2003.pdf',
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/ciu2003.pdf',
    'paginas': 95,
    'fecha': '2003-10-20',
    'unidad': 'propuesta',
    'unidades': 'propuestas',
    'desguionar': False,
    'presentacion_titulo': 'Una nova generació per a Catalunya i XXI compromisos',
    'presentacion': presentacion,
    'observaciones': [
        'Copia archivada por la Biblioteca de la Generalitat Valenciana (95 páginas, «Versió 29/09/03»).',
        'El programa está en catalán y se reproduce en su idioma original.',
        'La introducción («Una nova generació per a Catalunya», «El nostre projecte de país» y los «XXI compromisos per al segle XXI») pasa a presentación; en cada apartado, «Plantejament marc» va a la introducción de la sección y cada viñeta bajo «Propostes» cuenta como una propuesta.',
    ],
    'cifras': [
        {
            'valor': '50 %',
            'unidad': 'del coste de construcción',
            'texto': 'Cofinanciación de la Generalitat para nuevas escuelas infantiles (llars d’infants)',
            'contexto': 'llars d’infants a tot el territori, sufragant el 50% del cost de la construcció',
        },
        {
            'valor': '>75 %',
            'unidad': 'grado de discapacidad',
            'texto': 'Ayudas universales para personas dependientes que requieran apoyo de tercera persona',
            'contexto': 'grau de discapacitat superior al 75%',
        },
        {
            'valor': '15 %',
            'unidad': 'de las promociones protegidas',
            'texto': 'Cuota de viviendas protegidas de 120 m² reservada para familias nombroses',
            'contexto': 'quota d’habitatges (15%) de mida més gran (120 m2)',
        },
        {
            'valor': '15.000',
            'unidad': 'agentes de Mossos d’Esquadra',
            'texto': 'Despliegue policial en toda Cataluña en 2008 con más de 157 nuevas sedes',
            'contexto': 'més de 15.000 policies i més de 157 noves seus policials',
        },
        {
            'valor': '15 %',
            'unidad': 'del consumo energético',
            'texto': 'Objetivo de energías renovables para el año 2010',
            'contexto': 'assolir el 2010 que el 15% de l’energia consumida sigui renovable',
        },
    ],
    'plazos': [
        {
            'plazo': '2008',
            'texto': 'Completar el despliegue de los Mossos d’Esquadra en toda Cataluña',
            'prueba': 'desplegament dels mossos d’esquadra a tot Catalunya l’any 2008',
        },
        {
            'plazo': '2010',
            'texto': 'Alcanzar el 15 % de consumo energético con fuentes renovables',
            'prueba': 'assolir el 2010 que el 15% de l’energia consumida sigui renovable',
        },
    ],
    'orden_plazos': ['2008', '2010'],
    'deroga': {},
    'excepciones': {},
}


if __name__ == '__main__':
    ejecutar_programa(CFG, parse)
