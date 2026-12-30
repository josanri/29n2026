"""Extrae el programa de PACMA para las elecciones al Parlamento Vasco del 21 de abril de 2024 (73 páginas).

Misma plantilla de Word/Acrobat PDFMaker (Acumin Pro) que `extract_pacma_2023.py`:
- Página 1: portada (imagen).
- Páginas 2 a 5: índice con códigos (1, 1.1, 1.1.1, 1.1.8.1…), títulos y número de página.
- Página 6: «PRESENTACIÓN» (pasa a `presentacion`), cerrada con el lema «EUSKADI, SIN EXCEPCIONES.».
- Página 7: separador visual sin texto.
- Páginas 8 a 73: cuerpo en tres grandes bloques («1. Animales», «2. Medio ambiente», «3. Personas») y 90 propuestas
  hoja (más las propuestas de tercer nivel con texto propio e hijos, 1.1.8 y 3.9.2).

Uso: python scripts/programas/extract_pacma_pv_2024.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
from extract_pacma import limpiar, unir
from prog_lib import ejecutar

VERDE = 0x22D65D
CODIGO_RE = re.compile(r'^(\d{1,2}(?:\.\d{1,2}){0,3})\.?$')
BLOQUE_RE = re.compile(r'^(\d)\.\s*(.*)$')

BLOQUES = {
    1: 'Animales',
    2: 'Medio ambiente',
    3: 'Personas',
}


def filas_de(doc):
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
            if fila['y'] > 800:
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
        if not 2 <= fila['pagina'] <= 5:
            continue
        spans = [s for s in fila['spans'] if s['bbox'][0] < 500]
        if not spans or round(spans[0]['size']) != 11:
            continue
        primero = spans[0]['text'].strip()
        txt = texto_de(spans)
        bloque = BLOQUE_RE.match(txt)
        if 'Black' in spans[0]['font'] and bloque:
            entradas.append({'codigo': bloque.group(1), 'titulo': bloque.group(2)})
        elif spans[0]['bbox'][0] < 55:
            m = re.match(r'^(\d{1,2}(?:\.\d{1,2}){1,3})\s+(.+)$', txt)
            if CODIGO_RE.match(primero) and len(spans) > 1:
                entradas.append({'codigo': CODIGO_RE.match(primero).group(1), 'titulo': texto_de(spans[1:])})
            elif m:
                entradas.append({'codigo': m.group(1), 'titulo': m.group(2)})
        elif entradas and spans[0]['bbox'][0] > 65:
            entradas[-1]['titulo'] = limpiar(f"{entradas[-1]['titulo']} {txt}")
    return entradas


def extraer_todo(doc):
    filas = list(filas_de(doc))
    indice = leer_indice(filas)
    cuerpo = [f for f in filas if f['pagina'] >= 6]

    pres, secciones, actual, parrafo = [], [], None, []
    previa = en_titulo = ultima_x = None

    def cerrar():
        nonlocal parrafo
        if parrafo:
            destino = actual['parrafos'] if actual is not None else pres
            destino.append(unir(parrafo))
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

        if tam == 16:
            previa = fila
            continue

        if tam == 14 and verde:
            cerrar()
            bloque = BLOQUE_RE.match(texto)
            actual = {'codigo': bloque.group(1), 'titulo': limpiar(bloque.group(2)), 'pagina': fila['pagina'], 'parrafos': []}
            secciones.append(actual)
            en_titulo, previa = None, fila
            continue

        codigo = CODIGO_RE.match(primero['text'].strip())
        if tam == 12 and verde and negra and x < 55:
            if codigo and len(spans) > 1:
                cerrar()
                actual = {'codigo': codigo.group(1), 'titulo': texto_de(spans[1:]), 'pagina': fila['pagina'], 'parrafos': []}
                secciones.append(actual)
                en_titulo, previa = actual, fila
                continue
            m = re.match(r'^(\d{1,2}\.\d{1,2})\s+(.+)$', texto)
            if m:
                cerrar()
                actual = {'codigo': m.group(1), 'titulo': m.group(2), 'pagina': fila['pagina'], 'parrafos': []}
                secciones.append(actual)
                en_titulo, previa = actual, fila
                continue

        if tam == 11 and x < 55:
            if codigo and len(spans) > 1 and spans[1]['bbox'][0] > 80 and '.' in codigo.group(1):
                cerrar()
                actual = {'codigo': codigo.group(1), 'titulo': texto_de(spans[1:]), 'pagina': fila['pagina'], 'parrafos': []}
                secciones.append(actual)
                en_titulo, previa = actual, fila
                continue
            m = re.match(r'^(\d{1,2}(?:\.\d{1,2}){2,3})\s+(.+)$', texto)
            if m and (verde or re.match(r'^\d+\.\d+\.\d+\.\d+$', m.group(1))):
                cerrar()
                actual = {'codigo': m.group(1), 'titulo': m.group(2), 'pagina': fila['pagina'], 'parrafos': []}
                secciones.append(actual)
                en_titulo, previa = actual, fila
                continue

        if en_titulo is not None and salto is not None and salto < 21 and x > 60 and texto[:1] not in '-•':
            mismo_estilo = (tam == 12 and negra and verde) if en_titulo['codigo'].count('.') == 1 else (tam == 11 and x > 80)
            if mismo_estilo:
                en_titulo['titulo'] = unir([en_titulo['titulo'], texto])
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

    codigos_indice = [e['codigo'] for e in indice]
    codigos_cuerpo = [a['codigo'] for a in secciones]
    assert codigos_indice == codigos_cuerpo, (
        f'El índice y el cuerpo no coinciden. Faltan: {[c for c in codigos_indice if c not in codigos_cuerpo]}; '
        f'sobran: {[c for c in codigos_cuerpo if c not in codigos_indice]}'
    )
    return pres, secciones


def presentacion(doc):
    pres, _ = extraer_todo(doc)
    return '\n\n'.join(pres)


def parse(doc):
    _, secciones = extraer_todo(doc)
    codigos = [a['codigo'] for a in secciones]
    tiene_hijos = {c: any(o.startswith(c + '.') for o in codigos) for c in codigos}

    apartados, puntos = [], []
    for a in secciones:
        codigo = a['codigo']
        partes = codigo.split('.')
        bloque = int(partes[0])
        texto = '\n\n'.join(a['parrafos'])
        if len(partes) == 1:
            apartados.append({'titulo': BLOQUES[bloque], 'pagina': a['pagina']})
            continue
        if len(partes) == 2 and tiene_hijos[codigo]:
            continue
        if not texto:
            if tiene_hijos[codigo]:
                continue
            raise ValueError(f'El apartado {codigo} no tiene texto')
        puntos.append({
            'apartado': bloque,
            'pagina': a['pagina'],
            'titulo': a['titulo'].rstrip(' .'),
            'texto': texto,
        })
    return apartados, puntos


CFG = {
    'id': 'pacma', 'partido': 'Partido Animalista Con el Medio Ambiente', 'siglas': 'PACMA',
    'comunidad': 'País Vasco', 'color': '#0BEC52', 'claro': '#91F6B1',
    'programa': 'Euskadi, sin excepciones',
    'subtitulo': '90 propuestas en tres compromisos: los animales, el medio ambiente y las personas',
    'elecciones': 'Elecciones al Parlamento Vasco · 21 de abril de 2024',
    'pdf': '/programas/pacma-programa-pais-vasco-2024.pdf', 'paginas': 73, 'fecha': '2024-04-04',
    'fuente': 'https://pacma.es/wp-content/uploads/2024/04/PE_PAIS-VASCO_21A24_.pdf',
    'total': 90, 'unidad': 'propuesta', 'presentacion': presentacion, 'presentacion_titulo': 'Presentación',
    'observaciones': [
        'La taxonomía común no tiene una categoría de protección animal. Cada propuesta va a la categoría más '
        'cercana: el marco legal y penal a «Justicia», la caza, la ganadería y la fauna a «Campo, mar y mundo '
        'rural», y la tauromaquia y los espectáculos a «Lengua, cultura y memoria».',
        'Cada propuesta corresponde a un apartado final del índice (más los apartados 1.1.8 y 3.9.2, que tienen '
        'texto propio y subapartados), numerados del 1 al 90 en el orden del documento.',
    ],
    'categorias': {
        1: 'justicia', 2: 'rural', 3: 'social',
    },
    'excepciones': {
        'identidad': [6, 7, 63, 64, 65],
        'rural': [8, 9, 10, 11, 20, 24, 28, 29, 30, 72, 76],
        'administracion': [12, 15, 17],
        'seguridad': [14, 84],
        'emergencias': [18, 19],
        'social': [22],
        'sanidad': [23, 51, 52, 53, 54, 55, 56, 57, 90],
        'educacion': [27, 46, 58, 59, 60, 61, 62, 69],
        'energia': [31, 32, 34, 39, 48],
        'infraestructuras': [33, 40, 42],
        'empleo': [66, 68, 70, 74],
        'familia': [67],
        'innovacion': [71, 77],
        'vivienda': [73, 75],
        'fiscalidad': [78],
        'justicia': [79],
        'democracia': [80, 81, 82, 83],
        'inmigracion': [88],
    },
    'cifras': [
        {'valor': '5 %', 'unidad': 'de barrera electoral', 'texto': 'a eliminar en la Ley de elecciones al Parlamento Vasco, junto con avanzar hacia una circunscripción única',
         'contexto': 'eliminación de la barrera electoral del 5%'},
        {'valor': '24 h', 'unidad': 'unidades policiales', 'texto': 'especializadas en violencia machista disponibles los 365 días del año',
         'contexto': 'disponibles las 24 horas, los 365 días del año'},
        {'valor': '0-3 años', 'unidad': 'educación infantil', 'texto': 'asignación de plazas públicas suficientes en la red vasca',
         'contexto': 'niños y niñas de 0 a 3 años'},
    ],
    'plazos': [
        {'plazo': 'De inmediato', 'texto': 'Retirar toda subvención pública a los espectáculos, tradiciones y festejos con animales',
         'prueba': 'la retirada inmediata de toda subvención pública'},
        {'plazo': 'De inmediato', 'texto': 'Cesar las autorizaciones para ampliar explotaciones ganaderas y avícolas (macrogranjas)',
         'prueba': 'Cese inmediato de autorizaciones para la ampliación'},
    ],
    'orden_plazos': ['De inmediato'],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
