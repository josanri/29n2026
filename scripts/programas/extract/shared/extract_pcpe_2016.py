"""Extrae el programa del PCPE para las elecciones generales del 26 de junio de 2016 (24 páginas).

Estructura del PDF:
- Páginas 1 a 3: portada, índice e imagen «Revolución. Sin lucha no hay cambio».
- Páginas 4 a 5: «0. EJES PROGRAMÁTICOS» (4 ejes rectores) -> `presentacion`.
- Páginas 6 a 23: 9 apartados numerados (con epígrafes heredados de 2015, incl. `2.2`..`2.4` bajo `3. SERVICIOS PÚBLICOS`,
  `4. AGRICULTURA` tras `4. MEDIO AMBIENTE`, y salto `7. JUVENTUD` -> `9. PROYECTO DEL PCPE`):
  * Apartado 1 («1. LUCHA CONTRA LA REFORMA LABORAL»): 8 medidas en párrafos breves sin viñeta.
  * Apartados 2 a 7: propuestas con viñeta «•» (más algún párrafo inicial directo en 7.1 y 7.2).
  * Apartado 9 («9. PROYECTO DEL PCPE»): medidas en líneas sangradas (x ≈ 112) bajo «Política presupuestaria y fiscal.»
    y «Luchamos decididamente por:».

Uso: python scripts/programas/extract_pcpe_2016.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
from prog_lib import ejecutar, unir

CATEGORIAS = {
    1: 'empleo',
    2: 'innovacion',
    3: 'sanidad',
    4: 'educacion',
    5: 'social',
    6: 'social',
    7: 'vivienda',
    8: 'energia',
    9: 'rural',
    10: 'empleo',
    11: 'identidad',
    12: 'empleo',
    13: 'administracion',
}

EXCEPCIONES = {
    'social': [5, 46, 47],
    'seguridad': [7, 43, 44],
    'familia': [45, 63, 64],
    'infraestructuras': [58, 59, 60, 71],
    'administracion': [61, 62],
    'rural': [75, 78, 79, 80, 81, 82, 83],
    'emergencias': [84, 85],
    'fiscalidad': [162, 163, 164, 165, 166, 169],
    'democracia': [167, 168, 172],
    'exterior': [173, 174, 177],
    'defensa': [175, 176],
}

CATEGORIA_JUVENTUD = {
    '7.1': 'vivienda',
    '7.2': 'educacion',
    '7.3': 'empleo',
    '7.4': 'identidad',
    '7.5': 'identidad',
    '7.6': 'infraestructuras',
    '7.7': 'inmigracion',
    '7.8': 'inmigracion',
    '7.9': 'sanidad',
    '7.10': 'identidad',
    '7.11': 'familia',
    '7.12': 'social',
}


def lineas_doc(doc):
    filas = []
    for pno, page in enumerate(doc, 1):
        p_filas = []
        for b in page.get_text('dict')['blocks']:
            for l in b.get('lines', []):
                spans = sorted(l['spans'], key=lambda s: s['bbox'][0])
                txt = ''.join(s['text'] for s in spans).strip()
                if not txt or txt == '>ÍNDICE':
                    continue
                if txt in ('Partido Comunista', 'de los Pueblos', 'de España'):
                    continue
                if l['bbox'][1] > 730 and txt == str(pno):
                    continue
                s0 = spans[0]
                p_filas.append({
                    'pagina': pno, 'x': l['bbox'][0], 'y': l['bbox'][1],
                    'fuente': s0['font'], 'tamano': round(s0['size'], 1), 'texto': txt,
                })
        p_filas.sort(key=lambda r: (r['y'], r['x']))
        bandas = []
        for r in p_filas:
            if bandas and abs(r['y'] - bandas[-1][0]['y']) < 4.0:
                bandas[-1].append(r)
            else:
                bandas.append([r])
        for b_filas in bandas:
            b_filas.sort(key=lambda r: r['x'])
            filas.extend(b_filas)
    return filas


def presentacion(doc):
    piezas = []
    for f in lineas_doc(doc):
        if f['pagina'] in (4, 5):
            if f['texto'] == '0. EJES PROGRAMÁTICOS':
                continue
            piezas.append(f['texto'])
    return unir(piezas)


def parse(doc):
    apartados = []
    puntos = []
    actual = None
    en_propuestas = False
    sub_cod = None
    ultimo_y = None
    ultima_pag = None

    def abrir_apartado(titulo, pno):
        nonlocal actual, en_propuestas, sub_cod, ultimo_y
        apartados.append({'titulo': titulo, 'pagina': pno})
        actual = None
        en_propuestas = False
        sub_cod = None
        ultimo_y = None

    def abrir_punto(pno, texto):
        nonlocal actual
        piezas = [texto] if texto else []
        actual = {'apartado': len(apartados), 'pagina': pno, 'piezas': piezas, '_sub': sub_cod}
        puntos.append(actual)

    for f in lineas_doc(doc):
        t = f['texto']
        pno = f['pagina']
        if pno < 6 or pno > 23:
            continue
        if t.startswith('TU VOTO, PARA EL PCPE'):
            break

        if f['tamano'] >= 18.0 and re.match(r'^\d+\.\s+\S', t):
            tit = re.sub(r'^\d+\.\s+', '', t).strip()
            if tit.startswith('LUCHA CONTRA LA REFORMA'):
                tit = 'Lucha contra la reforma laboral'
            elif tit.startswith('SERVICIOS PÚBLICOS'):
                en_propuestas = False
                actual = None
                continue
            elif tit.startswith('JUVENTUD'):
                abrir_apartado('Juventud', pno)
                continue
            elif tit.startswith('PROYECTO DEL PCPE'):
                abrir_apartado('Proyecto político del PCPE', pno)
                continue
            abrir_apartado(tit, pno)
            continue

        if 15.0 <= f['tamano'] < 18.0 and 'Bold' in f['fuente'] and re.match(r'^\d+(?:\.\d+)?\s+\S', t) and not re.match(r'^7\.\d+', t):
            tit = re.sub(r'^\d+(?:\.\d+)?\s+', '', t).strip()
            abrir_apartado(tit, pno)
            continue

        if not apartados:
            continue

        ap_tit = apartados[-1]['titulo']

        if ap_tit == 'Lucha contra la reforma laboral':
            if t.endswith('objetivos superiores revolucionarios:'):
                en_propuestas = True
                continue
            if not en_propuestas:
                continue
            hueco = (f['y'] - ultimo_y) if (ultimo_y is not None and ultima_pag == pno) else 99
            if actual is None or hueco > 18 or (re.search(r'\.$', actual['piezas'][-1]) and f['x'] < 75 and re.match(r'^(Derogaci|Eliminaci|Salario|Reducci|Defensa|Plena|Prestaci)', t)):
                abrir_punto(pno, t)
            else:
                actual['piezas'].append(t)
            ultimo_y, ultima_pag = f['y'], pno
            continue

        if ap_tit == 'Juventud':
            m_sub = re.match(r'^(7\.\d+)\s+(.+?):?$', t)
            if m_sub and 'Bold' in f['fuente'] and f['tamano'] >= 14.0:
                sub_cod = m_sub.group(1)
                en_propuestas = True
                actual = None
                continue
            if not en_propuestas:
                continue
            if t.startswith('Partidas presupuestarias para apoyar') or t.startswith('de la juventud inmigrante:') or t.startswith('Medidas de apoyo para que la juventud') or t.startswith('Medidas para el acceso al deporte'):
                actual = None
                continue
            if t == '•':
                abrir_punto(pno, '')
            elif t.startswith('•'):
                abrir_punto(pno, t.lstrip('•').strip())
            elif actual is None and f['x'] < 110 and not t.startswith('Medidas '):
                abrir_punto(pno, t)
            elif actual is not None:
                actual['piezas'].append(t)
            continue

        if ap_tit == 'Proyecto político del PCPE':
            if t in ('Política presupuestaria y fiscal.', 'Luchamos decididamente por:'):
                en_propuestas = True
                actual = None
                continue
            if t.startswith('Nuestras propuestas son para') or t.startswith('Es necesario organizas'):
                en_propuestas = False
                actual = None
                continue
            if not en_propuestas:
                continue
            if f['x'] >= 108:
                hueco = (f['y'] - ultimo_y) if (ultimo_y is not None and ultima_pag == pno) else 99
                if actual is None or (hueco > 18 and re.search(r'[.!?]$', actual['piezas'][-1])):
                    abrir_punto(pno, t)
                else:
                    actual['piezas'].append(t)
                ultimo_y, ultima_pag = f['y'], pno
            continue

        if t == '•':
            abrir_punto(pno, '')
        elif t.startswith('•'):
            abrir_punto(pno, t.lstrip('•').strip())
        elif actual is not None:
            actual['piezas'].append(t)

    puntos = [p for p in puntos if p['piezas']]
    for idx, p in enumerate(puntos, 1):
        sub = p.pop('_sub', None)
        if sub and sub in CATEGORIA_JUVENTUD:
            cat_j = CATEGORIA_JUVENTUD[sub]
            if idx == 127:  # Centros de estudio en los centros de trabajo
                cat_j = 'educacion'
            elif idx == 144:  # Acceso buco-dental infancia y juventud
                cat_j = 'sanidad'
            elif idx == 147:  # Periodos laborales en Seguridad Social
                cat_j = 'social'
            elif idx == 158:  # Lucha contra el machismo
                cat_j = 'seguridad'
            elif idx == 161:  # Equiparación salarial 1300 euros
                cat_j = 'empleo'
            EXCEPCIONES.setdefault(cat_j, []).append(idx)
    return apartados, puntos


CFG = {
    'id': 'pcpe',
    'partido': 'Partido Comunista de los Pueblos de España',
    'siglas': 'PCPE',
    'color': '#bf0e1d',
    'claro': '#efc3c6',
    'programa': 'Programa electoral del PCPE',
    'subtitulo': 'Programa electoral del PCPE para las elecciones generales del 26 de junio de 2016',
    'elecciones': 'Elecciones generales · 26 de junio de 2016',
    'pdf': '/programas/pcpe-programa-26j-2016.pdf',
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/cortes_generales/2016/pcpe_generales2016.pdf',
    'paginas': 24,
    'fecha': '2016-06-09',
    'unidad': 'medida',
    'presentacion': presentacion,
    'presentacion_titulo': 'Ejes programáticos',
    'observaciones': [
        'Se extraen individualmente las medidas concretas de cada apartado; la introducción general («0. Ejes programáticos») pasa a la presentación.',
        'La numeración del PDF repite el número «2.» en los subapartados de Servicios Públicos y el «4.» en Agricultura; las medidas se numeran correlativamente por orden de aparición.',
    ],
    'categorias': CATEGORIAS,
    'excepciones': EXCEPCIONES,
    'cifras': [
        {'valor': '1.200 €', 'unidad': 'SMI', 'texto': 'Salario Mínimo Interprofesional propuesto',
         'contexto': 'Salario Mínimo Interprofesional de 1.200 euros'},
        {'valor': '35', 'unidad': 'horas semanales', 'texto': 'reducción de la jornada laboral sin rebaja salarial',
         'contexto': 'jornada laboral a 35 horas'},
        {'valor': '45', 'unidad': 'días por año', 'texto': 'recuperación de la indemnización por despido',
         'contexto': 'indemnización por despido de 45 días'},
        {'valor': '60', 'unidad': 'años', 'texto': 'rebaja de la edad legal de jubilación',
         'contexto': 'jubilación a los 60 años'},
        {'valor': '1,5 %', 'unidad': 'del PIB', 'texto': 'financiación mínima inicial de la Universidad Pública',
         'contexto': '1,5% del PIB'},
    ],
    'plazos': [
        {'plazo': 'Inmediato', 'texto': 'Derogar la Ley de Seguridad Ciudadana (Ley Mordaza)',
         'prueba': 'Derogación inmediata de la Ley Orgánica de Seguridad Ciudadana'},
        {'plazo': 'Inmediato', 'texto': 'Derogar los conciertos sanitarios',
         'prueba': 'inmediata derogación'},
    ],
    'orden_plazos': ['Inmediato'],
    'deroga': {
        'Derogación de todas las contrarreformas laborales': 'Reformas laborales',
        'Derogación inmediata de la Ley Orgánica de Seguridad Ciudadana': 'Ley Orgánica de Seguridad Ciudadana (Ley Mordaza)',
        'inmediata derogación': 'Conciertos sanitarios',
    },
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
