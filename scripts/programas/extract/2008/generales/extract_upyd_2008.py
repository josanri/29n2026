# -*- coding: utf-8 -*-
"""Extrae el programa de UPyD de las generales de 2008 al esquema compartido.

El PDF tiene 105 páginas (PDFCreator, Times): portada e índice en las páginas 1-3 y cuerpo desde la 4.
Capítulos, apartados y listas van sin numeración global; la letra menor de 11 pt es cabecera, pie o nota.

Qué es una propuesta: cada punto de primer nivel de «Propuestas» (número o viñeta), con sus subpuntos dentro.
Un punto numerado que solo nombra un tema es un rótulo, y sus puntos son las propuestas. Un punto que solo
describe o diagnostica va a la introducción. En Política exterior cuentan las categorías desarrolladas; el
sumario ejecutivo (páginas 59-62), que las resume, no se repite. Los párrafos se localizan por su posición
en el documento, y el script comprueba cómo empiezan los que usa como ancla.

Uso: python scripts/extract_upyd_2008.py <pdf> <salida.json> [--depurar <volcado.txt>]
     npm run data -- 2008/generales upyd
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

PAGINAS = 105
CUERPO = range(4, 106)


def filas(documento, paginas):
    """Las líneas de cada página, sin las notas al pie (letra menor de 11 pt) ni el número de página."""
    for numero in paginas:
        piezas = []
        for bloque in documento[numero - 1].get_text('dict')['blocks']:
            for linea in bloque.get('lines', []):
                for s in linea['spans']:
                    if s['text'].strip() and s['size'] > 10.5:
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
            texto = limpiar(texto)
            if texto and not re.fullmatch(r'\d{1,3}', texto):
                primera = grupo[0]
                yield {'pagina': numero, 'y': primera['origin'][1], 'x': primera['bbox'][0], 'texto': texto,
                       'negrita': all('Bold' in s['font'] for s in grupo if len(s['text'].strip()) > 1)}


def unir(texto, otro):
    if not texto:
        return otro
    if texto.endswith('-') and texto[-2:-1].isalpha() and otro[:1].islower():
        return texto[:-1] + otro
    return f'{texto} {otro}'


MARCA = re.compile(r'^(\d{1,2}[.)]\s|\d{1,2}\s+[–-]\s|[a-zA-Z]\)|[•\uf0b7·]|[–-]\s)')


def parrafos(documento):
    """Párrafos del cuerpo: hueco mayor que el interlineado, o una marca de lista al principio de la línea."""
    hechos, previa = [], None
    for fila in filas(documento, CUERPO):
        junta = previa is not None and previa['pagina'] == fila['pagina']
        nuevo = (
            previa is None or bool(MARCA.match(fila['texto']))
            or (junta and fila['y'] - previa['y'] > 19)
            or (not junta and re.search(r'[.:]["”»]?$', previa['texto']) is not None)
            or fila['negrita'] != previa['negrita'] and fila['texto'].isupper()
        )
        if nuevo:
            hechos.append({'pagina': fila['pagina'], 'x': fila['x'], 'texto': fila['texto'], 'negrita': fila['negrita']})
        else:
            hechos[-1]['texto'] = unir(hechos[-1]['texto'], fila['texto'])
            hechos[-1]['negrita'] = hechos[-1]['negrita'] and fila['negrita']
        previa = fila
    return hechos


def limpio(texto):
    return re.sub(r' ([,.;:])(?=\s|$)', r'\1', limpiar(texto))


# Anclas: si el PDF o la lectura cambian, el script para.
ANCLAS = {
    0: 'INTRODUCCIÓN', 9: '1. REFORMA DE LA CONSTITUCIÓN', 43: '2. REGENERACIÓN DEMOCRÁTICA', 114: '3. POLÍTICAS',
    119: 'A) POLÍTICA MACROECONÓMICA', 207: 'B) POLÍTICA DE DESARROLLO', 280: 'C) POLÍTICAS SOCIALES',
    344: 'D) LA FINANCIACIÓN', 363: '4. EDUCACIÓN', 387: 'B) UNIVERSIDAD', 431: '5. POLÍTICA EXTERIOR',
    437: 'SUMARIO EJECUTIVO', 484: 'A) PRESENTACIÓN', 489: 'B) CATEGORÍAS GEOGRÁFICAS', 546: 'C) CATEGORÍAS TEMÁTICAS',
    598: '6. TERRORISMO', 613: 'B) SEGURIDAD', 629: 'C) DEFENSA', 645: '7. SANIDAD', 663: '8. CULTURA',
    739: '9. MEDIO AMBIENTE', 796: '10. REFORMA DE LA ADMINISTRACIÓN',
}
ROTULOS = {'DIAGNÓSTICO-DESCRIPCIÓN', 'DIAGNÓSTICO', 'PROPUESTAS', 'INTRODUCCIÓN', 'OBJETIVOS Y FINES',
           'DIAGNÓSTICO: UN MODELO DE CRECIMIENTO CON DEMASIADAS INCERTIDUMBRES'}

# (id, título, página, introducción del capítulo)
CAPITULOS = [
    (1, 'Reforma de la Constitución y de la Ley Electoral'), (2, 'Regeneración democrática'),
    (3, 'Políticas económicas y sociales'), (4, 'Educación'), (5, 'Política exterior'),
    (6, 'Terrorismo, seguridad y defensa'), (7, 'Sanidad'), (8, 'Cultura'), (9, 'Medio ambiente'),
    (10, 'Reforma de la Administración Pública'),
]
INTRO_BLOQUE = {3: range(115, 119)}

NUMERO = r'^\d{1,2}\s*[.)–-]?\s'
GUION = r'^\d{1,2}\s*[–-]\s'
VIÑETA = r'^[•\uf0b7·]'


def con(patron, margen=None):
    return lambda i, p: bool(re.match(patron, p['texto'])) and (margen is None or p['x'] < margen)


def estos(*indices):
    return lambda i, p: i in indices


def alguno(*reglas):
    return lambda i, p: any(r(i, p) for r in reglas)


# Cada apartado: (capítulo, id, título, desde, hasta, regla de inicio de propuesta, rótulos de subapartado,
# párrafos que vuelven a la introducción). Con «sangrado», todo párrafo al margen que no abre propuesta es introducción.
APARTADOS = [
    (1, '1.1', 'Reformas básicas', 11, 25, con(NUMERO), (), (), False),
    (1, '1.2', 'La separación de poderes', 26, 33, con(NUMERO), (), (), False),
    (1, '1.3', 'Reforma de la Ley Electoral', 34, 43, con(NUMERO), (), (), False),
    (2, '2.0', 'Regeneración democrática', 44, 114, con(NUMERO, 90), (), (113,), False),
    (3, '3.1', 'Política macroeconómica', 120, 207, con(VIÑETA), (170, 177, 183, 193, 199, 204), (), True),
    (3, '3.2', 'Política de desarrollo y competitividad', 208, 280, con(VIÑETA), (211, 223, 244, 252, 261, 272), (), True),
    (3, '3.3', 'Políticas sociales para la equidad', 281, 344, con(VIÑETA), (284, 306, 314, 318, 328, 336), (), True),
    (3, '3.4', 'La financiación de las comunidades autónomas', 345, 363, con(VIÑETA), (), (), True),
    (4, '4.1', 'Enseñanzas no universitarias', 365, 387, con(GUION, 90), (), (), False),
    (4, '4.2', 'Universidad', 388, 431,
     estos(400, 401, 402, 403, 404, 405, 410, 417, 422, 427, 428, 429, 430), (406, 411, 421, 425), (407, 412, 426), False),
    (5, '5.0', 'Diagnóstico', 432, 437, estos(), (), (), False),
    (5, '5.1', 'Presentación: parámetros generales', 485, 489, con(GUION), (), (), False),
    (5, '5.2', 'Categorías geográficas de actuación', 490, 546, lambda i, p: con(GUION)(i, p) and i != 539,
     (490, 499, 508, 511, 514, 521, 524, 528, 537, 543), (509,), False),
    (5, '5.3', 'Categorías temáticas de actuación', 547, 598, alguno(con(GUION), estos(593)),
     (547, 554, 558, 567, 578, 588, 592, 594), (549, 552, 555, 559, 591, 595), False),
    (6, '6.1', 'Política antiterrorista', 600, 613, con(GUION, 90), (), (), False),
    (6, '6.2', 'Seguridad', 614, 629, con(GUION, 90), (), (), False),
    (6, '6.3', 'Defensa', 630, 645, con(GUION, 90), (), (), False),
    (7, '7.0', 'Sanidad', 646, 663, con(GUION, 90), (), (), False),
    (8, '8.0', 'Cultura', 664, 739, con(GUION, 90), (), (), False),
    (9, '9.0', 'Medio ambiente', 740, 796, alguno(con(r'^[a-g]\)'), estos(752, 753)),
     (743, 750, 760, 768, 775, 782, 790), (751,), False),
    (10, '10.0', 'Reforma de la Administración Pública', 797, 810, con(GUION, 90), (), (), False),
]
# Diagnósticos y objetivos numerados: aquí las propuestas empiezan detrás del rótulo «Propuestas».
CON_ROTULO = {'1.1', '1.2', '1.3', '2.0', '4.1', '4.2', '6.1', '6.2', '6.3', '7.0', '8.0', '10.0'}
# En 2.0, los puntos 8 y 9 siguen al 7 («Democracia parlamentaria»). En 5, párrafos numerados dentro de otro.
CONTINUA = {85, 86, 539}


def rotulo_corto(texto):
    """«2 - Política energética» o «1 - Políticas del agua. El Agua…»: el título y el resto."""
    texto = re.sub(r'^\d{1,2}\s*[.–-]?\s*', '', texto)
    corte = re.match(r'([^.]{3,90}?)\.\s+(\S.*)', texto, re.S)
    return (corte.group(1), corte.group(2)) if corte else (texto.rstrip(' .:'), '')


PROPIOS = ('Unión Europea', 'Cáucaso', 'Asia Central', 'Oriente Medio', 'Estados Unidos', 'Canadá', 'América Latina',
           'África', 'Asia', 'Oceanía')


def frase_titulo(texto):
    """Los rótulos en mayúsculas pasan a frase, con los nombres propios."""
    if not texto.isupper():
        return texto
    texto = texto[0] + texto[1:].lower()
    for propio in PROPIOS:
        texto = re.sub(r'\b' + propio + r'\b', propio, texto, flags=re.I)
    return texto


def sin_marca(texto):
    return re.sub(r'^([•\uf0b7·]\s*|\d{1,2}\.\d{1,2}\s*[–-]?\s*|\d{1,2}\s*[.)–-]\s*|[a-z]\)\s*[–-]?\s*)', '', texto)


def cuerpo(parrafo):
    texto = re.sub(r'^[•\uf0b7·]\s*', '– ', parrafo['texto'])
    texto = re.sub(r'^([a-i]\))\s*[–-]?\s*', r'– \1 ', texto)
    texto = re.sub(r'^-\s+', '– ', texto)
    return limpio(texto)


def extraer(pdf):
    documento = fitz.open(pdf)
    texto = parrafos(documento)
    for i, comienzo in ANCLAS.items():
        if not texto[i]['texto'].startswith(comienzo):
            raise ValueError(f'El párrafo {i} no empieza por «{comienzo}»: «{texto[i]["texto"][:60]}»')
    secciones, medidas = [], []
    for capitulo, codigo, titulo, desde, hasta, inicia, subrotulos, vuelven, sangrado in APARTADOS:
        seccion = {'id': codigo, 'bloque': capitulo, 'titulo': titulo, 'pagina': texto[desde]['pagina'],
                   'intro': [], 'subapartados': []}
        secciones.append(seccion)
        actual, listo = None, codigo not in CON_ROTULO
        for i in range(desde, hasta):
            p = texto[i]
            if p['texto'] in ROTULOS or p['texto'].startswith('SEIS PROPUESTAS'):
                listo = listo or p['texto'] == 'PROPUESTAS'
                continue
            if i in subrotulos:
                nombre, resto = rotulo_corto(p['texto'])
                seccion['subapartados'].append({'titulo': frase_titulo(nombre), 'intro': [resto] if resto else []})
                actual = None
                continue
            destino_intro = seccion['subapartados'][-1]['intro'] if seccion['subapartados'] else seccion['intro']
            if listo and i not in CONTINUA and i not in vuelven and inicia(i, p):
                actual = {'bloque': capitulo, 'seccion': codigo, 'pagina': p['pagina'], 'parrafos': [],
                          'subapartado': len(seccion['subapartados']) - 1 if seccion['subapartados'] else None}
                medidas.append(actual)
                primero = limpio(sin_marca(p['texto']))
                actual['parrafos'].append(primero[:1].upper() + primero[1:])
                continue
            if i in vuelven or (sangrado and p['x'] < 90):
                actual = None
            (actual['parrafos'] if actual else destino_intro).append(cuerpo(p))
    for s in secciones:
        s['intro'] = '\n\n'.join(s['intro'])
        for sub in s['subapartados']:
            sub['intro'] = '\n\n'.join(limpio(t) for t in sub['intro'])
    for n, m in enumerate(medidas, 1):
        m['n'] = n
        m['texto'] = '\n\n'.join(m.pop('parrafos'))
    introducciones = {c: '\n\n'.join(cuerpo(texto[i]) for i in indices) for c, indices in INTRO_BLOQUE.items()}
    presentacion = '\n\n'.join(cuerpo(texto[i]) for i in range(1, 9))
    paginas = {c: texto[i]['pagina'] for c, i in zip(range(1, 11), (9, 43, 114, 363, 431, 598, 645, 663, 739, 796))}
    return documento, secciones, medidas, introducciones, presentacion, paginas


# Categoría base de cada apartado y, después, las excepciones propuesta a propuesta (por su número).
SECCION = {
    '1.1': 'territorio', '1.2': 'justicia', '1.3': 'democracia', '2.0': 'democracia', '3.1': 'fiscalidad',
    '3.2': 'innovacion', '3.3': 'social', '3.4': 'territorio', '4.1': 'educacion', '4.2': 'educacion',
    '5.0': 'exterior', '5.1': 'exterior', '5.2': 'exterior', '5.3': 'exterior', '6.1': 'seguridad',
    '6.2': 'seguridad', '6.3': 'defensa', '7.0': 'sanidad', '8.0': 'identidad', '9.0': 'energia',
    '10.0': 'administracion',
}
EXCEPCIONES = {
    'identidad': [9, 17, 18, 19, 87],
    'justicia': [20, 21, 22, 27, 230, 231, 239, 282],
    'administracion': [28, 44, 45, 89],
    'empleo': [32, 46, 47, 48, 49, 50, 52, 53, 54, 68, 69, 88, 95],
    'social': [34, 64],
    'innovacion': [55, 58, 59, 60, 63, 157, 158, 159, 160, 304],
    'educacion': [61, 66, 67, 113, 114, 115],
    'territorio': [62, 90],
    'infraestructuras': [81, 82, 83, 262, 263, 264, 265, 266, 267, 288],
    'familia': [93, 96, 97, 98, 99, 100, 101, 103],
    'vivienda': [102, 118, 119, 120, 121, 122],
    'sanidad': [116, 117],
    'inmigracion': [123, 124, 125, 126, 127, 214, 215],
}

DEROGA = {
    242: 'El artículo 71.1.b de la Ley 16/2003, de cohesión del Sistema Nacional de Salud, y parte del Real '
         'Decreto 1030/2006, sobre la cartera de servicios',
    261: 'El canon digital',
}

# (valor, unidad, descripción, propuesta, prueba literal)
CIFRAS = [
    ('15', 'magistrados', 'en el Tribunal Constitucional, en lugar de doce', 11, 'de doce a quince magistrados'),
    ('400', 'diputados', 'en el Congreso, 50 más que hoy', 14, 'sus 400 diputados'),
    ('8', 'años', 'como máximo en un cargo: dos mandatos de cuatro años', 24, 'con un total de ocho'),
    ('0,25 %', 'del PIB cada año', 'de aumento del gasto educativo hasta la media de la UE', 66,
     '0,25 por 100 del PIB cada año'),
    ('1.000', 'inspectores de trabajo', 'al final de la legislatura, el doble de las 500 plazas', 68,
     '1.000 en el final de la legislatura'),
    ('1.500 millones', 'de euros', 'de coste estimado del programa de fibra óptica', 80,
     'El coste total del programa se estima en 1.500 millones'),
    ('75 %', 'de bonificación', 'en las cuotas por contratar cuidadores para familias numerosas', 97,
     'Incrementar hasta el 75 por 100'),
    ('1.080', 'euros al año', 'de prestación por hijo a cargo al final de la legislatura', 100,
     '1.080 € al final de la legislatura'),
    ('4 %', 'IVA', 'superreducido para pañales y otros productos infantiles', 101, 'IVA superreducido (4 %)'),
    ('90 %', 'de la pensión', 'como nivel de las pensiones de viudedad', 109, 'equivalente al 90 por 100'),
    ('75 %', 'de cobertura', 'de la ley de dependencia al final de la legislatura', 112,
     'grado de cobertura del 75 por 100'),
    ('1.730 millones', 'de euros', 'para el Fondo de Compensación Interterritorial en 2012', 133,
     '1.730 millones de € en 2.012'),
]
PLAZOS = [
    (160, 'De inmediato', 'Contratos indefinidos para el Programa Ramón y Cajal y similares', 'la inmediata conversión'),
    (66, 'En la legislatura', 'Gasto educativo en el promedio de la UE', 'a lo largo de la legislatura'),
    (68, 'En la legislatura', 'Plantilla de 1.000 inspectores de trabajo', 'en el final de la legislatura'),
    (81, 'En la legislatura', 'Red de autovías completa', 'dentro de la legislatura'),
    (100, 'En la legislatura', 'Prestación por hijo a cargo de 1.080 € al año', 'al final de la legislatura'),
    (112, 'En la legislatura', 'Cobertura del 75 % en la ley de dependencia', 'al finalizar la legislatura'),
    (133, 'En 2012', 'Fondo de Compensación Interterritorial de 1.730 millones de euros', 'en 2.012'),
    (232, 'En cuatro años', 'Equiparación salarial de las fuerzas de seguridad del Estado', 'en un plazo de cuatro años'),
    (80, 'En diez años', 'Fibra óptica para toda la población', 'en un plazo de diez años'),
]
ORDEN_PLAZOS = ['De inmediato', 'En la legislatura', 'En 2012', 'En cuatro años', 'En diez años']

TOTAL = 311
OBSERVACIONES = [
    'El análisis sigue la paginación de la edición que publicó El Mundo. También se ofrece la edición de 111 páginas '
    'archivada desde la web de UPyD, aprobada por el Consejo Político el 2 de febrero de 2008.',
    'El programa no numera sus propuestas de forma correlativa. Aquí cada punto o viñeta de primer nivel de '
    '«Propuestas» es una propuesta, con sus subpuntos dentro; en Medio ambiente, cada letra es una propuesta. Los '
    'puntos que solo diagnostican o describen quedan en la introducción de su apartado.',
    'En Política exterior cuentan las categorías desarrolladas. El «Sumario ejecutivo» (páginas 59-62), que las '
    'resume, no se cuenta ni se repite aquí.',
    'El capítulo de Cultura salta el punto 5 y algunas de sus listas saltan la letra «d».',
]


def crear_programa(pdf, actual):
    documento, secciones, medidas, introducciones, presentacion, paginas = extraer(pdf)
    if len(documento) != PAGINAS or (TOTAL and len(medidas) != TOTAL):
        raise ValueError(f'Se esperaban {PAGINAS} páginas y {TOTAL} propuestas: {len(documento)}, {len(medidas)}')
    categoria = {n: c for c, ns in EXCEPCIONES.items() for n in ns}
    if len(categoria) != sum(map(len, EXCEPCIONES.values())):
        raise ValueError('Una propuesta tiene dos excepciones de categoría')
    salida = []
    for m in medidas:
        titulo = titulo_de(m['texto'])
        titulo = titulo[:1].upper() + titulo[1:]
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

    programa = {clave: actual[clave] for clave in ('id', 'partido', 'siglas', 'color', 'colorClaro', 'resultados')
                if clave in actual}
    programa.update({
        'vacio': False, 'programa': 'Programa electoral 9M', 'subtitulo': 'Elecciones Generales 2008',
        'elecciones': 'Elecciones generales · 9 de marzo de 2008',
        'observaciones': OBSERVACIONES,
        'pdf': '/programas/upyd-programa-9m-2008.pdf',
        'documentos': [
            {'titulo': 'Copia de El Mundo · edición analizada', 'pdf': '/programas/upyd-programa-9m-2008.pdf',
             'nombreDescarga': 'upyd-programa-9m-2008.pdf', 'paginas': len(documento)},
            {'titulo': 'Edición del partido · web archivada', 'pdf': '/programas/upyd-programa-9m-2008-oficial.pdf',
             'nombreDescarga': 'upyd-programa-9m-2008-oficial.pdf', 'paginas': 111},
        ],
        'fuentePdf': 'https://web.archive.org/web/20081203101933id_/http://www.upyd.es:80/fckupload/file/Programa%20electoral%202008/Programa%20Electoral%202008.pdf',
        'paginas': len(documento), 'fechaPdf': '2008-02-16',
        'unidadMedida': 'propuesta', 'unidadMedidas': 'propuestas',
        'presentacion': {'titulo': 'Introducción', 'texto': presentacion},
        'cifras': cifras, 'plazos': plazos, 'ordenPlazos': ORDEN_PLAZOS, 'verbos': [],
        'bloques': [{'id': i, 'titulo': t, 'lema': '', 'cita': '', 'intro': introducciones.get(i, ''),
                     'pagina': paginas[i]} for i, t in CAPITULOS],
        'secciones': [{'id': x['id'], 'bloque': x['bloque'], 'titulo': x['titulo'], 'tituloFrase': x['titulo'],
                       'intro': x['intro'], 'pagina': x['pagina'], 'subapartados': x['subapartados']}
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
            for s in programa['secciones']:
                archivo.write(f"\n== {s['id']} {s['titulo']} p.{s['pagina']} intro {len(s['intro'])}\n")
                for j, sub in enumerate(s['subapartados']):
                    archivo.write(f"  sub {j} {sub['titulo']} | {sub['intro'][:80]}\n")
            for m in programa['medidas']:
                archivo.write(f"\n### {m['n']} [{m['seccion']}/{m['subapartado']}] p.{m['pagina']} {m['categoria']} | {m['titulo']}\n{m['texto']}\n")
    print('secciones', len(programa['secciones']), 'propuestas', len(programa['medidas']))
    print('categorías', Counter(m['categoria'] for m in programa['medidas']).most_common())


if __name__ == '__main__':
    main()
