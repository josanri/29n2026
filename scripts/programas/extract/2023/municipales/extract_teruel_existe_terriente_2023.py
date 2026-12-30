"""Extrae el programa electoral de Teruel Existe en Terriente (Teruel) para las elecciones municipales de 2023 (28M 2023,
1 página, en castellano).

Maquetación del PDF (Word): título «PROGRAMA ELECTORAL DE TERRIENTE», lema entre comillas y siete propuestas, cada una con un
número y guion («1-») en su propia línea y el texto en las líneas siguientes. La última frase («Esta es nuestra propuesta...»)
es el cierre y no se cuenta.

Uso: python scripts/programas/extract_teruel_existe_terriente_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
    lineas = [l.strip() for l in doc[0].get_text().splitlines() if l.strip()]
    puntos, actual = [], None
    for t in lineas:
        if re.fullmatch(r'\d+-', t):
            actual = {'apartado': 1, 'pagina': 1, 'piezas': []}
            puntos.append(actual)
        elif t.startswith('Esta es nuestra propuesta'):
            actual = None
        elif actual is not None:
            actual['piezas'].append(t)
    assert len(puntos) == 7, len(puntos)
    return [{'titulo': 'Propuestas para Terriente', 'pagina': 1}], puntos


CFG = {
    'id': 'teruel-existe-terriente', 'partido': 'Teruel Existe (Terriente)', 'siglas': 'Teruel Existe', 'comunidad': 'Aragón',
    'color': '#2e7d32', 'claro': '#cfe8d1',
    'programa': 'Somos de Terriente los que amamos a Terriente',
    'subtitulo': 'Programa electoral de Teruel Existe en Terriente (Teruel), mayo de 2023',
    'elecciones': 'Elecciones municipales · 28 de mayo de 2023',
    'pdf': '/programas/teruel-existe-terriente-programa-2023.pdf', 'paginas': 1, 'fecha': None,
    'fuente': 'https://teruelexiste.info/wp-content/uploads/2023/05/Programa-Terriente.docx.pdf',
    'total': 7, 'unidad': 'propuesta', 'presentacion': '', 'presentacion_titulo': 'Somos de Terriente los que amamos a Terriente',
    'observaciones': [
        'Programa de la candidatura de Teruel Existe solo para el municipio de Terriente (Teruel): una página con siete propuestas numeradas.',
        'El PDF no lleva fecha, ni escrita ni en los metadatos (se subió a la web del partido en mayo de 2023, según la ruta del archivo), por eso no se indica.',
    ],
    'categorias': {1: 'rural'},
    'excepciones': {'democracia': [1], 'infraestructuras': [2], 'social': [3, 6], 'educacion': [], 'vivienda': []},
    'cifras': [], 'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF de una página del programa de Teruel Existe en Terriente ({pdf}). Cada una de las {n} '
        'propuestas numeradas del documento es una medida; la última frase de cierre no se cuenta. Las propuestas 6 y 7 '
        'recuerdan lo ya hecho (residencia de mayores, colegio, aumento del censo) y no se han tratado como cifras de compromiso. '
        'La categoría es la de cada propuesta, leída una a una; los colectivos, las palancas y los territorios se detectan con '
        'palabras clave, por eso son una aproximación.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    with open(sys.argv[2], encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA
    with open(sys.argv[2], 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
