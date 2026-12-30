"""Extrae la «Propuesta de programa electoral 2019» de Euskal Herria Bildu (3 volúmenes temáticos, 80 páginas).

El PDF instalado reúne en un único archivo los tres volúmenes publicados por EH Bildu el 30 de octubre de 2018
(marco de propuestas para el ciclo electoral de 2019, con alcance territorial y municipal):
- Páginas 1 a 28: «Un País avanzado» (6 capítulos).
- Páginas 29 a 48: «Un País democrático» (4 capítulos).
- Páginas 49 a 80: «Un País de futuro» (3 capítulos).

Maquetación uniforme en InDesign:
- Título de capítulo: Bulo-Black de 25 pt en verde (0x8dc63f), salvo «Índice» (páginas 3, 31 y 51).
- «Diagnóstico, situación» y «Objetivo general» (Bulo-HairDark 25 pt): fuera.
- «LÍNEAS GENERALES Y MEDIDAS» (Bulo-Bold 10 pt): abre las propuestas del capítulo.
- Subtítulos numerados en verde (Trola-BoldItalic 10 pt): agrupan las medidas, se saltan.
- Cada viñeta principal («•» en x < 92) abre una medida; las subviñetas («•» en x > 95) se añaden a su medida padre.
- Cabecera y número de página (6 pt en y < 100): fuera.

Uso: python scripts/programas/extract_eh_bildu_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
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


def parse(doc):
    apartados, puntos, actual = [], [], None
    en_medidas = False

    for numero in range(1, len(doc) + 1):
        pagina = doc[numero - 1]
        filas = []
        for b in pagina.get_text('dict')['blocks']:
            for l in b.get('lines', []):
                spans = sorted(l['spans'], key=lambda s: s['bbox'][0])
                txt = ''.join(s['text'] for s in spans).strip()
                if not txt:
                    continue
                s0 = spans[0]
                filas.append({
                    'x': l['bbox'][0], 'y': l['bbox'][1],
                    'fuente': s0['font'], 'tamano': round(s0['size'], 1),
                    'color': s0['color'], 'texto': txt,
                })
        # Ordenar por y (agrupando viñeta y texto en la misma línea visual) y luego x.
        filas.sort(key=lambda f: (round(f['y'] / 2), f['x']))

        for f in filas:
            t = f['texto']
            if f['tamano'] <= 7.0 or f['y'] < 100:
                continue
            if f['tamano'] >= 60 or f['tamano'] == 17.5:
                continue
            if f['fuente'] == 'Bulo-Black' and f['tamano'] == 25.0:
                if t == 'Índice':
                    en_medidas, actual = False, None
                else:
                    if apartados and apartados[-1]['pagina'] == numero and apartados[-1]['_y'] and abs(f['y'] - apartados[-1]['_y']) < 40:
                        apartados[-1]['titulo'] += ' ' + t
                    else:
                        apartados.append({'titulo': t, 'pagina': numero, '_y': f['y']})
                    en_medidas, actual = False, None
                continue
            if f['fuente'] == 'Bulo-HairDark':
                en_medidas, actual = False, None
                continue
            if f['fuente'] == 'Bulo-Bold' and ('LÍNEAS GENERALES' in t.upper() or 'LINEAS GENERALES' in t.upper()):
                en_medidas, actual = True, None
                continue
            if not en_medidas or not apartados:
                continue
            if f['fuente'] == 'Trola-BoldItalic' and f['color'] == 0x8dc63f:
                actual = None
                continue
            if t == '•':
                if f['x'] < 92:
                    actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': []}
                    puntos.append(actual)
                elif actual is not None:
                    actual['piezas'].append('—')
                continue
            if t.startswith('•'):
                resto = t[1:].strip()
                if f['x'] < 92:
                    actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [resto] if resto else []}
                    puntos.append(actual)
                elif actual is not None and resto:
                    actual['piezas'].append('— ' + resto)
                continue
            if actual is not None:
                if actual['piezas'] and actual['piezas'][-1] == '—':
                    actual['piezas'][-1] = '— ' + t
                else:
                    actual['piezas'].append(t)

    for a in apartados:
        a.pop('_y', None)
    puntos = [p for p in puntos if p['piezas']]
    return apartados, puntos


CFG = {
    'id': 'eh-bildu', 'partido': 'Euskal Herria Bildu', 'siglas': 'EH Bildu', 'comunidad': 'País Vasco',
    'color': '#00c1a2', 'claro': '#bff0e8',
    'programa': 'Propuesta de programa electoral 2019',
    'subtitulo': 'Un País avanzado · Un País democrático · Un País de futuro',
    'elecciones': 'Elecciones generales · 28 de abril de 2019',
    'pdf': '/programas/eh-bildu-propuesta-programa-2019.pdf', 'paginas': 80, 'fecha': '2018-10-30',
    'fuente': 'https://ehbildu.eus/dokumentuak/herriprogramak/HERRI%20AURRERATUA_CAS.pdf',
    'total': 212, 'unidad': 'medida', 'presentacion': '', 'presentacion_titulo': 'Propuesta de programa electoral 2019',
    'observaciones': [
        'EH Bildu publicó esta «Propuesta de programa electoral 2019» el 30 de octubre de 2018 en tres volúmenes '
        'temáticos («Un País avanzado», «Un País democrático» y «Un País de futuro») como marco de propuestas para el '
        'ciclo electoral de 2019, con enfoque territorial y municipal (el texto mantiene referencias genéricas como '
        '«territorio/municipio»), no como programa exclusivo de las generales del 28A.',
        'El PDF publicado reúne los tres volúmenes oficiales en orden: páginas 1 a 28 (HERRI AURRERATUA_CAS.pdf), '
        '29 a 48 (HERRI DEMOKRATIKOA_CAS.pdf) y 49 a 80 (ETORKIZUNEKO HERRIA_CAS.pdf).',
        'De cada capítulo se recogen las medidas con viñeta bajo «Líneas generales y medidas» (las subviñetas van '
        'integradas en su medida padre); no se incluyen los apartados «Diagnóstico, situación» ni «Objetivo general».',
    ],
    'categorias': {
        1: 'innovacion', 2: 'rural', 3: 'energia', 4: 'innovacion', 5: 'innovacion', 6: 'identidad',
        7: 'democracia', 8: 'seguridad', 9: 'administracion', 10: 'justicia',
        11: 'inmigracion', 12: 'social', 13: 'identidad',
    },
    'excepciones': {
        'democracia': [109, 111, 112, 113, 180, 182, 190, 191],
        'fiscalidad': [114],
        'exterior': [126, 129],
        'vivienda': [171, 173, 174],
        'infraestructuras': [172],
        'empleo': [175, 176, 177, 178],
        'rural': [179],
        'educacion': [183, 184],
        'identidad': [185, 187, 189],
    },
    'cifras': [
        {'valor': '18', 'unidad': 'años', 'texto': 'edad desde la que toda persona podría solicitar vivienda en alquiler protegido sin ingresos mínimos',
         'contexto': 'mayor de 18 años tendrá derecho'},
        {'valor': '16', 'unidad': 'años', 'texto': 'edad hasta la que la administración priorizaría el uso del euskera en actividades y relaciones',
         'contexto': 'menores de 16 años'},
    ],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {
        'derogación de las tasas judiciales': 'Tasas judiciales',
    },
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
