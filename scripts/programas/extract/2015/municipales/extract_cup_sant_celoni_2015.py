"""Extrae el programa político completo de la CUP–PC de Sant Celoni para las municipales del 24 de mayo de 2015 (36 páginas, en catalán).

Maquetación del PDF (Word, Trebuchet MS 12 pt):
- Página 1: índice de seis ejes. Cuerpo: «EIX N. TÍTULO» en negrita y mayúsculas; después apartados «N.N Título» (negrita).
- Propuesta: viñeta de primer nivel (marcador «-» o «•» en x ≤ 108; el texto va en x = 121) con un avance en negrita
  «Título: texto». Las viñetas de segundo nivel («o», «-» o «•» más a la derecha) son párrafos de la propuesta, «– ».
- Los párrafos sueltos al margen (x = 85) son introducción del apartado y no son propuestas.

Uso: python scripts/programas/extract_cup_sant_celoni_2015.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

EIX = re.compile(r'^EIX\s+(\d)\.\s*(.*)$')
SECCION = re.compile(r'^\d+\.\d+\s*$')
MARCAS = ('-', '•', '–')


def lineas(doc):
    resultado = []
    for numero in range(1, len(doc) + 1):
        filas = []
        for b in doc[numero - 1].get_text('dict')['blocks']:
            for l in b.get('lines', []):
                spans = [s for s in l['spans'] if s['text'].strip()]
                texto = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
                if not spans or not texto or l['bbox'][1] > 770 or (numero > 1 and l['bbox'][1] < 60):
                    continue
                filas.append({'p': numero, 'x': l['bbox'][0], 'y': l['bbox'][1], 'texto': texto,
                              'negrita': 'Bold' in spans[0]['font'], 'primero': spans[0]['text'].strip()})
        resultado.extend(sorted(filas, key=lambda f: f['y']))
    return resultado


ROMANO = re.compile(r'^[ivx]+\.$')


def parse(doc):
    apartados, puntos, cur = [], [], None
    for f in lineas(doc):
        t, x = f['texto'], f['x']
        m = EIX.match(t) if f['negrita'] else None
        if m:
            cur = None
            apartados.append({'titulo': m.group(2).strip(), 'pagina': f['p']})
            continue
        if not apartados:
            continue
        if f['negrita'] and (SECCION.match(t) or re.match(r'^\d+\.\d+(\.\d+)?\s+\S', t)):
            cur = None
            continue
        primero = f['primero']
        if ROMANO.match(t) and x < 100:
            cur = {'apartado': len(apartados), 'pagina': f['p'], 'tipo': 'romano', 'partes': [[]]}
            puntos.append(cur)
            continue
        if len(primero) == 1 and primero in MARCAS and t[0] == primero:
            resto = t[1:].strip()
            if cur is not None and cur['tipo'] == 'romano' and x < 190:
                cur['partes'].append([resto] if resto else [])
            elif x <= 108:
                cur = {'apartado': len(apartados), 'pagina': f['p'], 'tipo': 'vineta', 'partes': [[resto] if resto else []]}
                puntos.append(cur)
            elif cur is not None:
                cur['partes'].append([resto] if resto else [])
            continue
        if len(primero) == 1 and primero == 'o' and cur is not None and x > 130:
            cur['partes'].append([t[1:].strip()])
            continue
        if cur is None:
            continue
        if cur['tipo'] == 'vineta' and x < 100:
            cur = None  # párrafo de introducción al margen
        else:
            cur['partes'][-1].append(t)
    final = []
    for p in puntos:
        partes = [unir(x) for x in p['partes'] if x]
        if not partes:
            continue
        cuerpo = partes[0]
        m = re.match(r'^(.{3,140}?):\s+(.*)$', cuerpo, re.S)
        if m:
            titulo, resto = m.group(1), m.group(2)
        else:
            titulo, resto = titulo_y_texto(cuerpo)
            titulo = titulo.rstrip(' .:')
            if len(titulo) > 125:
                titulo = titulo[:122].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
                resto = cuerpo
        textos = [resto] + ['– ' + x for x in partes[1:]]
        final.append({'apartado': p['apartado'], 'pagina': p['pagina'], 'titulo': titulo, 'texto': '\n\n'.join(x for x in textos if x)})
    return apartados, final


CFG = {
    'id': 'cup-sant-celoni', 'partido': 'CUP–PC Sant Celoni', 'siglas': 'CUP–PC',
    'comunidad': 'Cataluña', 'color': '#e8c600', 'claro': '#fbf2b5',
    'programa': 'Programa polític sencer 2015',
    'subtitulo': 'Programa polític sencer de la CUP–Poble Cavall de Sant Celoni para las elecciones municipales del 24 de mayo de 2015',
    'elecciones': 'Elecciones municipales · 24 de mayo de 2015',
    'pdf': '/programas/cup-sant-celoni-programa-municipal-2015.pdf', 'paginas': 36,
    'fuente': 'https://santceloni.cup.cat/sites/default/files/programa_complet_cup-pc_2015_sant_celoni.pdf',
    'unidad': 'propuesta', 'presentacion': '', 'presentacion_titulo': 'Programa electoral',
    'observaciones': [
        'Programa de la candidatura CUP–PC al Ayuntamiento de Sant Celoni, en catalán. Se publica en el idioma original; falta la traducción al castellano.',
        'El programa no numera sus propuestas: cada viñeta de primer nivel (o cada punto «i., ii.…») es una propuesta y sus subviñetas forman parte de ella.',
        'Los apartados escritos solo en prosa, sin viñetas (parte de vivienda, sanidad, medio ambiente y movilidad), no se han troceado en propuestas y no figuran.',
    ],
    'categorias': {1: 'democracia', 2: 'social', 3: 'empleo', 4: 'territorio', 5: 'identidad', 6: 'territorio'},
    'excepciones': {
        'administracion': list(range(15, 23)),
        'vivienda': list(range(23, 33)),
        'educacion': list(range(33, 49)),
        'seguridad': [49, 50],
        'rural': [63, 64],
        'innovacion': [65, 66, 67],
        'infraestructuras': [68, 69],
        'fiscalidad': list(range(74, 79)),
        'social': [89],
    },
    'cifras': [], 'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF del programa de la CUP–PC de Sant Celoni ({pdf}), en catalán. El programa no numera sus '
        'propuestas: aquí cada viñeta de primer nivel es una propuesta y se numeran por su orden ({n} en total); las subviñetas '
        'forman parte de la propuesta que las anuncia. El título es el avance en negrita de la viñeta, o su primera frase. Los '
        'bloques son los seis ejes del índice y la categoría es la de cada propuesta. Los colectivos, las palancas y los '
        'territorios se detectan con palabras clave, por eso son una aproximación. El número de página es el del PDF.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
