"""Extrae el programa electoral de Eusko Alkartasuna (EA) para las elecciones al Parlamento Vasco del 1 de marzo de 2009 (95 páginas).

Maquetación del PDF (Microsoft Word / Acrobat Distiller 7.0, 12 de febrero de 2009):
- Página 1: portada («Por Euskal Herria y el Estado del Bienestar»).
- Páginas 2-3: índice.
- Páginas 4-5: «1. Nuestro proyecto. La construcción nacional y social» (presentación y prioridades «⇒»).
- Páginas 6-92: «2. Construyendo país y cohesionando nuestra sociedad», en cinco ejes (2.1 a 2.5) y 22 áreas (2.1.1 a 2.5.4).
- Páginas 93-95: «3. Anexo. Nuestro Código Ético» (10 principios y 3 compromisos finales).

Uso: python scripts/programas/extract_ea_pais_vasco_2009.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
from prog_lib import ejecutar, unir  # noqa: E402

SECCIONES = [
    ('2.1.1', 'Pacificación y normalización', 'democracia'),
    ('2.1.2', 'Hacia un nuevo marco jurídico político', 'territorio'),
    ('2.1.3', 'Integridad, vertebración y cohesión territorial', 'territorio'),
    ('2.1.4', 'Acción exterior', 'exterior'),
    ('2.2.1', 'Educación', 'educacion'),
    ('2.2.2', 'Empleo, prestaciones sociales y política social', 'empleo'),
    ('2.2.3', 'Igualdad real de oportunidades', 'social'),
    ('2.2.4', 'Sanidad', 'sanidad'),
    ('2.2.5', 'Vivienda', 'vivienda'),
    ('2.2.6', 'Justicia y derechos humanos', 'justicia'),
    ('2.2.7', 'Administración eficiente', 'administracion'),
    ('2.2.8', 'Seguridad y convivencia', 'seguridad'),
    ('2.3.1', 'Planificación económica', 'fiscalidad'),
    ('2.3.2', 'Investigación, desarrollo e innovación', 'innovacion'),
    ('2.3.3', 'Agricultura, ganadería, pesca y alimentación', 'rural'),
    ('2.3.4', 'Comercio y consumo', 'innovacion'),
    ('2.3.5', 'Turismo', 'innovacion'),
    ('2.4.1', 'Medio ambiente y ordenación del territorio', 'energia'),
    ('2.4.2', 'Energía y transporte', 'infraestructuras'),
    ('2.5.1', 'Cultura y euskara', 'identidad'),
    ('2.5.2', 'Deportes', 'identidad'),
    ('2.5.3', 'EiTB', 'identidad'),
    ('2.5.4', 'Sociedad de la información y el conocimiento', 'innovacion'),
    ('3.', 'Código Ético de conducta', 'democracia'),
]

SEC_IDX = {code: i for i, (code, _, _) in enumerate(SECCIONES, 1)}
ROMAN_ORD = re.compile(r'^(PRIMERO|SEGUNDO|TERCERO|CUARTO|QUINTO|SEXTO|SÉPTIMO|OCTAVO|NOVENO|DÉCIMO)$')


def _row_lines(page):
    raw = []
    for b in page.get_text('dict')['blocks']:
        if b.get('type') != 0:
            continue
        for l in b['lines']:
            spans = [s for s in l['spans'] if s['text'].strip()]
            if not spans:
                continue
            y0 = min(s['bbox'][1] for s in spans)
            x0 = min(s['bbox'][0] for s in spans)
            if y0 < 95 or y0 > 785:
                continue
            sz = max(round(s['size'], 1) for s in spans)
            fn = spans[0]['font']
            txt = ''.join(s['text'] for s in spans).replace('\xa0', ' ').strip()
            if txt:
                raw.append((y0, x0, sz, fn, txt))
    raw.sort(key=lambda t: (t[0], t[1]))
    rows = []
    for item in raw:
        if rows and abs(item[0] - rows[-1][0][0]) < 3.5:
            rows[-1].append(item)
        else:
            rows.append([item])
    res = []
    for row in rows:
        row.sort(key=lambda t: t[1])
        y0, x0, sz, fn, t0 = row[0]
        if len(row) >= 2 and t0 in ('•', '-', '⇒'):
            rest = ' '.join(t[4] for t in row[1:]).strip().lstrip('.:; ')
            res.append((y0, x0, row[1][2], row[1][3], t0, rest))
        else:
            joined = ' '.join(t[4] for t in row).strip()
            m = re.match(r'^([•⇒]|-(?=\s))\s*(.+)$', joined)
            if m:
                res.append((y0, x0, sz, fn, m.group(1), m.group(2).strip().lstrip('.:; ')))
            else:
                res.append((y0, x0, sz, fn, None, joined))
    return res


def presentacion(doc):
    piezas = []
    for pno in (4, 5):
        for _, _, sz, fn, mark, txt in _row_lines(doc[pno - 1]):
            if 'POR EUSKAL HERRIA Y EL ESTADO DEL BIENESTAR' in txt or txt.startswith('1. NUESTRO PROYECTO'):
                continue
            piezas.append(f'• {txt}' if mark == '⇒' else txt)
    texto = unir(piezas)
    return texto[:1600].rsplit(' ', 1)[0] + '…' if len(texto) > 1600 else texto


def parse(doc):
    apartados = []
    puntos = []
    ap_actual = 0
    sub_cat = None
    actual = None
    prose_buf = []
    prose_pg = None
    en_codigo = False

    def cerrar():
        nonlocal actual
        if actual and ap_actual > 0:
            completo = unir(actual['piezas'])
            if len(completo) >= 15:
                puntos.append({
                    'apartado': actual['apartado'],
                    'pagina': actual['pagina'],
                    'piezas': actual['piezas'],
                    '_cat': actual['cat'],
                })
        actual = None

    def abrir(code, pno):
        nonlocal ap_actual, sub_cat, prose_buf, prose_pg, en_codigo
        cerrar()
        prose_buf = []
        prose_pg = None
        en_codigo = (code == '3.')
        idx = SEC_IDX[code]
        while len(apartados) + 1 < idx:
            i = len(apartados) + 1
            apartados.append({'titulo': SECCIONES[i - 1][1], 'pagina': pno})
        if len(apartados) < idx:
            apartados.append({'titulo': SECCIONES[idx - 1][1], 'pagina': pno})
        ap_actual = idx
        sub_cat = None

    for pno in range(6, len(doc) + 1):
        rows = _row_lines(doc[pno - 1])
        prev_y = None
        for y0, x0, sz, fn, mark, txt in rows:
            # Normalizar «2.2 4 SANIDAD» -> «2.2.4»
            norm = re.sub(r'^2\.2\s+4\b', '2.2.4', txt)
            m_sec = re.match(r'^(2\.\d\.\d)(?=\b|\s|[A-ZÁÉÍÓÚÑ])', norm)
            if m_sec and m_sec.group(1) in SEC_IDX and mark is None:
                abrir(m_sec.group(1), pno)
                prev_y = y0
                continue
            if re.match(r'^3\.\s*ANEXO\b', txt):
                abrir('3.', pno)
                prev_y = y0
                continue

            if ap_actual == 0:
                continue

            # Saltar cabeceras de eje (2.1, 2.2, 2.3, 2.4, 2.5)
            if re.match(r'^2\.\d\.?$', txt) or txt in (
                'UN NUEVO MARCO PARA VIVIR MEJOR',
                'DERECHOS DE CIUDADANÍA Y ESTADO DEL BIENESTAR',
                'UNA TIERRA DE OPORTUNIDADES PARA LA PROSPERIDAD ECONÓMICA',
                'POR UN DESARROLLO SOSTENIBLE',
                'DE NUESTRAS RAÍCES A LA SOCIEDAD DE LA INFORMACIÓN',
            ):
                prev_y = y0
                continue

            # Subcategorías en bloques mixtos
            if '::' in txt:
                cerrar()
                if ap_actual == 6:  # 2.2.2
                    if 'pensiones' in txt.lower():
                        sub_cat = 'social'
                    elif 'inclusión' in txt.lower() or 'Servicios Sociales' in txt:
                        sub_cat = 'social'
                    elif 'Familia' in txt:
                        sub_cat = 'familia'
                    else:
                        sub_cat = 'empleo'
                elif ap_actual == 7:  # 2.2.3
                    if 'Inmigración' in txt:
                        sub_cat = 'inmigracion'
                    else:
                        sub_cat = 'social'
                elif ap_actual == 10:  # 2.2.6
                    sub_cat = 'justicia' if 'Justicia' in txt else 'democracia'
                elif ap_actual == 12:  # 2.2.8
                    sub_cat = 'emergencias' if 'Protección Civil' in txt else 'seguridad'
                elif ap_actual == 19:  # 2.4.2
                    sub_cat = 'energia' if 'energética' in txt else 'infraestructuras'
                prev_y = y0
                continue

            # Caso especial 2.1.1 (Pacificación, sin viñetas): extraer compromisos en prosa
            if ap_actual == 1:
                if mark is None and ('nos comprometemos' in txt.lower() or 'exigimos' in txt.lower() or 'es necesario' in txt.lower() or 'es imprescindible' in txt.lower()):
                    prose_pg = prose_pg or pno
                if prev_y is not None and y0 - prev_y > 18 and prose_buf:
                    p_txt = unir(prose_buf)
                    if any(w in p_txt.lower() for w in ('comprometemos', 'exigimos', 'necesario', 'imprescindible', 'preciso')):
                        puntos.append({'apartado': 1, 'pagina': prose_pg or pno, 'piezas': [p_txt], '_cat': None})
                    prose_buf = []
                    prose_pg = pno
                prose_buf.append(txt)
                prose_pg = prose_pg or pno
                prev_y = y0
                continue

            # Caso especial 3. ANEXO (Código Ético): los 10 artículos PRIMERO..DÉCIMO + los 3 guiones finales
            if en_codigo:
                if ROMAN_ORD.match(txt):
                    cerrar()
                    actual = {'apartado': ap_actual, 'pagina': pno, 'piezas': [], 'cat': None}
                    prev_y = y0
                    continue
                if mark == '-':
                    cerrar()
                    actual = {'apartado': ap_actual, 'pagina': pno, 'piezas': [txt], 'cat': None}
                    prev_y = y0
                    continue
                if actual is not None:
                    actual['piezas'].append(txt)
                prev_y = y0
                continue

            # Viñetas principales «•» o «-» (en 2.1.2.3 y 2.2.5 hay «-»)
            if mark in ('•', '-'):
                cerrar()
                actual = {'apartado': ap_actual, 'pagina': pno, 'piezas': [txt], 'cat': sub_cat}
                prev_y = y0
                continue

            # En 2.2.5 (Vivienda, p. 43-47), pocas viñetas: capturar párrafos de propuesta explícitos («Eusko Alkartasuna propone...», «defendemos...», «Se hace preciso...»)
            if ap_actual == 9 and actual is None and mark is None:
                if re.match(r'^(Eusko Alkartasuna (propone|apoya|defiende)|Se hace preciso|En este momento debiera impulsarse|La vivienda protegida ha de)', txt):
                    actual = {'apartado': 9, 'pagina': pno, 'piezas': [txt], 'cat': None}
                    prev_y = y0
                    continue

            if actual is not None:
                gap = (y0 - prev_y) if prev_y is not None else 0.0
                if 'Italic' in fn and len(txt) < 85 and gap > 16:
                    cerrar()
                elif re.match(r'^\d+\.\d+', txt):
                    cerrar()
                elif gap < 21.0:
                    actual['piezas'].append(txt)
                else:
                    cerrar()
            prev_y = y0

        # Al final de la página de 2.1.1, vaciar prose_buf si procede
        if ap_actual == 1 and prose_buf:
            p_txt = unir(prose_buf)
            if any(w in p_txt.lower() for w in ('comprometemos', 'exigimos', 'necesario', 'imprescindible', 'preciso')):
                puntos.append({'apartado': 1, 'pagina': prose_pg or pno, 'piezas': [p_txt], '_cat': None})
            prose_buf = []

    cerrar()
    assert len(apartados) == len(SECCIONES), f'Esperadas {len(SECCIONES)} secciones, hay {len(apartados)}'
    usados = {p['apartado'] for p in puntos}
    assert not (set(range(1, len(apartados) + 1)) - usados), f'Secciones sin medidas: {set(range(1, len(apartados)+1)) - usados}'

    exc = {}
    for idx, p in enumerate(puntos, 1):
        cat = p.pop('_cat')
        if cat and cat != SECCIONES[p['apartado'] - 1][2]:
            exc.setdefault(cat, []).append(idx)
    CFG['excepciones'] = exc
    return apartados, puntos


CFG = {
    'id': 'ea',
    'partido': 'Eusko Alkartasuna',
    'siglas': 'EA',
    'comunidad': 'País Vasco',
    'color': '#0f7a3e',
    'claro': '#bbf7d0',
    'programa': 'Por Euskal Herria y el Estado del Bienestar',
    'subtitulo': 'Programa electoral de Eusko Alkartasuna para las elecciones al Parlamento Vasco del 1 de marzo de 2009',
    'elecciones': 'Elecciones al Parlamento Vasco · 1 de marzo de 2009',
    'pdf': '/programas/ea-vascas-2009.pdf',
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/ea2009.pdf',
    'paginas': 95,
    'fecha': '2009-02-12',
    'unidad': 'propuesta',
    'presentacion': presentacion,
    'presentacion_titulo': 'Nuestro proyecto: la construcción nacional y social',
    'observaciones': [
        'Programa oficial de Eusko Alkartasuna para las elecciones al Parlamento Vasco del 1 de marzo de 2009 (copia archivada por la Generalitat Valenciana).',
        'Recoge las propuestas con viñeta («•» y «-») de las 22 áreas del bloque 2, los párrafos de compromiso en las secciones redactadas en prosa (2.1.1 y 2.2.5) y los 10 artículos y compromisos del Código Ético anexo.',
    ],
    'categorias': {i: cat for i, (_, _, cat) in enumerate(SECCIONES, 1)},
    'excepciones': {},
    'cifras': [
        {'valor': '0,7 % – 1 %', 'unidad': 'del PIB a cooperación',
         'texto': 'Cumplir el 0,7 % del PIB en cooperación al desarrollo y avanzar al 1 % del PIB',
         'contexto': 'destinar el 0,7% del PIB a la cooperación al desarrollo'},
        {'valor': '700 millones €', 'unidad': 'plan escolar',
         'texto': 'Materializar el segundo plan de inversiones en la Escuela Pública Vasca (700 millones)',
         'contexto': 'segundo plan de inversiones dotado con 700 millones'},
        {'valor': '1.000', 'unidad': 'plazas anuales en Haurreskolak',
         'texto': 'Continuar creando 1.000 plazas anuales en la red Haurreskolak',
         'contexto': 'creación de 1.000 plazas anuales en la Haurreskolak'},
        {'valor': '250', 'unidad': 'plazas de PAS (2011–2014)',
         'texto': 'Crear 250 plazas de personal de administración y servicios universitarios en 2011–2014',
         'contexto': 'Crear 250 plazas de PAS durante el período 2011-2014'},
    ],
    'plazos': [
        {'plazo': 'Inmediato', 'texto': 'Transferencia inmediata de la Inspección de Trabajo a Euskadi',
         'prueba': 'inmediata transferencia de las funciones y competencias de la Inspección de Trabajo'},
    ],
    'orden_plazos': ['Inmediato'],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
