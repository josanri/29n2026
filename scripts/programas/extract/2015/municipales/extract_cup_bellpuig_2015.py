"""Extrae el programa político de la CUP Bellpuig 2015-2019 (27 páginas, en catalán).

Maquetación del PDF (InDesign, Helvetica Neue LT Std):
- Cada página del PDF es un pliego de dos páginas (1191 pt de ancho; la mitad derecha empieza en x = 595). La portada
  y la contraportada son páginas sueltas. La página 1 contiene texto de relleno (latín) que no se lee.
- Las páginas 5 y 6 resumen las «idees principals»; el detalle está en las páginas 11 a 26 y es lo que se extrae,
  con el código ético de la página 8.
- Eje: página de portada «FEM …!» (páginas 10, 14, 16, 19 y 21); sus páginas de detalle siguen hasta la portada siguiente.
- Propuesta: línea que empieza por «-» (a veces con tabulaciones al final de línea); las líneas siguientes, a 14 pt, la continúan.
  Los párrafos sin guion y los subtítulos en negrita no son propuestas.

Uso: python scripts/programas/extract_cup_bellpuig_2015.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
from prog_lib import ejecutar, unir, titulo_y_texto

APARTADOS = [
    {'titulo': 'Principis d’acció política', 'pagina': 8, 'paginas': (8, 8)},
    {'titulo': 'Educació i lleure', 'pagina': 11, 'paginas': (11, 13)},
    {'titulo': 'Cultura', 'pagina': 15, 'paginas': (15, 15)},
    {'titulo': 'Cohesió social', 'pagina': 17, 'paginas': (17, 18)},
    {'titulo': 'Economia social', 'pagina': 20, 'paginas': (20, 20)},
    {'titulo': 'Vila i territori', 'pagina': 22, 'paginas': (22, 26)},
]
CATEGORIA_PAGINA = {22: 'vivienda', 23: 'infraestructuras', 24: 'energia', 25: 'rural', 26: 'rural'}
GUION = re.compile(r'^\s*-\s*')


def parse(doc):
    puntos = []
    for i, a in enumerate(APARTADOS, 1):
        for numero in range(a['paginas'][0], a['paginas'][1] + 1):
            filas = []
            for b in doc[numero - 1].get_text('dict')['blocks']:
                for l in b.get('lines', []):
                    texto = ''.join(s['text'] for s in l['spans']).replace('\t', '').replace('\xa0', ' ').strip()
                    if not texto or l['bbox'][1] > 795 or l['bbox'][1] < 60 and numero > 1:
                        continue
                    filas.append({'mitad': 0 if l['bbox'][0] < 595 else 1, 'x': l['bbox'][0], 'y': l['bbox'][1], 'texto': texto,
                                  'tam': round(l['spans'][0]['size']), 'negrita': 'Bold' in l['spans'][0]['font']})
            filas.sort(key=lambda f: (f['mitad'], f['y']))
            cur, previa = None, None
            for f in filas:
                nueva_mitad = previa is None or f['mitad'] != previa['mitad']
                if f['tam'] >= 14:
                    cur = None
                elif GUION.match(f['texto']):
                    cur = {'apartado': i, 'pagina': numero, 'piezas': [GUION.sub('', f['texto'])]}
                    puntos.append(cur)
                elif cur is not None and not nueva_mitad and f['y'] - previa['y'] < 20:
                    cur['piezas'].append(f['texto'])
                else:
                    cur = None
                previa = f
    CFG['excepciones'] = {}
    final = []
    for n, p in enumerate(puntos, 1):
        completo = unir(p['piezas'])
        m = re.match(r'^(.{3,140}?):\s+(.*)$', completo, re.S)
        titulo, sigue = (m.group(1), m.group(2)) if m else titulo_y_texto(completo)
        titulo = titulo.rstrip(' .:')
        if len(titulo) > 125:
            titulo = titulo[:122].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
            sigue = completo
        final.append({'apartado': p['apartado'], 'pagina': p['pagina'], 'titulo': titulo, 'texto': sigue})
        if p['apartado'] == 6:
            CFG['excepciones'].setdefault(CATEGORIA_PAGINA[p['pagina']], []).append(n)
    return [{'titulo': a['titulo'], 'pagina': a['pagina']} for a in APARTADOS], final


CFG = {
    'id': 'cup-bellpuig', 'partido': 'CUP Bellpuig', 'siglas': 'CUP Bellpuig',
    'comunidad': 'Cataluña', 'color': '#e8c600', 'claro': '#fbf2b5',
    'programa': 'Programa polític 2015-2019',
    'subtitulo': 'Programa político de la CUP Bellpuig para las elecciones municipales del 24 de mayo de 2015',
    'elecciones': 'Elecciones municipales · 24 de mayo de 2015',
    'pdf': '/programas/cup-bellpuig-programa-municipal-2015.pdf', 'paginas': 27,
    'fuente': 'https://bellpuig.cup.cat/sites/default/files/programa-interactiu.pdf',
    'unidad': 'propuesta', 'presentacion': '', 'presentacion_titulo': 'Programa electoral',
    'observaciones': [
        'Programa de la candidatura CUP Bellpuig al Ayuntamiento de Bellpuig, en catalán. Se publica en el idioma original; falta la traducción al castellano.',
        'El programa no numera sus propuestas: cada punto con guion es una propuesta. Se recogen las páginas de detalle y el código ético; el resumen de «idees principals» repite lo mismo y no se cuenta dos veces.',
    ],
    'categorias': {1: 'democracia', 2: 'educacion', 3: 'identidad', 4: 'social', 5: 'empleo', 6: 'territorio'},
    'excepciones': {},
    'cifras': [], 'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF del programa de la CUP Bellpuig ({pdf}), en catalán. El programa no numera sus propuestas: aquí '
        'cada punto con guion es una propuesta y se numeran por su orden ({n} en total). El título es su primera frase. Los bloques '
        'son los cinco ejes del programa más los principios de acción política, y la categoría es la de cada propuesta (en «Vila i '
        'territori», la de su apartado). Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son '
        'una aproximación. El número de página es el del PDF, que agrupa dos páginas del programa en cada una.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
