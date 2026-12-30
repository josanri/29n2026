"""Extrae el programa de PRUNE para las elecciones municipales de Algeciras del 26 de mayo de 2019 (6 páginas).

Maquetación del PDF (Word, Times New Roman 12 pt):
- Página 1 portada, página 2 introducción, páginas 2 a 6 los doce puntos del programa.
- Punto: título `TimesNewRomanPS-BoldMT` «N.º Título.» (el 12 va en la fuente normal) y párrafos de `TimesNewRomanPSMT`.
- Las líneas de un párrafo distan unos 19 pt; un hueco mayor de 25 pt separa los párrafos.
- Cada punto es una propuesta. El programa no tiene más niveles, así que forma un solo apartado.

Uso: python scripts/programas/extract_prune_algeciras_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

TITULO = re.compile(r'^\s*(\d{1,2})\.º\s+(.*)$')


def parse(doc):
    puntos = []
    actual = None
    previa = None  # (pagina, y) de la línea anterior
    for numero in range(2, len(doc) + 1):
        lineas = []
        for b in doc[numero - 1].get_text('dict')['blocks']:
            for l in b.get('lines', []):
                texto = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
                if texto:
                    lineas.append((l['bbox'][1], texto))
        for y, texto in sorted(lineas):
            m = TITULO.match(texto)
            if m:
                actual = {'apartado': 1, 'pagina': numero, 'titulo': m.group(2).strip().rstrip('.'), 'parrafos': [[]]}
                puntos.append(actual)
            elif actual is not None:
                nuevo = False
                if previa and previa[0] == numero:
                    nuevo = y - previa[1] > 25
                elif previa:
                    ultima = actual['parrafos'][-1]
                    nuevo = bool(ultima) and ultima[-1].rstrip().endswith(('.', ':'))
                if nuevo and actual['parrafos'][-1]:
                    actual['parrafos'].append([])
                actual['parrafos'][-1].append(texto)
            previa = (numero, y)
    final = []
    for p in puntos:
        parrafos = [unir(x) for x in p['parrafos'] if x]
        final.append({'apartado': 1, 'pagina': p['pagina'], 'titulo': p['titulo'], 'texto': '\n\n'.join(parrafos)})
    assert len(final) == 12, len(final)
    return [{'titulo': 'Los doce puntos del programa', 'pagina': 2}], final


CFG = {
    'id': 'prune-algeciras', 'partido': 'PRUNE Algeciras', 'siglas': 'PRUNE',
    'comunidad': 'Andalucía', 'color': '#6b4c9a', 'claro': '#e6dff0',
    'programa': 'Programa electoral 2019',
    'subtitulo': 'Programa del Partido Renacimiento y Unión de Europa (PRUNE) para las elecciones municipales de Algeciras del 26 de mayo de 2019',
    'elecciones': 'Elecciones municipales · 26 de mayo de 2019',
    'pdf': '/programas/prune-algeciras-programa-municipal-2019.pdf', 'paginas': 6,
    'fuente': 'https://www.newtral.es/wp-content/uploads/2019/05/programa-electoral-Ageciras-2019.pdf',
    'unidad': 'propuesta', 'presentacion': '', 'presentacion_titulo': 'Programa electoral',
    'observaciones': [
        'Programa de la candidatura de PRUNE al Ayuntamiento de Algeciras. El PDF procede de la web de Newtral, no de la del partido: no se ha encontrado una fuente oficial.',
        'El programa tiene doce puntos fundamentales; cada punto es una propuesta y se publica entero.',
    ],
    'categorias': {1: 'social'},
    'excepciones': {'empleo': [1, 2, 4], 'identidad': [7], 'territorio': [9], 'vivienda': [10]},
    'cifras': [], 'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF del programa de PRUNE para Algeciras ({pdf}), publicado por Newtral. El programa tiene doce '
        'puntos numerados y cada uno es una propuesta ({n} en total); el título es el del punto y el texto es el del punto entero, '
        'con sus subapartados. Todos forman un solo bloque. La categoría es la de cada punto, leído uno a uno. Los colectivos, '
        'las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. El número de página es el del PDF.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
