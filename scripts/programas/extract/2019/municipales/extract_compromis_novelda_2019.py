"""Extrae el programa de Compromís per Novelda para las elecciones municipales del 26 de mayo de 2019 (49 páginas).

Maquetación del PDF (Word, Arial):
- Página 1 portada, página 2 índice (11 apartados), páginas 3 a 49 cuerpo.
- Apartado: `Arial-BoldMT` 14 pt (puede ocupar dos líneas y seguir en la página siguiente).
- Subapartado y párrafo de introducción: `Arial-BoldMT` 12 pt. No son medidas.
- Medida: viñeta «●» (`ArialMT` 11 pt, x = 85) y su texto sangrado (x = 106), con frases sueltas en negrita de 11 pt.
- Los puntos de segundo nivel «•» (`SymbolMT`) pertenecen a la medida que los anuncia: son párrafos de ella que empiezan por «– ».

Uso: python scripts/programas/extract_compromis_novelda_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

APARTADOS_INDICE = 11
BOLOS = ('●', '•', '')


def lineas_pagina(pagina):
    """Líneas de la página con su x, y, fuente, tamaño y texto, en orden de lectura."""
    resultado = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = sorted(l['spans'], key=lambda s: s['bbox'][0])
            texto = ''.join(s['text'] for s in spans).replace('\xa0', ' ')
            if not texto.strip():
                continue
            resultado.append({'x': l['bbox'][0], 'y': l['bbox'][1], 'texto': texto.strip(), 'fuente': spans[0]['font'],
                              'tam': round(spans[0]['size'], 1), 'color': spans[0]['color']})
    return sorted(resultado, key=lambda f: (round(f['y']), f['x']))


def parse(doc):
    apartados, puntos = [], []
    sub = False
    actual = None  # medida en construcción: {'apartado', 'pagina', 'piezas': [..]}

    def cerrar():
        nonlocal actual
        if actual and actual['piezas']:
            puntos.append(actual)
        actual = None

    for numero in range(3, len(doc) + 1):
        ls = lineas_pagina(doc[numero - 1])
        titulo_pag = []
        for l in ls:
            if l['tam'] == 14.0 and l['fuente'] == 'Arial-BoldMT' and l['y'] < 130:
                titulo_pag.append(l['texto'])
        if titulo_pag:
            titulo = ' '.join(titulo_pag)
            if not apartados or apartados[-1]['titulo'] != titulo:
                cerrar()
                apartados.append({'titulo': titulo, 'pagina': numero})
        for k, l in enumerate(ls):
            t, x, y = l['texto'], l['x'], l['y']
            if y > 770 or re.fullmatch(r'\d{1,2}', t) or (l['tam'] == 14.0 and l['fuente'] == 'Arial-BoldMT'):
                continue
            if t[0] in '●•-' and (len(t) == 1 or t[1] == ' '):
                nuevo = t[0]
                resto = t[1:].strip()
                sigue_titulo = any(m['tam'] == 12.0 and abs(m['y'] - y) < 5 and m is not l for m in ls[k + 1:k + 3])
                if nuevo == '●':
                    cerrar()
                    sub = bool(sigue_titulo and not resto)
                    if not sub:
                        actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [resto] if resto else []}
                elif sub and x < 130:
                    cerrar()
                    actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [resto] if resto else []}
                elif actual is not None:
                    actual['piezas'].append('\n\n– ' + resto if resto else '\n\n– ')
                continue
            if l['tam'] == 12.0:
                cerrar()  # subapartado o introducción
                continue
            if actual is None:
                continue
            if x < 100 and not t.startswith('–'):
                cerrar()
                continue
            actual['piezas'].append(t)
    cerrar()
    final = []
    for p in puntos:
        partes = juntar(p['piezas'])
        titulo, sigue = titulo_y_texto(partes[0])
        titulo = titulo.rstrip(' .:')
        if len(titulo) > 125:
            titulo = titulo[:122].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
            sigue = partes[0]
        texto = '\n\n'.join([x for x in [sigue] + partes[1:] if x])
        final.append({'apartado': p['apartado'], 'pagina': p['pagina'], 'titulo': titulo, 'texto': texto})
    return apartados, final


def juntar(piezas):
    partes, actual = [], []
    for p in piezas:
        if p.startswith('\n\n– '):
            if actual:
                partes.append(unir(actual))
            actual = [p[4:]]
        else:
            actual.append(p)
    if actual:
        partes.append(unir(actual))
    return partes


CFG = {
    'id': 'compromis-novelda', 'partido': 'Compromís per Novelda', 'siglas': 'Compromís Novelda',
    'comunidad': 'Comunidad Valenciana', 'color': '#f0861e', 'claro': '#fbe1c7',
    'programa': 'Programa electoral 2019',
    'subtitulo': 'Programa de Compromís per Novelda para las elecciones municipales de Novelda del 26 de mayo de 2019',
    'elecciones': 'Elecciones municipales · 26 de mayo de 2019',
    'pdf': '/programas/compromis-novelda-programa-municipal-2019.pdf', 'paginas': 49, 'fecha': '2019-05-09',
    'fuente': 'https://novelda.compromis.net/files/2019/05/Programa-electoral-Comprom%C3%ADs-2019_cast.pdf',
    'unidad': 'propuesta', 'presentacion': '', 'presentacion_titulo': 'Programa electoral',
    'observaciones': [
        'Programa de la candidatura de Compromís al Ayuntamiento de Novelda (versión en castellano).',
        'El programa no numera sus propuestas: cada viñeta de primer nivel es una propuesta, y los puntos de segundo nivel forman parte de la propuesta que los anuncia.',
    ],
    'categorias': {1: 'identidad', 2: 'empleo', 3: 'educacion', 4: 'social', 5: 'administracion', 6: 'social',
                   7: 'infraestructuras', 8: 'energia', 9: 'democracia', 10: 'social', 11: 'territorio'},
    'excepciones': {
        'fiscalidad': [42, 44, 52, 102, 103, 106, 107, 163],
        'rural': list(range(67, 76)),
        'sanidad': [91, 225],
        'seguridad': [139, 140, 141, 142, 143, 144],
        'energia': [125, 126, 127, 128, 129, 133, 134, 135, 136, 137, 138],
        'vivienda': [105, 215, 219, 247, 248, 249],
        'empleo': [45, 49, 124, 145, 146, 147, 211, 220],
        'inmigracion': [199, 200, 201],
        'familia': [221, 222],
        'educacion': [224, 223],
        'democracia': [104, 123],
        'infraestructuras': [130, 131, 132, 234, 240, 242, 243, 245, 246],
    },
    'cifras': [
        {'valor': '50 %', 'unidad': 'ahorro energético reinvertido',
         'texto': 'el 50 % del ahorro energético se reinvierte en eficiencia y el otro 50 % se destina al AMPA',
         'contexto': 'el 50% del ahorro energético se reinvierta en eficiencia'},
    ],
    'plazos': [
        {'prueba': 'La finalización del Órgano de Piedra debe ser un objetivo para este mandato',
         'plazo': 'Este mandato', 'texto': 'Finalizar el Órgano de Piedra'},
    ],
    'orden_plazos': ['Este mandato'],
    'deroga': {},
}

NOTA = ('El texto se extrae del PDF del programa de Compromís per Novelda ({pdf}; la fecha es la de creación del archivo), '
        'en su versión en castellano. El programa no numera sus propuestas: aquí cada viñeta de primer nivel es una propuesta '
        'y se numeran por su orden ({n} en total); los puntos de segundo nivel forman parte de la propuesta que los anuncia, '
        'salvo cuando la viñeta de primer nivel es solo un subtítulo: entonces cada punto es una propuesta. El título es su '
        'primera frase. Los bloques son los once apartados del índice y la categoría es la de cada propuesta, leída una a una. '
        'Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. El número '
        'de página es el del PDF.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
