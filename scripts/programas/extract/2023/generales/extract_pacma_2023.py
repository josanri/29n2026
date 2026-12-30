"""Extrae el programa de PACMA (Elecciones generales del 23J de 2023) al esquema compartido.

Estructura del PDF (76 páginas, exportado de Word con Acrobat PDFMaker; tipografía Acumin Pro):
- Páginas 2-5: índice. Cada entrada lleva su código en una pieza aparte (x ≈ 50), el título a la derecha (x = 71 en
  el segundo nivel, x = 85 en el tercero y el cuarto) y el número de página al final (x > 500). Los títulos largos
  siguen en la línea de abajo, a la misma x. Los bloques («1. NUESTRO COMPROMISO…») van en Black verde.
  El índice es la referencia: la extracción para si un apartado del índice no está en el cuerpo o al revés.
- Página 6: «PRESENTACIÓN» (Black 16 pt, verde) y su texto, que termina en «EL PLANETA NO TIENE PRECIO.».
- Cuerpo (desde la página 8):
  - Bloque: Black 14 pt verde («1. NUESTRO COMPROMISO CON LOS ANIMALES»), seguido de su introducción.
  - Segundo nivel: Black 12 pt verde, el código («1.1») en una pieza y el título en otra; el título puede seguir en
    otra línea de Black 12 pt.
  - Tercer y cuarto nivel: Light 11 pt; el código («1.1.1», verde; «1.1.8.1», negro) sola en x ≈ 49 y el título en
    x ≈ 85, que puede seguir en la línea de abajo a la misma x.
  - Texto: Light 11 pt en x = 50 (con frases en Black 11 pt). Las listas: una pieza «-» en Calibri, o «a)», en
    x = 68 u 86, y el texto en x = 86 o 104; las líneas que siguen a un punto van a la misma x que su texto.
- Pie: el número de página (y ≈ 815).

Niveles de numeración → esquema (como el programa de 2026, `extract_pacma.py`):
- 1, 2, 3 (los tres compromisos: Animales, Medio Ambiente, Personas) → bloques.
- 1.1 … 3.9 → secciones. Si el apartado tiene subapartados, su texto es la introducción de la sección; si no,
  el apartado entero es una propuesta.
- 1.1.1, 1.1.8.1 … → una propuesta cada uno. Un apartado de tercer nivel con hijos y texto propio (1.1.8 «Oposición
  a la caza», 3.8.2 «Democracia real y participativa») también es una propuesta.
El número de propuesta (`n`) es correlativo y el título es el del PDF, sin el código. Las tablas de este script
(categoría, derogaciones, cifras y plazos) usan el código del PDF.

Uso: python scripts/extract_pacma_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import json
import os
import re
import sys
from collections import Counter

import fitz

sys.path.insert(0, os.path.dirname(__file__))
from extract_pacma import (  # noqa: E402  (mismas reglas de limpieza y de colectivos que el programa de 2026)
    COLECTIVOS,
    PALANCAS,
    TERRITORIOS,
    coincidencias,
    frase,
    frase_con,
    limpiar,
    unir,
)

ID = 'pacma'
PDF_PUBLICO = '/programas/pacma-programa-2023.pdf'
FUENTE = 'https://pacma.es/wp-content/uploads/2023/07/PACMA_PE_GENERALES_23J23.pdf'
FECHA_PDF = '2023-07-06'  # metadatos del PDF (creationDate); el documento no escribe la fecha
COLOR = '#0BEC52'
COLOR_CLARO = '#91F6B1'
PAGINAS = 76
VERDE = 0x22D65D
PRIMERA_PAGINA_CUERPO = 6
ULTIMA_PAGINA_INDICE = 5

BLOQUES = {
    1: 'Animales',
    2: 'Medio ambiente',
    3: 'Personas',
}

# Categoría de cada propuesta, por su código en el PDF, con el mismo criterio que el programa de 2026. La taxonomía
# común no tiene una categoría de protección animal: cada propuesta va a la más cercana.
# - Ley de Bienestar, maltrato, sanciones, Fiscalía → «justicia» (marco legal y penal).
# - Caza, ganadería, granjas, pesca, fauna silvestre, montes y biodiversidad → «rural».
# - Tauromaquia, festejos, zoos y espectáculos → «identidad» (cultura y tradiciones).
# - Clima, energía, contaminación, residuos y consumo → «energia».
CATEGORIA = {
    '1.1.1': 'justicia', '1.1.2': 'justicia', '1.1.3': 'justicia', '1.1.4': 'justicia', '1.1.5': 'justicia',
    '1.1.6': 'identidad', '1.1.7': 'identidad', '1.1.8': 'rural', '1.1.8.1': 'rural', '1.1.8.2': 'rural',
    '1.1.9': 'rural', '1.1.10': 'administracion', '1.1.11': 'justicia', '1.1.12': 'administracion',
    '1.1.13': 'justicia', '1.1.14': 'administracion', '1.1.15': 'emergencias', '1.1.16': 'emergencias',
    '1.1.17': 'rural', '1.1.18': 'justicia', '1.1.19': 'social', '1.1.20': 'sanidad', '1.1.21': 'rural',
    '1.1.22': 'justicia', '1.1.23': 'justicia',
    '1.2.1': 'justicia', '1.2.2': 'justicia', '1.2.3': 'seguridad',
    '1.3': 'educacion',
    '1.4.1': 'rural', '1.4.2': 'rural', '1.4.3': 'rural',
    '1.5': 'rural', '1.6': 'innovacion', '1.7': 'fiscalidad',
    '2.1.1': 'energia', '2.1.2': 'energia', '2.1.3': 'infraestructuras', '2.1.4': 'energia',
    '2.2': 'rural', '2.3': 'rural', '2.4': 'rural', '2.5': 'energia', '2.6': 'infraestructuras', '2.7': 'rural',
    '2.8': 'infraestructuras', '2.9': 'rural', '2.10': 'rural', '2.11': 'rural', '2.12': 'educacion',
    '2.13': 'rural', '2.14': 'energia',
    '3.1.1': 'social', '3.1.2': 'social',
    '3.2.1': 'sanidad', '3.2.2': 'sanidad', '3.2.3': 'sanidad', '3.2.4': 'sanidad', '3.2.5': 'sanidad',
    '3.2.6': 'sanidad', '3.2.7': 'sanidad',
    '3.3.1': 'educacion', '3.3.2': 'educacion', '3.3.3': 'educacion', '3.3.4': 'educacion', '3.3.5': 'educacion',
    '3.3.6': 'identidad', '3.3.7': 'identidad', '3.3.8': 'identidad',
    '3.4.1': 'empleo', '3.4.2': 'familia', '3.4.3': 'empleo', '3.4.4': 'educacion', '3.4.5': 'empleo',
    '3.4.6': 'innovacion', '3.4.7': 'rural', '3.4.8': 'vivienda', '3.4.9': 'empleo',
    '3.5': 'vivienda', '3.6': 'innovacion', '3.7': 'fiscalidad',
    '3.8.1': 'justicia', '3.8.2': 'democracia', '3.8.2.1': 'democracia', '3.8.2.2': 'democracia',
    '3.8.2.3': 'democracia',
    '3.9.1': 'seguridad', '3.9.2': 'social', '3.9.3': 'social', '3.9.4': 'social', '3.9.5': 'inmigracion',
    '3.9.6': 'social', '3.9.7': 'sanidad',
}

# Derogaciones explícitas («derogar», «derogación»), por código. Se comprueba que la palabra está en el texto.
DEROGA = {
    '1.1.7': 'Ley 18/2013, de la Tauromaquia como patrimonio cultural',
}

# Cifras clave: solo compromisos. Cada prueba debe estar en el texto de su propuesta (por código).
CIFRAS = [
    ('4 %', 'IVA veterinario', 'tipo superreducido para los servicios veterinarios, hoy al 21 %', '1.7', 'superreducido del 4%'),
    ('30 %', 'del territorio protegido', 'en áreas naturales protegidas para 2030; hoy son el 18 %', '2.7', 'al menos, un 30% para 2030'),
    ('5', 'años de prisión', 'o más en el maltrato animal agravado, y sin la multa como pena alternativa', '1.2.1', 'por encima de los cinco años'),
    ('50 %', 'de mujeres en las listas', 'como mínimo, en una reforma de la ley electoral (LOREG)', '3.4.1', 'al menos, el 50% de las listas'),
    ('24 h', 'unidades policiales', 'especializadas en violencia machista, los 365 días del año', '3.9.1', 'las 24 horas'),
]

# Plazos: solo cuándo se aplica la propuesta. (código, plazo, texto, prueba literal)
PLAZOS = [
    ('1.1.7', 'De inmediato', 'Retirar toda subvención pública a los espectáculos y festejos con animales', 'la retirada inmediata de toda subvención pública'),
    ('2.7', '2030', 'Áreas naturales protegidas en el 30 % del territorio, como mínimo', 'un 30% para 2030'),
]
ORDEN_PLAZOS = ['De inmediato', '2030']

NO_VERBOS = {'veremos', 'cansaremos'}

CODIGO_RE = re.compile(r'^(\d{1,2}(?:\.\d{1,2}){0,3})\.?$')
BLOQUE_RE = re.compile(r'^(\d)\.\s*(.*)$')


def filas_de(documento):
    """Las líneas de cada página, con las piezas de la misma altura unidas de izquierda a derecha."""
    for numero, pagina in enumerate(documento, start=1):
        piezas = []
        for bloque in pagina.get_text('dict')['blocks']:
            for linea in bloque.get('lines', []):
                for span in linea['spans']:
                    if span['text'].strip():
                        piezas.append({'y': round(span['bbox'][1], 1), 'span': span})
        piezas.sort(key=lambda p: (p['y'], p['span']['bbox'][0]))
        filas = []
        for pieza in piezas:
            if filas and abs(filas[-1]['y'] - pieza['y']) < 3:
                filas[-1]['spans'].append(pieza['span'])
            else:
                filas.append({'y': pieza['y'], 'spans': [pieza['span']]})
        for fila in filas:
            if fila['y'] > 800:  # número de página
                continue
            spans = sorted(fila['spans'], key=lambda s: s['bbox'][0])
            yield {'pagina': numero, 'y': fila['y'], 'spans': spans}


def texto_de(spans):
    texto = ''
    for anterior, span in zip([None] + spans[:-1], spans):
        hueco = anterior is not None and span['bbox'][0] - anterior['bbox'][2] > 1
        if hueco and not texto.endswith(' ') and not span['text'].startswith(' '):
            texto += ' '
        texto += span['text']
    return limpiar(texto)


def leer_indice(filas):
    """Las entradas del índice: código y título, en orden."""
    entradas = []
    for fila in filas:
        if not 2 <= fila['pagina'] <= ULTIMA_PAGINA_INDICE:
            continue
        spans = [s for s in fila['spans'] if s['bbox'][0] < 500]  # sin el número de página
        if not spans or round(spans[0]['size']) != 11:
            continue
        primero = spans[0]['text'].strip()
        bloque = BLOQUE_RE.match(texto_de(spans))
        if 'Black' in spans[0]['font'] and bloque:
            entradas.append({'codigo': bloque.group(1), 'titulo': bloque.group(2)})
        elif CODIGO_RE.match(primero) and spans[0]['bbox'][0] < 55 and len(spans) > 1:
            entradas.append({'codigo': CODIGO_RE.match(primero).group(1), 'titulo': texto_de(spans[1:])})
        elif entradas and spans[0]['bbox'][0] > 65:
            entradas[-1]['titulo'] = limpiar(f"{entradas[-1]['titulo']} {texto_de(spans)}")
    return entradas


def extraer(pdf):
    documento = fitz.open(pdf)
    if len(documento) != PAGINAS:
        raise ValueError(f'Se esperaban {PAGINAS} páginas; el PDF tiene {len(documento)}')
    filas = list(filas_de(documento))
    indice = leer_indice(filas)
    cuerpo = [f for f in filas if f['pagina'] >= PRIMERA_PAGINA_CUERPO]

    presentacion = []
    apartados = []  # {codigo, titulo, pagina, parrafos}
    actual = None
    parrafo = []
    previa = None
    en_titulo = None  # el apartado cuyo título puede seguir en la línea siguiente
    ultima_x = None

    def destino():
        return actual['parrafos'] if actual is not None else presentacion

    def cerrar():
        nonlocal parrafo
        if parrafo:
            destino().append(unir(parrafo))
            parrafo = []

    for fila in cuerpo:
        spans = fila['spans']
        primero = spans[0]
        x = primero['bbox'][0]
        tam = round(primero['size'])
        verde = primero['color'] == VERDE
        negra = 'Black' in primero['font']
        texto = texto_de(spans)
        salto = fila['y'] - previa['y'] if previa and previa['pagina'] == fila['pagina'] else None

        if tam == 16:  # «PRESENTACIÓN»
            previa = fila
            continue

        # Bloque: Black 14 pt verde.
        if tam == 14 and verde:
            cerrar()
            bloque = BLOQUE_RE.match(texto)
            actual = {'codigo': bloque.group(1), 'titulo': limpiar(bloque.group(2)), 'pagina': fila['pagina'], 'parrafos': []}
            apartados.append(actual)
            en_titulo, previa = None, fila
            continue

        # Segundo nivel: Black 12 pt verde, con el código en la primera pieza.
        codigo = CODIGO_RE.match(primero['text'].strip())
        if tam == 12 and verde and negra and codigo and x < 55:
            cerrar()
            actual = {'codigo': codigo.group(1), 'titulo': texto_de(spans[1:]), 'pagina': fila['pagina'], 'parrafos': []}
            apartados.append(actual)
            en_titulo, previa = actual, fila
            continue
        # Tercer y cuarto nivel: Light 11 pt, el código solo en x ≈ 49 y el título en x ≈ 85.
        if tam == 11 and codigo and x < 55 and len(spans) > 1 and spans[1]['bbox'][0] > 80 and '.' in codigo.group(1):
            cerrar()
            actual = {'codigo': codigo.group(1), 'titulo': texto_de(spans[1:]), 'pagina': fila['pagina'], 'parrafos': []}
            apartados.append(actual)
            en_titulo, previa = actual, fila
            continue
        # Continuación de un título: la línea siguiente, pegada, sangrada como el título y en su misma letra.
        if en_titulo is not None and salto is not None and salto < 21 and x > 60 and texto[:1] not in '-•':
            mismo_estilo = (tam == 12 and negra and verde) if '.' in en_titulo['codigo'] and en_titulo['codigo'].count('.') == 1 else (tam == 11 and x > 80)
            if mismo_estilo:
                en_titulo['titulo'] = unir([en_titulo['titulo'], texto])
                previa = fila
                continue
        en_titulo = None

        # Listas: «-» (Calibri) o «a)» en una pieza aparte, delante del texto.
        marca = primero['text'].strip()
        vineta = len(spans) > 1 and (marca in {'-', '•'} or re.fullmatch(r'[a-z]\)', marca)) and 60 < x < 95
        if vineta:
            cuerpo_linea = texto_de(spans[1:])
            texto = ('– ' if marca in {'-', '•'} else f'{marca} ') + cuerpo_linea
        nuevo = (
            vineta
            or previa is None
            or (salto is not None and salto > 19)
            or (salto is None and re.search(r'[.:;]$', ' '.join(parrafo).strip() or '.'))
            # Un texto en x = 50 después de una lista sangrada abre otro párrafo.
            or (ultima_x is not None and ultima_x > 60 and x < 55)
        )
        if nuevo:
            cerrar()
        parrafo.append(texto)
        previa = fila
        ultima_x = x
    cerrar()

    codigos_indice = [e['codigo'] for e in indice]
    codigos_cuerpo = [a['codigo'] for a in apartados]
    if codigos_indice != codigos_cuerpo:
        faltan = [c for c in codigos_indice if c not in codigos_cuerpo]
        sobran = [c for c in codigos_cuerpo if c not in codigos_indice]
        raise ValueError(f'El índice y el cuerpo no coinciden. Faltan en el cuerpo: {faltan}. Sobran: {sobran}')
    # El título del cuerpo debe ser el del índice (sin contar mayúsculas ni signos).
    clave = lambda t: re.sub(r'[^a-z0-9áéíóúñü]', '', t.lower())  # noqa: E731
    for entrada, apartado in zip(indice, apartados):
        if clave(entrada['titulo']) != clave(apartado['titulo']):
            print(f"aviso: título distinto en {entrada['codigo']}: índice «{entrada['titulo']}» / cuerpo «{apartado['titulo']}»")
    return documento, presentacion, apartados


def crear_programa(pdf):
    documento, presentacion, apartados = extraer(pdf)
    codigos = [a['codigo'] for a in apartados]
    tiene_hijos = {c: any(o.startswith(c + '.') for o in codigos) for c in codigos}

    bloques, secciones, medidas = [], [], []
    por_codigo = {}
    n = 0
    for apartado in apartados:
        codigo = apartado['codigo']
        partes = codigo.split('.')
        bloque = int(partes[0])
        texto = '\n\n'.join(apartado['parrafos'])
        if len(partes) == 1:
            nombre = BLOQUES[bloque]
            bloques.append({
                'id': bloque,
                'titulo': nombre,
                'tituloMayus': nombre.upper(),
                'lema': apartado['titulo'][:1] + apartado['titulo'][1:].lower(),
                'cita': '',
                'intro': texto,
                'pagina': apartado['pagina'],
            })
            continue
        seccion = '.'.join(partes[:2])
        if len(partes) == 2:
            secciones.append({
                'id': seccion,
                'bloque': bloque,
                'titulo': apartado['titulo'],
                'tituloFrase': frase(apartado['titulo']),
                'intro': texto if tiene_hijos[codigo] else '',
                'pagina': apartado['pagina'],
                'subapartados': [],
            })
            if tiene_hijos[codigo]:
                continue
        if not texto:
            if tiene_hijos[codigo]:
                continue
            raise ValueError(f'El apartado {codigo} no tiene texto')
        n += 1
        completo = f"{apartado['titulo']} {texto}"
        medida = {
            'n': n,
            'bloque': bloque,
            'seccion': seccion,
            'pagina': apartado['pagina'],
            'subapartado': None,
            'titulo': apartado['titulo'].rstrip(' .'),
            'tituloFrase': frase(apartado['titulo']),
            'texto': texto,
            'oculta': False,
            'categoria': CATEGORIA.get(codigo, 'administracion'),
            'colectivos': coincidencias(completo, COLECTIVOS),
            'palancas': coincidencias(completo, PALANCAS),
            'territorios': coincidencias(completo, TERRITORIOS),
            'cifras': [],
            'plazo': None,
            'deroga': None,
        }
        if codigo in DEROGA:
            if not re.search(r'derog', completo, re.I):
                raise ValueError(f'El apartado {codigo} no dice «derogar»')
            medida['deroga'] = DEROGA[codigo]
        medidas.append(medida)
        por_codigo[codigo] = medida

    if CATEGORIA:
        faltan = [c for c in por_codigo if c not in CATEGORIA]
        sobran = sorted(set(CATEGORIA) - set(por_codigo))
        if faltan or sobran:
            raise ValueError(f'Categorías: faltan {faltan}; sobran {sobran}')

    cifras = []
    for valor, unidad, texto, codigo, prueba in CIFRAS:
        medida = por_codigo[codigo]
        cuerpo = f"{medida['titulo']} {medida['texto']}"
        if prueba not in cuerpo:
            raise ValueError(f'La cifra «{valor}» no aparece en el apartado {codigo}: «{prueba}»')
        cifras.append({'valor': valor, 'unidad': unidad, 'texto': texto, 'contexto': prueba, 'medida': medida['n']})
        frase_cifra = frase_con(medida['texto'], prueba)
        if frase_cifra not in medida['cifras']:
            medida['cifras'].append(frase_cifra)

    plazos = []
    for codigo, plazo, texto, prueba in PLAZOS:
        medida = por_codigo[codigo]
        if prueba not in medida['texto']:
            raise ValueError(f'El plazo «{plazo}» no aparece en el apartado {codigo}: «{prueba}»')
        medida['plazo'] = plazo
        plazos.append({'plazo': plazo, 'texto': texto, 'medida': medida['n']})

    verbos = Counter()
    for medida in medidas:
        for verbo in re.findall(r'\b([a-záéíóúñ]{3,}(?:aremos|eremos|iremos))\b', medida['texto'].lower()):
            if verbo not in NO_VERBOS:
                verbos[verbo] += 1

    return {
        'id': ID,
        'partido': 'Partido Animalista Con el Medio Ambiente',
        'siglas': 'PACMA',
        'vacio': False,
        'color': COLOR,
        'colorClaro': COLOR_CLARO,
        # La portada es una imagen y el PDF no tiene título: el lema es la frase con la que cierra la presentación.
        'programa': 'El planeta no tiene precio',
        'subtitulo': f'{len(medidas)} propuestas en tres compromisos: los animales, el medio ambiente y las personas',
        'elecciones': 'Elecciones generales · 23 de julio de 2023',
        'observaciones': [
            'La taxonomía común no tiene una categoría de protección animal. Cada propuesta va a la categoría más '
            'cercana: el marco legal y penal a «Justicia», la caza, la ganadería y la fauna a «Campo, mar y mundo '
            'rural», y la tauromaquia y los espectáculos a «Lengua, cultura y memoria».',
        ],
        'pdf': PDF_PUBLICO,
        'fuentePdf': FUENTE,
        'paginas': len(documento),
        'fechaPdf': FECHA_PDF,
        'unidadMedida': 'propuesta',
        'unidadMedidas': 'propuestas',
        'presentacion': {'titulo': 'Presentación', 'texto': '\n\n'.join(presentacion)},
        'cifras': cifras,
        'plazos': plazos,
        'ordenPlazos': ORDEN_PLAZOS,
        'verbos': [{'verbo': v, 'n': c} for v, c in verbos.most_common(15)],
        'bloques': bloques,
        'secciones': secciones,
        'medidas': medidas,
    }, por_codigo


def main():
    pdf, salida = sys.argv[1], sys.argv[2]
    programa, por_codigo = crear_programa(pdf)
    with open(salida, 'w', encoding='utf-8') as archivo:
        json.dump(programa, archivo, ensure_ascii=False, indent=1)
    if '--depurar' in sys.argv:
        volcado = sys.argv[sys.argv.index('--depurar') + 1]
        with open(volcado, 'w', encoding='utf-8') as archivo:
            for codigo, medida in por_codigo.items():
                archivo.write(f"\n### {medida['n']} [{codigo}] p.{medida['pagina']} {medida['categoria']} | {medida['titulo']}\n")
                archivo.write(medida['texto'] + '\n')
    print('páginas', programa['paginas'], 'bloques', len(programa['bloques']), 'secciones', len(programa['secciones']),
          'propuestas', len(programa['medidas']))
    print('categorías', Counter(m['categoria'] for m in programa['medidas']).most_common())


if __name__ == '__main__':
    main()
