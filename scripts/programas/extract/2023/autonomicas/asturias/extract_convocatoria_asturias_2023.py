"""Extrae el resumen en lectura fácil del programa de Convocatoria por Asturies (IU, Más País, IAS) para las elecciones
asturianas del 28 de mayo de 2023 (14 páginas).

Maquetación del PDF (Arimo):
- Páginas 1 a 3: portada, créditos y explicación de la lectura fácil; el resumen empieza en la página 4.
- Área (bloque): `Arimo-Bold` 18 pt. Texto en `Arimo-Regular` 14 pt en x = 59.
- Los recuadros de glosario van en el margen derecho (x > 380) y no son medidas.
- Propuesta: cada párrafo (salto vertical mayor de 26 pt) o cada línea con viñeta «•» con sus líneas de continuación.

Uso: python scripts/programas/extract_convocatoria_asturias_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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


def lineas(pagina):
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = [s for s in l['spans'] if s['text'].strip()]
            texto = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
            if spans and texto and 60 < l['bbox'][1] < 775 and l['bbox'][0] < 380:
                yield l['bbox'][1], l['bbox'][0], texto, spans[0]['font'], spans[0]['size']


def parse(doc):
    apartados, puntos, actual, previo = [], [], None, None
    for numero in range(4, len(doc) + 1):
        for y, x, texto, fuente, tam in sorted(lineas(doc[numero - 1])):
            if 'Bold' in fuente and tam >= 17:
                if apartados and apartados[-1]['titulo'] == texto:
                    continue
                apartados.append({'titulo': texto, 'pagina': numero})
                actual, previo = None, None
                continue
            if not apartados:
                continue
            nuevo = (actual is None or texto.startswith('•') or previo is None or previo[0] != numero
                     or y - previo[1] > 26)
            if nuevo and actual is not None and previo and previo[0] != numero and texto[:1].islower():
                nuevo = False
            if nuevo:
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [texto.lstrip('• ').strip()]}
                puntos.append(actual)
            else:
                actual['piezas'].append(texto)
            previo = (numero, y)
    final = []
    for p in puntos:
        completo = unir(p['piezas'])
        if not completo or (completo.startswith('Por este motivo') and len(completo) < 60):
            continue
        titulo = re.split(r'(?<=[a-záéíóúñ)])[.:]\s', completo, maxsplit=1)[0].rstrip('.:')
        if len(titulo) > 120:
            titulo = titulo[:117].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
        final.append({'apartado': p['apartado'], 'pagina': p['pagina'], 'titulo': titulo, 'texto': completo})
    return apartados, final


CFG = {
    'id': 'convocatoria', 'partido': 'Convocatoria por Asturies', 'siglas': 'Convocatoria',
    'comunidad': 'Asturias', 'color': '#c8102e', 'claro': '#f2c4cb',
    'programa': 'Programa electoral 2023 (lectura fácil)',
    'subtitulo': 'Resumen en lectura fácil del programa de Convocatoria por Asturies (IU, Más País, IAS) para las elecciones a la Junta General del 28 de mayo de 2023',
    'elecciones': 'Elecciones a la Junta General del Principado de Asturias · 28 de mayo de 2023',
    'pdf': '/programas/convocatoria-lectura-facil-asturias-2023.pdf', 'paginas': 14,
    'fuente': 'https://mivotocuenta.es/wp-content/uploads/2023/05/Programa_Lectura_Facil_CONVOCATORIA_POR_ASTURIES.pdf',
    'unidad': 'propuesta', 'presentacion': '', 'presentacion_titulo': 'Programa electoral',
    'observaciones': [
        'Es el resumen en lectura fácil del programa de la candidatura, no el programa completo. El PDF procede de Mi voto cuenta, no de la web del partido.',
        'Cada párrafo o viñeta del resumen cuenta como una propuesta. Los recuadros de glosario del margen no se cuentan.',
    ],
    'categorias': {1: 'administracion', 2: 'sanidad', 3: 'social', 4: 'educacion', 5: 'educacion', 6: 'social', 7: 'social', 8: 'social', 9: 'familia', 10: 'social', 11: 'empleo', 12: 'rural', 13: 'infraestructuras', 14: 'vivienda', 15: 'identidad', 16: 'exterior'},
    'excepciones': {}, 'cifras': [], 'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF del resumen en lectura fácil del programa de Convocatoria por Asturies ({pdf}). Cada área es '
        'un bloque; cada párrafo o viñeta es una propuesta ({n} en total) y el título es su primera frase. Los recuadros de glosario '
        'no se cuentan. La categoría es la de cada área. Los colectivos, las palancas y los territorios se detectan con palabras '
        'clave, por eso son una aproximación. El número de página es el del PDF.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA.replace('{pdf}', CFG['pdf']).replace('{n}', str(len(datos['medidas'])))
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
