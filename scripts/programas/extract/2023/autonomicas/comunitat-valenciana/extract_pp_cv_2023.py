"""Extrae el Programa de Gobierno del PPCV para las elecciones a las Corts Valencianes de 2023 (230 páginas).

Maquetación del PDF (macOS Pages):
- Páginas 1-4: portada e índice.
- Páginas 5-230: 9 grandes bloques agrupados en 4 ejes (`I. COMPETITIVIDAD`, `II. COHESIÓN`, `III. COMPROMISO`, `IV. DEFENSA Y LUCHA`).
- Las propuestas están marcadas con viñeta `•` o `-` (guion de lista en Pages); los números de página y párrafos introductorios de diagnóstico se omiten.

Uso: python scripts/programas/extract_pp_cv_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
    (5, 28, 'Economía y empleo', 'fiscalidad'),
    (29, 47, 'Formación para afrontar el futuro', 'educacion'),
    (48, 75, 'Competitividad y sostenibilidad de nuestros sectores productivos', 'innovacion'),
    (76, 83, 'Cohesión territorial: infraestructuras y movilidad sostenible', 'infraestructuras'),
    (84, 136, 'Cohesión social: sanidad, familias, vivienda e igualdad de oportunidades', 'sanidad'),
    (137, 162, 'Administración eficiente y gobernanza', 'administracion'),
    (163, 191, 'Medio ambiente, agua, energía y sostenibilidad', 'energia'),
    (192, 212, 'De lo nuestro: señas de identidad, cultura y deporte', 'identidad'),
    (213, 230, 'De la protección: igualdad, seguridad y justicia', 'seguridad'),
]

BULLET_TOKENS = ('•', '▪', '●', '\uf0b7', '-', '–')


def bloque_de_pagina(pno):
    for idx, (sp, ep, _, _) in enumerate(BLOQUES, 1):
        if sp <= pno <= ep:
            return idx
    return len(BLOQUES)


def parse(doc):
    apartados = [{'titulo': tit, 'pagina': sp} for sp, _, tit, _ in BLOQUES]
    puntos = []
    cur = None

    def flush():
        nonlocal cur
        if cur:
            completo = unir(cur['piezas'])
            if len(completo) >= 20:
                puntos.append({
                    'apartado': cur['apartado'],
                    'pagina': cur['pagina'],
                    'piezas': cur['piezas'],
                })
        cur = None

    for pno in range(5, len(doc) + 1):
        ap = bloque_de_pagina(pno)
        if cur is not None and cur['apartado'] != ap:
            flush()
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
            if txt in BULLET_TOKENS and i + 1 < len(raw) and abs(raw[i + 1][0] - y0) < 6.0:
                ny0, nx0, nsz, nbold, ntxt = raw[i + 1]
                lines.append((y0, nx0, nsz, nbold, True, ntxt))
                i += 2
            elif txt.startswith(('• ', '▪ ', '● ', '- ', '– ')):
                lines.append((y0, x0, sz, bold, True, txt[2:].strip()))
                i += 1
            elif txt in BULLET_TOKENS:
                i += 1
            else:
                lines.append((y0, x0, sz, bold, False, txt))
                i += 1

        prev_y = None
        for y0, x0, sz, bold, is_bul, txt in lines:
            if not is_bul and (sz >= 13.5 or (bold and txt.isupper() and len(txt) < 95)):
                flush()
                prev_y = y0
                continue
            if is_bul:
                flush()
                cur = {'apartado': ap, 'pagina': pno, 'piezas': [txt], 'min_x': x0}
                prev_y = y0
                continue
            if cur is not None:
                gap = (y0 - prev_y) if prev_y is not None else 0.0
                if gap < 22.0 and x0 >= cur['min_x'] - 15.0:
                    cur['piezas'].append(txt)
                else:
                    flush()
            prev_y = y0

    flush()
    return apartados, puntos


CFG = {
    'id': 'pp',
    'partido': 'Partido Popular de la Comunitat Valenciana',
    'siglas': 'PPCV',
    'color': '#0055a5',
    'claro': '#c4dcf2',
    'comunidad': 'Comunitat Valenciana',
    'programa': 'Programa de Gobierno 2023-2027',
    'subtitulo': 'Elecciones a las Corts Valencianes 2023 (28M)',
    'elecciones': 'Elecciones a las Corts Valencianes (28 de mayo de 2023)',
    'pdf': '/2023/autonomicas/comunitat-valenciana/programas/pp-programa-corts-2023.pdf',
    'fuente': 'https://s1.ppllstatics.com/lasprovincias/www/multimedia/2023/05/26/programa-ppcv.pdf',
    'paginas': 230,
    'fecha': '2023-05-12',
    'unidad': 'medida',
    'presentacion': '',
    'presentacion_titulo': 'Presentación',
    'observaciones': [
        'Programa de Gobierno completo del PPCV para las elecciones a las Corts Valencianes del 28 de mayo de 2023 (230 páginas, copia de Las Provincias).',
        'Cada punto con viñeta («•» o «-») en los 9 bloques del índice (páginas 5 a 230) cuenta como una medida; los párrafos de diagnóstico en prosa no se cuentan.',
    ],
    'categorias': {i: cat for i, (_, _, _, cat) in enumerate(BLOQUES, 1)},
    'excepciones': {},
    'retoques_titulos': {},
    'cifras': [
        {
            'valor': '350 €',
            'unidad': 'IRPF mayores',
            'texto': 'Deducción de 350 € en el IRPF para mayores de 65 años con un descendiente a cargo (hasta 600 € con dos o más)',
            'contexto': 'Deducción de 350€ para mayores de 65 años',
        },
        {
            'valor': '250 €',
            'unidad': 'alta autónomo',
            'texto': 'Deducción de 250 € por alta de autónomo menor de 35 años o mayor de 50 años',
            'contexto': 'Deducción de 250€ por alta de autónomo',
        },
        {
            'valor': '99%',
            'unidad': 'Sucesiones',
            'texto': 'Bonificar al 99 % el Impuesto de Sucesiones para hijos menores de 21 años',
            'contexto': 'Hijos menores de 21 años: del 75% al 99%',
        },
        {
            'valor': '6%',
            'unidad': 'ITP vivienda',
            'texto': 'Bajar al 6 % el ITP para inmuebles de menos de 250.000 euros (8 % hasta 600.000 €)',
            'contexto': 'Inmuebles de menos de 250.000€ un 6%',
        },
        {
            'valor': '30',
            'unidad': 'días',
            'texto': 'Reducir progresivamente hasta 30 días el plazo de pago en el Turno de Oficio',
            'contexto': 'plazos de abono hasta 30 días',
        },
        {
            'valor': '3.000 €',
            'unidad': 'ayudas directas',
            'texto': 'Convocatoria de ayudas directas de 3.000 € para modernización y adecuación de locales',
            'contexto': 'ayudas directas de 3.000€ para modernización',
        },
    ],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

NOTA = (
    'El texto se extrae del PDF del Programa de Gobierno del PPCV para el 28M de 2023 ({pdf}, copia de Las Provincias). '
    'Los 9 grandes bloques del índice (páginas 5 a 230) forman los bloques y cada ítem con viñeta cuenta como una medida ({n} en total); '
    'los párrafos introductorios y de diagnóstico en prosa no se cuentan. '
    'La categoría es la del bloque. El número de página es el del PDF.'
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
