"""Extrae el programa electoral de Escaños en Blanco para las elecciones a las Corts Valencianes de 2015 (1 página, artículo único).

Maquetación del PDF:
- Página 1: artículo único («01 No tomaremos posesión del cargo.») seguido de tres párrafos de desarrollo y dos párrafos de fundamentación.
- Copia archivada en la Biblioteca de la Generalitat Valenciana (PDF del 4 de mayo de 2015).

Uso: python scripts/programas/extract_eb_cv_2015.py <pdf> <salida.json> [--depurar <volcado.txt>]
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


def parse(doc):
    page = doc[0]
    titulo_lineas = []
    cuerpo_parrafos = []
    presentacion_parrafos = []

    for b in page.get_text('dict')['blocks']:
        if b['type'] != 0:
            continue
        lines = []
        x0_first = None
        y0_first = None
        bold_first = False
        sz_first = 0.0
        for l in b['lines']:
            spans = [s for s in l['spans'] if s['text'].strip()]
            if not spans:
                continue
            x0, y0, x1, y1 = l['bbox']
            if x0_first is None:
                x0_first = x0
                y0_first = y0
                bold_first = 'Bold' in spans[0]['font']
                sz_first = round(spans[0]['size'], 1)
            txt = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
            if txt:
                lines.append(txt)
        if not lines or sz_first != 10.0 or y0_first < 270 or y0_first > 510:
            continue
        joined = unir(lines)
        if joined == '01':
            continue
        # Remove footnote superscripts attached to end of sentences ("concejal1." -> "concejal.", ")2." -> ").")
        joined = re.sub(r'(\bconcejal)1\.', r'\1.', joined)
        joined = re.sub(r'\)2\.', ').', joined)
        if x0_first >= 150.0:
            if bold_first and not titulo_lineas:
                titulo_lineas.append(joined.rstrip('.'))
            else:
                cuerpo_parrafos.append(joined)
        else:
            presentacion_parrafos.append(joined)

    titulo = titulo_lineas[0] if titulo_lineas else 'No tomaremos posesión del cargo'
    texto = '\n\n'.join(cuerpo_parrafos)
    CFG['presentacion'] = '\n\n'.join(presentacion_parrafos)

    apartados = [{'titulo': 'Artículo único', 'pagina': 1}]
    puntos = [{
        'apartado': 1,
        'pagina': 1,
        'titulo': titulo,
        'texto': texto,
    }]
    return apartados, puntos


CFG = {
    'id': 'eb',
    'partido': 'Escaños en Blanco',
    'siglas': 'EB',
    'color': '#000000',
    'claro': '#FFFFFF',
    'comunidad': 'Comunitat Valenciana',
    'programa': 'Programa electoral de artículo único',
    'subtitulo': 'No tomar posesión del cargo y dejar el escaño vacío',
    'elecciones': 'Elecciones a las Corts Valencianes (24 de mayo de 2015)',
    'pdf': '/2015/autonomicas/comunitat-valenciana/programas/eb-programa-corts-2015.pdf',
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/corts_valencianes/2015/escanos_autonomicas2015.pdf',
    'paginas': 1,
    'fecha': '2015-05-04',
    'unidad': 'propuesta',
    'total': 1,
    'presentacion': '',
    'presentacion_titulo': 'Fundamentación',
    'observaciones': [
        'Programa oficial de Escaños en Blanco para las elecciones municipales y autonómicas del 24 de mayo de 2015 (1 página), archivado por la Biblioteca de la Generalitat Valenciana.',
        'Las llamadas a las notas al pie (1 y 2) se omiten en el texto de la propuesta; la categoría principal es una asignación editorial.',
    ],
    'categorias': {
        1: 'democracia',
    },
    'excepciones': {},
    'retoques_titulos': {},
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

NOTA = (
    'El programa tiene un artículo único, que es aquí una sola propuesta ({n} en total). '
    'El texto se extrae del PDF oficial archivado por la Biblioteca de la Generalitat Valenciana ({pdf}), '
    'sin las llamadas a las notas al pie. La categoría principal es una asignación editorial.'
)

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA.replace('{pdf}', CFG['pdf']).replace('{n}', str(len(datos['medidas'])))
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
