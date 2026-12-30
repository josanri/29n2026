"""Extrae el programa electoral de Coalición Canaria para las elecciones al Parlamento de Canarias de 2015 («De aquí en adelante», 164 páginas).

Maquetación del PDF:
- Páginas 1-7: portada, índice (pág. 3) y presentación («De aquí en adelante», págs. 5-7).
- Páginas 8-164: 5 grandes áreas divididas en apartados temáticos (agrupados en 16 bloques temáticos según el índice).
- Las propuestas aparecen con viñetas `•`, `••`, `\x8b\x8b`, `’`/`t ` (glifo de viñeta en InDesign) o listas numeradas `N.` con sangría (x >= 118).
- En los apartados que combinan análisis en prosa y listas, solo se extraen las propuestas marcadas con viñeta o número; los números de página (y > 545) y ladillos laterales (x < 100) se omiten.

Uso: python scripts/programas/extract_cc_canarias_2015.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

BLOQUES_TOC = [
    (8, 14, 'Política económica y empleo', 'empleo'),
    (15, 29, 'Los desafíos económicos de Canarias', 'innovacion'),
    (30, 30, 'Política fiscal', 'fiscalidad'),
    (31, 57, 'Sectores productivos', 'innovacion'),
    (58, 64, 'Infraestructuras y transportes', 'infraestructuras'),
    (65, 74, 'Educación', 'educacion'),
    (75, 85, 'Sanidad', 'sanidad'),
    (86, 93, 'Bienestar social', 'social'),
    (94, 98, 'Vivienda', 'vivienda'),
    (99, 103, 'Territorio y sostenibilidad', 'territorio'),
    (104, 108, 'Energía', 'energia'),
    (109, 124, 'Autogobierno, Unión Europea y acción exterior', 'exterior'),
    (125, 128, 'Seguridad y justicia', 'seguridad'),
    (129, 138, 'Canarios en el exterior, cultura y deporte', 'identidad'),
    (139, 145, 'Políticas de igualdad', 'social'),
    (146, 164, 'Administraciones públicas y ética pública', 'administracion'),
]

NUM_RE = re.compile(r'^(\d{1,2})\.\s+(.+)$')
BULLET_TOKENS = ('•', '••', '\x8b\x8b', '\x8b', '’', '▪', '●', '')


def bloque_de_pagina(pno):
    for idx, (sp, ep, _, _) in enumerate(BLOQUES_TOC, 1):
        if sp <= pno <= ep:
            return idx
    return len(BLOQUES_TOC)


def parse(doc):
    apartados = [{'titulo': tit, 'pagina': sp} for sp, _, tit, _ in BLOQUES_TOC]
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

    for pno in range(8, len(doc) + 1):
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
                if y0 > 545 or y0 < 50 or x0 < 105:
                    continue
                sz = max(round(s['size'], 1) for s in spans)
                fn0 = spans[0]['font']
                txt = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
                if not txt:
                    continue
                raw.append((y0, x0, sz, fn0, txt))

        raw.sort(key=lambda t: (round(t[0] / 3.0), t[1]))
        # Pair standalone bullet markers with the text on same/next y
        lines = []
        i = 0
        while i < len(raw):
            y0, x0, sz, fn0, txt = raw[i]
            if txt in BULLET_TOKENS and i + 1 < len(raw) and abs(raw[i + 1][0] - y0) < 12.0:
                ny0, nx0, nsz, nfn0, ntxt = raw[i + 1]
                # Strip leading dingbat 't ' if preceded by '’'
                if txt == '’' and ntxt.startswith('t '):
                    ntxt = ntxt[2:].strip()
                lines.append((y0, nx0, nsz, nfn0, True, ntxt))
                i += 2
            elif txt.startswith(('• ', '•\t', '\x8b\x8b ', '\x8b\x8b\t')):
                clean = re.sub(r'^[•\x8b]+\s*', '', txt).strip()
                lines.append((y0, x0, sz, fn0, True, clean))
                i += 1
            elif txt.startswith('t ') and len(txt) > 15 and x0 < 140.0:
                lines.append((y0, x0, sz, fn0, True, txt[2:].strip()))
                i += 1
            elif txt in BULLET_TOKENS:
                i += 1
            else:
                lines.append((y0, x0, sz, fn0, False, txt))
                i += 1

        prev_y = None
        for y0, x0, sz, fn0, is_bullet, txt in lines:
            if sz >= 11.5:
                flush()
                prev_y = y0
                continue

            if is_bullet:
                flush()
                cur = {'apartado': ap, 'pagina': pno, 'piezas': [txt], 'min_x': x0}
                prev_y = y0
                continue

            m = NUM_RE.match(txt)
            if m and x0 < 135.0:
                flush()
                cur = {'apartado': ap, 'pagina': pno, 'piezas': [m.group(2).strip()], 'min_x': x0 + 8.0}
                prev_y = y0
                continue

            if cur is not None:
                # Continuation line if indented or tight vertical spacing inside same bullet
                gap = (y0 - prev_y) if prev_y is not None else 0.0
                if x0 >= cur['min_x'] - 2.0 and gap < 22.0:
                    cur['piezas'].append(txt)
                else:
                    flush()
            prev_y = y0

    flush()

    # Prune any block with 0 measures and renumber
    used = sorted({p['apartado'] for p in puntos})
    mapping = {old: new for new, old in enumerate(used, 1)}
    apartados_f = [apartados[old - 1] for old in used]
    for p in puntos:
        p['apartado'] = mapping[p['apartado']]
    # Update categories map accordingly
    CFG['categorias'] = {new: BLOQUES_TOC[old - 1][3] for old, new in mapping.items()}
    return apartados_f, puntos


CFG = {
    'id': 'cc',
    'partido': 'Coalición Canaria',
    'siglas': 'CC',
    'color': '#ffd200',
    'claro': '#fff4b8',
    'comunidad': 'Canarias',
    'programa': 'De aquí en adelante',
    'subtitulo': 'Elecciones Autonómicas Mayo 2015',
    'elecciones': 'Elecciones al Parlamento de Canarias (24 de mayo de 2015)',
    'pdf': '/2015/autonomicas/canarias/programas/cc-de-aqui-en-adelante-2015.pdf',
    'fuente': 'https://coalicioncanaria.org/wp-content/uploads/cc-pdf/programas-electorales/09%20Programa%20electoral%20%E2%80%98De%20aqu%C3%AD%20en%20adelante%E2%80%99%20Clavijo2015.pdf',
    'paginas': 164,
    'fecha': '2015-04-23',
    'unidad': 'propuesta',
    'presentacion': '',
    'presentacion_titulo': 'De aquí en adelante',
    'observaciones': [
        'Programa electoral completo de Coalición Canaria para las elecciones al Parlamento de Canarias del 24 de mayo de 2015 (164 páginas).',
        'Cada punto con viñeta o numerado cuenta como una propuesta; los apartados puramente narrativos o de diagnóstico en prosa no se trocean.',
    ],
    'categorias': {},
    'excepciones': {},
    'retoques_titulos': {},
    'cifras': [
        {
            'valor': '75%',
            'unidad': 'bonificación',
            'texto': 'Incrementar hasta el 75 % la bonificación a pasajeros en rutas de débil tráfico',
            'contexto': 'hasta un 75% del precio del billete',
        },
        {
            'valor': '100%',
            'unidad': 'bonificación',
            'texto': 'Recuperar bonificaciones de hasta el 100 % al transporte de mercancías agrícolas e industriales',
            'contexto': 'hasta el 100% del coste del transporte',
        },
        {
            'valor': '90',
            'unidad': 'días',
            'texto': 'Fijar esperas máximas de 90 días para especialista y pruebas diagnósticas (menos de 30 en oncología)',
            'contexto': 'con esperas máximas de 90 días',
        },
        {
            'valor': '50%',
            'unidad': 'cirugía ambulatoria',
            'texto': 'Aumentar la Cirugía Mayor Ambulatoria hasta el 50 % de las intervenciones quirúrgicas',
            'contexto': 'alcance el 50% de las intervenciones quirúrgicas',
        },
        {
            'valor': '100%',
            'unidad': 'reposición',
            'texto': 'Reemplazar el 100 % de las vacantes sanitarias por jubilación o incapacidad permanente',
            'contexto': 'Reemplazar el 100% de las vacantes por jubilación',
        },
        {
            'valor': '12%',
            'unidad': 'tope conciertos',
            'texto': 'Limitar el gasto en conciertos sanitarios con recursos privados a un máximo del 12 %',
            'contexto': 'no superior al 12% del gasto',
        },
        {
            'valor': '100%',
            'unidad': 'cobertura RESCAN',
            'texto': 'Reforzar la Red de Emergencias y Seguridad de Canarias (RESCAN) hasta el 100 % del territorio',
            'contexto': 'cobertura del 100% del territorio',
        },
    ],
    'plazos': [
        {
            'plazo': 'Primer año',
            'texto': 'Aprobar el Plan de Urgencias Canario',
            'prueba': 'Aprobar en el primer año el Plan de Urgencias Canario',
        },
        {
            'plazo': 'Primer año',
            'texto': 'Finalizar la integración del Hospital Insular de Lanzarote en el Servicio Canario de la Salud',
            'prueba': 'hospital insular de Lanzarote en el SCS en el primer año',
        },
    ],
    'orden_plazos': ['Primer año'],
    'deroga': {},
}

NOTA = (
    'El texto se extrae del PDF oficial de Coalición Canaria para las autonómicas de 2015 ({pdf}). '
    'Los apartados temáticos del índice forman los bloques y cada ítem con viñeta o numerado cuenta como una propuesta ({n} en total); '
    'la introducción (páginas 5 a 7) y los párrafos de diagnóstico en prosa no se cuentan. '
    'La categoría es la del bloque. Los colectivos, las palancas y los territorios se detectan con palabras clave. '
    'El número de página es el del PDF.'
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
