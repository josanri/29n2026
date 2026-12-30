"""Extrae el programa de Ciudadanos-Partido de la Ciudadanía para las generales del 9 de marzo de 2008 (96 páginas).

El PDF (Word convertido a PDF, archivado por la Biblioteca de la Generalitat Valenciana) se divide en 12 capítulos:
- Páginas 1 a 11: portada del archivo GVA, portadilla y sumario.
- Páginas 12 a 95: 12 capítulos (título en Arial,Bold de 22,1 pt en portada de capítulo), divididos en subáreas
  en negrita (11 pt) y apartados numerados «N.NN Título» (Arial,Bold 11 pt).
- Cada medida es un párrafo encabezado por guion «-» en Arial de 11 pt (algunos ítems abren con un prefijo en
  negrita como «-IRPF: …» o «-Consejo General del Poder Judicial: …»).
- Cabeceras y pies de página (Arial 7 pt, y < 60 o y > 790): fuera.

Uso: python scripts/programas/extract_cs_2008.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
from prog_lib import ejecutar

SUBAREA_CAT = {
    'modelo de estado': 'territorio',
    'profundización democrática': 'democracia',
    'vivienda': 'vivienda',
    'urbanismo': 'vivienda',
    'infraestructuras': 'infraestructuras',
    'educación': 'educacion',
    'universidades': 'educacion',
    'cultura y deporte': 'identidad',
    'trabajo': 'empleo',
    'asuntos sociales': 'social',
    'derechos y libertades': 'democracia',
    'inmigración': 'inmigracion',
    'jóvenes': 'social',
    'sanidad': 'sanidad',
    'consumo': 'innovacion',
    'política exterior': 'exterior',
    'cooperación': 'exterior',
    'defensa': 'defensa',
    'energía': 'energia',
    'recursos hídricos': 'infraestructuras',
    'medio ambiente': 'energia',
    'i+d+i': 'innovacion',
    'modelo productivo': 'innovacion',
    'seguridad': 'seguridad',
    'justicia': 'justicia',
    'fiscalidad y tributos': 'fiscalidad',
    'economía': 'fiscalidad',
    'financiación autonómica': 'territorio',
    'agricultura': 'rural',
    'ganadería': 'rural',
    'pesca': 'rural',
    'acuicultura': 'rural',
}


def parse(doc):
    apartados, puntos, actual = [], [], None
    subarea = ''
    cats_por_medida = {}

    for numero in range(12, 96):
        pagina = doc[numero - 1]
        filas = []
        for b in pagina.get_text('dict')['blocks']:
            for l in b.get('lines', []):
                spans = sorted(l['spans'], key=lambda s: s['bbox'][0])
                txt = ''.join(s['text'] for s in spans).strip()
                if not txt:
                    continue
                s0 = spans[0]
                if s0['size'] < 9 or l['bbox'][1] < 60 or l['bbox'][1] > 790:
                    continue
                filas.append({
                    'x': l['bbox'][0], 'y': l['bbox'][1],
                    'fuente': s0['font'], 'tamano': round(s0['size'], 1),
                    'texto': txt,
                })
        filas.sort(key=lambda f: (round(f['y'] / 2), f['x']))

        # Portada de capítulo (22.1 pt Bold).
        titulos = [f['texto'] for f in filas if 'Bold' in f['fuente'] and f['tamano'] > 20]
        if titulos:
            tit = re.sub(r'^\d+\.\s*', '', ' '.join(titulos)).strip()
            apartados.append({'titulo': tit, 'pagina': numero})
            actual, subarea = None, ''
            continue

        if not apartados:
            continue

        for f in filas:
            t = f['texto']
            es_bold = 'Bold' in f['fuente']
            if es_bold and re.match(r'^-?\d+\.\d+\s', t):
                actual = None
                continue
            if es_bold and t.lower() in SUBAREA_CAT:
                subarea = t.lower()
                actual = None
                continue
            if re.match(r'^-[A-ZÁÉÍÓÚÑ¡¿"«0-9]', t) or (t.startswith('- ') and len(t) > 3):
                limpio = t[1:].lstrip()
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [limpio]}
                puntos.append(actual)
                if subarea in SUBAREA_CAT:
                    cats_por_medida[len(puntos)] = SUBAREA_CAT[subarea]
            elif actual is not None:
                if es_bold and len(t) < 70 and not t.endswith('.') and not actual['piezas'][-1].endswith(','):
                    # Línea de continuación de un título de apartado en negrita.
                    continue
                actual['piezas'].append(t)

    # Volcar las categorías por subárea en CFG['excepciones'] antes de construir.
    ex = {}
    for n, cat in cats_por_medida.items():
        ex.setdefault(cat, []).append(n)
    CFG['excepciones'] = ex
    return apartados, puntos


CFG = {
    'id': 'cs', 'partido': 'Ciudadanos', 'siglas': 'Cs',
    'color': '#f48f1d', 'claro': '#fce3c6',
    'programa': 'Todos únicos, todos ciudadanos',
    'subtitulo': 'Programa electoral de Ciudadanos para las elecciones generales de 2008',
    'elecciones': 'Elecciones generales · 9 de marzo de 2008',
    'pdf': '/programas/cs-programa-9m-2008.pdf', 'paginas': 96, 'fecha': '2008-02-07',
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/ciudadanosCs2008.pdf',
    'total': 552, 'unidad': 'medida', 'presentacion': '', 'presentacion_titulo': 'Todos únicos, todos ciudadanos',
    'retoques_titulos': {'estado': 'Estado', 'i+d+i': 'I+D+i'},
    'observaciones': [
        'El PDF procede del archivo de programas electorales de la Biblioteca de la Generalitat Valenciana (portada '
        'añadida en la página 1).',
        'Cada propuesta con guion («-») bajo los apartados numerados de los doce capítulos se recoge como una medida '
        'correlativa. No se incluyen el índice ni los encabezados de apartado sin texto.',
    ],
    'categorias': {
        1: 'democracia', 2: 'vivienda', 3: 'educacion', 4: 'empleo', 5: 'sanidad', 6: 'exterior',
        7: 'defensa', 8: 'energia', 9: 'innovacion', 10: 'seguridad', 11: 'fiscalidad', 12: 'rural',
    },
    'excepciones': {},
    'cifras': [
        {'valor': '75 %', 'unidad': 'de nuevas VPO', 'texto': 'como mínimo para crear un parque público de vivienda en alquiler',
         'contexto': 'un 75% de todas las nuevas viviendas'},
        {'valor': '20 %', 'unidad': 'vivienda social', 'texto': 'mínimo destinado a alquiler social para colectivos con mayores dificultades',
         'contexto': 'un 20% a vivienda social'},
        {'valor': '5,8 %', 'unidad': 'del PIB en 2012', 'texto': 'inversión educativa para alcanzar la media de la OCDE',
         'contexto': '5’8 % del PIB'},
        {'valor': '3 %', 'unidad': 'del PIB en 2012', 'texto': 'inversión en I+D+i',
         'contexto': 'alcanzar el 3% del PIB en 2012'},
        {'valor': '20 %', 'unidad': 'en IRPF capital', 'texto': 'subida del 18 % al 20 % en el gravamen sobre las rentas del capital',
         'contexto': 'del 18% al 20% el tipo de gravamen'},
    ],
    'plazos': [
        {'plazo': 'Para 2012', 'texto': 'Alcanzar el 5,8 % del PIB en educación (media de la OCDE)',
         'prueba': '5’8 % del PIB'},
        {'plazo': 'Para 2012', 'texto': 'Alcanzar el 3 % del PIB en inversión en I+D+i',
         'prueba': 'alcanzar el 3% del PIB en 2012'},
        {'plazo': 'En dos legislaturas', 'texto': 'Objetivo de una cama por habitación en hospitales',
         'prueba': 'una cama por habitación en un plazo de dos legislaturas'},
    ],
    'orden_plazos': ['Para 2012', 'En dos legislaturas'],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
