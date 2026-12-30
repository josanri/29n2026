"""Extrae el programa del BNG para las elecciones generales del 3 de marzo de 1996 (8 páginas escaneadas).

El PDF oficial de 8 páginas es un escaneo en doble página sin capa de texto. El texto proviene de la
transcripción OCR revisada (`scripts/data/1996/generales/bng-1996-ocr.txt`) e incrustada como capa invisible
de búsqueda en el PDF publicado mediante `scripts/programas/ocr_text_layer.py`.

Estructura (10 bloques, 53 medidas en gallego original):
- Página 2: presentación («Para que Galiza poida decidir»).
- Páginas 3 a 8: Política Económica (9), Política Financeira (2), Servizos Públicos: Sanidade e Educación (5),
  Transportes e Comunicacións (2), Ecoloxía (5), Meios de Comunicación (3), Política Laboral e Sindical (8),
  Direitos Cívicos (5), Reformulación da estructura política do Estado Español (8) y A posición a respeito da U.E. (6).

Uso: python scripts/programas/extract_bng_1996.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
from pathlib import Path
from prog_lib import ejecutar, unir

ROOT = Path(__file__).resolve().parents[5]
TRANSCRIPCION = ROOT / 'scripts/data/1996/generales/bng-1996-ocr.txt'
TOTAL = 53

BLOQUES_HEAD = {
    'Política Económica': 'Política Económica',
    'Política Financeira': 'Política Financeira',
    'Sanidade e Educación': 'Servizos Públicos: Sanidade e Educación',
    'Transportes e Comunicacións': 'Transportes e Comunicacións',
    'Ecoloxía': 'Ecoloxía',
    'Meios de Comunicación': 'Meios de Comunicación',
    'Política Laboral e Sindical': 'Política Laboral e Sindical',
    'Direitos Cívicos': 'Direitos Cívicos',
    'Reformulación da estructura': 'Reformulación da estructura política do Estado Español',
    'A posición a respeito da U. E.': 'A posición a respeito da U. E.',
}


def leer_lineas():
    paginas = {}
    pag = 0
    for raw in TRANSCRIPCION.read_text(encoding='utf-8').splitlines():
        line = raw.strip()
        m = re.fullmatch(r'## (\d+)', line)
        if m:
            pag = int(m.group(1))
            paginas[pag] = []
        elif line and pag:
            paginas[pag].append(line)
    return paginas


def presentacion(_doc):
    lineas = leer_lineas().get(2, [])
    cuerpo = [l for l in lineas if l not in ('GALIZA', 'Para que', 'poida', 'DECIDIR')]
    return unir(cuerpo)


def parse(_doc):
    paginas = leer_lineas()
    apartados, puntos, actual = [], [], None
    en_bloque_letras = False  # bloques 5 (Ecoloxía) y 10 (UE) y subletras de bloque 8 (Direitos Cívicos)

    for pag in range(3, 9):
        for line in paginas.get(pag, []):
            if line in ('10', '11', '12', 'Servizos Públicos', 'política do Estado Español'):
                continue
            if line in BLOQUES_HEAD:
                apartados.append({'titulo': BLOQUES_HEAD[line], 'pagina': pag})
                actual = None
                en_bloque_letras = len(apartados) in (5, 10)
                continue
            if not apartados:
                continue
            ap = len(apartados)
            # En Direitos Cívicos (bloque 8), 1.- abre a), b), c) y sigue con 4.- y 5.-
            if ap == 8 and line.startswith('1.-'):
                actual = None
                continue
            if ap == 8 and re.match(r'^[a-c]\)\s+', line):
                actual = {'apartado': ap, 'pagina': pag, 'piezas': [re.sub(r'^[a-c]\)\s+', '', line)]}
                puntos.append(actual)
                continue
            if en_bloque_letras and re.match(r'^[a-f]\)\s+', line):
                actual = {'apartado': ap, 'pagina': pag, 'piezas': [re.sub(r'^[a-f]\)\s+', '', line)]}
                puntos.append(actual)
                continue
            if not en_bloque_letras and re.match(r'^\d+\.\-\s*', line):
                # En Política Financeira (ap 2), los subpuntos 1.-/2.-/3.- de a) van dentro de 1.-
                if ap == 2 and actual is not None and any('a)' in x for x in actual['piezas']) and re.match(r'^[1-3]\.\-\s*(O défice|O nível|A dispersión)', line):
                    actual['piezas'].append(line)
                    continue
                actual = {'apartado': ap, 'pagina': pag, 'piezas': [re.sub(r'^\d+\.\-\s*', '', line)]}
                puntos.append(actual)
                continue
            if actual is not None:
                if ap == 10 and line.startswith('A Europa que defende'):
                    actual = None
                    continue
                actual['piezas'].append(line)

    return apartados, puntos


CFG = {
    'id': 'bng', 'partido': 'Bloque Nacionalista Galego', 'siglas': 'BNG', 'comunidad': 'Galicia',
    'resultados': ['bng'],
    'color': '#5bb5e6', 'claro': '#d6ecf9',
    'programa': 'Para que Galiza poida decidir',
    'subtitulo': "Programa Eleicións Xerais '96 do Bloque Nacionalista Galego (3 de marzo de 1996)",
    'elecciones': 'Elecciones generales · 3 de marzo de 1996',
    'pdf': '/programas/bng-programa-3m-1996.pdf', 'paginas': 8, 'fecha': '1996-02-15',
    'fuente': 'https://www.bng.gal/media/bnggaliza/files/2016/10/05/xerais_1996.pdf',
    'total': TOTAL, 'unidad': 'medida', 'presentacion': presentacion,
    'presentacion_titulo': 'Para que Galiza poida decidir',
    'retoques_titulos': {'u. e.': 'U.E.', 'estado español': 'Estado Español'},
    'observaciones': [
        'El PDF original es un folleto escaneado de 8 páginas sin capa de texto; el texto se obtiene mediante OCR revisado y se incrusta como capa de búsqueda invisible en el PDF publicado.',
        'El texto conserva la ortografía gallega original del documento de 1996 sin traducir.',
        'En Direitos Cívicos los apartados a), b) y c) se cuentan como medidas separadas (siguiendo la numeración propia del documento, que salta después a 4.- y 5.-).',
    ],
    'categorias': {
        1: 'empleo', 2: 'territorio', 3: 'sanidad', 4: 'infraestructuras', 5: 'energia',
        6: 'democracia', 7: 'empleo', 8: 'justicia', 9: 'territorio', 10: 'exterior',
    },
    'excepciones': {
        'energia': [2],
        'rural': [5, 6, 9, 16],
        'infraestructuras': [7],
        'territorio': [8],
        'educacion': [14, 15],
        'emergencias': [18, 22, 23],
        'social': [32, 33],
        'seguridad': [35, 38],
        'inmigracion': [39],
        'identidad': [41],
        'democracia': [45, 46],
        'exterior': [47],
    },
    'cifras': [
        {'valor': '12 millas', 'unidad': 'mar territorial',
         'texto': 'defensa de la competencia de la Comunidad Autónoma de Galicia sobre las 12 millas de su litoral',
         'contexto': 'sobre as 12 millas do seu litoral'},
    ],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {
        'Derogación da Lei de Participación': 'Lei de Participación, Avaliación e Governo dos Centros Docentes',
        'Derogación da Lei de Extranxeiria': 'Ley de Extranjería',
        'Derogación ou modificación da Lei de Infraestruturas de Defensa': 'Ley de Infraestructuras de Defensa',
    },
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
