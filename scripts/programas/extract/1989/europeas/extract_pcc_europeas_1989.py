"""Extrae el programa del PCC (Partit dels Comunistes de Catalunya) para las europeas del 15 de junio de 1989.

Es un folleto escaneado, «La proposta comunista», que el PCC presenta en coalición con el PCPE. El PDF tiene 26 páginas
(la cubierta en color y 25 páginas impresas; la página impresa n es la página n + 1 del PDF) y una capa de texto invisible
hecha con `scripts/programas/ocr_text_layer.py`. El texto sale de la transcripción
`scripts/data/1989/europeas/pcc-transcripcion.txt` (OCR de Tesseract en catalán con corrección de los fallos claros; «## n»
abre la página n del PDF y una línea en blanco separa dos párrafos).

Estructura del folleto:
  2        Presentación.
  3-13     Cinco capítulos: «1.- El PCC davant de les eleccions europees», «2.- Els comunistes davant de la CEE i l'Acta
           Única», «3.- L'entrada a la CE ha estat negativa per a Espanya», «4.- Coordinar el moviment comunista a Europa» y
           «5.- La proposta comunista: el programa electoral del PCC».
  13-26    Capítulo 5: nueve apartados de propuestas, cada uno con su título («Per una Europa de l'Atlàntic als Urals»…).

Bloques: los capítulos 1 a 4 forman uno (la posición del PCC ante la CE y las elecciones) y cada apartado del capítulo 5 es otro.
Propuestas: en el primer bloque, cada párrafo que fija una posición o un compromiso (verbo de acción); en el resto, cada viñeta
y cada párrafo, salvo los que solo describen la situación. Las cabeceras de capítulo, los números de página y la presentación no se cuentan.

Uso: python scripts/programas/extract_pcc_europeas_1989.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
import unicodedata
from pathlib import Path

from prog_lib import ejecutar, unir

RAIZ = Path(__file__).resolve().parents[5]
TRANSCRIPCION = RAIZ / 'scripts/data/1989/europeas/pcc-transcripcion.txt'

BLOQUES = [
    (None, 'La posició del PCC davant la CE, l\'Acta Única i les eleccions', 'exterior'),
    ("per una europa de l'atlantic als urals", "Per una Europa de l'Atlàntic als Urals", 'exterior'),
    ('per una europa de pau', "Per una Europa de pau. Per un món sense armes nuclears a l'any 2000", 'defensa'),
    ('en defensa de la sobirania nacional', 'En defensa de la sobirania nacional', 'democracia'),
    ('per la renegociacio del tractat', "Per la renegociació del Tractat d'Adhesió", 'empleo'),
    ('reequilibracio economica', 'Reequilibració econòmica, territorial i financera en el marc de la CEE', 'fiscalidad'),
    ('defensa dels drets sindicals', 'Defensa dels drets sindicals i les conquestes dels treballadors', 'empleo'),
    ('nou ordre economic internacional', 'Nou Ordre Econòmic Internacional (NOEI)', 'exterior'),
    ('drets democratics i llibertats', 'Drets democràtics i llibertats', 'democracia'),
    ('pel ple respecte al medi ambient', 'Pel ple respecte al medi ambient', 'energia'),
]

# Párrafos que solo describen la situación o presentan una lista: no son propuestas.
DESCRIPTIVOS = [
    r'^El Partit del Comunistes de Catalunya, conjuntament', r'^Vivim en un m', r'^La Comissi', r'^L.Acta Unica és un salt',
    r'^L.alt nivell de desenvolupament', r'^La lluita per la defensa del medi ambient', r'^Avui en dia', r'^Aprofitament integral', r'^En l.Europa a la qual aspirem',
    r'^Les eleccions al Parlament Europeu', r'^Els comunistes pensem que Europa és quelcom', r'^Aquesta constataci',
    r'^Independentment d.això', r'^Amb l.objectiu d.aconseguir un front ampli', r'^Fins ara', r'^Entre els efectes',
    r'^La proposta comunista que dóna resposta', r'^La necessitat de reforçar', r'^Davant d.aquests fets', r'^De res no serveix',
    r'^Les eleccions europees també', r'^En primer lloc', r'^El grau de relaci', r'^La proposta de configuraci',
]
COMPROMISO = re.compile(
    r"\b(?:proposa|proposen|proposem|planteja|reclama|rebutgem|rebutja|defensem|defensa|valora|valorem|exigeix|exigim|"
    r"reivindiquem|ens oposem|ens pronunciem|volem|vol|considerem|considera que és necessari|demanem|cal|caldrà|"
    r"hem d|ha de|han de|hauria de|estem a favor|és necessari|és urgent|la sortida d.Espanya)\b", re.I)
MARCA = re.compile(r'^[-–—.•]\s*')
ENCABEZADO_CAP = re.compile(r'^\d[.,]-?\s+\S')
RAPIDO = {'ds'}


def normal(texto):
    base = unicodedata.normalize('NFKD', texto).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9\' ,]', '', base).strip()


def leer_paginas():
    paginas, actual = {}, None
    for linea in TRANSCRIPCION.read_text(encoding='utf-8').split('\n'):
        if linea.startswith('## '):
            actual = int(linea[3:])
            paginas[actual] = []
        elif actual is not None and not linea.startswith('#'):
            paginas[actual].append(linea.rstrip())
    return paginas


def parrafos_de(lineas):
    resultado, actual = [], []
    for linea in lineas:
        texto = linea.strip()
        if not texto:
            if actual:
                resultado.append(actual)
                actual = []
            continue
        if re.fullmatch(r'\d{1,2}', texto) or texto in RAPIDO or re.fullmatch(r'[\W_]*', texto):
            continue
        if MARCA.match(texto) and actual and not actual[-1].endswith('-'):
            resultado.append(actual)
            actual = []
        actual.append(texto)
    if actual:
        resultado.append(actual)
    return resultado


def parse(doc):
    paginas = leer_paginas()
    apartados = []
    puntos = []
    bloque = 0
    anterior = None
    descartado = False
    apartados.append({'titulo': BLOQUES[0][1], 'pagina': 2})
    for pno in range(2, 27):
        for indice, lineas in enumerate(parrafos_de(paginas.get(pno, []))):
            texto = unir(lineas)
            sin_marca = MARCA.sub('', texto)
            # Un párrafo que sigue al anterior (cambio de página): empieza en minúscula, o el anterior no acabó la frase.
            sigue = not MARCA.match(texto) and (
                re.match(r'[a-zà-ú]', sin_marca)
                or (indice == 0 and anterior is not None and not re.search(r'[.!?:;]$', ' '.join(anterior['piezas']).strip())))
            if sigue and anterior is not None:
                anterior['piezas'].append(texto)
                continue
            if sigue and descartado:
                continue
            anterior = None
            descartado = True
            norma = normal(sin_marca)
            encontrado = next((i for i, (clave, _, _) in enumerate(BLOQUES) if clave and norma.startswith(clave)), None)
            if encontrado is not None:
                bloque = encontrado
                descartado = True
                apartados.append({'titulo': BLOQUES[bloque][1], 'pagina': pno})
                # Texto que sigue al título en el mismo párrafo: se descarta (introduce la lista).
                continue
            if ENCABEZADO_CAP.match(sin_marca) and len(sin_marca) < 100:
                continue
            if any(re.search(p, sin_marca) for p in DESCRIPTIVOS):
                continue
            if bloque == 0 and not (MARCA.match(texto) and COMPROMISO.search(sin_marca)) and not COMPROMISO.search(sin_marca):
                continue
            if len(sin_marca) < 25:
                continue
            punto = {'apartado': len(apartados), 'pagina': pno, 'piezas': [sin_marca]}
            puntos.append(punto)
            anterior = punto
            descartado = False
    for punto in puntos:
        punto['piezas'][-1] = re.sub(r'\s+[-—–]+\s*$', '', punto['piezas'][-1])
    return apartados, puntos


CFG = {
    'id': 'pcc',
    'partido': 'Partit dels Comunistes de Catalunya',
    'siglas': 'PCC',
    'color': '#c8102e',
    'claro': '#f2c4cb',
    'programa': 'La proposta comunista. Programa electoral 1989',
    'subtitulo': 'Programa del Partit dels Comunistes de Catalunya, en coalición con el PCPE, para las elecciones al Parlamento Europeo del 15 de junio de 1989',
    'elecciones': 'Elecciones al Parlamento Europeo · 15 de junio de 1989',
    'pdf': '/programas/pcc-programa-europeas-1989.pdf',
    'paginas': 27,
    'fuente': 'https://arxiujosepserradell.cat/wp-content/uploads/2020/11/1989-Programa-electoral-del-PCC-Eleccions-europees.pdf',
    'unidad': 'propuesta',
    'presentacion': '',
    'observaciones': [
        'Folleto escaneado en catalán, sin texto. El texto de este sitio es una transcripción por OCR (Tesseract, catalán) con corrección de los fallos claros: puede tener erratas, y se conservan las del impreso.',
        'El primer bloque reúne los capítulos 1 a 4 (posición ante la CE y las elecciones) y cada apartado del capítulo 5 es otro bloque. Cuenta como propuesta cada viñeta o párrafo que fija una posición o un compromiso; no se cuentan los párrafos que solo describen la situación.',
    ],
    'categorias': {i: c for i, (_, _, c) in enumerate(BLOQUES, 1)},
    'excepciones': {},
    'cifras': [
        {'valor': '35 horas', 'unidad': 'jornada laboral semanal',
         'texto': 'reducir la jornada laboral a 35 horas semanales sin bajar los salarios',
         'contexto': 'jornada laboral a 35 hores setmanals'},
        {'valor': '3 % PIB', 'unidad': 'inversión en investigación',
         'texto': 'subir la inversión en investigación del 0,7 % al 3 % del PIB, el óptimo de la CEE',
         'contexto': 'del 0,7% al 3% del PIB'},
        {'valor': '0,7 % PIB', 'unidad': 'ayuda al desarrollo',
         'texto': 'invertir el 0,7 % del PIB de cada país en ayuda a los países en vías de desarrollo',
         'contexto': 'Invertir el 0,7% del Producte Interior Brut'},
        {'valor': 'cada 6 meses', 'unidad': 'reunión conjunta de los sindicatos',
         'texto': 'derecho de los sindicatos a reunirse en sesión conjunta al menos cada seis meses',
         'contexto': 'com a mínim cada sis mesos'},
    ],
    'plazos': [
        {'prueba': "programa de desarmament nuclear per l'any 2000",
         'plazo': '2000', 'texto': 'Apoyar el programa soviético de desarme nuclear para el año 2000'},
    ],
    'orden_plazos': ['2000'],
    'deroga': {
        'Derogació de la disposició que retrassa fins el 1998': 'Disposición del Tratado de Adhesión que retrasa hasta 1998 la libre circulación de trabajadores españoles',
    },
}

NOTA = (
    'El PDF ({pdf}) es un folleto escaneado sin texto; el texto sale de su transcripción por OCR (Tesseract en catalán), con corrección de los fallos claros. '
    'Los capítulos 1 a 4 forman el primer bloque y cada apartado del capítulo 5 es otro; cada viñeta o párrafo que fija una posición o un compromiso cuenta como propuesta ({n} en total) '
    'y su título es la primera frase. Los párrafos descriptivos, las cabeceras y la presentación no se cuentan. '
    'La categoría es la del bloque. Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. '
    'El número de página es el del PDF (la página impresa n es la n + 1).'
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
