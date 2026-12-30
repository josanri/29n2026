"""Extrae las medidas del programa electoral autonómico del PP de Cantabria 2023-2027 (202 páginas).

Maquetación del PDF:
- Cada capítulo empieza en una página con el número («01» a «20») en tamaño 48 y el título en 18 pt; los títulos del índice
  (páginas 4 y 5) se repiten aquí en la lista TITULOS porque en la página del capítulo se parten en varias frases.
- Las medidas van numeradas de forma continua con «N.» en tamaño 8 y negrita (a veces en una línea aparte, unos puntos por encima del
  texto, y otras veces en la misma línea). El texto sigue sangrado (x + 23). La lista de la página 9 reinicia la numeración en 1;
  se cuenta por orden.
- Los subapartados («1.2. …», 14 pt) cierran la medida anterior. Las viñetas «•» son parte de la medida.
- Cabecera (y < 60) y pie (y > 790) no cuentan. Las páginas anteriores a la 7 son portada, índice y presentación.
- Palabras partidas con guion al final de línea.

Uso: python scripts/programas/extract_pp_cantabria_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
    'Creación de empleo y transformación económica que permitan recuperar los niveles de crecimiento',
    'Los residentes en Cantabria son los clientes y beneficiarios cuando elaboramos nuestra política fiscal',
    'La industria y la energía son el motor de un crecimiento económico estable y de futuro',
    'Impulso al turismo y comercio como generadores de empleo respetando un consumo responsable',
    'Las raíces de nuestra historia económica: mejora de los sectores agropecuario-alimentario, pesquero y forestal',
    'La planificación y actuación en las infraestructuras y el transporte: una asignatura pendiente',
    'Una administración moderna, ágil y transparente con un empleo público estable y eficiente en el marco europeo',
    'Una Cantabria donde la justicia y la seguridad acompañen a sus ciudadanos',
    'Una sociedad libre de violencia contra las mujeres y que garantice la igualdad',
    'Garantizar un desarrollo sostenible y la conservación del patrimonio medioambiental de Cantabria',
    'La política de vivienda, mucho más que la dinamización económica y cohesión social',
    'Una educación de calidad que ayude al alumnado y reconozca al docente',
    'Una universidad referente en docencia e investigación',
    'Una política cultural para una sociedad en constante evolución',
    'La persona como eje central de un sistema de salud transparente, sostenible, eficaz, cercano y de máxima calidad',
    'Las personas y su bienestar, nuestra prioridad',
    'Una comunidad que integra a las personas con capacidades diferentes',
    'Nuestros pueblos y ciudades. Nuestra gente',
    'Cantabria, una comunidad que apuesta por el deporte',
    'Cantabria tierra de futuro: un plan de rescate para los jóvenes',
]
MARCA = re.compile(r'^(\d{1,4})\.\s*$')
SUBAPARTADO = re.compile(r'^\d{1,2}\.\d{1,2}\.?\s')
PRIMERA = 7


def lineas(pagina):
    """Líneas del cuerpo con su marca de medida (si la tienen), ordenadas por posición."""
    marcas, resto = [], []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            y = l['bbox'][1]
            if y < 60 or y > 790:
                continue
            sp = l['spans']
            texto = ''.join(s['text'] for s in sp).replace('\xa0', ' ').replace('\t', ' ').strip()
            if not texto:
                continue
            primero = sp[0]['text'].replace('\t', '').strip()
            if round(sp[0]['size']) == 8 and MARCA.match(primero):
                resto_texto = ''.join(s['text'] for s in sp[1:]).replace('\t', ' ').strip()
                if resto_texto:
                    resto.append({'y': y, 'x': l['bbox'][0], 'texto': resto_texto, 'marca': int(MARCA.match(primero).group(1)),
                                  'tam': round(sp[-1]['size'])})
                else:
                    marcas.append({'y': y, 'x': l['bbox'][0], 'marca': int(MARCA.match(primero).group(1))})
                continue
            resto.append({'y': y, 'x': l['bbox'][0], 'texto': texto, 'marca': None, 'tam': round(sp[0]['size'])})
    for m in marcas:
        cerca = [r for r in resto if r['marca'] is None and abs(r['y'] - m['y']) < 8 and r['x'] > m['x']]
        if cerca:
            min(cerca, key=lambda r: abs(r['y'] - m['y']))['marca'] = m['marca']
    return sorted(resto, key=lambda r: r['y'])


def capitulo(pagina):
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            sp = l['spans'][0]
            t = ''.join(s['text'] for s in l['spans']).strip()
            if round(sp['size']) == 48 and re.fullmatch(r'\d{2}', t):
                return int(t)
    return None


def parse(doc):
    apartados, medidas, actual = [], [], None
    for numero in range(PRIMERA, len(doc) + 1):
        n = capitulo(doc[numero - 1])
        if n is not None and n == len(apartados) + 1:
            apartados.append({'titulo': TITULOS[n - 1], 'pagina': numero})
            actual = None
        if not apartados:
            continue
        for r in lineas(doc[numero - 1]):
            if r['tam'] >= 14:
                if SUBAPARTADO.match(r['texto']):
                    actual = None
                continue
            if r['marca'] is not None:
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [r['texto']]}
                medidas.append(actual)
            elif actual is not None:
                actual['piezas'].append(r['texto'])
    puntos = []
    for med in medidas:
        texto = unir(med['piezas'])
        titulo = re.split(r'(?<=[a-záéíóúñ0-9)])[.:]\s', texto, maxsplit=1)[0].rstrip('.:')
        if len(titulo) > 120:
            titulo = titulo[:117].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
        puntos.append({'apartado': med['apartado'], 'pagina': med['pagina'], 'titulo': titulo, 'texto': texto})
    return apartados, puntos


CFG = {
    'id': 'pp', 'partido': 'Partido Popular de Cantabria', 'siglas': 'PP',
    'comunidad': 'Cantabria', 'color': '#0056a7', 'claro': '#b7d4ee',
    'programa': 'Programa electoral autonómico 2023-2027',
    'subtitulo': 'Programa del PP de Cantabria para las elecciones al Parlamento de Cantabria del 28 de mayo de 2023',
    'elecciones': 'Elecciones al Parlamento de Cantabria · 28 de mayo de 2023',
    'pdf': '/programas/pp-programa-cantabria-2023.pdf', 'paginas': 202,
    'fuente': 'https://ppcantabria.org/wp-content/uploads/2026/10/ProgramaElectoralCantabria23-27.pdf',
    'unidad': 'medida', 'presentacion': '', 'presentacion_titulo': 'Programa electoral',
    'observaciones': [
        'Las medidas son las numeradas del programa. La lista de la página 9 reinicia la numeración en 1; aquí se cuentan por orden de aparición.',
        'Algunas medidas son listas con viñetas; se cuentan como una sola medida.',
    ],
    'retoques_titulos': {'cantabria': 'Cantabria'},
    'categorias': {1: 'empleo', 2: 'fiscalidad', 3: 'energia', 4: 'empleo', 5: 'rural', 6: 'infraestructuras', 7: 'administracion', 8: 'justicia', 9: 'social', 10: 'energia', 11: 'vivienda', 12: 'educacion', 13: 'educacion', 14: 'identidad', 15: 'sanidad', 16: 'social', 17: 'social', 18: 'territorio', 19: 'social', 20: 'social'},
    'excepciones': {}, 'cifras': [], 'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF del programa electoral autonómico del PP de Cantabria ({pdf}). Cada capítulo es un bloque y cada '
        'medida numerada es una medida ({n} en total); el título es su primera frase. La prosa que introduce cada subapartado no se '
        'cuenta. La categoría es la del capítulo. Los colectivos, las palancas y los territorios se detectan con palabras clave, por '
        'eso son una aproximación. El número de página es el del PDF.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA.replace('{pdf}', CFG['pdf']).replace('{n}', str(len(datos['medidas'])))
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
