"""Extrae las propuestas del programa de gobierno del PSPV-PSOE para las elecciones autonómicas valencianas de 2023 (79 páginas).

Maquetación del PDF (páginas apaisadas, estilo presentación):
- Cada capítulo empieza con una página de portada con una frase en 42 pt (Outfit Light/SemiBold). Los capítulos son 11.
- Las propuestas van en páginas con el rótulo «Propuestas» (41 pt). Cada propuesta lleva un número «N.» en Outfit-Black 21 pt,
  que se reinicia en cada capítulo, y su texto a la derecha del número.
- Dos columnas: izquierda (x < 400) y derecha (x >= 430). El texto de una propuesta son las líneas de su columna que están
  entre su número y el número siguiente de esa columna (o el pie de página, y >= 555).
- Los rótulos en 21 pt normal, el rótulo «Propuestas» y el pie «#ElPresident | …» no cuentan. Las páginas 1 a 5 son la
  portada y la presentación.

Uso: python scripts/programas/extract_pspv_valencia_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

TITULOS = [
    'Sanidad pública', 'Empleo y trabajo de calidad', 'Vivienda', 'Mitigación y adaptación al cambio climático', 'Menos inflación',
    'Más prosperidad económica', 'Educación, ciencia, cultura y deporte', 'Protección social',
    'Un nuevo modelo de justicia valenciana', 'Derechos humanos, igualdad y diversidad', 'Autogobierno y vía valenciana',
]
LIGADURAS = {'\ufb00': 'ff', '\ufb01': 'fi', '\ufb02': 'fl', '\ufb03': 'ffi', '\ufb04': 'ffl'}
MARCA = re.compile(r'^(\d{1,3})\.$')
PRIMERA = 6


def es_portada(pagina):
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            if round(l['spans'][0]['size']) == 42 and ''.join(x['text'] for x in l['spans']).strip():
                return True
    return False


def propuestas(pagina):
    marcas, cuerpo = [], []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            sp = l['spans'][0]
            t = ''.join(x['text'] for x in l['spans']).replace('\xa0', ' ').strip()
            for lig, letras in LIGADURAS.items():
                t = t.replace(lig, letras)
            y, x = l['bbox'][1], l['bbox'][0]
            if not t or y >= 555:
                continue
            if round(sp['size']) >= 20:
                if 'Black' in sp['font'] and MARCA.match(t):
                    marcas.append({'y': y, 'x': x, 'n': int(MARCA.match(t).group(1))})
                continue
            cuerpo.append({'y': y, 'x': x, 'texto': t})
    resultado = []
    for lado in (lambda x: x < 400, lambda x: x >= 400):
        ms = sorted([m for m in marcas if lado(m['x'])], key=lambda m: m['y'])
        for i, m in enumerate(ms):
            fin = ms[i + 1]['y'] - 6 if i + 1 < len(ms) else 9999
            lineas = sorted([c for c in cuerpo if lado(c['x']) and m['y'] - 6 <= c['y'] < fin], key=lambda c: c['y'])
            resultado.append((m['n'], [c['texto'] for c in lineas]))
    return sorted(resultado, key=lambda r: r[0])


def parse(doc):
    apartados, items = [], []
    for numero in range(PRIMERA, len(doc) + 1):
        pagina = doc[numero - 1]
        if es_portada(pagina):
            apartados.append({'titulo': TITULOS[len(apartados)], 'pagina': numero})
            continue
        if not apartados:
            continue
        for n, lineas in propuestas(pagina):
            texto = unir(lineas)
            if texto:
                items.append({'apartado': len(apartados), 'pagina': numero, 'texto': texto})
    puntos = []
    for it in items:
        texto = it['texto']
        titulo = re.split(r'(?<=[a-záéíóúñ0-9)])[.:]\s', texto, maxsplit=1)[0].rstrip('.:')
        if len(titulo) > 120:
            titulo = titulo[:117].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
        puntos.append({'apartado': it['apartado'], 'pagina': it['pagina'], 'titulo': titulo, 'texto': texto})
    return apartados, puntos


CFG = {
    'id': 'pspv', 'partido': 'PSPV-PSOE', 'siglas': 'PSPV-PSOE',
    'comunidad': 'Comunitat Valenciana', 'color': '#e30613', 'claro': '#f7c0c4',
    'programa': 'Programa de gobierno 2023',
    'subtitulo': 'Programa de gobierno del PSPV-PSOE para las elecciones a las Corts Valencianes del 28 de mayo de 2023',
    'elecciones': 'Elecciones a las Corts Valencianes · 28 de mayo de 2023',
    'pdf': '/programas/pspv-programa-gobierno-comunitat-valenciana-2023.pdf', 'paginas': 79,
    'fuente': 'https://www.pspvpsoe.es/wp-content/uploads/2023/05/2023-Programa-de-Gobierno-PSPV-PSOE-1.pdf',
    'unidad': 'propuesta', 'presentacion': '', 'presentacion_titulo': 'Programa de gobierno',
    'observaciones': [
        'Las propuestas son las numeradas dentro de cada capítulo; la numeración se reinicia en cada capítulo. La presentación y los datos de las páginas de portada no se cuentan.',
        'Los títulos de los capítulos son resúmenes nuestros; el programa usa frases largas en cada portada.',
    ],
    'categorias': {1: 'sanidad', 2: 'empleo', 3: 'vivienda', 4: 'energia', 5: 'fiscalidad', 6: 'empleo', 7: 'educacion', 8: 'social', 9: 'justicia', 10: 'social', 11: 'territorio'},
    'excepciones': {}, 'cifras': [], 'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF del programa de gobierno del PSPV-PSOE ({pdf}). Cada uno de los 11 capítulos es un bloque y cada '
        'propuesta numerada es una propuesta ({n} en total); el título es su primera frase. La presentación y las portadas de '
        'capítulo no se cuentan. La categoría es la del capítulo. Los colectivos, las palancas y los territorios se detectan con '
        'palabras clave, por eso son una aproximación. El número de página es el del PDF.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA.replace('{pdf}', CFG['pdf']).replace('{n}', str(len(datos['medidas'])))
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
