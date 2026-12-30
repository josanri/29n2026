"""Extrae la propuesta de intervención de la CUP–Per la Ruptura para las elecciones generales del 10 de noviembre de 2019 (10 páginas).

Maquetación del PDF (InDesign, Arial 11 pt):
- Páginas 1 a 4: portada, nota previa, contexto y «cómo vamos a intervenir». Página 5: «grandes líneas de intervención
  política» con cuatro puntos «a)» a «d)» (x = 92) y las cinco «coordenadas» del programa.
- Coordenada: «N.\t TÍTULO EN MAYÚSCULAS, explicación» (negrita, x = 92). Sus medidas son los puntos con letra «a.\t»…
  (x = 128, con la continuación a x = 146). La página 10 está vacía.
- Aviso: la CUP-PR dice que no presenta un programa exhaustivo, sino una propuesta de intervención.

Uso: python scripts/programas/extract_cup_2019n.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

COORD = re.compile(r'^(\d)\.\s+(.*)$')
LETRA = re.compile(r'^([a-d])\.\s+(.*)$')
LINEA = re.compile(r'^([a-d])\)\s+(.*)$')


def parse(doc):
    apartados = [{'titulo': 'Grandes líneas de intervención política', 'pagina': 5}]
    puntos, cur = [], None
    for numero in range(5, 10):
        filas = []
        for b in doc[numero - 1].get_text('dict')['blocks']:
            for l in b.get('lines', []):
                texto = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').replace('\t', ' ').strip()
                if texto and l['bbox'][1] < 770:
                    filas.append((l['bbox'][1], l['bbox'][0], texto))
        for y, x, t in sorted(filas):
            if numero == 5 and y < 170:
                continue  # texto de introducción
            if numero == 5 and y > 515 and y < 640:
                continue  # «El combate está en lo que se dice…»
            m = COORD.match(t) if x < 100 else None
            if m:
                cabecera = re.sub(r'\s+[A-ZÁÉÍÓÚÑ]$', '', re.match(r"^[A-ZÁÉÍÓÚÑ¡!,\s:]+", m.group(2)).group(0).strip(' ,:'))
                apartados.append({'titulo': cabecera, 'pagina': numero})
                cur = None
                continue
            m = LINEA.match(t) if x < 100 and len(apartados) == 1 else None
            if m:
                cur = {'apartado': 1, 'pagina': numero, 'piezas': [m.group(2)]}
                puntos.append(cur)
                continue
            m = LETRA.match(t) if 120 <= x < 140 and len(apartados) > 1 else None
            if m:
                cur = {'apartado': len(apartados), 'pagina': numero, 'piezas': [m.group(2)]}
                puntos.append(cur)
                continue
            if cur is not None and x >= 100:
                cur['piezas'].append(t)
            elif cur is not None and x < 100:
                cur = None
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
    'id': 'cup', 'partido': "Candidatura d'Unitat Popular", 'siglas': 'CUP', 'comunidad': 'Cataluña',
    'color': '#fff200', 'claro': '#fffcbf',
    'programa': 'Propuesta de intervención electoral 10-N',
    'subtitulo': 'Combatimos el régimen, extendemos la rebeldía: propuesta de intervención electoral de la CUP–Per la Ruptura en las elecciones estatales del 10 de noviembre de 2019',
    'elecciones': 'Elecciones generales · 10 de noviembre de 2019',
    'pdf': '/programas/cup-propuesta-intervencion-10n-2019.pdf', 'paginas': 10, 'fecha': '2019-10-28',
    'fuente': 'https://web.archive.org/web/2019/https://10n.cup.cat/programa/PROGRAMA%20cup%2010N%20CAST.pdf',
    'unidad': 'propuesta', 'presentacion': '', 'presentacion_titulo': 'Nota previa',
    'observaciones': [
        'La CUP–Per la Ruptura dice en su nota previa que no presenta un programa electoral exhaustivo, sino una propuesta de intervención política: no pretende transformar ni gobernar el Estado español. El documento tiene diez páginas, no un programa extenso.',
        'El PDF se tomó de una copia de Internet Archive de la web 10n.cup.cat, que ya no está en línea. La fecha es la de creación del archivo.',
        'Se recogen las cuatro líneas de intervención y los puntos con letra de las cinco «coordenadas». No se recogen el contexto político ni la explicación general de cada coordenada.',
    ],
    'categorias': {1: 'democracia', 2: 'territorio', 3: 'social', 4: 'energia', 5: 'social', 6: 'democracia'},
    'excepciones': {},
    'cifras': [], 'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF de la propuesta de intervención de la CUP–Per la Ruptura ({pdf}), tomado de una copia de Internet Archive. '
        'No es un programa electoral exhaustivo. Cada punto con letra es una propuesta y se numeran por su orden ({n} en total); '
        'el título es su primera frase. Los bloques son las líneas de intervención y las cinco coordenadas del documento, y la '
        'categoría es la de cada coordenada. Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso '
        'son una aproximación. El número de página es el del PDF.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
