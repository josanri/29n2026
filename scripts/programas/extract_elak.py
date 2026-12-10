"""Extrae el programa de ELAK/PCTE («Borroka programa», elecciones generales 2026) al esquema compartido.

Es la versión en euskera del «Programa de lucha» del PCTE (`extract_pcte.py`), publicada en oposicionobrera.pcte.es:
las mismas 11 secciones y las mismas 95 fichas, en el mismo orden. El PDF (28 páginas, A4, tipografías Montserrat y
Barlow Condensed) tiene una maquetación como la del PCTG (`extract_pctg.py`):
- Páginas 1-2: portada (imagen). Página 3: presentación (sin título). Página 5: índice con los 11 bloques.
- Cada bloque: número y título (Barlow Condensed) arriba de la página, una introducción (x ≈ 51), la etiqueta
  «BORROKA-ARDATZAK» y las fichas en dos columnas (título Montserrat Bold 10,5-11 pt; texto 8,4-8,8 pt).
- Páginas 26-27: cierre, sin medidas. Página 28: contraportada.
- Pie: «BORROKA PROGRAMA» y el número de página (y > 800).
- Una línea que termina en guion es una palabra compuesta («soldata-berrikuspen»): se une sin espacio y con el guion.

Las tablas de este script usan el código «bloque.ficha», igual que las del PCTE: el script comprueba que hay 95
fichas y que cada bloque tiene las mismas.

El PDF no tiene fecha ni en el texto ni en los metadatos.

Uso: python scripts/extract_elak.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
import json
import re
import sys
import unicodedata
from collections import Counter

import fitz

ID = 'elak-pcte'
PDF_PUBLICO = '/programas/elak-borroka-programa-2026.pdf'
FUENTE = 'https://oposicionobrera.pcte.es/assets/docs/EUSK-Borroka-Programa-ELAK.pdf'
PAGINAS = 28
GRANATE = 0xAF2D36
PAGINA_EPILOGO = 26
FICHAS_POR_BLOQUE = {1: 9, 2: 7, 3: 12, 4: 13, 5: 10, 6: 7, 7: 9, 8: 5, 9: 8, 10: 8, 11: 7}  # = 95, como el PCTE

# Categoría de cada bloque (la base) y excepciones ficha a ficha, leyendo cada medida.
CATEGORIA_BLOQUE = {
    1: 'empleo', 2: 'empleo', 3: 'vivienda', 4: 'social', 5: 'rural', 6: 'empleo', 7: 'empleo', 8: 'identidad',
    9: 'exterior', 10: 'democracia', 11: 'empleo',
}
CATEGORIA_MEDIDA = {
    '1.4': 'social',
    '2.4': 'innovacion', '2.5': 'innovacion', '2.6': 'innovacion',
    '4.3': 'administracion', '4.4': 'sanidad', '4.5': 'sanidad', '4.6': 'educacion', '4.7': 'educacion',
    '4.13': 'infraestructuras',
    '6.4': 'vivienda', '6.5': 'educacion', '6.6': 'identidad', '6.7': 'social',
    '7.4': 'familia', '7.5': 'familia', '7.6': 'seguridad', '7.7': 'sanidad', '7.8': 'seguridad', '7.9': 'familia',
    '8.4': 'innovacion', '8.5': 'innovacion',
    '9.1': 'defensa', '9.2': 'defensa', '9.4': 'defensa', '9.5': 'defensa',
    '10.3': 'vivienda', '10.4': 'seguridad', '10.5': 'inmigracion', '10.6': 'identidad', '10.8': 'social',
}

# Derogaciones explícitas, por código. Se comprueba que la medida dice «indargabe(tu)».
DEROGA = {
    '4.1': 'Ley 15/1997, de nuevas formas de gestión del Sistema Nacional de Salud',
    '10.1': 'Ley de Seguridad Ciudadana («Ley Mordaza»)',
    '10.2': 'Ley de Convivencia Universitaria',
    '10.7': 'Delitos de injurias a la Corona y a las instituciones y de ultrajes a símbolos',
}

COLECTIVOS = {
    'jovenes': r'\bgazte\w*|\bikasle\w*',
    'mayores': r'\berretiro\w*|\bpentsio\w*',
    'mujeres': r'\bemakume\w*|\bamatasun\w*|\bamen\b|\bmatxista\b|\bhaurdunaldi\w*',
    'familias': r'\bfamilia\w*|\bseme\w*|\balaba\w*|\bzaintz\w*|\bjaiotza\w*|\bkontziliazio\w*',
    'infancia': r'\bhaur(?:ra|rak|ren|rei)?\b|\bume\w*|\badingabe\w*|\b0-3\b',
    'autonomos': r'\bautonomo\w*',
    'empresas': r'\benpresa\w*|\bpatronal\w*|\bugazab\w*',
    'rural': r'\blanda\b|\blandako\b|\bnekaza\w*|\bjornalari\w*|\babeltz\w*|\barrantza\w*|\bbaserritar\w*|\bekoizle txiki\w*',
    'funcionarios': r'\benplegu publiko\w*|\bfuntzionari\w*',
    'discapacidad': r'\bdesgaitasun\w*|\bmendekotasun\w*(?= eta desgaitasun| itxaron)',
    'victimas': r'\bbiktima\w*',
    'inmigrantes': r'\bmigratzaile\w*|\bpaperik gabe\w*|\bCIE\b|\batzerritar\w*',
    'pacientes': r'\bpaziente\w*|\bosasungintza publiko\w*',
    'agentes': r'\bpolizi\w*|\bGuardia Zibil\w*',
}

PALANCAS = {
    'ley': r'\blege(?:a|ak|aren|ari|z)?\b|\bindargabe\w*|\berreforma\w*|\blegeria\w*|\bdebek\w*|\blegez kanpo\w*|\bbaliogabe\w*|\barautegi\w*',
    'impuestos': r'\bBEZ\b|\bfiskal\w*|\bzerga\w*|\bkotiz\w*',
    'gasto': r'\binbertsio\w*|\bfinantz\w*|\bfunts(?:a|ak|en|etara)?\b|\blaguntz\w*|\bdiru-laguntz\w*|\bdoako\w*|\bdoan\b|\bgastu\w*|\bbeka\w*',
    'organizacion': r'\bsorrera\w*|\bsortzea\b|\bEstatu-jabetz\w*|\bEstatuaren jabetz\w*|\benpresa publiko\w*|\bnazionaliz\w*|\bdesjabet\w*|\bkudeaketa publiko\w*|\bsare publiko\w*|\bparke publiko\w*|\bbanku publiko\w*|\bgaitasun publiko\w*',
    'plan': r'\bplan(?:a|ak|en)?\b|\bplangintza\w*|\bplanifika\w*|\bestrateg\w*|\bprograma\w*|\bprotokolo\w*',
}

TERRITORIOS = {
    'Unión Europea': r'\bEuropar Batasun\w*|\bEB\b|\bBrusela\w*',
    'Palestina': r'\bPalestina\w*|\bIsrael\w*',
    'Estados Unidos': r'\bAmeriketako Estatu Batuak\b|\bAEB\w*',
}

# Cifras: solo compromisos cuantificados. (valor, unidad, texto, código, prueba literal)
CIFRAS = [
    ('35', 'horas semanales', 'Jornada máxima ya, sin reducción salarial, como paso hacia las 30', '1.2', 'Asteko 35 orduko lanaldia orain bertan'),
    ('1.540', 'horas al año', 'Tope de trabajo efectivo anual', '1.2', 'Urtean, gehienez, 1540 ordu erreal lan egin'),
    ('25', 'días laborables de vacaciones', 'Cinco semanas de vacaciones retribuidas', '1.3', 'Bost asteko (25 lanegun) opor ordainduak'),
    ('60', 'años', 'Jubilación ordinaria, sin penalización; a los 55 en trabajos penosos', '1.4', 'Erretiro arrunta 60 urterekin'),
    ('50 %', 'menos de alquiler', 'Bajada inmediata de los alquileres, a costa de los propietarios', '3.5', 'Alokairuen berehalako %50eko jaitsiera'),
    ('15 %', 'de los ingresos', 'Alquiler social obligatorio en viviendas de bancos, fondos y grandes propietarios', '3.3', 'diru-sarreren % 15 baino gehiagokoa izango ez dena'),
    ('10 %', 'de las viviendas', 'Parque público permanente de vivienda en alquiler', '3.8', 'etxebizitza guztien %10 gutxienez'),
    ('0,5 %', 'de viviendas turísticas', 'Límite de la vivienda turística en el parque inmobiliario', '3.7', 'higiezin parkearen %0,5era mugatzea'),
    ('25 %', 'del gasto sanitario', 'Para la atención primaria', '4.4', '%25 lehen mailako arretarako'),
    ('52', 'semanas de permiso', 'Permiso por nacimiento igual, intransferible y retribuido al 100 %', '7.4', 'Jaiotzagatiko 52 asteko baimena'),
]
# Otros compromisos cuantificados que no van en la cabecera. (código, prueba literal)
CIFRAS_MEDIDA = [
    ('1.4', 'erretiroa 55 urterekin'),
    ('1.5', '12 hilabeteko epean 6 hilabetez kontratuak kateatu ondoren'),
    ('4.12', 'soldataren %100ean ordainduta, lehen egunetik'),
    ('6.4', 'Alokairuko parke publikoaren herena'),
    ('7.3', '0-3 urteko haurren amen despidoen debekua'),
    ('11.2', 'urtean gutxienez 10 ordu ordainduta'),
    # Cuantías fijadas por referencia al salario mínimo (como en el PCTE).
    ('4.10', 'Pentsio bat ere ez gutxieneko soldataren azpitik'),
    ('4.12', 'inoiz ez gutxieneko soldata baino txikiagoa'),
    ('6.2', 'gutxieneko soldata baino txikiagoa ez den konpentsazioarekin'),
    ('6.5', 'gutxieneko soldataren pareko beka-soldata'),
]
# Plazos: solo cuándo se aplica la medida. (código, plazo, texto, prueba literal)
PLAZOS = [
    ('1.2', 'De inmediato', 'Jornada de 35 horas semanales sin reducción salarial', 'Asteko 35 orduko lanaldia orain bertan'),
    ('3.5', 'De inmediato', 'Bajar un 50 % los alquileres', 'Alokairuen berehalako %50eko jaitsiera'),
]
ORDEN_PLAZOS = ['De inmediato', 'A corto plazo']


def limpiar(texto):
    texto = unicodedata.normalize('NFC', texto)
    texto = texto.replace('​', '').replace('\xa0', ' ').replace('\xad', '').replace('\t', ' ')
    return re.sub(r'\s+', ' ', texto).strip()


def unir(partes):
    """Une líneas: tras un guion de palabra compuesta no hay espacio."""
    return limpiar(re.sub(r'(?<=\w)-\n(?=\w)', '-', '\n'.join(partes)))


def lineas(documento):
    """Las líneas de cada página, con las piezas de la misma altura y columna unidas de izquierda a derecha."""
    for numero, pagina in enumerate(documento, start=1):
        piezas = []
        for bloque in pagina.get_text('dict')['blocks']:
            for linea in bloque.get('lines', []):
                spans = [s for s in linea['spans'] if s['text'].strip()]
                if not spans or linea['bbox'][1] > 800:  # pie de página
                    continue
                piezas.append({'y': round(linea['bbox'][1], 1), 'x': linea['bbox'][0], 'spans': spans})
        piezas.sort(key=lambda p: (p['y'], p['x']))
        filas = []
        for pieza in piezas:
            columna = 1 if pieza['x'] > 300 else 0
            if filas and abs(filas[-1]['y'] - pieza['y']) < 2 and filas[-1]['columna'] == columna:
                filas[-1]['spans'].extend(pieza['spans'])
            else:
                filas.append({'y': pieza['y'], 'x': pieza['x'], 'columna': columna, 'spans': list(pieza['spans'])})
        for fila in filas:
            spans = sorted(fila['spans'], key=lambda s: s['bbox'][0])
            texto = ''
            for anterior, span in zip([None] + spans[:-1], spans):
                # Entre una pieza en negrita y la siguiente puede faltar el espacio: se añade si hay hueco.
                hueco = anterior is not None and span['bbox'][0] - anterior['bbox'][2] > 1
                if hueco and not texto.endswith(' ') and not span['text'].startswith(' '):
                    texto += ' '
                texto += span['text']
            primero = spans[0]
            yield {
                'pagina': numero,
                'y': fila['y'],
                'x': round(fila['x']),
                'columna': fila['columna'],
                'texto': limpiar(texto),
                'fuente': primero['font'],
                'tam': round(primero['size'], 1),
                'granate': primero['color'] == GRANATE,
                'negrita': 'Bold' in primero['font'] or 'SemiBold' in primero['font'],
            }


def leer_indice(filas):
    """Los bloques del índice (página 5): número y título. El título (una a tres líneas) queda centrado en
    altura con su número: cada línea va al número más cercano."""
    de_indice = [f for f in filas if f['pagina'] == 5 and 'Barlow' in f['fuente']]
    numeros = [f for f in de_indice if f['granate'] and re.fullmatch(r'\d{2}', f['texto'])]
    bloques = {int(f['texto']): [] for f in numeros}
    for fila in de_indice:
        if fila['tam'] != 16:
            continue
        cercano = min(numeros, key=lambda f: abs(f['y'] + 5 - (fila['y'] + 8)))
        bloques[int(cercano['texto'])].append(fila)
    return [{'id': numero, 'titulo': limpiar(' '.join(f['texto'] for f in sorted(lineas_, key=lambda f: f['y'])))}
            for numero, lineas_ in sorted(bloques.items())]


def parrafos(filas):
    """Une líneas en párrafos: un salto vertical mayor que el interlineado abre párrafo nuevo."""
    resultado, actual, previa = [], [], None
    for fila in filas:
        if previa is not None and (fila['pagina'] != previa['pagina'] or fila['y'] - previa['y'] > fila['tam'] * 2):
            resultado.append(unir(actual))
            actual = []
        actual.append(fila['texto'])
        previa = fila
    if actual:
        resultado.append(unir(actual))
    return resultado


def extraer(pdf):
    documento = fitz.open(pdf)
    if len(documento) != PAGINAS:
        raise ValueError(f'Se esperaban {PAGINAS} páginas; el PDF tiene {len(documento)}')
    filas = list(lineas(documento))
    indice = leer_indice(filas)

    presentacion = parrafos([f for f in filas if f['pagina'] == 3 and f['texto']])

    bloques = {}      # id → {titulo, pagina, intro (filas)}
    fichas = []       # {bloque, titulo, pagina, filas}
    bloque = None
    for pagina in range(7, PAGINA_EPILOGO):
        de_pagina = [f for f in filas if f['pagina'] == pagina]
        numero = [f for f in de_pagina if 'Barlow' in f['fuente'] and f['granate'] and re.fullmatch(r'\d{2}', f['texto'])]
        if numero:
            bloque = int(numero[0]['texto'])
            titulo = [f['texto'] for f in sorted(de_pagina, key=lambda f: f['y'])
                      if 'Barlow' in f['fuente'] and not f['granate'] and f['tam'] >= 25]
            bloques[bloque] = {'titulo': limpiar(' '.join(titulo)), 'pagina': pagina, 'intro': []}
        if bloque is None:
            raise ValueError(f'La página {pagina} no tiene bloque')
        etiqueta = [f for f in de_pagina if f['texto'] == 'BORROKA-ARDATZAK']
        inicio_fichas = etiqueta[0]['y'] if etiqueta else (0 if not numero else 10_000)
        for fila in sorted(de_pagina, key=lambda f: f['y']):
            if 'Barlow' in fila['fuente'] or fila['texto'] == 'BORROKA-ARDATZAK':
                continue
            if fila['y'] < inicio_fichas:
                if fila['x'] > 60:
                    raise ValueError(f'Texto inesperado antes de las fichas en la página {pagina}: {fila["texto"]}')
                bloques[bloque]['intro'].append(fila)
        # Fichas: columna izquierda y luego derecha, de arriba abajo.
        for columna in (0, 1):
            for fila in sorted((f for f in de_pagina if f['columna'] == columna and f['y'] > inicio_fichas
                                and 'Barlow' not in f['fuente'] and f['texto'] != 'BORROKA-ARDATZAK'),
                               key=lambda f: f['y']):
                es_titulo = fila['negrita'] and fila['tam'] >= 10.4
                if es_titulo and fichas and fichas[-1]['bloque'] == bloque and not fichas[-1]['filas']:
                    fichas[-1]['titulo'] = unir([fichas[-1]['titulo'], fila['texto']])
                elif es_titulo:
                    fichas.append({'bloque': bloque, 'titulo': fila['texto'], 'pagina': pagina, 'filas': []})
                elif not fichas or fichas[-1]['bloque'] != bloque:
                    raise ValueError(f'Texto de ficha sin título en la página {pagina}: {fila["texto"]}')
                else:
                    fichas[-1]['filas'].append(fila)

    por_bloque = Counter(f['bloque'] for f in fichas)
    if dict(por_bloque) != FICHAS_POR_BLOQUE:
        raise ValueError(f'Las fichas por bloque no coinciden con las del PCTE: {dict(por_bloque)}')
    if [b['id'] for b in indice] != sorted(bloques):
        raise ValueError(f'El índice y el cuerpo no coinciden: {[b["id"] for b in indice]} / {sorted(bloques)}')
    for entrada in indice:
        cuerpo = bloques[entrada['id']]['titulo'].replace(' ', '')
        if cuerpo != entrada['titulo'].replace(' ', ''):
            raise ValueError(f'El título del bloque {entrada["id"]} no coincide: {entrada["titulo"]} / {cuerpo}')
    return documento, presentacion, indice, bloques, fichas


def coincidencias(texto, patrones):
    return [clave for clave, patron in patrones.items() if re.search(patron, texto, re.I)]


def frase_con(texto, prueba):
    """La frase del texto que contiene la prueba de una cifra."""
    for parte in re.split(r'(?<=[.!?])\s+|\n\n', texto):
        if prueba in parte:
            return parte.strip()
    return prueba


def capitalizar(texto):
    texto = texto.lower()
    return texto[:1].upper() + texto[1:]


def crear_programa(pdf):
    documento, presentacion, indice, bloques_cuerpo, fichas = extraer(pdf)
    bloques, secciones = [], []
    for entrada in indice:
        datos = bloques_cuerpo[entrada['id']]
        titulo = capitalizar(entrada['titulo'])
        bloques.append({
            'id': entrada['id'],
            'titulo': titulo,
            'tituloMayus': entrada['titulo'],
            'lema': '',
            'cita': '',
            'intro': '\n\n'.join(parrafos(datos['intro'])),
            'pagina': datos['pagina'],
        })
        secciones.append({
            'id': str(entrada['id']),
            'bloque': entrada['id'],
            'titulo': titulo,
            'tituloFrase': titulo,
            'intro': '',
            'pagina': datos['pagina'],
            'subapartados': [],
        })

    medidas, por_codigo = [], {}
    contador = Counter()
    for n, ficha in enumerate(fichas, start=1):
        contador[ficha['bloque']] += 1
        codigo = f"{ficha['bloque']}.{contador[ficha['bloque']]}"
        texto = '\n\n'.join(parrafos(ficha['filas']))
        if not texto:
            raise ValueError(f'La ficha {codigo} («{ficha["titulo"]}») no tiene texto')
        completo = f"{ficha['titulo']} {texto}"
        medida = {
            'n': n,
            'bloque': ficha['bloque'],
            'seccion': str(ficha['bloque']),
            'pagina': ficha['pagina'],
            'subapartado': None,
            'titulo': ficha['titulo'],
            'tituloFrase': ficha['titulo'],
            'texto': texto,
            'oculta': False,
            'categoria': CATEGORIA_MEDIDA.get(codigo, CATEGORIA_BLOQUE[ficha['bloque']]),
            'colectivos': coincidencias(completo, COLECTIVOS),
            'palancas': coincidencias(completo, PALANCAS),
            'territorios': coincidencias(completo, TERRITORIOS),
            'cifras': [],
            'plazo': None,
            'deroga': None,
        }
        if codigo in DEROGA:
            if not re.search(r'indargabe', completo, re.I):
                raise ValueError(f'La medida {codigo} no dice «derogar»')
            medida['deroga'] = DEROGA[codigo]
        medidas.append(medida)
        por_codigo[codigo] = medida

    for tabla, nombre in ((CATEGORIA_MEDIDA, 'CATEGORIA_MEDIDA'), (DEROGA, 'DEROGA')):
        sobrantes = set(tabla) - set(por_codigo)
        if sobrantes:
            raise ValueError(f'{nombre} tiene códigos que no son medidas: {sorted(sobrantes)}')

    cifras = []
    for valor, unidad, texto, codigo, prueba in CIFRAS:
        medida = por_codigo[codigo]
        if prueba not in medida['texto']:
            raise ValueError(f'La cifra «{valor}» no aparece en la medida {codigo}: «{prueba}»')
        cifras.append({'valor': valor, 'unidad': unidad, 'texto': texto, 'contexto': prueba, 'medida': medida['n']})
        frase_cifra = frase_con(medida['texto'], prueba)
        if frase_cifra not in medida['cifras']:
            medida['cifras'].append(frase_cifra)
    for codigo, prueba in CIFRAS_MEDIDA:
        medida = por_codigo[codigo]
        if prueba not in medida['texto']:
            raise ValueError(f'La cifra de la medida {codigo} no aparece en su texto: «{prueba}»')
        frase_cifra = frase_con(medida['texto'], prueba)
        if frase_cifra not in medida['cifras']:
            medida['cifras'].append(frase_cifra)

    plazos = []
    for codigo, plazo, texto, prueba in PLAZOS:
        medida = por_codigo[codigo]
        if prueba not in medida['texto']:
            raise ValueError(f'El plazo «{plazo}» no aparece en la medida {codigo}: «{prueba}»')
        medida['plazo'] = plazo
        plazos.append({'plazo': plazo, 'texto': texto, 'medida': medida['n']})

    return {
        'notaMetodo': 'El texto se extrae del PDF en euskera de la web de la oposición obrera del PCTE ({pdf}), que es '
        'la versión en euskera del «Programa de lucha» del PCTE: las mismas once secciones y las mismas 95 fichas, en '
        'el mismo orden. Cada sección tiene una introducción y unas fichas, los «borroka-ardatzak», sin numerar: cada '
        'ficha es aquí una medida, con su título, numerada del 1 al {n} en el orden del documento. El texto se '
        'mantiene en euskera. El programa se presenta como un programa de lucha y no como un programa para aplicar '
        'desde las instituciones. La categoría principal de cada medida es una asignación editorial. Los colectivos, '
        'las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. El número de '
        'página enlaza con el PDF.',
        'id': ID,
        'partido': 'ELAK / PCTE',
        'siglas': 'ELAK/PCTE',
        'color': '#fc0000',
        'colorClaro': '#feb2b2',
        'programa': 'Borroka programa',
        'subtitulo': f'{len(medidas)} borroka-ardatz {len(bloques)} ataletan, langile oposizio bat eraikitzeko',
        'elecciones': 'Elecciones generales · 29 de noviembre de 2026',
        'observaciones': [
            'Programa en euskera. Los textos se mantienen en euskera: no están traducidos.',
            'Es la versión en euskera del «Programa de lucha» del PCTE, publicada en oposicionobrera.pcte.es: mismas '
            '11 secciones y mismas 95 fichas, con el mismo orden. El texto lo firma Euskadiko Langileen Alderdi '
            'Komunista (ELAK-PCTE). El PDF no tiene fecha.',
            'El texto dice «Hau ez da hauteskunde-programa bat»: se presenta como programa de lucha y no como '
            'programa electoral.',
            'Cada ficha de «Borroka-ardatzak» es una medida, con su título. Las fichas no están numeradas en el '
            'original: el número sigue el orden del PDF.',
        ],
        'pdf': PDF_PUBLICO,
        'fuentePdf': FUENTE,
        'paginas': len(documento),
        'unidadMedida': 'medida',
        'unidadMedidas': 'medidas',
        'presentacion': {'titulo': 'Presentación', 'texto': '\n\n'.join(presentacion)},
        'cifras': cifras,
        'plazos': plazos,
        'ordenPlazos': [p for p in ORDEN_PLAZOS if any(x['plazo'] == p for x in plazos)],
        'verbos': [],
        'bloques': bloques,
        'secciones': secciones,
        'medidas': medidas,
        'comunidad': 'País Vasco',
    }, por_codigo


def main():
    pdf, salida = sys.argv[1], sys.argv[2]
    programa, por_codigo = crear_programa(pdf)
    with open(salida, 'w', encoding='utf-8') as archivo:
        json.dump(programa, archivo, ensure_ascii=False, indent=1)
    if '--depurar' in sys.argv:
        volcado = sys.argv[sys.argv.index('--depurar') + 1]
        with open(volcado, 'w', encoding='utf-8') as archivo:
            for bloque in programa['bloques']:
                archivo.write(f"\n## BLOQUE {bloque['id']} p.{bloque['pagina']} {bloque['titulo']}\n{bloque['intro']}\n")
                for codigo, medida in por_codigo.items():
                    if medida['bloque'] == bloque['id']:
                        archivo.write(f"\n### {medida['n']} [{codigo}] p.{medida['pagina']} {medida['categoria']} | {medida['titulo']}\n")
                        archivo.write(medida['texto'] + '\n')
    print('páginas', programa['paginas'], 'bloques', len(programa['bloques']), 'medidas', len(programa['medidas']))
    print('categorías', Counter(m['categoria'] for m in programa['medidas']).most_common())


if __name__ == '__main__':
    main()
