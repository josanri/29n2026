"""Extrae el resumen en lectura fácil del programa de Unidas Pinto (Ganemos Pinto) para las municipales del 26 de mayo de 2019 (6 páginas).

Maquetación del PDF (Word, Calibri):
- Página 1 portada, página 2 presentación, páginas 3 a 5 las once medidas principales, página 6 vacía.
- Medida: `Calibri,Bold` 16 pt «Medida N Título.» (a veces «MEDIDA N»); texto en `Calibri` 14 pt.
- Los recuadros de glosario van en el margen derecho (x > 340, 12 pt) y no son medidas.
- La medida 11 reúne seis proyectos con viñeta (Wingdings «» en x = 103): cada uno es un párrafo «– ».

Uso: python scripts/programas/extract_unidas_pinto_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

TITULO = re.compile(r'^\s*medida\s+(\d{1,2})\s+(.*)$', re.I)


def parse(doc):
    medidas, actual = [], None
    for numero in range(3, 6):
        lineas = []
        for b in doc[numero - 1].get_text('dict')['blocks']:
            for l in b.get('lines', []):
                spans = [s for s in l['spans'] if s['text'].strip()]
                texto = ''.join(s['text'] for s in l['spans']).replace('\uf0fc', '').replace('\uf020', '').replace('\xa0', ' ').strip()
                if not spans or not texto or l['bbox'][0] > 340 or spans[0]['size'] < 13.5:
                    continue
                lineas.append((l['bbox'][1], l['bbox'][0], texto, '\uf0fc' in ''.join(s['text'] for s in l['spans']), spans[0]['size']))
        for y, x, texto, vineta, tam in sorted(lineas):
            m = TITULO.match(texto)
            if m and tam >= 15.5:
                actual = {'pagina': numero, 'n': int(m.group(1)), 'titulo': m.group(2).strip().rstrip('.'), 'partes': []}
                medidas.append(actual)
            elif actual is None:
                continue  # encabezado de la página
            elif vineta or not actual['partes']:
                actual['partes'].append([texto])
            else:
                actual['partes'][-1].append(texto)
    assert [m['n'] for m in medidas] == list(range(1, 12)), [m['n'] for m in medidas]
    final = []
    for m in medidas:
        partes = [unir(p) for p in m['partes']]
        if len(partes) > 1:
            partes = [partes[0]] + ['– ' + p for p in partes[1:]]
        final.append({'apartado': 1, 'pagina': m['pagina'], 'titulo': m['titulo'], 'texto': '\n\n'.join(partes)})
    return [{'titulo': 'Las once medidas principales', 'pagina': 3}], final


CFG = {
    'id': 'unidas-pinto', 'partido': 'Unidas Pinto', 'siglas': 'Unidas Pinto',
    'comunidad': 'Comunidad de Madrid', 'color': '#7a3b8f', 'claro': '#eadcf0',
    'programa': 'Programa electoral 2019 (lectura fácil)',
    'subtitulo': 'Resumen en lectura fácil del programa de Unidas Pinto (Ganemos Pinto) para las elecciones municipales de Pinto del 26 de mayo de 2019',
    'elecciones': 'Elecciones municipales · 26 de mayo de 2019',
    'pdf': '/programas/unidas-pinto-lectura-facil-municipal-2019.pdf', 'paginas': 6,
    'fuente': 'https://mivotocuenta.es/wp-content/uploads/2020/11/Unidas-Pinto.pdf',
    'unidad': 'propuesta', 'presentacion': '', 'presentacion_titulo': 'Programa electoral',
    'observaciones': [
        'Es el resumen en lectura fácil del programa de la candidatura, adaptado por el grupo de lectura fácil de la AMP de Pinto (Plena Inclusión Madrid). El programa completo está en la web de Ganemos Pinto y no se ha incorporado.',
        'El PDF procede de Mi voto cuenta, no de la web del partido. Recoge once medidas principales; la medida 11 reúne seis proyectos.',
    ],
    'categorias': {1: 'social'},
    'excepciones': {'administracion': [1], 'territorio': [2, 3, 9], 'infraestructuras': [7], 'identidad': [8], 'empleo': [10]},
    'cifras': [], 'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF del resumen en lectura fácil del programa de Unidas Pinto ({pdf}). Es un resumen, no el programa '
        'completo. Las once medidas principales aparecen numeradas ({n} en total); el título es el de la medida y el texto es el '
        'de la medida entera. En la medida 11 cada proyecto con viñeta es un párrafo que empieza por «– ». Todas forman un solo '
        'bloque. La categoría es la de cada medida, leída una a una. Los colectivos, las palancas y los territorios se detectan con '
        'palabras clave, por eso son una aproximación. El número de página es el del PDF.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
