"""Extrae el programa de Escaños en Blanco para las elecciones al Parlamento Europeo de 2014 (1 página, artículo único).

Maquetación del PDF:
- Página 1: fecha («2 de abril de 2014»), título («PROGRAMA ELECTORAL EUROPEAS’14»), artículo único
  («1. No tomaremos posesión del cargo.»), tres párrafos de desarrollo/fundamentación y dos notas al pie.

Uso: python scripts/programas/extract_eb_eu_2014.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
from prog_lib import ejecutar, limpiar, unir


def parse(doc):
    page = doc[0]
    lineas = [limpiar(l) for l in page.get_text('text').splitlines() if limpiar(l)]

    titulo = 'No tomaremos posesión del cargo'
    cuerpo = []
    presentacion_parrafos = []
    modo = None

    for t in lineas:
        if t.startswith('2 de abril') or t.startswith('PROGRAMA ELECTORAL') or t.startswith('Elecciones al Parlamento'):
            continue
        if t.startswith('----'):
            break
        if t.startswith('1. No tomaremos posesión'):
            titulo = re.sub(r'^1\.\s*', '', t).rstrip('.')
            modo = 'cuerpo'
            continue
        t = re.sub(r'\s*\((1|2)\)\.', '.', t)
        if t.startswith('Con este programa') or t.startswith('La fundamentación ideológica'):
            modo = 'pres'
        if modo == 'cuerpo':
            cuerpo.append(t)
        elif modo == 'pres':
            presentacion_parrafos.append(t)

    # Reconstruir párrafos de cuerpo y presentación con saltos claros
    cuerpo_txt = unir(cuerpo).replace('Asimismo, el partido Escaños en Blanco', '\n\nAsimismo, el partido Escaños en Blanco')
    CFG['presentacion'] = unir(presentacion_parrafos).replace(
        'La fundamentación ideológica', '\n\nLa fundamentación ideológica'
    )

    apartados = [{'titulo': 'Artículo único', 'pagina': 1}]
    puntos = [{
        'apartado': 1,
        'pagina': 1,
        'titulo': titulo,
        'texto': cuerpo_txt,
    }]
    return apartados, puntos


CFG = {
    'id': 'eb',
    'partido': 'Escaños en Blanco',
    'siglas': 'EB',
    'color': '#64748b',
    'claro': '#e2e8f0',
    'programa': 'Programa Electoral Europeas’14',
    'subtitulo': 'No tomar posesión del cargo y dejar el escaño vacío',
    'elecciones': 'Elecciones al Parlamento Europeo · 25 de mayo de 2014',
    'pdf': '/programas/eb-europeas-2014.pdf',
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/parlamento_europeo/2014/eb_europeas2014.pdf',
    'fuenteNoOficial': True,
    'paginas': 1,
    'fecha': '2014-04-02',
    'total': 1,
    'unidad': 'propuesta',
    'presentacion': '',
    'presentacion_titulo': 'Fundamentación',
    'observaciones': [
        'Copia conservada en el archivo electoral de la Generalitat Valenciana (Argos), fechada el 2 de abril de 2014.',
        'Programa de artículo único (1 página); las llamadas a las notas al pie (1 y 2) se omiten en el texto de la propuesta.',
    ],
    'notaMetodo': (
        'El programa tiene un artículo único, que es aquí una sola propuesta ({n} en total). '
        'El texto se extrae de la copia conservada en el archivo electoral de la Generalitat Valenciana '
        '(Argos, {pdf}), sin las llamadas a las notas al pie. La categoría principal es una asignación editorial.'
    ),
    'categorias': {
        1: 'democracia',
    },
    'excepciones': {},
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
