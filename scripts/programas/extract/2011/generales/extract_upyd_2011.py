# -*- coding: utf-8 -*-
"""Extrae el programa de UPyD de las generales del 20 de noviembre de 2011 al esquema compartido.

El PDF tiene 50 páginas (InDesign, Calibri):
- Página 2: cómo se elaboró el programa. Páginas 3-4: índice. Cuerpo en las páginas 5-49. Página 50: contraportada.
- Capítulo: «1 – REFORMA DE LA LEY ELECTORAL GENERAL», en mayúsculas. Apartado: «2.1 – …». Subapartado: «2.6.1 - …».
- Propuesta: «37 – …», número y raya al principio de la línea. Los números 86 y 87 aparecen dos veces y no hay 232.
- Texto Calibri de 11 y 12 pt; la negrita resalta frases dentro del texto. La cabecera y el pie usan Interstate.

Uso: python scripts/extract_upyd_2011.py <pdf> <salida.json> [--depurar <volcado.txt>]
     npm run data -- 2011/generales upyd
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
from extract_pacma import COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias, frase_con  # noqa: E402
from extract_upyd_2015 import limpiar, titulo_de  # noqa: E402

PAGINAS = 50
CUERPO = range(5, 50)
CAPITULOS = [
    'Reforma de la Ley Electoral General', 'Reforma de la Constitución y del Estado', 'Economía',
    'Educación, deporte e investigación', 'Políticas sociales', 'Sanidad', 'Justicia',
    'Transparencia y lucha contra la corrupción', 'Medio ambiente y gestión del territorio', 'Cultura',
    'Política internacional, cooperación y defensa',
]
# Los números que escribe el PDF, en orden.
NUMEROS = [*range(1, 88), 86, 87, *range(88, 232), *range(233, 424)]


def filas(documento, paginas):
    for numero in paginas:
        piezas = []
        for bloque in documento[numero - 1].get_text('dict')['blocks']:
            for linea in bloque.get('lines', []):
                for s in linea['spans']:
                    if s['text'].strip() and not s['font'].startswith('Interstate'):
                        piezas.append(s)
        piezas.sort(key=lambda s: s['origin'][1])
        grupos = []
        for s in piezas:
            if grupos and s['origin'][1] - grupos[-1][0]['origin'][1] < 4:
                grupos[-1].append(s)
            else:
                grupos.append([s])
        for grupo in grupos:
            grupo.sort(key=lambda s: s['bbox'][0])
            texto, derecha = '', None
            for s in grupo:
                if derecha is not None and s['bbox'][0] - derecha > 1.5 and not texto.endswith(' '):
                    texto += ' '
                texto += s['text']
                derecha = s['bbox'][2]
            primera = grupo[0]
            texto = limpiar(texto)
            if texto:
                yield {'pagina': numero, 'y': primera['origin'][1], 'x': primera['bbox'][0], 'texto': texto,
                       'negrita': 'Bold' in primera['font']}


class Parrafos:
    def __init__(self):
        self.hechos, self.abierto, self.previa = [], '', None

    def cerrar(self):
        if self.abierto:
            # Los resaltados en negrita dejan un espacio antes de la puntuación.
            self.hechos.append(re.sub(r' ([,.;:])(?=\s|$)', r'\1', limpiar(self.abierto)))
        self.abierto = ''

    def añadir(self, fila, texto, nuevo=False):
        previa = self.previa
        if previa is not None and fila['pagina'] == previa['pagina']:
            nuevo = nuevo or fila['y'] - previa['y'] > 19
        elif previa is not None:
            nuevo = nuevo or re.search(r'[.!?]["”»]?$', previa['texto']) is not None
        if nuevo:
            self.cerrar()
        if not self.abierto:
            self.abierto = texto
        elif self.abierto.endswith('-') and self.abierto[-2:-1].isalpha() and texto[:1].islower():
            self.abierto = self.abierto[:-1] + texto
        else:
            self.abierto += ' ' + texto
        self.previa = fila

    def texto(self):
        self.cerrar()
        return '\n\n'.join(self.hechos)


def extraer(pdf):
    documento = fitz.open(pdf)
    bloques, secciones, medidas = [], [], []
    destino = rotulo = None

    def nueva_seccion(codigo, titulo, pagina):
        secciones.append({'id': codigo, 'bloque': len(bloques), 'pagina': pagina, 'titulo': titulo,
                          'subapartados': [], 'intro': Parrafos()})
        return secciones[-1]

    def seccion_actual(pagina):
        if not secciones or secciones[-1]['bloque'] != len(bloques):
            # Capítulo sin apartados: es su propia sección.
            nueva_seccion(f'{len(bloques)}.0', CAPITULOS[len(bloques) - 1], pagina)
        return secciones[-1]

    for fila in filas(documento, CUERPO):
        texto = fila['texto']
        capitulo = re.match(r'(\d{1,2})\s*[–-]\s*([A-ZÁÉÍÓÚÑ ,]{5,})$', texto)
        if capitulo and int(capitulo.group(1)) == len(bloques) + 1:
            bloques.append({'id': len(bloques) + 1, 'pagina': fila['pagina']})
            destino = rotulo = None
            continue
        sub = re.match(r'(\d{1,2}\.\d{1,2}\.\d{1,2})\s*[–-]\s*(.*)', texto)
        if sub:
            seccion = seccion_actual(fila['pagina'])
            seccion['subapartados'].append({'titulo': sub.group(2)})
            destino, rotulo = None, None
            continue
        apartado = re.match(r'(\d{1,2})\.(\d{1,2})\s*[–-]\s*(.*)', texto)
        if apartado and fila['negrita'] or apartado and texto.startswith('1.8 '):
            # El PDF numera «1.8» el apartado 3.8.
            seccion = nueva_seccion(f'{len(bloques)}.{apartado.group(2)}', apartado.group(3), fila['pagina'])
            rotulo, destino = (seccion, fila), None
            continue
        numero = re.match(r'(\d{1,3})\s*[–-]\s*(.*)', texto)
        if numero and len(medidas) < len(NUMEROS) and int(numero.group(1)) == NUMEROS[len(medidas)]:
            seccion = seccion_actual(fila['pagina'])
            dentro = seccion['subapartados'] and fila['x'] > 100
            medidas.append({'n': len(medidas) + 1, 'numero': int(numero.group(1)), 'bloque': len(bloques),
                            'seccion': seccion['id'], 'pagina': fila['pagina'],
                            'subapartado': len(seccion['subapartados']) - 1 if dentro else None, 'cuerpo': Parrafos()})
            rotulo, destino = None, medidas[-1]['cuerpo']
            destino.añadir(fila, numero.group(2).lstrip('–- '))
            continue
        if rotulo and fila['negrita'] and fila['pagina'] == rotulo[1]['pagina'] and fila['y'] - rotulo[1]['y'] < 18:
            rotulo[0]['titulo'] += ' ' + texto
            rotulo = (rotulo[0], fila)
            continue
        rotulo = None
        if destino is None:
            destino = seccion_actual(fila['pagina'])['intro']
        punto = re.match(r'([a-z])\)\s*[–-]?\s*(.*)', texto)
        if punto:
            destino.añadir(fila, f'– {punto.group(1)}) {punto.group(2)}', nuevo=True)
        else:
            destino.añadir(fila, texto)
    for s in secciones:
        s['intro'] = s['intro'].texto()
        s['titulo'] = limpiar(s['titulo']).rstrip(' .')
    for m in medidas:
        m['texto'] = m.pop('cuerpo').texto()
    return documento, bloques, secciones, medidas


def presentacion(documento):
    parrafos = Parrafos()
    for fila in list(filas(documento, [2]))[1:]:
        punto = re.match(r'[a-z]\.\s', fila['texto'])
        parrafos.añadir(fila, fila['texto'], nuevo=bool(punto))
    return parrafos.texto()


# Categoría base de cada apartado y, después, las excepciones propuesta a propuesta.
SECCION = {
    '1.0': 'democracia', '1.2': 'democracia', '2.1': 'territorio', '2.2': 'democracia', '2.3': 'identidad',
    '2.4': 'identidad', '2.5': 'democracia', '2.6': 'justicia', '2.7': 'democracia', '2.8': 'administracion',
    '3.1': 'administracion', '3.2': 'territorio', '3.3': 'territorio', '3.4': 'innovacion', '3.5': 'fiscalidad',
    '3.6': 'empleo', '3.7': 'innovacion', '3.8': 'energia', '3.9': 'infraestructuras', '3.10': 'infraestructuras',
    '3.11': 'rural', '4.1': 'educacion', '4.2': 'educacion', '4.3': 'identidad', '5.1': 'social', '5.2': 'vivienda',
    '5.3': 'social', '5.4': 'social', '5.5': 'inmigracion', '5.6': 'familia', '5.7': 'seguridad', '6.1': 'sanidad',
    '6.2': 'sanidad', '6.3': 'sanidad', '6.4': 'sanidad', '6.5': 'sanidad', '7.0': 'justicia', '8.1': 'democracia',
    '8.2': 'administracion', '9.0': 'energia', '10.1': 'identidad', '10.2': 'identidad', '10.3': 'identidad',
    '11.1': 'exterior', '11.2': 'exterior', '11.3': 'defensa',
}
EXCEPCIONES = {
    'administracion': [17, 137, 143, 328],
    'territorio': [32, 43],
    'infraestructuras': [37],
    'fiscalidad': [52],
    'familia': [94, 244],
    'vivienda': [125, 126, 127, 129, 130, 131, 132],
    'energia': [128],
    'innovacion': [139, 201, 202, 203, 204, 205, 206, 207, 208, 209, 210, 378, 379],
    'democracia': [142, 329, 330, 343, 344],
    'social': [144, 250, 257],
    'empleo': [226, 243],
    'seguridad': [251],
    'exterior': [258],
    'justicia': [324, 326, 327, 355],
    'rural': [353, 354],
    'inmigracion': [395, 396, 397, 398],
}

DEROGA = {
    305: 'La normativa procesal que restringe el derecho a la tutela judicial',
    318: 'La Ley Orgánica 12/2011, sobre el retorno de jueces y fiscales con cargo público',
    366: 'La llamada «Ley Sinde» y los monopolios de las sociedades de gestión de derechos de autor',
}

# (valor, unidad, descripción, propuesta, prueba literal)
CIFRAS = [
    ('400', 'diputados', 'en lugar de 350, con una fórmula más proporcional', 2, 'Aumento del número de diputados de 350 a 400'),
    ('200', 'diputados', 'elegidos en una circunscripción única nacional', 4,
     'Los 200 Diputados restantes se elegirán en una circunscripción única'),
    ('5.000', 'habitantes', 'como umbral para fusionar ayuntamientos', 16, 'ayuntamientos menores de 5.000 habitantes'),
    ('15', 'magistrados', 'en el Tribunal Constitucional, en lugar de 12', 26, 'pasará de 12 a 15 magistrados'),
    ('500.000', 'firmas', 'para que los ciudadanos pidan un referéndum', 28, 'al menos 500.000 firmas acreditadas'),
    ('42.000 millones', 'de euros', 'de recorte del gasto público superfluo, el 4 % del PIB', 31,
     'reducir en 42.000 millones € (4% del PIB)'),
    ('80 %', 'de los entes', 'autonómicos y municipales no administrativos, como recorte aproximado', 40, 'sobre un 80%'),
    ('20 %', 'a 100 Mbps', 'de los puntos de conexión a Internet en 2015', 133,
     'el 20% de los puntos de conexión disponga en el año 2015 de una velocidad de 100 Mbps'),
    ('10 Mbps', 'para todos', 'como velocidad mínima antes de 2013', 134, 'una velocidad mínima de 10 Mbps antes de 2013'),
    ('2 %', 'del PIB en I+D+i', 'como inversión mínima durante la legislatura', 203, 'inversión mínima en I+D+i del 2% del PIB'),
    ('2', 'legislaturas', 'como límite de mandatos de los cargos públicos', 329,
     'limitación de los mandatos a un máximo de dos legislaturas'),
    ('4 %', 'IVA', 'superreducido para los libros electrónicos', 384, 'tipo superreducido (4%)'),
]
PLAZOS = [
    (56, 'De inmediato', 'Reforma de la administración local y de su financiación', 'Abordar de manera inmediata'),
    (134, 'Antes de 2013', 'Acceso a Internet de 10 Mbps en todo el territorio', 'antes de 2013'),
    (133, 'En 2015', 'Redes de 100 Mbps para el 20 % de los puntos de conexión', 'en el año 2015'),
    (203, 'En la legislatura', 'Pacto de Estado con una inversión mínima en I+D+i', 'para toda la legislatura'),
]
ORDEN_PLAZOS = ['De inmediato', 'Antes de 2013', 'En 2015', 'En la legislatura']


def mayuscula(texto):
    return texto[:1].upper() + texto[1:]


def crear_programa(pdf, actual):
    documento, bloques, secciones, medidas = extraer(pdf)
    if len(documento) != PAGINAS or len(bloques) != len(CAPITULOS) or len(medidas) != len(NUMEROS):
        raise ValueError(f'Se esperaban {PAGINAS} páginas, {len(CAPITULOS)} capítulos y {len(NUMEROS)} propuestas: '
                         f'{len(documento)}, {len(bloques)}, {len(medidas)}')
    categoria = {n: c for c, ns in EXCEPCIONES.items() for n in ns}
    if len(categoria) != sum(map(len, EXCEPCIONES.values())):
        raise ValueError('Una propuesta tiene dos excepciones de categoría')

    salida = []
    for m in medidas:
        if not m['texto']:
            raise ValueError(f"La propuesta {m['n']} no tiene texto")
        titulo = mayuscula(titulo_de(m['texto']))
        deroga = DEROGA.get(m['n'])
        if bool(deroga) != bool(re.search('derog', m['texto'], re.I)):
            raise ValueError(f"La propuesta {m['n']}: revisar «derogar»")
        salida.append({
            'n': m['n'], 'bloque': m['bloque'], 'seccion': m['seccion'], 'pagina': m['pagina'],
            'subapartado': m['subapartado'], 'titulo': titulo, 'tituloFrase': titulo, 'texto': m['texto'],
            'oculta': False, 'categoria': categoria.get(m['n'], SECCION[m['seccion']]),
            'colectivos': coincidencias(m['texto'], COLECTIVOS), 'palancas': coincidencias(m['texto'], PALANCAS),
            'territorios': coincidencias(m['texto'], TERRITORIOS), 'cifras': [], 'plazo': None, 'deroga': deroga,
        })
    por_n = {m['n']: m for m in salida}

    cifras, plazos = [], []
    for valor, unidad, descripcion, n, prueba in CIFRAS:
        medida = por_n[n]
        if prueba not in medida['texto']:
            raise ValueError(f'La cifra «{valor}» no aparece en la propuesta {n}: «{prueba}»')
        cifras.append({'valor': valor, 'unidad': unidad, 'texto': descripcion, 'contexto': prueba, 'medida': n})
        entera = frase_con(medida['texto'], prueba)
        if entera not in medida['cifras']:
            medida['cifras'].append(entera)
    for n, plazo, descripcion, prueba in PLAZOS:
        if prueba not in por_n[n]['texto']:
            raise ValueError(f'El plazo «{plazo}» no aparece en la propuesta {n}: «{prueba}»')
        por_n[n]['plazo'] = plazo
        plazos.append({'plazo': plazo, 'texto': descripcion, 'medida': n})
    plazos.sort(key=lambda p: (ORDEN_PLAZOS.index(p['plazo']), p['medida']))

    titulos = [{'id': b['id'], 'titulo': CAPITULOS[b['id'] - 1], 'lema': '', 'cita': '', 'intro': '',
                'pagina': b['pagina']} for b in bloques]
    programa = {clave: actual[clave] for clave in ('id', 'partido', 'siglas', 'color', 'colorClaro', 'resultados')
                if clave in actual}
    programa.update({
        'vacio': False, 'programa': 'Programa electoral 20N', 'subtitulo': 'Elecciones Generales 2011',
        'elecciones': 'Elecciones generales · 20 de noviembre de 2011',
        'observaciones': [
            'El archivo no viene de la web del partido: es la copia del servidor s01.s3c.es. No se encontró una copia '
            'oficial ni una copia oficial archivada.',
            'El PDF numera sus propuestas hasta la 423: repite los números 86 y 87 y salta el 232. Aquí van numeradas '
            f'del 1 al {len(salida)} en el orden del documento. El apartado de política energética aparece como «1.8».',
        ],
        'pdf': '/programas/upyd-programa-20n-2011.pdf',
        'fuentePdf': 'https://s01.s3c.es/imag3/pdf/elecciones/UPyD.pdf',
        'fuenteNoOficial': True, 'paginas': len(documento), 'fechaPdf': '2011-10-26',
        'unidadMedida': 'propuesta', 'unidadMedidas': 'propuestas',
        'presentacion': {'titulo': 'Cómo se elaboró el programa', 'texto': presentacion(documento)},
        'cifras': cifras, 'plazos': plazos, 'ordenPlazos': ORDEN_PLAZOS, 'verbos': [],
        'bloques': titulos,
        'secciones': [{'id': x['id'], 'bloque': x['bloque'], 'titulo': x['titulo'], 'tituloFrase': x['titulo'],
                       'intro': x['intro'], 'pagina': x['pagina'],
                       'subapartados': [{'titulo': y['titulo'].rstrip(' .:'), 'intro': ''} for y in x['subapartados']]}
                      for x in secciones],
        'medidas': salida,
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
                archivo.write(f"\n### {m['n']} [{m['seccion']}] p.{m['pagina']} {m['categoria']} | {m['titulo']}\n{m['texto']}\n")
    print('secciones', len(programa['secciones']), 'propuestas', len(programa['medidas']))
    print('categorías', Counter(m['categoria'] for m in programa['medidas']).most_common())


if __name__ == '__main__':
    main()
