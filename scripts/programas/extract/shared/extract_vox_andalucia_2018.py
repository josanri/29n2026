"""Extrae las 100 medidas del programa de VOX para las elecciones al Parlamento de Andalucía de 2018 (25 páginas).

Maquetación del PDF:
- Página 1: portada sin texto. Páginas 2-24: 10 capítulos en OpenSans-Bold 14 pt azul (`0x24408f`) y 100 medidas numeradas
  (`1.` a `100.`) en OpenSans 12 pt (`0x231f20`). Página 25: contraportada sin texto.
- Pie con el número de página (`y > 395`).

Uso: python scripts/programas/extract_vox_andalucia_2018.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
from prog_lib import ejecutar

TOTAL = 100
NUM_RE = re.compile(r'^(\d{1,3})\.\s*(.*)$')


def parse(doc):
    apartados, puntos, actual = [], [], None
    for numero in range(2, 25):
        filas = []
        for b in doc[numero - 1].get_text('dict')['blocks']:
            for l in b.get('lines', []):
                sp = l['spans'][0]
                t = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
                y = l['bbox'][1]
                if t and y < 395:
                    filas.append((y, l['bbox'][0], t, sp['font'], sp['size'], sp['color']))
        for y, x, t, font, sz, color in sorted(filas):
            if 'Bold' in font and sz >= 13 and color == 0x24408F:
                apartados.append({'titulo': t, 'pagina': numero})
                actual = None
                continue
            m = NUM_RE.match(t)
            if m and int(m.group(1)) == len(puntos) + 1 and apartados:
                resto = m.group(2).strip()
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [resto] if resto else []}
                puntos.append(actual)
            elif actual is not None:
                actual['piezas'].append(t)
    assert len(puntos) == TOTAL, f'Esperadas {TOTAL} medidas, hay {len(puntos)}'
    return apartados, puntos


CFG = {
    'id': 'vox', 'partido': 'VOX', 'siglas': 'VOX', 'comunidad': 'Andalucía',
    'color': '#63be21', 'claro': '#d2efbe',
    'programa': '100 medidas para la España Viva',
    'subtitulo': 'Programa de VOX para las elecciones al Parlamento de Andalucía del 2 de diciembre de 2018',
    'elecciones': 'Elecciones al Parlamento de Andalucía · 2 de diciembre de 2018',
    'pdf': '/programas/vox-programa-andalucia-2018.pdf', 'paginas': 25, 'fecha': '2018-12-01',
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/Andalucia/2018/VOX.pdf',
    'fuenteNoOficial': True,
    'total': TOTAL, 'unidad': 'medida', 'presentacion': '', 'presentacion_titulo': '100 medidas para la España Viva',
    'observaciones': [
        'El PDF procede de la Biblioteca de Programas Electorales de la Generalitat Valenciana, no de la web del partido.',
        'Cada punto numerado del documento (1 a 100) se cuenta como una medida.',
    ],
    'retoques_titulos': {},
    'categorias': {
        1: 'territorio', 2: 'democracia', 3: 'inmigracion', 4: 'seguridad', 5: 'empleo',
        6: 'sanidad', 7: 'educacion', 8: 'familia', 9: 'justicia', 10: 'exterior',
    },
    'excepciones': {
        'identidad': [4, 71, 72, 73, 74, 75],
        'seguridad': [5, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 87, 88, 89],
        'exterior': [7],
        'administracion': [9, 37, 94],
        'fiscalidad': [39, 40, 41, 42, 43, 44, 45],
        'energia': [38, 49, 50],
        'infraestructuras': [46],
        'rural': [47, 48, 52, 98],
        'social': [53, 60, 61, 62, 63, 76, 82, 83, 84, 85],
        'democracia': [10, 11, 12, 13, 86],
        'defensa': [19, 20, 21],
        'familia': [56, 57, 77, 78, 79, 80, 81],
    },
    'cifras': [
        {'valor': '12.000 €', 'unidad': 'mínimo exento IRPF',
         'texto': 'aumento del mínimo personal y familiar exento del IRPF a 12.000 euros',
         'contexto': 'mínimo personal y familiar exento a 12.000 euros'},
        {'valor': '20 %', 'unidad': 'tipo fijo IRPF y Sociedades',
         'texto': 'tipo único fijo del 20 % en IRPF hasta 60.000 € y tipo general del 20 % en Sociedades',
         'contexto': 'Tipo único fijo del 20% hasta los 60.000'},
        {'valor': '30 %', 'unidad': 'tipo máximo IRPF',
         'texto': 'tributación del 30 % en el IRPF para el exceso sobre 60.000 € anuales',
         'contexto': 'tributando al 30% cualquier exceso'},
    ],
    'plazos': [
        {'plazo': 'Inmediato', 'texto': 'Devolución al Estado de Educación, Sanidad, Seguridad y Justicia',
         'prueba': 'devolución inmediata al Estado de las competencias'},
    ],
    'orden_plazos': ['Inmediato'],
    'deroga': {
        'Derogación ley de violencia de género': 'Ley de Violencia de Género',
        'Derogación inmediata de la Ley de Memoria Histórica': 'Ley de Memoria Histórica',
    },
}

NOTA = ('El texto se extrae del PDF del programa de VOX para Andalucía 2018 ({pdf}). Cada apartado es un bloque y cada punto '
        'numerado es una medida ({n} en total); el título es su primera frase. La categoría parte del apartado y se ajusta por '
        'tema. Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. '
        'El número de página es el del PDF.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA.replace('{pdf}', CFG['pdf']).replace('{n}', str(len(datos['medidas'])))
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
