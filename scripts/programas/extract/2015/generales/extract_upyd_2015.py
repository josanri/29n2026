# -*- coding: utf-8 -*-
"""Extrae el programa de UPyD de las generales de 2015 (20D) al esquema compartido.

El PDF tiene 80 páginas (InDesign, familia Gotham):
- Página 2: palabras del candidato. Páginas 3-5: índice. Cuerpo en las páginas 6-79. Página 80: contraportada.
- Capítulo: GothamBold de 22 pt rosa («1. Reforma de la Constitución española y del Estado»).
- Apartado: «1.1.» en GothamBold de 17 pt y su título en 14 pt gris. Subapartado: «1.3.1.» en 12 pt gris.
- Propuesta: número en GothamBold negro al margen (x = 36); los números son correlativos en todo el programa (el 16 no va en negrita).
- Texto GothamBook de 12 pt; los resaltados rosas forman parte del texto. Subpuntos «a.», «b.» sangrados (x = 64).
- La cabecera (por encima de y = 90) y el pie (por debajo de y = 790) se quitan.

Uso: python scripts/extract_upyd_2015.py <pdf> <salida.json> [--depurar <volcado.txt>]
     npm run data -- 2015/generales upyd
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
from collections import Counter
from pathlib import Path

import fitz

sys.path.insert(0, str(Path(__file__).resolve().parent))

from extract_pacma import COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias, frase_con  # noqa: E402

PAGINAS = 80
CUERPO = range(6, 80)
ROSA, NEGRO = 0xEC008C, 0x000000


def limpiar(texto):
    for mal, bien in (('ﬁ', 'fi'), ('ﬂ', 'fl'), ('­', ''), (' ', ' ')):
        texto = texto.replace(mal, bien)
    return re.sub(r'\s+', ' ', unicodedata.normalize('NFC', texto)).strip()


def filas(documento, paginas):
    for numero in paginas:
        piezas = []
        for bloque in documento[numero - 1].get_text('dict')['blocks']:
            for linea in bloque.get('lines', []):
                for s in linea['spans']:
                    if s['text'].strip() and 90 < s['origin'][1] < 790:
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
            yield {'pagina': numero, 'y': primera['origin'][1], 'x': primera['bbox'][0], 'texto': limpiar(texto),
                   'tam': round(primera['size']), 'negrita': 'Bold' in primera['font'], 'color': primera['color']}


class Parrafos:
    def __init__(self):
        self.hechos, self.abierto, self.previa = [], '', None

    def cerrar(self):
        if self.abierto:
            self.hechos.append(limpiar(self.abierto))
        self.abierto = ''

    def añadir(self, fila, texto, nuevo=False):
        previa = self.previa
        if previa is not None:
            if fila['pagina'] == previa['pagina']:
                nuevo = nuevo or fila['y'] - previa['y'] > 27
            else:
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
    """(documento, bloques, secciones, medidas) tal como están en el PDF."""
    documento = fitz.open(pdf)
    bloques, secciones, medidas = [], [], []
    destino = None
    rotulo = None
    for fila in filas(documento, CUERPO):
        texto = fila['texto']
        if fila['tam'] >= 20:
            nuevo = re.match(r'(\d{1,2})\s?\.\s*(.+)', texto)
            if nuevo and int(nuevo.group(1)) == len(bloques) + 1:
                bloques.append({'id': len(bloques) + 1, 'pagina': fila['pagina'], 'titulo': nuevo.group(2)})
                rotulo, destino = bloques[-1], None
            else:
                bloques[-1]['titulo'] += ' ' + texto
            continue
        apartado = re.match(r'(\d{1,2}\.\d{1,2})\.?\s*(.*)', texto)
        if apartado and fila['negrita'] and fila['tam'] >= 15 and fila['x'] < 40:
            secciones.append({'id': apartado.group(1), 'bloque': len(bloques), 'pagina': fila['pagina'],
                              'titulo': apartado.group(2), 'subapartados': [], 'intro': Parrafos()})
            rotulo, destino = secciones[-1], secciones[-1]['intro']
            continue
        sub = re.match(r'(\d{1,2}\.\d{1,2}\.\d{1,2})\.?\s*(.*)', texto)
        if sub and fila['negrita'] and fila['x'] < 40:
            secciones[-1]['subapartados'].append({'id': sub.group(1), 'titulo': sub.group(2)})
            rotulo, destino = secciones[-1]['subapartados'][-1], None
            continue
        numero = re.match(r'(\d{1,3})\s?\.\s*(.*)', texto)
        if numero and fila['x'] < 40 and int(numero.group(1)) == len(medidas) + 1:
            if not secciones or secciones[-1]['bloque'] != len(bloques):
                # Capítulo sin apartados: es su propia sección.
                secciones.append({'id': f'{len(bloques)}.0', 'bloque': len(bloques), 'pagina': fila['pagina'],
                                  'titulo': bloques[-1]['titulo'], 'subapartados': [], 'intro': Parrafos()})
            seccion = secciones[-1]
            sub_actual = len(seccion['subapartados']) - 1 if seccion['subapartados'] else None
            medidas.append({'n': len(medidas) + 1, 'bloque': len(bloques), 'seccion': seccion['id'],
                            'subapartado': sub_actual, 'pagina': fila['pagina'], 'cuerpo': Parrafos()})
            rotulo, destino = None, medidas[-1]['cuerpo']
            destino.añadir(fila, numero.group(2))
            continue
        if rotulo is not None and (fila['negrita'] or fila['color'] == 0x4D4D4F) and fila['tam'] >= 12 \
                and (destino is None or not destino.abierto):
            rotulo['titulo'] = limpiar(f"{rotulo['titulo']} {texto}")
            continue
        if destino is None:
            if not secciones or secciones[-1]['bloque'] != len(bloques):
                secciones.append({'id': f'{len(bloques)}.0', 'bloque': len(bloques), 'pagina': fila['pagina'],
                                  'titulo': bloques[-1]['titulo'], 'subapartados': [], 'intro': Parrafos()})
            destino = secciones[-1]['intro']
        rotulo = None
        punto = fila['x'] > 55 and re.match(r'([a-z])\s?[.)]\s*(.*)', texto)
        if punto and fila['negrita']:
            destino.añadir(fila, '– ' + punto.group(2), nuevo=True)
        else:
            destino.añadir(fila, texto)
    for s in secciones:
        s['intro'] = s['intro'].texto()
    for m in medidas:
        m['texto'] = m.pop('cuerpo').texto()
    return documento, bloques, secciones, medidas


def titulo_de(texto):
    """La primera frase de la propuesta o, si es larga, sus primeras palabras."""
    primero = texto.split('\n\n')[0]
    corte = re.search(r'(?<![A-ZÁÉÍÓÚ])(?<!\bart)(?<!\bArt)[.:](?=\s|$)', primero)
    frase = primero[:corte.start()] if corte else primero.rstrip('.')
    if len(frase) <= 110:
        return frase
    corta = frase[:90].rsplit(' ', 1)[0]
    return corta.rstrip(' ,;(–-') + '…'


TOTAL = 483

# Categoría base de cada apartado y, después, las excepciones propuesta a propuesta.
SECCION = {
    '1.1': 'territorio', '1.2': 'democracia', '1.3': 'justicia', '1.4': 'democracia', '2.0': 'democracia',
    '3.1': 'administracion', '3.2': 'territorio', '3.3': 'territorio', '3.4': 'innovacion', '3.5': 'fiscalidad',
    '3.6': 'empleo', '3.7': 'empleo', '3.8': 'innovacion', '3.9': 'energia', '3.10': 'infraestructuras',
    '3.11': 'innovacion', '3.12': 'rural', '4.1': 'justicia', '4.2': 'justicia', '5.1': 'democracia',
    '5.2': 'administracion', '6.1': 'educacion', '6.2': 'educacion', '6.3': 'educacion', '6.4': 'educacion',
    '6.5': 'educacion', '6.6': 'educacion', '6.7': 'innovacion', '6.8': 'innovacion', '6.9': 'identidad',
    '7.1': 'familia', '7.2': 'empleo', '7.3': 'vivienda', '7.4': 'social', '7.5': 'social', '7.6': 'inmigracion',
    '7.7': 'inmigracion', '7.8': 'social', '7.9': 'seguridad', '7.10': 'seguridad', '8.1': 'sanidad',
    '8.2': 'sanidad', '8.3': 'sanidad', '8.4': 'sanidad', '8.5': 'sanidad', '9.0': 'energia', '10.1': 'identidad',
    '10.2': 'identidad', '10.3': 'identidad', '11.0': 'innovacion', '12.1': 'exterior', '12.2': 'exterior',
    '12.3': 'defensa',
}
EXCEPCIONES = {
    'democracia': [6, 39, 40, 157, 180, 190, 191, 328],
    'identidad': [7, 8, 9, 329],
    'fiscalidad': [33, 41, 48, 56, 58, 76, 79],
    'infraestructuras': [37, 107, 382, 383, 384, 385, 386, 387, 388, 406],
    'innovacion': [42, 77, 81, 82, 83, 94, 122, 200, 410, 417, 420, 421],
    'administracion': [54, 172, 173, 174, 179, 201],
    'social': [68, 273, 274, 275, 317, 318, 319],
    'familia': [97, 294, 301, 314, 315, 316],
    'energia': [110],
    'vivienda': [118, 119, 120, 126],
    'justicia': [153, 154, 156, 158, 159, 160, 161, 162, 163, 164, 176, 327, 330, 331, 395],
    'seguridad': [155, 313, 372],
    'educacion': [244, 271],
    'sanidad': [298, 299],
    'empleo': [300],
    'exterior': [320, 332],
    'rural': [389, 390, 391, 396, 397, 398],
    'emergencias': [392],
}

DEROGA = {
    144: 'La normativa procesal que restringe el derecho a la tutela judicial',
    145: 'La reforma de 2014 que limitó la justicia universal',
    146: 'La reforma de la Ley de Enjuiciamiento Criminal que acorta la instrucción',
    147: 'Las tasas judiciales',
    150: 'La Ley Orgánica 12/2011, sobre el retorno de jueces y fiscales con cargo político',
    151: 'Las leyes que recortan derechos fundamentales, como la Ley de Seguridad Ciudadana',
    153: 'La «doctrina Botín» sobre la acusación popular',
    154: 'Cualquier ley de punto final en procesos penales',
    369: 'Los preceptos que impiden la gestación subrogada',
}

# (valor, unidad, descripción, propuesta, prueba literal)
CIFRAS = [
    ('22.000 millones', 'de euros al año', 'de ahorro con la fusión de municipios y sin diputaciones', 5,
     'ahorrar 22.000 millones de euros al año'),
    ('20.000', 'habitantes', 'como umbral para fusionar ayuntamientos', 5, 'ayuntamientos menor es de 20.000 habitantes'),
    ('15', 'magistrados', 'en el Tribunal Constitucional, en lugar de 12', 20, 'pasará de 12 a 15 magistrados'),
    ('18 meses', 'de cuota reducida', 'a la Seguridad Social para las empresas de nueva creación', 80,
     'durante 18 meses, la cuota de la SS será de tipo reducido'),
    ('80 %', 'de la población', 'con conexión de alta velocidad en 2020', 121,
     'en 2020 el 80% de la población disponga de conexiones de alta velocidad'),
    ('2 %', 'del PIB en I+D+i', 'como inversión anual mínima', 247, 'igual o superior al 2% del PIB'),
    ('100 euros', 'por hijo', 'en una prestación universal de la Seguridad Social', 269,
     'Prestación universal de 100 euros por hijo a cargo'),
    ('4 %', 'IVA cultural', 'superreducido para libros electrónicos y entradas', 423, 'IVA superreducido (4%)'),
    ('100 %', 'de deducción', 'fiscal para el micromecenazgo', 426, 'con un 100 % de deducción fiscal'),
    ('0,7 %', 'del PIB', 'para la cooperación al desarrollo, de forma progresiva', 464,
     'el 0,7% del PIB a la cooperación al desarrollo'),
]
PLAZOS = [
    (280, 'De inmediato', 'Una única web nacional de ofertas de empleo y formación', 'Crear urgentemente'),
    (218, 'En la legislatura', 'Acceso gratuito al primer ciclo de Educación Infantil', 'Impulsar en esta Legislatura'),
    (131, 'En 2017', 'Revisión intermedia de la política agrícola común', 'revisión intermedia de la PAC en 2017'),
    (121, 'En 2020', 'Conexión de alta velocidad para el 80 % de la población', 'en 2020 el 80% de la población'),
]
ORDEN_PLAZOS = ['De inmediato', 'En 2017', 'En la legislatura', 'En 2020']


def presentacion(documento):
    parrafos = Parrafos()
    for fila in filas(documento, [2]):
        parrafos.añadir(fila, fila['texto'])
    cita, firma = parrafos.texto().split('»', 1)
    return f"«{limpiar(cita.replace('«', ''))}»\n\n{limpiar(firma)}"


def crear_programa(pdf, actual):
    documento, bloques, secciones, medidas = extraer(pdf)
    if len(documento) != PAGINAS or len(bloques) != 12 or len(medidas) != TOTAL:
        raise ValueError(f'Se esperaban {PAGINAS} páginas, 12 capítulos y {TOTAL} propuestas: '
                         f'{len(documento)}, {len(bloques)}, {len(medidas)}')
    categoria = {n: c for c, ns in EXCEPCIONES.items() for n in ns}
    if len(categoria) != sum(map(len, EXCEPCIONES.values())):
        raise ValueError('Una propuesta tiene dos excepciones de categoría')

    salida = []
    for m in medidas:
        if not m['texto']:
            raise ValueError(f"La propuesta {m['n']} no tiene texto")
        titulo = titulo_de(m['texto'])
        deroga = DEROGA.get(m['n'])
        if deroga and not re.search('derog', m['texto'], re.I):
            raise ValueError(f"La propuesta {m['n']} no dice «derogar»")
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

    programa = {clave: actual[clave] for clave in ('id', 'partido', 'siglas', 'color', 'colorClaro', 'resultados')
                if clave in actual}
    programa.update({
        'vacio': False, 'programa': 'Más España', 'subtitulo': 'No te preguntes qué va a pasar, sino qué puedes hacer',
        'elecciones': 'Elecciones generales · 20 de diciembre de 2015',
        'observaciones': [
            'El archivo no es una copia del partido: es el PDF que publica la web todoliteratura.es. No se encontró '
            'una copia oficial ni una copia oficial archivada.',
            'La propuesta 371 acaba con una línea repetida que el documento imprime con el número «369».',
        ],
        'pdf': '/programas/upyd-mas-espana-20d-2015.pdf',
        'fuentePdf': 'https://www.todoliteratura.es/adjuntos/9423/Programa-electoral-UPYD.pdf',
        'fuenteNoOficial': True, 'paginas': len(documento), 'fechaPdf': '2015-12-02',
        'unidadMedida': 'propuesta', 'unidadMedidas': 'propuestas',
        'presentacion': {'titulo': 'Presentación', 'texto': presentacion(documento)},
        'cifras': cifras, 'plazos': plazos, 'ordenPlazos': ORDEN_PLAZOS, 'verbos': [],
        'bloques': [{'id': b['id'], 'titulo': limpiar(b['titulo']).rstrip('.'), 'lema': '', 'cita': '', 'intro': '',
                     'pagina': b['pagina']} for b in bloques],
        'secciones': [{'id': x['id'], 'bloque': x['bloque'], 'titulo': x['titulo'].rstrip('.'),
                       'tituloFrase': x['titulo'].rstrip('.'), 'intro': x['intro'], 'pagina': x['pagina'],
                       'subapartados': [{'titulo': y['titulo'].rstrip('.'), 'intro': ''} for y in x['subapartados']]}
                      for x in secciones],
        'medidas': salida,
    })
    return programa


def main():
    pdf, salida = sys.argv[1:3]
    documento, bloques, secciones, medidas = extraer(pdf)
    if '--esquema' in sys.argv:
        for b in bloques:
            print('#', b['id'], b['titulo'])
            for s in secciones:
                if s['bloque'] == b['id']:
                    ns = [m['n'] for m in medidas if m['seccion'] == s['id']]
                    print('  ', s['id'], s['titulo'], f'{ns[0]}-{ns[-1]}' if ns else 'sin propuestas', '| intro', len(s['intro']), s['intro'][:80])
                    for sub in s['subapartados']:
                        print('      ', sub['id'], sub['titulo'])
        print(len(medidas), 'propuestas')
        for m in medidas:
            print(m['n'], m['pagina'], len(m['texto']), titulo_de(m['texto']))
        return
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
