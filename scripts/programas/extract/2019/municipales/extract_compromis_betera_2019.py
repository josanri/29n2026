"""Extrae el programa de Compromís per Bétera para las elecciones municipales del 26 de mayo de 2019 (24 páginas).

Maquetación del PDF (apaisado, bilingüe valenciano / castellano, `Univers Condensed`):
- Páginas 1 a 4: portada, índice, carta de la alcaldesa en valenciano y en castellano. Cuerpo: páginas 5 a 24.
- Cada página lleva la versión en valenciano (`Univers-Condensed`, 10,7 pt) y la versión en castellano
  (`Univers-CondensedLight`, 11 pt) en dos columnas. El extractor lee solo la versión en castellano.
- Apartado: titular en castellano `Univers-Condensed` 15 pt «continuamos mejorando en …» (puede ocupar dos líneas).
  Un apartado puede seguir en la página siguiente sin titular.
- Propuesta: viñeta «•» y su texto en `Univers-CondensedLight` 11 pt; las líneas siguientes van sangradas.

Uso: python scripts/programas/extract_compromis_betera_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

CUERPO_DESDE = 5


def lineas_pagina(pagina):
    """Líneas de la página en castellano (cuerpo) y titulares de 15 pt, con x, y y texto."""
    cuerpo, titulares = [], []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = sorted(l['spans'], key=lambda s: s['bbox'][0])
            texto = ''.join(s['text'] for s in spans).replace('\xa0', ' ')
            if not texto.strip():
                continue
            y, x = l['bbox'][1], l['bbox'][0]
            if y > 380:
                continue  # número de página y firmas
            fuentes = {(s['font'], round(s['size'], 1)) for s in spans if s['text'].strip()}
            if any(f.endswith('Condensed') and t == 15.0 for f, t in fuentes) and not texto.lstrip().startswith('•'):
                titulares.append({'x': x, 'y': y, 'texto': texto.strip()})
            elif any(f.endswith('CondensedLight') and 10.5 <= t <= 11.2 for f, t in fuentes):
                cuerpo.append({'x': x, 'y': y, 'texto': texto.strip()})
    return sorted(cuerpo, key=lambda f: (round(f['x'] / 120), f['y'])), titulares


def parse(doc):
    apartados, puntos = [], []
    actual = None

    def cerrar():
        nonlocal actual
        if actual and actual['piezas']:
            puntos.append(actual)
        actual = None

    for numero in range(CUERPO_DESDE, len(doc) + 1):
        cuerpo, titulares = lineas_pagina(doc[numero - 1])
        if titulares:
            titulo = unir([t['texto'] for t in sorted(titulares, key=lambda t: t['y'])])
            titulo = re.sub(r'^continuamos mejorando (en )?', '', titulo, flags=re.I).strip() or titulo
            if not apartados or apartados[-1]['titulo'] != titulo:
                cerrar()
                apartados.append({'titulo': titulo, 'pagina': numero})
        for l in cuerpo:
            t = l['texto']
            if t.startswith('•'):
                cerrar()
                resto = t[1:].strip()
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [resto] if resto else []}
            elif actual is not None:
                actual['piezas'].append(t)
            else:
                # texto suelto sin viñeta: cada bloque suelto es una propuesta
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [t]}
    cerrar()
    final = []
    for p in puntos:
        completo = unir(p['piezas'])
        titulo, sigue = titulo_y_texto(completo)
        titulo = titulo.rstrip(' .:')
        if len(titulo) > 125:
            titulo = titulo[:122].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
            sigue = completo
        final.append({'apartado': p['apartado'], 'pagina': p['pagina'], 'titulo': titulo, 'texto': sigue})
    return apartados, final


CFG = {
    'id': 'compromis-betera', 'partido': 'Compromís per Bétera', 'siglas': 'Compromís Bétera',
    'comunidad': 'Comunidad Valenciana', 'color': '#f0861e', 'claro': '#fbe1c7',
    'programa': 'Programa electoral 2019',
    'subtitulo': 'Continuamos mejorando: programa de Compromís per Bétera para las elecciones municipales del 26 de mayo de 2019',
    'elecciones': 'Elecciones municipales · 26 de mayo de 2019',
    'pdf': '/programas/compromis-betera-programa-municipal-2019.pdf', 'paginas': 24, 'fecha': '2019-05-01',
    'fuente': 'https://betera.compromis.net/files/2019/05/ProgramaCompromisBetera2019.pdf',
    'unidad': 'propuesta', 'presentacion': '', 'presentacion_titulo': 'Programa electoral',
    'observaciones': [
        'Programa de la candidatura de Compromís al Ayuntamiento de Bétera. El documento es bilingüe (valenciano y castellano); se recogen las propuestas de la versión en castellano.',
        'El programa no numera sus propuestas: cada viñeta es una propuesta.',
    ],
    'categorias': {1: 'democracia', 2: 'educacion', 3: 'administracion', 4: 'social', 5: 'sanidad', 6: 'identidad',
                   7: 'identidad', 8: 'social', 9: 'social', 10: 'social', 11: 'empleo', 12: 'empleo', 13: 'fiscalidad',
                   14: 'territorio', 15: 'infraestructuras', 16: 'rural', 17: 'energia', 18: 'territorio'},
    'excepciones': {
        'territorio': [8, 68, 69],
        'inmigracion': [16],
        'infraestructuras': [10, 47, 73],
        'educacion': [63],
        'administracion': [55],
        'social': [38],
    },
    'cifras': [
        {'valor': '1.800', 'unidad': 'alumnos',
         'texto': 'Escuela Oficial de Idiomas para 1.800 alumnos',
         'contexto': 'Escuela Oficial de Idiomas para 1800 alumnos'},
    ],
    'plazos': [
        {'prueba': 'A partir de 2020 y durante al menos los últimos 3 años de legislatura', 'plazo': 'Desde 2020',
         'texto': 'Plan de inversiones en la zona sur'},
    ],
    'orden_plazos': ['Desde 2020'],
    'deroga': {},
}

NOTA = ('El texto se extrae del PDF del programa de Compromís per Bétera ({pdf}; la fecha es la de creación del archivo). '
        'El documento es bilingüe y se lee la versión en castellano. El programa no numera sus propuestas: aquí cada viñeta '
        'es una propuesta y se numeran por su orden ({n} en total). El título es su primera frase. Los bloques son los apartados '
        'del índice y la categoría es la de cada propuesta, leída una a una. Los colectivos, las palancas y los territorios se '
        'detectan con palabras clave, por eso son una aproximación. El número de página es el del PDF.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
