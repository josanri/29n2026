"""Extrae «Mucho por hacer», programa de PACMA para las autonómicas de Galicia (18F 2024, 71 páginas).

Maquetación (exportado de Word con Acrobat PDFMaker 23; tipografía Acumin Pro, misma plantilla que 2023):
- Página 1: portada («18F Compromiso electoral · Mucho por hacer»).
- Páginas 2 a 5: índice con todos los apartados y subapartados (102 entradas; comprobado frente al cuerpo).
- Página 6: «PRESENTACIÓN» (Black 16 pt verde) y texto de presentación cerrado por «MUCHO POR HACER.».
- Páginas 8 a 71: 3 bloques (Black 14 pt verde: Animales, Medio ambiente, Personas), apartados de segundo nivel
  (Black 12 pt verde) y propuestas de tercer y cuarto nivel (Light 11 pt, código en x ≈ 49 y título en x ≈ 85).
  Cada apartado sin hijos y los dos de tercer nivel con texto propositivo propio (`1.1.8 Oposición a la caza` y
  `3.8.2 Democracia real y participativa`) forman las 90 propuestas del programa.

Uso: python scripts/programas/extract_pacma_galicia_2024.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
from extract_pacma import limpiar, unir as unir_pacma
from prog_lib import ejecutar

TOTAL = 90
VERDE = 0x22D65D
ULTIMA_PAGINA_INDICE = 5
PRIMERA_PAGINA_CUERPO = 6

BLOQUES = {
    1: 'Animales',
    2: 'Medio ambiente',
    3: 'Personas',
}

CODIGO_RE = re.compile(r'^(\d{1,2}(?:\.\d{1,2}){0,3})\.?$')
CODIGO_PREFIJO_RE = re.compile(r'^(\d{1,2}(?:\.\d{1,2}){1,3})\.?\s+(.+)$')
BLOQUE_RE = re.compile(r'^(\d)\.\s*(.*)$')


def filas_de(doc):
    """Líneas de cada página, agrupando piezas a la misma altura de izquierda a derecha."""
    for numero, pagina in enumerate(doc, start=1):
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
    entradas = []
    for fila in filas:
        if not 2 <= fila['pagina'] <= ULTIMA_PAGINA_INDICE:
            continue
        spans = [s for s in fila['spans'] if s['bbox'][0] < 500]
        if not spans or round(spans[0]['size']) != 11:
            continue
        primero = spans[0]['text'].strip()
        texto = texto_de(spans)
        bloque = BLOQUE_RE.match(texto)
        prefijo = CODIGO_PREFIJO_RE.match(texto)
        if 'Black' in spans[0]['font'] and bloque:
            entradas.append({'codigo': bloque.group(1), 'titulo': bloque.group(2)})
        elif CODIGO_RE.match(primero) and spans[0]['bbox'][0] < 55 and len(spans) > 1:
            entradas.append({'codigo': CODIGO_RE.match(primero).group(1), 'titulo': texto_de(spans[1:])})
        elif prefijo and spans[0]['bbox'][0] < 55:
            entradas.append({'codigo': prefijo.group(1), 'titulo': prefijo.group(2)})
        elif entradas and spans[0]['bbox'][0] > 65:
            entradas[-1]['titulo'] = limpiar(f"{entradas[-1]['titulo']} {texto}")
    return entradas


def extraer_cuerpo(doc):
    filas = list(filas_de(doc))
    indice = leer_indice(filas)
    cuerpo = [f for f in filas if f['pagina'] >= PRIMERA_PAGINA_CUERPO]

    pres, apartados = [], []
    actual, parrafo, previa, en_titulo, ultima_x = None, [], None, None, None

    def destino():
        return actual['parrafos'] if actual is not None else pres

    def cerrar():
        nonlocal parrafo
        if parrafo:
            destino().append(unir_pacma(parrafo))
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

        if tam == 14 and verde:
            cerrar()
            bloque = BLOQUE_RE.match(texto)
            actual = {'codigo': bloque.group(1), 'titulo': limpiar(bloque.group(2)),
                      'pagina': fila['pagina'], 'parrafos': []}
            apartados.append(actual)
            en_titulo, previa = None, fila
            continue

        codigo = CODIGO_RE.match(primero['text'].strip())
        if tam == 12 and verde and negra and codigo and x < 55:
            cerrar()
            actual = {'codigo': codigo.group(1), 'titulo': texto_de(spans[1:]),
                      'pagina': fila['pagina'], 'parrafos': []}
            apartados.append(actual)
            en_titulo, previa = actual, fila
            continue

        if tam == 11 and codigo and x < 55 and len(spans) > 1 and spans[1]['bbox'][0] > 80 and '.' in codigo.group(1):
            cerrar()
            actual = {'codigo': codigo.group(1), 'titulo': texto_de(spans[1:]),
                      'pagina': fila['pagina'], 'parrafos': []}
            apartados.append(actual)
            en_titulo, previa = actual, fila
            continue

        if en_titulo is not None and salto is not None and salto < 21 and x > 60 and texto[:1] not in '-•':
            mismo_estilo = (tam == 12 and negra and verde) if en_titulo['codigo'].count('.') == 1 else (tam == 11 and x > 80)
            if mismo_estilo:
                en_titulo['titulo'] = unir_pacma([en_titulo['titulo'], texto])
                previa = fila
                continue
        en_titulo = None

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
            or (ultima_x is not None and ultima_x > 60 and x < 55)
        )
        if nuevo:
            cerrar()
        parrafo.append(texto)
        previa = fila
        ultima_x = x
    cerrar()

    cod_indice = [e['codigo'] for e in indice]
    cod_cuerpo = [a['codigo'] for a in apartados]
    assert cod_indice == cod_cuerpo, f'El índice ({len(cod_indice)}) y el cuerpo ({len(cod_cuerpo)}) no coinciden'
    return pres, apartados


def presentacion(doc):
    pres, _ = extraer_cuerpo(doc)
    return '\n\n'.join(pres)


def parse(doc):
    _, apartados = extraer_cuerpo(doc)
    codigos = [a['codigo'] for a in apartados]
    tiene_hijos = {c: any(o.startswith(c + '.') for o in codigos) for c in codigos}

    bloques, puntos = [], []
    for a in apartados:
        partes = a['codigo'].split('.')
        bloque = int(partes[0])
        if len(partes) == 1:
            bloques.append({'titulo': BLOQUES[bloque], 'pagina': a['pagina']})
            continue
        if len(partes) == 2 and tiene_hijos[a['codigo']]:
            continue
        texto = '\n\n'.join(a['parrafos']).strip()
        if not texto:
            if tiene_hijos[a['codigo']]:
                continue
            raise ValueError(f"El apartado {a['codigo']} no tiene texto")
        puntos.append({
            'apartado': bloque,
            'pagina': a['pagina'],
            'titulo': a['titulo'].rstrip(' .'),
            'texto': texto,
        })
    return bloques, puntos


CFG = {
    'id': 'pacma',
    'partido': 'Partido Animalista Con el Medio Ambiente',
    'siglas': 'PACMA',
    'comunidad': 'Galicia',
    'color': '#0BEC52',
    'claro': '#91F6B1',
    'programa': 'Mucho por hacer',
    'subtitulo': '90 propuestas en tres compromisos: los animales, el medio ambiente y las personas',
    'elecciones': 'Elecciones al Parlamento de Galicia · 18 de febrero de 2024',
    'pdf': '/programas/pacma-programa-galicia-2024.pdf',
    'fuente': 'https://pacma.es/wp-content/uploads/2024/02/PACMA_PE_GALLEGAS_18F24-1.pdf',
    'paginas': 71,
    'fecha': '2024-02-01',
    'total': TOTAL,
    'unidad': 'propuesta',
    'presentacion': presentacion,
    'presentacion_titulo': 'Presentación',
    'observaciones': [
        'La taxonomía común no tiene una categoría de protección animal. Cada propuesta va a la categoría más '
        'cercana: el marco legal y sancionador a «Justicia», la caza, la ganadería y la fauna a «Campo, mar y mundo '
        'rural», y la tauromaquia, los festejos y los zoológicos a «Lengua, cultura y memoria».',
        'Cada apartado terminal del índice (88) más los dos epígrafes de tercer nivel con desarrollo propio '
        '(«Oposición a la caza» y «Democracia real y participativa») conforman las 90 propuestas del programa.',
    ],
    # Por defecto en cada bloque: 1 (Animales) -> justicia, 2 (Medio ambiente) -> rural, 3 (Personas) -> social.
    'categorias': {
        1: 'justicia',
        2: 'rural',
        3: 'social',
    },
    'excepciones': {
        'identidad': [6, 7, 63, 64, 65],
        'rural': [8, 9, 10, 11, 20, 24, 28, 29, 30, 31, 73],
        'administracion': [12, 15, 17],
        'seguridad': [14, 84],
        'emergencias': [18, 19],
        'social': [22],
        'sanidad': [23, 51, 52, 53, 54, 55, 56, 57, 90],
        'educacion': [27, 46, 58, 59, 60, 61, 62, 69],
        'energia': [32, 33, 35, 39, 48],
        'infraestructuras': [34, 40, 42],
        'empleo': [66, 68, 70, 71, 75],
        'familia': [67],
        'innovacion': [72, 77],
        'vivienda': [74, 76],
        'fiscalidad': [78],
        'justicia': [79],
        'democracia': [80, 81, 82, 83],
        'inmigracion': [88],
    },
    'cifras': [
        {'valor': '5 %', 'unidad': 'barrera electoral',
         'texto': 'eliminación del umbral mínimo del 5 % en las elecciones al Parlamento de Galicia',
         'contexto': 'eliminación de la barrera electoral del 5%'},
        {'valor': '24 h', 'unidad': 'unidades policiales',
         'texto': 'especializadas en violencia machista disponibles los 365 días del año',
         'contexto': 'disponibles las 24 horas, los 365 días del año'},
        {'valor': '1 jun–31 oct', 'unidad': 'riesgo de incendios',
         'texto': 'ampliación del periodo de máximo riesgo con prohibición de quemas y vehículos a motor en montes',
         'contexto': 'del 1 de junio al 31 de octubre'},
        {'valor': '0 a 3 años', 'unidad': 'escuela infantil',
         'texto': 'asignación de plazas públicas suficientes en la primera infancia',
         'contexto': 'plazas públicas suficientes para niños y niñas de 0 a 3 años'},
        {'valor': '0 a 6 años', 'unidad': 'atención temprana',
         'texto': 'recursos para detección precoz y diagnóstico en menores con discapacidad o en situación de riesgo',
         'contexto': 'en la población infantil de 0 a 6 años'},
    ],
    'plazos': [
        {'plazo': 'Inmediato',
         'texto': 'Retirar toda subvención pública a espectáculos, tradiciones y festejos con animales',
         'prueba': 'la retirada inmediata de toda subvención pública'},
        {'plazo': 'Inmediato',
         'texto': 'Cese de autorizaciones para nuevas macrogranjas en Galicia',
         'prueba': 'Cese inmediato de autorizaciones para nuevas explotaciones'},
    ],
    'orden_plazos': ['Inmediato'],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
