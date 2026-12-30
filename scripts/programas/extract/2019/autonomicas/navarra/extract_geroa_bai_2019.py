"""Extrae el programa electoral de Geroa Bai para las elecciones al Parlamento de Navarra de 2019 (58 páginas).

Maquetación del PDF (InDesign):
- Páginas 1-4: portada, índice (pág. 2) y preámbulo (págs. 3-4).
- Páginas 5-58: 15 bloques romanos (`I. PROPUESTA POLÍTICO-INSTITUCIONAL Y AUTOGOBIERNO` a `XV. FUNCIÓN PÚBLICA, INTERIOR Y JUSTICIA`).
- Las propuestas están marcadas con `››` (`\u203a\u203a`) en `x0` sangrado; en capítulos redactados en prosa (como el bloque I) se extraen los párrafos con compromiso.

Uso: python scripts/programas/extract_geroa_bai_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import json
import re
import sys
from prog_lib import ejecutar, unir

BLOQUES = [
    (5, 8, 'Propuesta político-institucional y autogobierno', 'territorio'),
    (9, 12, 'Política fiscal y financiera', 'fiscalidad'),
    (13, 17, 'Políticas sociales', 'social'),
    (18, 19, 'Igualdad entre mujeres y hombres', 'social'),
    (20, 24, 'Educación', 'educacion'),
    (25, 28, 'Política lingüística', 'identidad'),
    (29, 33, 'Salud', 'sanidad'),
    (34, 35, 'Paz y convivencia', 'democracia'),
    (36, 40, 'Desarrollo económico y empleo', 'empleo'),
    (41, 43, 'Preservación del medio natural', 'energia'),
    (44, 45, 'Mundo local y equilibrio territorial', 'administracion'),
    (46, 47, 'Cultura', 'identidad'),
    (48, 50, 'Deporte', 'identidad'),
    (51, 54, 'Juventud', 'social'),
    (55, 58, 'Función pública, interior y justicia', 'administracion'),
]

COMPROMISO_RE = re.compile(
    r'\b(proponemos|defendemos|apostamos|impulsaremos|crearemos|garantizaremos|'
    r'promoveremos|trabajaremos|abordaremos|comprometemos|atribuye|reclama|'
    r'plantea|seguiremos|avanzaremos|fortaleceremos|mantendremos)\b',
    re.I,
)


def parse(doc):
    apartados = [{'titulo': tit, 'pagina': sp} for sp, _, tit, _ in BLOQUES]
    puntos = []

    for ap_idx, (sp, ep, tit, _) in enumerate(BLOQUES, 1):
        ch_items = []
        ch_paras = []
        cur = None
        cur_p = None

        def flush():
            nonlocal cur
            if cur:
                completo = unir(cur['piezas'])
                if len(completo) >= 20:
                    ch_items.append({
                        'apartado': ap_idx,
                        'pagina': cur['pagina'],
                        'piezas': cur['piezas'],
                    })
            cur = None

        def flush_p():
            nonlocal cur_p
            if cur_p:
                completo = unir(cur_p['piezas'])
                if len(completo) >= 40 and COMPROMISO_RE.search(completo):
                    ch_paras.append({
                        'apartado': ap_idx,
                        'pagina': cur_p['pagina'],
                        'piezas': cur_p['piezas'],
                    })
            cur_p = None

        for pno in range(sp, min(ep, len(doc)) + 1):
            page = doc[pno - 1]
            raw = []
            for b in page.get_text('dict')['blocks']:
                if b['type'] != 0:
                    continue
                for l in b['lines']:
                    spans = [s for s in l['spans'] if s['text'].strip()]
                    if not spans:
                        continue
                    x0, y0, x1, y1 = l['bbox']
                    if y0 < 40 or y0 > 790:
                        continue
                    sz = max(round(s['size'], 1) for s in spans)
                    bold = any('Bold' in s['font'] for s in spans)
                    txt = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
                    if not txt or txt.isdigit():
                        continue
                    raw.append((y0, x0, sz, bold, txt))

            raw.sort(key=lambda t: (round(t[0] / 3.0), t[1]))
            lines = []
            i = 0
            while i < len(raw):
                y0, x0, sz, bold, txt = raw[i]
                if txt in ('››', '›', '•', '▪', '●') and i + 1 < len(raw) and abs(raw[i + 1][0] - y0) < 6.0:
                    ny0, nx0, nsz, nbold, ntxt = raw[i + 1]
                    lines.append((y0, nx0, nsz, nbold, True, ntxt))
                    i += 2
                elif txt.startswith(('›› ', '• ')):
                    clean = re.sub(r'^[›•]+\s*', '', txt).strip()
                    lines.append((y0, x0, sz, bold, True, clean))
                    i += 1
                elif txt in ('››', '›', '•'):
                    i += 1
                else:
                    lines.append((y0, x0, sz, bold, False, txt))
                    i += 1

            prev_y = None
            for y0, x0, sz, bold, is_bul, txt in lines:
                if not is_bul and (sz >= 12.0 or (bold and txt.isupper() and len(txt) < 95)):
                    flush()
                    flush_p()
                    prev_y = y0
                    continue
                if is_bul:
                    flush()
                    flush_p()
                    cur = {'pagina': pno, 'piezas': [txt]}
                    prev_y = y0
                    continue
                gap = (y0 - prev_y) if prev_y is not None else 0.0
                if cur is not None and gap < 18.0:
                    cur['piezas'].append(txt)
                else:
                    flush()
                    if cur_p is None or gap >= 16.0:
                        flush_p()
                        cur_p = {'pagina': pno, 'piezas': [txt]}
                    else:
                        cur_p['piezas'].append(txt)
                prev_y = y0

        flush()
        flush_p()
        if ch_items:
            puntos.extend(ch_items)
        else:
            puntos.extend(ch_paras)

    return apartados, puntos


CFG = {
    'id': 'geroa-bai',
    'partido': 'Geroa Bai',
    'siglas': 'Geroa Bai',
    'color': '#eb5e28',
    'claro': '#fad3c4',
    'comunidad': 'Navarra',
    'programa': 'Programa electoral · Elecciones Forales 2019',
    'subtitulo': 'Parlamento de Navarra 2019 (26M)',
    'elecciones': 'Elecciones al Parlamento de Navarra (26 de mayo de 2019)',
    'pdf': '/2019/autonomicas/navarra/programas/geroa-bai-programa-navarra-2019.pdf',
    'fuente': 'https://geroabai.eus/files/2019/05/PROGRAMA-PARLAMENTO-2019%20(1).pdf',
    'paginas': 58,
    'fecha': '2019-05-13',
    'unidad': 'propuesta',
    'presentacion': '',
    'presentacion_titulo': 'Preámbulo',
    'observaciones': [
        'Programa electoral completo de Geroa Bai para las elecciones al Parlamento de Navarra del 26 de mayo de 2019 (58 páginas).',
        'Cada punto marcado con «››» en los 15 bloques (páginas 5 a 58) cuenta como una propuesta; en el bloque I (en prosa) se extraen los párrafos con compromiso.',
    ],
    'categorias': {i: cat for i, (_, _, _, cat) in enumerate(BLOQUES, 1)},
    'excepciones': {},
    'retoques_titulos': {},
    'cifras': [
        {
            'valor': '0,57 %',
            'unidad': 'del presupuesto para cooperación',
            'texto': 'Subir la cooperación al desarrollo hasta el 0,57 % al final de la legislatura',
            'contexto': 'el 0,57% para el final de la legislatura',
        },
        {
            'valor': '8 %',
            'unidad': 'de interinidad docente como máximo',
            'texto': 'Bajar la interinidad del profesorado por debajo del 8 % antes de 2021',
            'contexto': 'reducir la interinidad entre el personal docente por debajo del 8%',
        },
        {
            'valor': '50 %',
            'unidad': 'de pacientes en habitación individual',
            'texto': 'Habitaciones individuales para la mitad de las hospitalizaciones de más de dos días',
            'contexto': 'habitaciones individuales para el 50% de los pacientes',
        },
        {
            'valor': '35 años',
            'unidad': 'edad máxima de las deducciones por alquiler',
            'texto': 'Ampliar hasta los 35 años las deducciones por alquiler para jóvenes',
            'contexto': 'hasta los 35 años las deducciones por alquiler',
        },
        {
            'valor': '100 %',
            'unidad': 'del consumo con energía verde',
            'texto': 'Cubrir con energía verde todo el consumo de Navarra',
            'contexto': 'con el objetivo de llegar al 100% del consumo',
        },
    ],
    'plazos': [
        {
            'plazo': '2020',
            'texto': 'Nuevo decreto foral de financiación de los servicios sociales de base',
            'prueba': 'con vigencia a partir del 1 de enero de 2020',
        },
        {
            'plazo': '2020',
            'texto': 'II Plan Estratégico del Euskera en vigor',
            'prueba': 'que entre en vigor el año 2020',
        },
        {
            'plazo': '2020',
            'texto': 'Plan Director de Instalaciones deportivas',
            'prueba': 'Plan Director de Instalaciones en el año 2020',
        },
        {
            'plazo': 'Antes de 2021',
            'texto': 'Interinidad docente por debajo del 8 %',
            'prueba': 'por debajo del 8% antes del año 2021',
        },
    ],
    'orden_plazos': ['2020', 'Antes de 2021'],
    'deroga': {
        'Derogar la Ley Foral 17/2017, de 27 de diciembre, reguladora del acceso a la función pública docente': 'Ley Foral 17/2017 de acceso a la función pública docente',
    },
}

NOTA = (
    'El texto se extrae del PDF oficial de Geroa Bai para las elecciones forales de 2019 ({pdf}). '
    'Los 15 bloques romanos del índice (páginas 5 a 58) forman los bloques y cada ítem con viñeta «››» cuenta como una propuesta '
    '({n} en total; en bloques en prosa se cuentan los párrafos con compromiso). '
    'El preámbulo (páginas 3 y 4) no se cuenta. La categoría es la del bloque. El número de página es el del PDF.'
)

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA.replace('{pdf}', CFG['pdf']).replace('{n}', str(len(datos['medidas'])))
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
