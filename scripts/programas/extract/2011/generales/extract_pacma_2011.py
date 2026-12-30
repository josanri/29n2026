"""Extrae el programa de PACMA de las generales del 20 de noviembre de 2011 al esquema compartido.

El PDF oficial tiene 24 páginas en una columna:
- Página 3: «Principales propuestas electorales», diez puntos que resumen el programa. No son propuestas aparte.
- Página 4: introducción. Cuerpo desde la página 5.
- Área: Arial en negrita de 13 pt. Debajo, un texto de entrada y las propuestas.
- Propuesta: número correlativo (1-65) y título en negrita de 11 pt; el texto sigue en la misma línea.
- Las listas usan «•» (fuente Symbol) o un guion.
- La cabecera (letra de 9 pt) y el número de página (fuente Calibri) se quitan.

Cada área es un bloque con una sola sección. Cada punto numerado es una propuesta, con el título en negrita.

Uso: python scripts/extract_pacma_2011.py <pdf> <salida.json> [--depurar <volcado.txt>]
     npm run data -- 2011/generales pacma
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
from collections import Counter
from pathlib import Path

import fitz

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_pacma import COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias, frase, frase_con  # noqa: E402
from extract_pacma_2019 import limpiar, unir  # noqa: E402

PAGINAS = 24
PROPUESTAS = 65
PRESENTACION = 4
PRIMERA_PAGINA = 5


def filas(documento, paginas):
    """Las líneas de cada página, de arriba abajo, con sus trozos en orden."""
    for numero in paginas:
        piezas = []
        for bloque in documento[numero - 1].get_text('dict')['blocks']:
            for linea in bloque.get('lines', []):
                for span in linea['spans']:
                    if span['text'].strip() and span['size'] > 9.5 and not span['font'].startswith('Calibri'):
                        piezas.append(span)
        piezas.sort(key=lambda p: p['origin'][1])
        grupos = []
        for pieza in piezas:
            if grupos and pieza['origin'][1] - grupos[-1][0]['origin'][1] < 4:
                grupos[-1].append(pieza)
            else:
                grupos.append([pieza])
        for grupo in grupos:
            grupo.sort(key=lambda p: p['bbox'][0])
            vineta = grupo[0]['font'].startswith('Symbol')
            if vineta:
                grupo = grupo[1:]
            negrita = resto = ''
            anterior = None
            for pieza in grupo:
                hueco = ' ' if anterior and pieza['bbox'][0] - anterior['bbox'][2] > 1.5 else ''
                if 'Bold' in pieza['font'] and not resto:
                    negrita += hueco + pieza['text']
                else:
                    resto += hueco + pieza['text']
                anterior = pieza
            yield {'pagina': numero, 'y': grupo[0]['origin'][1], 'x': grupo[0]['bbox'][0],
                   'tam': round(grupo[0]['size']), 'negrita': limpiar(negrita), 'texto': limpiar(negrita + resto),
                   'resto': limpiar(resto), 'vineta': vineta}


class Parrafos:
    def __init__(self):
        self.hechos, self.abierto, self.previa = [], [], None

    def cerrar(self):
        if self.abierto:
            self.hechos.append(unir(self.abierto))
        self.abierto = []

    def anadir(self, linea, texto=None):
        texto = linea['texto'] if texto is None else texto
        previa = self.previa
        junta = previa and previa['pagina'] == linea['pagina']
        guion = re.match(r'^-\s+', texto)
        nuevo = (
            linea['vineta'] or guion or previa is None
            or (junta and linea['y'] - previa['y'] > 19)
            or (junta and linea['x'] < previa['x'] - 15)
        )
        if nuevo:
            self.cerrar()
        if guion:
            texto = texto[guion.end():]
        if linea['vineta'] or guion:
            texto = f'– {texto}'
        if texto:
            self.abierto.append(texto)
        self.previa = linea

    def texto(self):
        self.cerrar()
        return '\n\n'.join(self.hechos)


def extraer(pdf):
    documento = fitz.open(pdf)
    areas, propuestas = [], []
    actual = rotulo = None
    for linea in filas(documento, range(PRIMERA_PAGINA, len(documento) + 1)):
        if linea['tam'] >= 13:
            if rotulo and linea['pagina'] == rotulo['pagina'] and linea['y'] - rotulo['y'] < 20:
                areas[-1]['partes'].append(linea['texto'])
            else:
                areas.append({'id': len(areas) + 1, 'pagina': linea['pagina'], 'partes': [linea['texto']],
                              'entrada': Parrafos()})
                actual = None
            rotulo = linea
            continue
        rotulo = None
        numero = re.match(r'^(\d{1,2})\.\s*(.*)$', linea['negrita'])
        if numero and int(numero.group(1)) == len(propuestas) + 1:
            actual = {'n': len(propuestas) + 1, 'bloque': len(areas), 'pagina': linea['pagina'],
                      'titulo': [numero.group(2)], 'abierto': not linea['resto'], 'parrafos': Parrafos()}
            propuestas.append(actual)
            actual['parrafos'].anadir(linea, linea['resto'])
            continue
        if actual and actual['abierto']:
            if linea['negrita']:
                actual['titulo'].append(linea['negrita'])
                actual['abierto'] = not linea['resto']
                actual['parrafos'].anadir(linea, linea['resto'])
                continue
            actual['abierto'] = False
        (actual['parrafos'] if actual else areas[-1]['entrada']).anadir(linea)
    for area in areas:
        area['titulo'] = unir(area.pop('partes'))
        area['entrada'] = area['entrada'].texto()
    for propuesta in propuestas:
        propuesta['titulo'] = unir(propuesta['titulo'])
        propuesta['texto'] = propuesta.pop('parrafos').texto()
    return documento, areas, propuestas


BLOQUES = [
    'Educación', 'Cultura', 'Democracia participativa', 'Política exterior', 'Economía', 'Justicia',
    'Sanidad, política social e igualdad', 'Trabajo y asuntos sociales', 'Fomento', 'Ciencia y tecnología',
    'Políticas ambientales y para la defensa de los animales salvajes',
]

# Mismo criterio que los demás programas de PACMA: la taxonomía común no tiene una categoría de protección animal.
CATEGORIAS = {
    'educacion': (1, 3, 4, 6, 10),
    'justicia': (2, 25, 31, 37, 38, 39, 40, 41, 43, 44, 45, 46),
    'social': (5, 53, 55),
    'identidad': (7, 8, 11, 12, 14, 15, 16),
    'administracion': (9, 17),
    'rural': (13, 27, 32, 35, 36, 58, 62),
    'democracia': (18, 19, 20, 21, 22, 23, 34),
    'exterior': (24, 26, 28, 29),
    'empleo': (30, 50, 51),
    'fiscalidad': (33,),
    'energia': (42, 63, 65),
    'sanidad': (47, 48),
    'vivienda': (49,),
    'infraestructuras': (52, 54, 64),
    'innovacion': (56, 57, 59, 60, 61),
}

DEROGA = {
    39: 'La legislación sobre animales potencialmente peligrosos (Ley 50/1999 y Real Decreto 287/2002)',
    62: 'La Ley del Patrimonio Natural y la Biodiversidad',
}

# (valor, unidad, descripción, propuesta, prueba literal)
CIFRAS = [
    ('20', 'alumnos por aula', 'como máximo en las enseñanzas obligatorias', 10, 'Limitar a un máximo de 20 los alumnos por aula'),
    ('100.000', 'firmas', 'para presentar una iniciativa legislativa popular, en vez de 500.000', 20,
     'reduciremos a 100.000 el número de firmas'),
    ('0,7 %', 'del PIB', 'como meta de la Ayuda Oficial al Desarrollo', 28, 'hasta alcanzar el 0,7% del Producto Interior Bruto'),
    ('50 %', 'menos de sueldo', 'para diputados y senadores', 34, 'Reduciremos el sueldo de diputados y de senadores en un 50%'),
    ('3 años', 'de cárcel', 'como pena mínima por maltrato animal', 37, 'un límite inferior de tres años de cárcel'),
    ('20 años', 'de inhabilitación', 'como máximo para oficios relacionados con animales', 37,
     'inhabilitación especial hasta los veinte años'),
    ('50 €', 'en regalos', 'a partir de ese precio, un regalo no declarado a un político es cohecho', 45,
     'precio sea superior a 50 euros'),
]

NO_VERBOS = {'veremos', 'cansaremos'}


def presentacion(documento):
    parrafos = Parrafos()
    for linea in filas(documento, [PRESENTACION]):
        if linea['tam'] < 13:
            parrafos.anadir(linea)
    return parrafos.texto()


def crear_programa(pdf, actual):
    documento, areas, propuestas = extraer(pdf)
    if len(documento) != PAGINAS or len(areas) != len(BLOQUES) or len(propuestas) != PROPUESTAS:
        raise ValueError(f'Se esperaban {PAGINAS} páginas, {len(BLOQUES)} áreas y {PROPUESTAS} propuestas; hay '
                         f'{len(documento)}, {len(areas)} y {len(propuestas)}')
    categoria = {n: nombre for nombre, numeros in CATEGORIAS.items() for n in numeros}
    if sorted(categoria) != list(range(1, PROPUESTAS + 1)) or sum(map(len, CATEGORIAS.values())) != PROPUESTAS:
        raise ValueError('Cada propuesta tiene que tener una sola categoría')

    bloques, secciones, medidas = [], [], []
    for area, titulo in zip(areas, BLOQUES):
        bloques.append({'id': area['id'], 'titulo': titulo, 'lema': '', 'cita': '', 'intro': area['entrada'],
                        'pagina': area['pagina']})
        secciones.append({'id': str(area['id']), 'bloque': area['id'], 'titulo': titulo, 'tituloFrase': titulo,
                          'intro': '', 'pagina': area['pagina'], 'subapartados': []})
    for p in propuestas:
        titulo, texto = p['titulo'].rstrip(' .'), p['texto']
        completo = f'{titulo} {texto}'
        deroga = DEROGA.get(p['n'])
        if deroga and not re.search('derog', completo, re.I):
            raise ValueError(f"La propuesta {p['n']} no dice «derogar»")
        medidas.append({
            'n': p['n'], 'bloque': p['bloque'], 'seccion': str(p['bloque']), 'pagina': p['pagina'],
            'subapartado': None, 'titulo': titulo, 'tituloFrase': frase(titulo), 'texto': texto, 'oculta': False,
            'categoria': categoria[p['n']],
            'colectivos': coincidencias(completo, COLECTIVOS), 'palancas': coincidencias(completo, PALANCAS),
            'territorios': coincidencias(completo, TERRITORIOS), 'cifras': [], 'plazo': None, 'deroga': deroga,
        })

    cifras = []
    for valor, unidad, descripcion, n, prueba in CIFRAS:
        medida = medidas[n - 1]
        if prueba not in medida['texto']:
            raise ValueError(f'La cifra «{valor}» no aparece en la propuesta {n}: «{prueba}»')
        cifras.append({'valor': valor, 'unidad': unidad, 'texto': descripcion, 'contexto': prueba, 'medida': n})
        entera = frase_con(medida['texto'], prueba)
        if entera not in medida['cifras']:
            medida['cifras'].append(entera)

    verbos = Counter(
        v for m in medidas for v in re.findall(r'\b([a-záéíóúñ]{3,}(?:aremos|eremos|iremos))\b',
                                               f"{m['titulo']} {m['texto']}".lower())
        if v not in NO_VERBOS
    )
    programa = {clave: actual[clave] for clave in ('id', 'partido', 'siglas', 'color', 'colorClaro', 'resultados')
                if clave in actual}
    programa.update({
        'vacio': False, 'programa': 'Programa electoral 20N',
        'subtitulo': 'Elecciones a las Cortes Generales',
        'elecciones': 'Elecciones generales · 20 de noviembre de 2011',
        'observaciones': [
            'La página 3 resume el programa en diez «Principales propuestas electorales». No se cuentan aparte: '
            'las propuestas son los 65 puntos numerados del cuerpo.',
            'La taxonomía común no tiene una categoría de protección animal. Cada propuesta va a la categoría más '
            'cercana: el marco legal y penal a «Justicia», la caza, la ganadería y la fauna a «Campo, mar y mundo '
            'rural», y los espectáculos con animales a «Lengua, cultura y memoria».',
        ],
        'pdf': '/programas/pacma-programa-20n-2011.pdf',
        'fuentePdf': 'https://pacma.es/wp-content/uploads/2015/08/Programa-electoral-elecciones-generales-2011-castellano.pdf',
        'paginas': len(documento), 'fechaPdf': '2011-10-31',
        'unidadMedida': 'propuesta', 'unidadMedidas': 'propuestas',
        'presentacion': {'titulo': 'Introducción', 'texto': presentacion(documento)},
        'cifras': cifras, 'plazos': [], 'ordenPlazos': [],
        'verbos': [{'verbo': v, 'n': c} for v, c in verbos.most_common(15)] if sum(verbos.values()) >= 60 else [],
        'bloques': bloques, 'secciones': secciones, 'medidas': medidas,
    })
    return programa


def main():
    pdf, salida = sys.argv[1:3]
    actual = json.loads(Path(salida).read_text(encoding='utf-8'))
    programa = crear_programa(pdf, actual)
    Path(salida).write_text(json.dumps(programa, ensure_ascii=False, indent=1), encoding='utf-8')
    if '--depurar' in sys.argv:
        with open(sys.argv[sys.argv.index('--depurar') + 1], 'w', encoding='utf-8') as archivo:
            for m in programa['medidas']:
                archivo.write(f"\n### {m['n']} p.{m['pagina']} {m['categoria']} | {m['titulo']}\n{m['texto']}\n")
    print('propuestas', len(programa['medidas']), 'cifras', len(programa['cifras']), 'verbos', programa['verbos'][:5])
    print('categorías', Counter(m['categoria'] for m in programa['medidas']).most_common())


if __name__ == '__main__':
    main()
