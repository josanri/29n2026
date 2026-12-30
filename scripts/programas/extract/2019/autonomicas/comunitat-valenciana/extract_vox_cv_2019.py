"""Extrae las 27 propuestas de VOX para las Corts Valencianes de 2019 («Propuestas de Futuro para Valencia», 5 páginas).

Maquetación del PDF (copia de la web del partido guardada por la Biblioteca de la Generalitat):
- Páginas 1 a 3: lista numerada «N. texto», con el texto en varias líneas. Sin títulos: el título es la primera frase.
- Páginas 4 y 5: menú, pie y avisos legales de la web; no cuentan.
- Cabecera de la web («Inicio » Propuestas ...») y «Valencia» suelto al final de la página 1: se quitan.
- La ligadura «fi» sale como «Ø» al extraer el texto; se sustituye por «fi».
- Los bloques agrupan propuestas contiguas por tema; no vienen en el PDF.

Uso: python scripts/programas/extract_vox_cv_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

TOTAL = 27
# (primera propuesta, título del bloque)
BLOQUES = [(1, 'Policía y fuerzas de seguridad'), (4, 'Ayudas, impuestos y servicios locales'),
           (13, 'Sanidad y estructura de la Generalitat'), (17, 'Energía y hostelería'),
           (21, 'Competencias, educación e infraestructuras')]
RUIDO = re.compile(r'^(Inicio\s|Propuestas de Futuro para Valencia$|Valencia$)')


def parse(doc):
    items = []
    for numero in range(1, 4):
        for linea in doc[numero - 1].get_text().splitlines():
            linea = linea.replace('\xa0', ' ').replace('Ø', 'fi').strip()
            if not linea or RUIDO.match(linea):
                continue
            m = re.match(r'^(\d+)\.\s+(.*)$', linea)
            if m and int(m.group(1)) == len(items) + 1:
                items.append({'pagina': numero, 'piezas': [m.group(2)]})
            elif items:
                items[-1]['piezas'].append(linea)
    assert len(items) == TOTAL, f'Esperadas {TOTAL} propuestas, hay {len(items)}'
    apartados = []
    for i, (_, titulo) in enumerate(BLOQUES, 1):
        primera = next(it for k, it in enumerate(items, 1) if k >= BLOQUES[i - 1][0])
        apartados.append({'titulo': titulo, 'pagina': primera['pagina']})
    for n, it in enumerate(items, 1):
        it['apartado'] = max(i for i, (p, _) in enumerate(BLOQUES, 1) if n >= p)
    return apartados, items


CFG = {
    'id': 'vox', 'partido': 'VOX', 'siglas': 'VOX', 'comunidad': 'Comunitat Valenciana',
    'color': '#63be21', 'claro': '#cfeab3',
    'programa': 'Propuestas de futuro para Valencia',
    'subtitulo': 'Propuestas de VOX para las elecciones a las Corts Valencianes del 28 de abril de 2019',
    'elecciones': 'Elecciones a las Corts Valencianes · 28 de abril de 2019',
    'pdf': '/programas/vox-propuestas-corts-2019.pdf', 'paginas': 5,
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/corts_valencianes/2019/VOX.pdf',
    'unidad': 'propuesta', 'presentacion': '', 'presentacion_titulo': 'Propuestas de futuro para Valencia',
    'observaciones': [
        'El PDF es una copia de la página «Propuestas de Futuro para Valencia» de la web de VOX Valencia, guardada por la Biblioteca de la Generalitat Valenciana. No es un programa maquetado.',
        'Son 27 propuestas numeradas, sin títulos ni capítulos: el título de cada una es su primera frase y los cinco bloques los ha agrupado Electosfera por tema.',
        'El PDF no lleva fecha; se ha tomado como programa de las Corts Valencianes de 2019 por su ubicación en la Biblioteca.',
    ],
    'retoques_titulos': {},
    'total': TOTAL,
    'categorias': {1: 'seguridad', 2: 'social', 3: 'sanidad', 4: 'energia', 5: 'territorio'},
    'excepciones': {
        'familia': [4], 'fiscalidad': [7, 9, 20, 27], 'sanidad': [8, 14], 'empleo': [10, 19],
        'infraestructuras': [11, 23, 24, 25, 26], 'educacion': [12, 22], 'administracion': [15, 16],
        'territorio': [13, 21],
    },
    'cifras': [
        {'valor': '50 %', 'unidad': 'altos cargos de Sanidad',
         'texto': 'Reducción la estructura de la Consejería de Sanidad a la mitad de altos cargos',
         'contexto': 'a la mitad de altos cargos'},
    ],
    'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF de las propuestas de VOX para las Corts Valencianes de 2019 ({pdf}), copia de una página web. '
        'Cada punto numerado es una propuesta ({n} en total); el título es la primera frase. Las cinco secciones agrupan por tema '
        'propuestas contiguas y no vienen en el original. La categoría es una aproximación hecha medida a medida. Los colectivos, '
        'las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. El número de página es el del PDF.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA.replace('{pdf}', CFG['pdf']).replace('{n}', str(len(datos['medidas'])))
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
