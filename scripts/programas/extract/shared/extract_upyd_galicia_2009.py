"""Extrae el programa electoral de UPyD para las elecciones al Parlamento de Galicia del 1 de marzo de 2009 (62 páginas).

Maquetación del PDF (PDFCreator 0.9.5, copia de la Unitat de Documentació General de la GVA):
- Página 1: portada («Aprobado por el Consejo Político de UPyD el sábado 17 de enero de 2009»).
- Páginas 2-3: «CONTENIDOS» (tres partes: UNION, PROGRESO, DEMOCRACIA).
- Páginas 4-62: texto completo. Las propuestas se enumeran como «1 - ...», «2 - ...» (con guion o semirraya).
  Las listas diagnósticas previas («UPyD considera que todo el sistema descrito:», «las galescolas plantean los
  siguientes y serios problemas:») quedan fuera del cómputo de medidas.

Uso: python scripts/programas/extract_upyd_galicia_2009.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

BLOQUES = [
    ('La lengua: un problema artificial', 'identidad'),
    ('La educación en Galicia', 'educacion'),
    ('Propuestas para la educación', 'educacion'),
    ('Universidad gallega e Investigación', 'educacion'),
    ('Economía de Galicia', 'innovacion'),
    ('La política de vivienda', 'vivienda'),
    ('Medio ambiente y cuidado animal', 'energia'),
    ('Sanidad', 'sanidad'),
    ('Políticas sociales para la equidad', 'social'),
    ('Por un nuevo sistema electoral gallego', 'democracia'),
    ('Una Administración Pública más eficiente y eficaz', 'administracion'),
]

NUM_PROP_RE = re.compile(r'^(\d{1,2})\s*[–-]\s+(.+)$')
SUB_RE = re.compile(r'^[a-z]\)\s+')


def presentacion(doc):
    piezas = []
    for pno in (4, 5, 6):
        for b in doc[pno - 1].get_text('dict')['blocks']:
            if b.get('type') != 0:
                continue
            for l in b['lines']:
                spans = [s for s in l['spans'] if s['text'].strip()]
                if not spans:
                    continue
                y0 = l['bbox'][1]
                if y0 > 760:
                    continue
                sz = max(round(s['size'], 1) for s in spans)
                txt = ''.join(s['text'] for s in spans).replace('\xa0', ' ').strip()
                if not txt or re.fullmatch(r'\d{1,2}', txt) or sz >= 15.0:
                    continue
                if txt.startswith('II ') or 'La lengua:' in txt:
                    return unir(piezas)
                piezas.append(txt)
    return unir(piezas)


def parse(doc):
    apartados = []
    puntos = []
    ap_actual = 0
    sub_cat = None
    en_diagnostico = False
    actual = None
    en_sub = False

    def cerrar():
        nonlocal actual, en_sub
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
        en_sub = False

    def abrir_bloque(idx, pno):
        nonlocal ap_actual, sub_cat, en_diagnostico
        cerrar()
        while len(apartados) + 1 < idx:
            i = len(apartados) + 1
            apartados.append({'titulo': BLOQUES[i - 1][0], 'pagina': pno})
        if len(apartados) < idx:
            apartados.append({'titulo': BLOQUES[idx - 1][0], 'pagina': pno})
        ap_actual = idx
        sub_cat = None
        en_diagnostico = False

    for pno in range(6, len(doc) + 1):
        lines = []
        for b in doc[pno - 1].get_text('dict')['blocks']:
            if b.get('type') != 0:
                continue
            for l in b['lines']:
                spans = [s for s in l['spans'] if s['text'].strip()]
                if not spans:
                    continue
                y0 = min(s['bbox'][1] for s in spans)
                x0 = min(s['bbox'][0] for s in spans)
                if y0 > 760:
                    continue
                sz = max(round(s['size'], 1) for s in spans)
                fn = spans[0]['font']
                txt = ''.join(s['text'] for s in spans).replace('\xa0', ' ').strip()
                if not txt or re.fullmatch(r'\d{1,2}', txt):
                    continue
                lines.append((y0, x0, sz, fn, txt))

        lines.sort(key=lambda t: (round(t[0] / 3.0), t[1]))
        prev_y = None
        for y0, x0, sz, fn, txt in lines:
            # Cabeceras principales (16 pt o 14 pt)
            if sz >= 15.5 and 'Helvetica-Bold' in fn:
                if 'La lengua:' in txt:
                    abrir_bloque(1, pno)
                elif 'LA EDUCACIÓN EN GALICIA' in txt.upper():
                    abrir_bloque(2, pno)
                elif 'Propuestas para la educación' in txt:
                    abrir_bloque(3, pno)
                elif 'Universidad gallega' in txt:
                    abrir_bloque(4, pno)
                elif 'ECONOMIA' in txt.upper():
                    abrir_bloque(5, pno)
                elif 'Sanidad' in txt:
                    abrir_bloque(8, pno)
                elif 'POLITICAS SOCIALES' in txt.upper():
                    abrir_bloque(9, pno)
                elif 'nuevo sistema electoral' in txt:
                    abrir_bloque(10, pno)
                elif 'Administración Pública' in txt:
                    abrir_bloque(11, pno)
                prev_y = y0
                continue

            if sz >= 13.5 and 'Helvetica-BoldOblique' in fn:
                cerrar()
                en_diagnostico = False
                if txt.startswith('2') and 'vivienda' in txt.lower():
                    abrir_bloque(6, pno)
                elif txt.startswith('3') and 'Medio ambiente' in txt:
                    abrir_bloque(7, pno)
                elif ap_actual == 4 and ('I+D+i' in txt or 'Propuestas' in txt):
                    sub_cat = 'innovacion'
                elif ap_actual == 9:
                    if 'familias' in txt:
                        sub_cat = 'familia'
                    elif 'maltrato' in txt:
                        sub_cat = 'seguridad'
                    elif 'pensiones' in txt or 'dependientes' in txt:
                        sub_cat = 'social'
                    elif 'inmigración' in txt:
                        sub_cat = 'inmigracion'
                elif ap_actual == 11:
                    if 'financiación' in txt:
                        sub_cat = 'territorio'
                    elif 'Justicia' in txt:
                        sub_cat = 'justicia'
                    elif 'RTVG' in txt:
                        sub_cat = 'identidad'
                    else:
                        sub_cat = 'administracion'
                prev_y = y0
                continue

            if sz >= 12.5 and 'Helvetica' in fn:
                cerrar()
                if ap_actual == 4 and 'Propuestas' in txt:
                    sub_cat = 'innovacion'
                elif ap_actual == 7 and 'Cuidado animal' in txt:
                    sub_cat = 'rural'
                elif ap_actual == 7 and 'Gestión de residuos' in txt:
                    sub_cat = 'energia'
                prev_y = y0
                continue

            if ap_actual == 0:
                continue

            # Detectar listas meramente diagnósticas / críticas (no propuestas)
            if ('todo el sistema descrito:' in txt
                    or 'siguientes y serios problemas:' in txt):
                cerrar()
                en_diagnostico = True
                prev_y = y0
                continue
            if ('proponemos lo' in txt.lower()
                    or 'A tal fin proponemos' in txt
                    or 'propuesta lingüística' in txt.lower()):
                en_diagnostico = False

            m_num = NUM_PROP_RE.match(txt)
            if m_num and not en_diagnostico:
                cerrar()
                actual = {
                    'apartado': ap_actual,
                    'pagina': pno,
                    'piezas': [m_num.group(2).strip()],
                    'cat': sub_cat,
                }
                prev_y = y0
                continue

            if actual is not None:
                gap = (y0 - prev_y) if prev_y is not None else 0.0
                if SUB_RE.match(txt):
                    en_sub = True
                    actual['piezas'].append(f'– {txt}')
                elif en_sub and gap < 22.0 and x0 >= 100:
                    actual['piezas'].append(txt)
                elif gap < 22.0 and not (x0 > 105 and gap > 16.0):
                    actual['piezas'].append(txt)
                else:
                    cerrar()
            prev_y = y0

    cerrar()
    # Añadir la propuesta final en prosa de RTVG/publicidad institucional si el capítulo 11 terminó en prosa
    # Comprobar bloques vacíos
    usados = {p['apartado'] for p in puntos}
    assert len(apartados) == len(BLOQUES), f'Esperados {len(BLOQUES)} bloques, hay {len(apartados)}'
    assert not (set(range(1, len(apartados) + 1)) - usados), f'Bloques sin medidas: {set(range(1, len(apartados)+1)) - usados}'

    exc = {}
    for idx, p in enumerate(puntos, 1):
        cat = p.pop('_cat')
        if cat and cat != BLOQUES[p['apartado'] - 1][1]:
            exc.setdefault(cat, []).append(idx)
    CFG['excepciones'] = exc
    return apartados, puntos


CFG = {
    'id': 'upyd',
    'partido': 'Unión, Progreso y Democracia',
    'siglas': 'UPyD',
    'comunidad': 'Galicia',
    'color': '#e91e8c',
    'claro': '#fac7e2',
    'programa': 'Programa Electoral Autonómicas Gallegas 2009',
    'subtitulo': 'Programa electoral de UPyD para las elecciones al Parlamento de Galicia del 1 de marzo de 2009',
    'elecciones': 'Elecciones al Parlamento de Galicia · 1 de marzo de 2009',
    'pdf': '/programas/upyd-galegas-2009.pdf',
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/upyd2009.pdf',
    'paginas': 62,
    'fecha': '2009-01-17',
    'unidad': 'propuesta',
    'presentacion': presentacion,
    'presentacion_titulo': 'Unión, Progreso y Democracia para Galicia',
    'observaciones': [
        'Programa aprobado por el Consejo Político de UPyD el 17 de enero de 2009 (copia del archivo de la Generalitat Valenciana).',
        'Recoge las propuestas numeradas («1 - ...», «2 - ...») de los capítulos temáticos; las listas diagnósticas previas quedan en el texto introductorio.',
    ],
    'categorias': {i: cat for i, (_, cat) in enumerate(BLOQUES, 1)},
    'excepciones': {},
    'cifras': [
        {'valor': '6 %', 'unidad': 'reserva en VPO',
         'texto': 'Reservar al menos un 6 % de viviendas accesibles en promociones de VPO y pública',
         'contexto': 'reservará un mínimo del 6% de viviendas accesibles'},
        {'valor': '2 %', 'unidad': 'cuota de discapacidad',
         'texto': 'Hacer cumplir la cuota de reserva del 2 % en empresas de más de 50 empleados',
         'contexto': 'cuota de reserva del 2% por parte de empresas de más de 50 empleados'},
        {'valor': '5 %', 'unidad': 'barrera electoral a suprimir',
         'texto': 'Eliminar la barrera mínima del 5 % para entrar en el Parlamento de Galicia',
         'contexto': 'actualmente establecido en el 5%'},
    ],
    'plazos': [
        {'plazo': 'Inmediato', 'texto': 'Derogación inmediata del decreto lingüístico de 2007 en la enseñanza',
         'prueba': 'derogación inmediata del decreto de 2007'},
    ],
    'orden_plazos': ['Inmediato'],
    'deroga': {
        'derogación inmediata del decreto de 2007': 'Decreto 124/2007 (uso y promoción del gallego en la enseñanza)',
        'derogación del artículo 35 del Decreto Legislativo 1/2008': 'Artículo 35 del Decreto Legislativo 1/2008 (requisito de gallego en la función pública)',
        'Derogación del Decreto mediante el cual el bipartito': 'Decreto de expansión de fundaciones y consorcios («Administración Paralela»)',
    },
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
