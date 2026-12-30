"""Extrae el programa de EAJ-PNV para las elecciones al Parlamento Europeo (9J 2024, 26 páginas, coalición CEUS).

Maquetación del PDF (InDesign, A4, dos columnas, `columnas()` con cortes en x = 0 y 300):
- Página 3: resumen («Diversidad, proximidad y participación…») -> presentación.
- Páginas 14 a 25: «160 propuestas para consolidar el renacimiento de la Unión». Cuatro grandes ejes (`Gotham-Bold` 11 pt rojo,
  «3.1.» a «3.4.») y, dentro de cada eje, temas (`Gotham-Medium` 11 pt rojo, p. ej. «Empleo y bienestar»).
  Cada propuesta empieza por su número y una barra («1 / La mejora…», `Gotham-Medium` 9 pt) y sigue en `Gotham-Light` 9 pt
  hasta el hueco que la separa de la siguiente. Los números van del 1 al 160 sin saltos.
- Cada tema es un bloque. Las propuestas del eje 3.4 que van antes de «Defensa europea» no tienen tema propio y forman un
  bloque con el título del eje.

Uso: python scripts/programas/extract_pnv_eu_2024.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
from prog_lib import ejecutar, unir, columnas


def lineas(doc):
    for numero in range(14, 26):
        for f in columnas(doc[numero - 1], [0, 300]):
            if f['y'] < 125 or f['y'] > 800:
                continue
            yield numero, f


def parse(doc):
    apartados, puntos = [], []
    actual, eje, tema_abierto, pendiente_eje = None, None, False, None
    previa = None  # (pagina, col, y) de la última línea de texto
    for numero, f in lineas(doc):
        t = f['texto'].strip()
        if not t:
            continue
        fuente = f['fuente']
        if fuente.startswith('Gotham-Bold') and f['tamano'] == 11.0:
            if re.match(r'^3\.\d\.', t):
                eje = {'titulo': re.sub(r'^3\.\d\.\s*', '', t), 'pagina': numero, 'col': f['col'], 'y': f['y']}
                pendiente_eje = eje
                tema_abierto = False
            elif eje is not None and eje['pagina'] == numero and eje['col'] == f['col'] and f['y'] - eje['y'] < 20:
                eje['titulo'] += ' ' + t
                eje['y'] = f['y']
            actual = None
            continue
        if fuente.startswith('Gotham-Medium') and f['tamano'] == 11.0:
            if tema_abierto and apartados[-1]['pagina'] == numero and apartados[-1].get('col') == f['col'] \
                    and f['y'] - apartados[-1]['y'] < 20 and not apartados[-1]['con_puntos']:
                apartados[-1]['titulo'] += ' ' + t
                apartados[-1]['y'] = f['y']
            else:
                apartados.append({'titulo': t, 'pagina': numero, 'col': f['col'], 'y': f['y'], 'con_puntos': False})
                tema_abierto = True
                pendiente_eje = None
            actual = None
            continue
        m = re.match(r'^(\d{1,3}) / (.*)', t)
        if m:
            if pendiente_eje is not None:
                # propuestas de un eje sin tema propio: el bloque lleva el título del eje
                apartados.append({'titulo': pendiente_eje['titulo'], 'pagina': numero, 'col': f['col'], 'y': f['y'],
                                  'con_puntos': False})
                pendiente_eje = None
                tema_abierto = True
            actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [m.group(2)], 'y': f['y'], 'num': int(m.group(1))}
            apartados[-1]['con_puntos'] = True
            puntos.append(actual)
            continue
        if actual is not None:
            actual['piezas'].append(t)

    for a in apartados:
        for k in ('col', 'y', 'con_puntos'):
            a.pop(k, None)
    for i, p in enumerate(puntos, 1):
        assert p.pop('num') == i, f'La propuesta {i} sale con otro número del PDF'
        p.pop('y')
    return apartados, puntos


def presentacion(doc):
    """Resumen de la página 3: cada compromiso con su título (14 pt) y su párrafo. El título grande (21 pt) no se copia."""
    parrafos, actual, titulo = [], [], []
    for f in columnas(doc[2], [0, 300]):
        if f['y'] < 100 or f['y'] > 800 or f['tamano'] > 20:
            continue
        if f['tamano'] == 14.0:
            if actual:
                parrafos.append(unir(actual))
                actual = []
            titulo.append(f['texto'])
            continue
        if titulo:
            parrafos.append(' '.join(titulo))
            titulo = []
        actual.append(f['texto'])
    if actual:
        parrafos.append(unir(actual))
    return '\n\n'.join(p for p in parrafos if p)

CFG = {
    'id': 'pnv', 'partido': 'EAJ-PNV', 'siglas': 'EAJ-PNV',
    'resultados': ['CEUS'],
    'color': '#00833e', 'claro': '#a6dfc0',
    'programa': 'Tu voz importa',
    'subtitulo': 'Programa electoral de EAJ-PNV para las elecciones al Parlamento Europeo del 9 de junio de 2024 (coalición CEUS)',
    'elecciones': 'Elecciones al Parlamento Europeo · 9 de junio de 2024',
    'pdf': '/programas/eaj-pnv-tu-voz-importa-europeas-2024.pdf', 'paginas': 26, 'fecha': '2024-05-20',
    'fuente': 'https://www.eaj-pnv.eus/es/adjuntos-documentos/21326/pdf/programa-europeas-2024',
    'total': 160, 'unidad': 'propuesta', 'presentacion': presentacion,
    'presentacion_titulo': 'Diversidad, proximidad y participación que suman e interesan en Europa',
    'retoques_titulos': {},
    'observaciones': [
        'Recoge las 160 propuestas numeradas de los cuatro ejes del programa «Tu voz importa» (Indar Berria Europan) de EAJ-PNV para el 9J de 2024, con el que concurrió en la coalición CEUS. Los capítulos de contexto (páginas 6 a 11) no proponen medidas y no se cuentan.',
    ],
    # Una categoría por tema (bloque); las excepciones se han leído medida a medida.
    'categorias': {
        1: 'empleo', 2: 'empleo', 3: 'vivienda', 4: 'sanidad', 5: 'seguridad', 6: 'social', 7: 'inmigracion',
        8: 'innovacion', 9: 'rural', 10: 'administracion', 11: 'educacion', 12: 'innovacion', 13: 'infraestructuras',
        14: 'energia', 15: 'innovacion', 16: 'innovacion', 17: 'democracia', 18: 'territorio', 19: 'territorio',
        20: 'defensa',
    },
    'excepciones': {
        'social': [1, 2, 3, 4, 5, 12, 81],
        'familia': [8, 9],
        'educacion': [13, 16],
        'justicia': [37],
        'democracia': [38, 130, 132, 139],
        'seguridad': [41, 42, 64, 148],
        'inmigracion': [147],
        'exterior': [49, 63, 83, 84, 152, 153],
        'energia': [59, 61, 96, 100, 101],
        'fiscalidad': [62, 87, 88],
        'administracion': [65],
        'infraestructuras': [108, 115],
        'defensa': [119],
        'identidad': [133, 134, 135, 136, 138, 149],
        'empleo': [126],
        'territorio': [123],
    },
    'cifras': [
        {'valor': '100.000', 'unidad': 'estacionamientos seguros',
         'texto': 'para el transporte de mercancías por carretera en la red básica de las redes transeuropeas',
         'contexto': 'dotar a la red básica de las redes transeuropeas de 100.000 estacionamientos seguros'},
        {'valor': '20 %', 'unidad': 'del presupuesto europeo de defensa',
         'texto': 'mínimo que destinar al sector naval',
         'contexto': 'Destinar al menos el 20% del presupuesto europeo de defensa al sector naval'},
    ],
    'plazos': [
        {'plazo': '2030', 'texto': 'Garantizar los objetivos del Pilar Social en formación, empleo y pobreza',
         'prueba': 'objetivos en materia de formación y capacidades, empleo y reducción de la pobreza fijados para 2030'},
        {'plazo': '2030', 'texto': 'Cumplir las normas europeas de suministro de combustibles alternativos en la red principal',
         'prueba': 'transporte antes de 2030'},
    ],
    'orden_plazos': ['2030'],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
