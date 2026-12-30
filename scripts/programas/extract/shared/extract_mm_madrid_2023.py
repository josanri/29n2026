"""Extrae el resumen en lectura fácil del programa de Más Madrid para las elecciones a la Comunidad de Madrid del 28 de mayo de 2023 (29 páginas).

Maquetación del PDF (Lucida Sans):
- Páginas 1 a 8: portada, créditos, índice e ideas principales; las propuestas empiezan en la página 9.
- Área: `GillSansMT-Bold` 16 pt («Nuestras propuestas para …»), a veces en dos líneas. Tema: `LucidaSans` 14 pt. El bloque es el tema si lo hay.
- Texto en `LucidaSans` 12 pt en x = 85. Cada párrafo (salto vertical mayor de 30 pt) o viñeta es un candidato a propuesta.
- Los párrafos que explican una palabra («Una persona transexual es …») no llevan verbo de compromiso y se descartan.
- Pie (y > 770) y número de página (x > 480) se omiten.

Uso: python scripts/programas/extract_mm_madrid_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

PRIMERA = 9
COMPROMISO = re.compile(r'\b(\w+remos|\w+ré|queremos|vamos|proponemos|será|serán|podrá|podrán|tendrán|habrá|exigimos|pedimos)\b', re.I)


def lineas(pagina):
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = [s for s in l['spans'] if s['text'].strip()]
            texto = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
            if spans and texto and 60 < l['bbox'][1] < 770 and l['bbox'][0] < 480:
                yield l['bbox'][1], l['bbox'][0], texto, spans[0]['font'], spans[0]['size']


def titulo_area(texto):
    texto = re.sub(r'^Nuestras propuestas (para|sobre)\s+', '', texto, flags=re.I)
    texto = re.sub(r'^proteger el\s+', '', texto, flags=re.I)
    return texto[:1].upper() + texto[1:]


def parse(doc):
    bloques = []  # {'titulo','pagina','parrafos':[{'pagina','piezas'}]}
    area, actual, previo = None, None, None
    ultimo_titulo = None  # (nivel, y, pagina)
    for numero in range(PRIMERA, len(doc) + 1):
        for y, x, texto, fuente, tam in sorted(lineas(doc[numero - 1])):
            if 'Bold' in fuente and tam >= 15.5:
                if ultimo_titulo and ultimo_titulo[0] == 1 and ultimo_titulo[2] == numero and y - ultimo_titulo[1] < 35:
                    area['texto_titulo'] += ' ' + texto
                    area['titulo'] = titulo_area(area['texto_titulo'])
                    bloques[-1]['titulo'] = area['titulo']
                else:
                    area = {'texto_titulo': texto, 'titulo': titulo_area(texto)}
                    actual = {'titulo': area['titulo'], 'pagina': numero, 'parrafos': [], 'area': area}
                    bloques.append(actual)
                ultimo_titulo, previo = (1, y, numero), None
                continue
            if 'Lucida' in fuente and 13.8 <= tam <= 15 and area is not None:
                actual = {'titulo': texto, 'pagina': numero, 'parrafos': [], 'area': area}
                bloques.append(actual)
                ultimo_titulo, previo = (2, y, numero), None
                continue
            ultimo_titulo = None
            if actual is None:
                continue
            nuevo = (not actual['parrafos'] or texto.startswith('•') or previo is None or previo[0] != numero
                     or y - previo[1] > 30)
            if nuevo and actual['parrafos'] and previo and previo[0] != numero and texto[:1].islower():
                nuevo = False
            if nuevo:
                actual['parrafos'].append({'pagina': numero, 'piezas': [texto.lstrip('• ').strip()]})
            else:
                actual['parrafos'][-1]['piezas'].append(texto)
            previo = (numero, y)
    apartados, puntos = [], []
    for b in bloques:
        elementos = [(p['pagina'], unir(p['piezas'])) for p in b['parrafos']]
        elementos = [(pg, t) for pg, t in elementos if t and COMPROMISO.search(t)]
        if not elementos:
            continue
        apartados.append({'titulo': b['titulo'], 'pagina': b['pagina']})
        for pagina, completo in elementos:
            titulo = re.split(r'(?<=[a-záéíóúñ)])[.:]\s', completo, maxsplit=1)[0].rstrip('.:')
            if len(titulo) > 120:
                titulo = titulo[:117].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
            puntos.append({'apartado': len(apartados), 'pagina': pagina, 'titulo': titulo, 'texto': completo})
    return apartados, puntos


CFG = {
    'id': 'mas-madrid', 'partido': 'Más Madrid', 'siglas': 'Más Madrid',
    'comunidad': 'Comunidad de Madrid', 'color': '#0cb27d', 'claro': '#c2ebdd',
    'programa': 'Programa electoral 2023 (lectura fácil)',
    'subtitulo': 'Versión en lectura fácil del programa de Más Madrid para las elecciones a la Asamblea de Madrid del 28 de mayo de 2023',
    'elecciones': 'Elecciones a la Asamblea de Madrid · 28 de mayo de 2023',
    'pdf': '/programas/mas-madrid-lectura-facil-madrid-2023.pdf', 'paginas': 29,
    'fuente': 'https://programa.masmadrid.org/pdf/Comunidad%20de%20Madrid/Programa%20Lectura%20f%C3%A1cil%20-%20CM%202023.pdf',
    'unidad': 'propuesta', 'presentacion': '', 'presentacion_titulo': 'Programa electoral',
    'observaciones': [
        'Es la versión en lectura fácil del programa, adaptada por Plena Inclusión Madrid; no es el programa completo.',
        'Cada párrafo del resumen que expresa un compromiso cuenta como una propuesta. Las explicaciones de palabras y los párrafos sin compromiso no se cuentan.',
    ],
    'categorias': {1: 'sanidad', 2: 'social', 3: 'social', 4: 'energia', 5: 'energia', 6: 'energia', 7: 'rural', 8: 'energia', 9: 'infraestructuras', 10: 'empleo', 11: 'empleo', 12: 'empleo', 13: 'empleo', 14: 'empleo', 15: 'innovacion', 16: 'educacion', 17: 'vivienda', 18: 'identidad', 19: 'social', 20: 'inmigracion', 21: 'social', 22: 'familia', 23: 'administracion', 24: 'identidad', 25: 'administracion', 26: 'territorio', 27: 'fiscalidad'},
    'excepciones': {}, 'cifras': [], 'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF de la versión en lectura fácil del programa de Más Madrid ({pdf}). Cada tema es un bloque y '
        'cada párrafo con un compromiso (un verbo en futuro, «queremos», «vamos a»…) es una propuesta ({n} en total); el título es su '
        'primera frase. Las definiciones de palabras no se cuentan. La categoría es la de cada bloque. Los colectivos, las '
        'palancas y los territorios se detectan con palabras clave, por eso son una aproximación. El número de página es el del PDF.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA.replace('{pdf}', CFG['pdf']).replace('{n}', str(len(datos['medidas'])))
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
