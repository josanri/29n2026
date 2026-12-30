"""Extrae «Con Voz Propia», el programa del BNG para las generales del 10 de noviembre de 2019 (53 páginas, en gallego).

Maquetación en InDesign (RobotoSlab):
- Páginas 1 y 2: portada y portadilla.
- Páginas 3 a 7: «Introdución» (pasa a `presentacion`).
- Páginas 8 a 48: 14 capítulos numerados («01» a «14» en RobotoSlab-Light 36 pt, título en RobotoSlab-Bold 36 pt).
  Cada propuesta es una viñeta «•» en x = 172 (RobotoSlab-Regular 12 pt) con líneas de continuación sangradas
  (x >= 184). Los párrafos introductorios y subtítulos (RobotoSlab-Bold 12 pt) en x = 172 no son propuestas.
- Páginas 49 a 53: «ANEXO» con propuestas incorporadas de colectivos sociais galegos (viñetas en x = 172).
- Pies de página (8 pt en y > 760): fuera.

Uso: python scripts/programas/extract_bng_2019n.py <pdf> <salida.json> [--depurar <volcado.txt>]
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


def lineas_pag(pagina):
    filas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = sorted(l['spans'], key=lambda s: s['bbox'][0])
            txt = ''.join(s['text'] for s in spans).strip()
            if not txt:
                continue
            s0 = spans[0]
            if s0['size'] < 9 or l['bbox'][1] > 760:
                continue
            filas.append({
                'x': l['bbox'][0], 'y': l['bbox'][1],
                'fuente': s0['font'], 'tamano': round(s0['size'], 1),
                'texto': txt,
            })
    filas.sort(key=lambda f: (round(f['y'] / 2), f['x']))
    return filas


def presentacion(doc):
    piezas = []
    for numero in range(3, 8):
        for f in lineas_pag(doc[numero - 1]):
            if f['tamano'] == 12.0 and f['fuente'] == 'RobotoSlab-Regular':
                piezas.append(f['texto'])
    return unir(piezas)


def parse(doc):
    apartados, puntos, actual = [], [], None
    ultimo_y = None

    for numero in range(8, len(doc) + 1):
        filas = lineas_pag(doc[numero - 1])
        # Detectar título de capítulo (36 pt Bold).
        titulos = [f['texto'] for f in filas if f['fuente'] == 'RobotoSlab-Bold' and f['tamano'] == 36.0]
        if titulos:
            tit = ' '.join(titulos).rstrip('.').strip()
            if tit == 'ANEXO':
                tit = 'Anexo: propostas de colectivos sociais'
            apartados.append({'titulo': tit, 'pagina': numero})
            actual, ultimo_y = None, None

        if not apartados:
            continue

        es_prosa = len(apartados) == 3  # Capítulo 03 («As contas públicas») está redactado en párrafos sin viñetas.

        for f in filas:
            t = f['texto']
            if f['tamano'] >= 30:
                continue
            if f['fuente'] == 'RobotoSlab-Bold' and f['tamano'] == 12.0:
                actual, ultimo_y = None, None
                continue
            if f['tamano'] != 12.0:
                continue
            if es_prosa:
                nuevo = actual is None or (ultimo_y is not None and f['y'] - ultimo_y > 18)
                if ultimo_y is None and actual is not None:
                    prev = actual['piezas'][-1] if actual['piezas'] else ''
                    nuevo = bool(re.search(r'[.!?»"]$', prev))
                if nuevo:
                    actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [t]}
                    puntos.append(actual)
                else:
                    actual['piezas'].append(t)
                ultimo_y = f['y']
                continue
            if t == '•':
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': []}
                puntos.append(actual)
            elif t.startswith('•'):
                resto = re.sub(r'^•\s*', '', t)
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [resto] if resto else []}
                puntos.append(actual)
            elif f['x'] >= 182 and actual is not None:
                actual['piezas'].append(t)
            else:
                actual = None
        ultimo_y = None

    puntos = [p for p in puntos if p['piezas']]
    return apartados, puntos


CFG = {
    'id': 'bng', 'partido': 'Bloque Nacionalista Galego', 'siglas': 'BNG', 'comunidad': 'Galicia',
    'color': '#5bb5e6', 'claro': '#d6ecf9',
    'programa': 'Con Voz Propia',
    'subtitulo': 'Programa electoral do BNG para as eleccións xerais de novembro de 2019',
    'elecciones': 'Elecciones generales · 10 de noviembre de 2019',
    'pdf': '/programas/bng-con-voz-propia-10n-2019.pdf', 'paginas': 53, 'fecha': '2019-10-11',
    'fuente': 'https://bnggaliza.opennemas.com/media/bnggaliza/files/2019/10/11/19_bng_xerais_programa.pdf',
    'total': 243, 'unidad': 'medida', 'presentacion': presentacion, 'presentacion_titulo': 'Introdución',
    'observaciones': [
        'El programa está publicado originalmente en gallego; las medidas conservan el texto original del PDF.',
        'El PDF no numera sus propuestas: cada viñeta («•») de los capítulos y del anexo de colectivos sociais se '
        'recoge como una medida numerada por orden de aparición. El capítulo 03 («As contas públicas») está redactado '
        'en párrafos sin viñetas y se recogen sus párrafos. No se incluyen las introducciones de capítulo ni los '
        'textos sin viñeta del anexo (AGAL y BAMAD Galicia).',
        'La taxonomía común no tiene una categoría de protección animal; las medidas del bloque «Compromiso coa '
        'defensa dos animais» se asignan a la categoría más cercana («Justicia» para marco penal/legal, '
        '«Lengua, cultura y memoria» para espectáculos y «Campo, mar y mundo rural» para fauna y caza).',
    ],
    'categorias': {
        1: 'territorio', 2: 'empleo', 3: 'fiscalidad', 4: 'social', 5: 'educacion',
        6: 'identidad', 7: 'social', 8: 'social', 9: 'social', 10: 'energia',
        11: 'justicia', 12: 'democracia', 13: 'infraestructuras', 14: 'exterior', 15: 'social',
    },
    'excepciones': {
        'fiscalidad': [15, 16, 18, 22, 23, 50, 241],
        'innovacion': [19, 29, 30, 31, 32, 38, 39, 40, 48],
        'rural': [33, 34, 35, 36, 37, 192],
        'energia': [41, 42, 43, 44, 45, 46, 47],
        'territorio': [49, 54, 55, 56],
        'exterior': [51],
        'administracion': [65, 130, 210],
        'empleo': [66, 68, 159, 239],
        'sanidad': [122, 123, 124, 125, 126, 127, 128, 129, 131, 132, 160],
        'democracia': [147],
        'identidad': [190, 191, 240, 243],
        'justicia': [196, 197, 201],
        'infraestructuras': [231, 232, 233, 234, 235, 236, 237],
        'educacion': [238, 242],
    },
    'cifras': [
        {'valor': '35', 'unidad': 'horas semanales', 'texto': 'jornada laboral máxima sin reducción de salario',
         'contexto': 'xornada laboral a 35 horas'},
        {'valor': '188 M€', 'unidad': 'de deuda estatal', 'texto': 'que reclama al Estado por la financiación de la Ley de Dependencia',
         'contexto': '188 millóns de euros que o Estado adebeda'},
        {'valor': '60 %', 'unidad': 'del salario medio', 'texto': 'objetivo inicial al que equiparar el SMI y la pensión mínima',
         'contexto': 'equiparación até o 60% do Salario Medio'},
        {'valor': '65 / 61', 'unidad': 'años', 'texto': 'edad de jubilación ordinaria (65) y parcial (61)',
         'contexto': 'xubilación ordinaria aos 65 anos e a parcial aos 61'},
        {'valor': '1,5 %', 'unidad': 'del PIB', 'texto': 'referencia de financiación para las universidades públicas',
         'contexto': 'tomando como referencia o 1.5% do PIB'},
        {'valor': '16', 'unidad': 'años', 'texto': 'edad desde la que reconocer el derecho a voto',
         'contexto': 'mozas e mozos de 16 e 17 anos a poderen votar'},
    ],
    'plazos': [
        {'plazo': 'Inmediato', 'texto': 'Derogar las reformas laborales, de negociación colectiva y de pensiones',
         'prueba': 'Derrogación inmediata das últimas contrarreformas laborais'},
        {'plazo': 'Inmediato', 'texto': 'Equiparar los derechos laborales de las trabajadoras del hogar y cuidados',
         'prueba': 'inmediata equiparación de dereitos laborais'},
        {'plazo': 'Inmediato', 'texto': 'Derogar la Ley de Seguridad Ciudadana (Ley Mordaza)',
         'prueba': 'Derrogación inmediata da Lei de protección da seguridade cidadá'},
    ],
    'orden_plazos': ['Inmediato'],
    'deroga': {
        'Derrogación inmediata das últimas contrarreformas laborais': 'Reformas laborales, de negociación colectiva y de pensiones (2010–2013)',
        'Derrogación das leis de garantía de unidade de mercado': 'Leyes de garantía de unidad de mercado',
        'Derrogación da normativa sobre estabilidade financeira': 'Normativa de estabilidad financiera y reforma exprés de la Constitución (2011)',
        'Derrogar o Real Decreto 20/2012': 'Real Decreto 20/2012 sobre la Ley de Dependencia',
        'Derrogar a Lei de Racionalidade e Sustentabilidade': 'Ley de Racionalización Local 27/2013 y Ley de Estabilidad Presupuestaria',
        'Derrogar a Lei 27/ 2011': 'Ley 27/2011 de pensiones (jubilación a los 67 años)',
        'Derrogar o RD/ 23/ 2013': 'RD 23/2013 del factor de sostenibilidad de las pensiones',
        'Derrogar a LOMCE': 'LOMCE',
        'Derrogar o R/D 43/2015': 'RD 43/2015 de planes universitarios (3+2)',
        'Derrogar o Real Decreto Lei 16/2012': 'Real Decreto-Ley 16/2012 de sanidad',
        'Derrogar as reformas da Lei de Costas': 'Reformas de las leyes de Costas, Impacto Ambiental y Parques Nacionales',
        'Derrogación inmediata da Lei de protección da seguridade cidadá': 'Ley de Seguridad Ciudadana (Ley Mordaza)',
        'Derrogación da lei de amnistía': 'Ley de Amnistía de 1977 para delitos de genocidio y lesa humanidad',
        'Derrogación da prisión permanente revisábel': 'Prisión permanente revisable',
    },
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
