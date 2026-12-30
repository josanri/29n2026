"""Extrae el programa del Partido Comunista del Pueblo Andaluz (PCPA) para las elecciones andaluzas de 2018 (4 páginas).

Maquetación del PDF (díptico a dos columnas por página, x < 210 y x >= 210):
- Páginas 1 a 3 (columna izquierda): análisis político e introducción (`presentacion`).
- Página 3 (columna derecha) y página 4: tres bloques temáticos con título blanco (`c=0xffffff`, 10-11 pt) sobre fondo verde,
  con párrafos de propuestas concretas y una lista final de 7 viñetas verdes (`•`, `c=0x40ad49`).

Uso: python scripts/programas/extract_pcpa_andalucia_2018.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
from prog_lib import columnas, ejecutar, unir

NO_PROPUESTA = (
    'La clase obrera y el pueblo trabajador andaluz solamente encontrarán su liberación',
    'El capitalismo es incompatible con el respeto',
    'Por tanto, sólo un proyecto de la clase obrera',
    'En definitiva, se trata de contraponerse',
)


def agrupar_por_y(filas):
    grupos = []
    for f in filas:
        if grupos and abs(f['y'] - grupos[-1]['y']) < 2.5 and f['col'] == grupos[-1]['col']:
            grupos[-1]['texto'] = (grupos[-1]['texto'] + ' ' + f['texto']).strip()
        else:
            grupos.append(dict(f))
    return grupos


def parse_presentacion(doc):
    piezas = []
    for num in (1, 2, 3):
        cols = [0, 210] if num < 3 else [0]
        filas = agrupar_por_y(columnas(doc[num - 1], cols))
        for f in filas:
            if num == 3 and f['col'] == 1:
                continue
            if f['tamano'] >= 14 or f['color'] in (0x636466, 0xFFFFFF):
                continue
            if f['texto'] == 'L':
                piezas.append('Los')
                continue
            if num == 1 and f['texto'].startswith('os capitalistas') and piezas and piezas[-1] == 'Los':
                piezas[-1] = 'Los ' + f['texto'][3:]
            else:
                piezas.append(f['texto'])
    return unir(piezas)


def parse(doc):
    apartados = []
    puntos = []
    bloque_actual = None
    en_cuerpo = False
    parrafos = []
    y_prev = None
    col_prev = None

    def flush_parrafo():
        if parrafos:
            txt = unir(parrafos)
            parrafos.clear()
            if len(txt) > 25 and not any(txt.startswith(pref) for pref in NO_PROPUESTA):
                # Quitar encabezados introductorios terminados en «:» si abren una propuesta concreta
                if txt.startswith('Propugnamos un modelo de crecimiento sostenible'):
                    txt = re.sub(r'^.*?naturaleza:\s*', '', txt)
                puntos.append({'apartado': len(apartados), 'pagina': bloque_actual['pagina'], 'piezas': [txt]})

    for num in (3, 4):
        filas = agrupar_por_y(columnas(doc[num - 1], [0, 210]))
        for f in filas:
            if num == 3 and f['col'] == 0:
                continue
            t = f['texto']
            if f['color'] == 0xFFFFFF and f['tamano'] >= 9.5:
                flush_parrafo()
                if bloque_actual and y_prev is not None and f['y'] - y_prev < 15 and f['col'] == col_prev:
                    bloque_actual['titulo'] += ' ' + t
                else:
                    bloque_actual = {'titulo': t, 'pagina': num}
                    apartados.append(bloque_actual)
                en_cuerpo = True
                y_prev, col_prev = f['y'], f['col']
                continue
            if not en_cuerpo:
                continue
            if t.startswith('•'):
                flush_parrafo()
                parrafos.append(t.lstrip('• ').strip())
                y_prev, col_prev = f['y'], f['col']
                continue
            if f['color'] == 0x40AD49 and 'Blk' in f['fuente']:
                # Viñeta verde
                if not parrafos:
                    parrafos.append(t)
                else:
                    parrafos.append(t)
                y_prev, col_prev = f['y'], f['col']
                continue
            # Párrafo normal: salto > 15 pt entre líneas empieza un nuevo párrafo
            if y_prev is not None and f['col'] == col_prev and f['y'] - y_prev > 14:
                flush_parrafo()
            elif y_prev is not None and f['col'] != col_prev and parrafos and parrafos[-1].endswith(('…', '.')):
                flush_parrafo()
            parrafos.append(t)
            y_prev, col_prev = f['y'], f['col']
    flush_parrafo()
    return apartados, puntos


CFG = {
    'id': 'pcpa', 'partido': 'Partido Comunista del Pueblo Andaluz', 'siglas': 'PCPA',
    'comunidad': 'Andalucía', 'color': '#dc2626', 'claro': '#fee2e2',
    'programa': 'Comunistas, la fuerza de la clase obrera andaluza',
    'subtitulo': 'Programa electoral del Partido Comunista del Pueblo Andaluz (PCPA) para las elecciones al Parlamento de Andalucía del 2 de diciembre de 2018',
    'elecciones': 'Elecciones al Parlamento de Andalucía · 2 de diciembre de 2018',
    'pdf': '/programas/pcpa-programa-andalucia-2018.pdf', 'paginas': 4, 'fecha': '2018-12-01',
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/Andalucia/2018/PCPA.pdf',
    'fuenteNoOficial': True,
    'unidad': 'propuesta', 'presentacion': parse_presentacion,
    'presentacion_titulo': 'Comunistas, la fuerza de la clase obrera andaluza',
    'observaciones': [
        'El PDF procede de la Biblioteca de Programas Electorales de la Generalitat Valenciana, no de la web del partido.',
        'Las páginas 1 a 3 recogen la presentación política; la parte programática ocupa los tres bloques de la segunda mitad del documento.',
    ],
    'retoques_titulos': {},
    'categorias': {1: 'empleo', 2: 'energia', 3: 'exterior'},
    'excepciones': {
        'rural': [2, 3, 6],
        'social': [4, 10, 11],
        'democracia': [5],
        'justicia': [7, 14],
        'identidad': [9, 13],
        'vivienda': [12],
        'educacion': [13],
    },
    'cifras': [
        {'valor': '12 meses', 'unidad': 'subsidio agrario',
         'texto': 'duración de 12 meses del cobro del subsidio agrario y renta agraria igual al SMI',
         'contexto': '12 meses de duración del cobro del subsidio agrario'},
        {'valor': '4 meses', 'unidad': 'PFEA / PER especial',
         'texto': 'Plan de Fomento del Empleo Agrario (PFEA) especial de 4 meses para el campo andaluz',
         'contexto': 'especial de 4 meses'},
    ],
    'plazos': [], 'orden_plazos': [],
    'deroga': {'Derogación de la legislación especial represiva': 'Legislación especial represiva'},
}

NOTA = ('El texto se extrae del PDF del programa del PCPA para Andalucía 2018 ({pdf}). Los ejes programáticos de las páginas 3 y 4 '
        'se dividen en bloques y cada párrafo o viñeta de propuesta cuenta como una propuesta ({n} en total). La introducción política '
        'inicial figura en la presentación. Los colectivos, las palancas y los territorios se detectan con palabras clave. '
        'El número de página es el del PDF.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA.replace('{pdf}', CFG['pdf']).replace('{n}', str(len(datos['medidas'])))
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
