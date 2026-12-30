"""Extrae el programa de Nueva Canarias-Bloque Canarista para las generales del 23 de julio de 2023.

El PDF (36 páginas, tipografía Barlow) no tiene marcadores ni numera sus propuestas:
- Cada fragmento de texto está dos veces en el mismo sitio: se queda uno.
- Cabecera (y < 70), número de página y «www.nuevacanariasbc.org» se quitan.
- Apartados: Barlow-Bold de 13-14 pt. «Brecha digital» es un subapartado.
- Las propuestas van en negrita: puntos «·», letras «A)» a «E)» y dos párrafos de la página 7. El texto normal es
  la introducción de cada apartado.
- Los «-» de la página 13 y los puntos sangrados de la 35 son detalles de la propuesta de la que cuelgan.
- Las letras C) y D) encabezan una lista: cada punto de la lista es una propuesta, y la letra, su subapartado.
- La ligadura «ij» sale como «ū» («hūos»).

Uso: python scripts/extract_nc_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fitz  # noqa: E402

from extract_junts import limpiar  # noqa: E402
from extract_pacma import COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias, frase_con  # noqa: E402

PAGINAS = 36
TOTAL = 195
FUENTE = 'https://nuevacanariasbc.org/public/wp-content/uploads/2023/07/PROGRAMA_23J.pdf'
PDF_PUBLICO = '/programas/ncbc-programa-23j-2023.pdf'

# Bloques, con sus apartados: (página, principio del título en el PDF, título, categoría base).
BLOQUES = [
    ('Elegimos Canarias. Siempre', 4, [
        (4, '1. Defensa', 'Defensa de nuestros fueros históricos', 'fiscalidad'),
        (8, '2. Transferencias', 'Transferencias estatutarias', 'territorio'),
        (9, '3. Presupuestos', 'Presupuestos Generales del Estado', 'territorio'),
        (9, '4. Financiación', 'Financiación autonómica', 'territorio'),
        (10, '5. Condición', 'Condición RUP', 'exterior'),
    ]),
    ('Educación', 11, [(11, 'EDUCACIÓN', 'Educación', 'educacion')]),
    ('Sanidad y políticas de cuidados', 12, [(12, 'SANIDAD', 'Sanidad y políticas de cuidados', 'sanidad')]),
    ('Sostenibilidad y crisis climática', 13, [(13, 'SOSTENIBILIDAD', 'Sostenibilidad y crisis climática', 'energia')]),
    ('Movilidad sostenible', 14, [(14, 'MOVILIDAD', 'Movilidad sostenible', 'infraestructuras')]),
    ('Economía autocentrada', 14, [(14, 'ECONOMÍA', 'Economía autocentrada', 'innovacion')]),
    ('Empleo', 16, [(16, 'EMPLEO', 'Empleo', 'empleo')]),
    ('Pensiones', 17, [(17, 'PENSIONES', 'Pensiones', 'social')]),
    ('Administraciones públicas', 18, [(18, 'ADMINISTRACIONES', 'Administraciones públicas', 'administracion')]),
    ('Justicia y derechos humanos', 19, [(19, 'JUSTICIA', 'Justicia y derechos humanos', 'justicia')]),
    ('Seguridad', 22, [(22, 'SEGURIDAD', 'Seguridad', 'seguridad')]),
    ('Vivienda', 23, [(23, 'VIVIENDA', 'Vivienda', 'vivienda')]),
    ('Infraestructuras', 24, [(24, 'INFRAESTRUCTURAS', 'Infraestructuras', 'infraestructuras')]),
    ('Igualdad', 25, [(25, 'IGUALDAD', 'Igualdad', 'social')]),
    ('Cultura e identidad canaria', 26, [(26, 'CULTURA', 'Cultura e identidad canaria', 'identidad')]),
    ('Movimientos migratorios', 28, [(28, 'MOVIMIENTOS', 'Movimientos migratorios', 'inmigracion')]),
    ('Reto demográfico', 29, [(29, 'RETO', 'Reto demográfico', 'territorio')]),
    ('Combatir a la extrema derecha', 30, [(30, 'COMBATIR', 'Combatir a la extrema derecha', 'democracia')]),
    ('Canarias en el mundo', 31, [(31, 'CANARIAS EN', 'Canarias en el mundo', 'exterior')]),
    ('Bienestar animal', 33, [(33, 'BIENESTAR', 'Bienestar animal', 'social')]),
    ('Reconstrucción y reactivación de La Palma', 34, [
        (34, 'MEDIDAS PARA', 'Medidas para la reconstrucción y reactivación económica y social de La Palma',
         'emergencias'),
    ]),
]

# Párrafo de texto normal que es un compromiso explícito (la brecha digital no tiene puntos).
COMPROMISO = 'Desde NC-bc somos conscientes de que esta situación'

# Subapartados de las letras del primer apartado.
LETRAS = {
    'C)': 'Programas económicos del REF',
    'D)': 'Incentivos fiscales del REF',
    'E)': 'La opinión de Canarias y la actualización del REF',
}

# Excepciones a la categoría del apartado, por número de propuesta (leídas una a una).
# La taxonomía no tiene protección animal: esas propuestas se quedan en «social», salvo la tauromaquia y las
# especies exóticas.
EXCEPCIONES = {
    'energia': [3, 13, 77, 87, 140, 141],
    'infraestructuras': [4, 5, 6, 10, 12, 23, 24],
    'empleo': [7],
    'innovacion': [8, 143, 171, 173],
    'rural': [9, 72, 192],
    'social': [11, 51, 52, 53, 54, 55],
    'educacion': [14, 139, 155],
    'territorio': [2, 19],
    'exterior': [25, 112, 124, 125],
    'inmigracion': [35, 120, 121, 122, 123],
    'fiscalidad': [39],
    'identidad': [73, 118, 190],
    'seguridad': [113, 116, 119, 149],
    'emergencias': [128, 129, 130],
    'vivienda': [145, 174, 175],
}

# Cifras (solo compromisos) y plazos. La propuesta se busca por un texto que solo ella tiene.
# El programa no dice que vaya a derogar ninguna norma.
CIFRAS = [
    {'valor': '75 %', 'unidad': 'de rebaja', 'texto': 'en los billetes aéreos y marítimos entre islas y con el resto del Estado',
     'contexto': 'Reducción del 75% en los precios'},
    {'valor': '100 %', 'unidad': 'de ayudas', 'texto': 'al transporte de mercancías agrícolas e industriales',
     'contexto': 'Ayudas del cien por cien al transporte'},
    {'valor': '100 %', 'unidad': 'del POSEI adicional', 'texto': 'agropecuario, financiado por el Estado',
     'contexto': 'del cien por cien del POSEI adicional'},
    {'valor': '80 %', 'unidad': 'de diferencial', 'texto': 'sobre la deducción estatal para las producciones audiovisuales y escénicas en Canarias',
     'contexto': 'un 80% superior a la deducción estatal'},
    {'valor': '100 %', 'unidad': 'renovable', 'texto': 'el modelo energético en 2040',
     'contexto': '100% renovable en el 2040'},
    {'valor': '200 M€', 'unidad': 'de carreteras', 'texto': 'de los Presupuestos de 2023, más intereses, que el Estado debe terminar de transferir',
     'contexto': 'transferencia de los 200 millones'},
    {'valor': '40 %', 'unidad': 'de contenidos canarios', 'texto': 'en las programaciones de todos los niveles educativos',
     'contexto': 'el 40% de los contenidos'},
    {'valor': '0,7 %', 'unidad': 'de los recursos', 'texto': 'de las instituciones públicas, para solidaridad y cooperación al desarrollo',
     'contexto': 'el 0,7% de sus recursos'},
    {'valor': '100 M€', 'unidad': 'al año', 'texto': 'de aportación estatal al plan de reconstrucción de La Palma',
     'contexto': '100 millones de euros anuales'},
    {'valor': '50 %', 'unidad': 'de bonificación', 'texto': 'en las cuotas a la Seguridad Social en La Palma',
     'contexto': 'bonificación del 50% de las cuotas'},
]
PLAZOS = [
    {'plazo': 'De inmediato', 'texto': 'Impulsar el plan de reconstrucción de La Palma',
     'prueba': 'con carácter inmediato, el Plan'},
    {'plazo': 'Con urgencia', 'texto': 'Superar los déficits en la aplicación de la Ley de la Dependencia',
     'prueba': 'Es urgente superar los actuales déficits'},
    {'plazo': 'Lo antes posible', 'texto': 'Celebrar un referéndum de autodeterminación en el Sahara Occidental',
     'prueba': 'que se celebre lo antes posible'},
    {'plazo': 'En 2040', 'texto': 'Alcanzar un modelo energético 100 % renovable',
     'prueba': '100% renovable en el 2040'},
]
ORDEN_PLAZOS = ['De inmediato', 'Con urgencia', 'Lo antes posible', 'En 2040']
DEROGA = {}


def filas(doc, numero):
    """Las líneas de una página: piezas sin duplicados, unidas por altura y ordenadas por su x."""
    vistas, piezas = set(), []
    for bloque in doc[numero - 1].get_text('dict')['blocks']:
        for linea in bloque.get('lines', []):
            for s in linea['spans']:
                clave = (round(s['origin'][0]), round(s['origin'][1]), s['text'])
                if s['text'].strip() and s['origin'][1] >= 70 and clave not in vistas \
                        and not s['text'].startswith('www.') and not (s['origin'][1] > 795 and s['text'].strip().isdigit()):
                    vistas.add(clave)
                    piezas.append(s)
    grupos = []
    for s in sorted(piezas, key=lambda s: s['origin'][1]):
        if grupos and s['origin'][1] - grupos[-1][0] < 4:
            grupos[-1][1].append(s)
        else:
            grupos.append((s['origin'][1], [s]))
    for y, spans in grupos:
        spans.sort(key=lambda s: s['bbox'][0])
        texto, anterior = '', None
        for s in spans:
            if anterior and s['bbox'][0] - anterior['bbox'][2] > 1 and not texto.endswith(' ') \
                    and not s['text'].startswith(' '):
                texto += ' '
            texto += s['text']
            anterior = s
        texto = limpiar(texto.replace('ﬁ', 'fi').replace('ﬂ', 'fl').replace('ū', 'ij'))
        principal = max(spans, key=lambda s: len(s['text'].strip()))
        yield {'pagina': numero, 'x': spans[0]['bbox'][0], 'y': y, 'tam': principal['size'],
               'negrita': 'Bold' in principal['font'], 'texto': texto}


def unir(lineas):
    """Une líneas. Un guion al final de línea es un guion real («2021-» + «2027»)."""
    salida = ''
    for linea in lineas:
        junto = salida.endswith('-') and not salida.endswith(' -')
        salida = salida + linea if junto else f'{salida} {linea}'.strip()
    return limpiar(salida)


class Parrafos:
    def __init__(self):
        self.grupos: list[list[str]] = []
        self.ultimo = None

    def linea(self, fila, texto=None, nuevo=False):
        texto = fila['texto'] if texto is None else texto
        if self.ultimo is None:
            salto = False
        elif self.ultimo[0] == fila['pagina']:
            salto = fila['y'] - self.ultimo[1] > 19
        else:
            salto = self.grupos[-1][-1].endswith(('.', ':'))
        if not self.grupos or nuevo or salto:
            self.grupos.append([])
        self.grupos[-1].append(texto)
        self.ultimo = (fila['pagina'], fila['y'])

    def texto(self):
        return '\n\n'.join(unir(g) for g in self.grupos)


def apartado(**datos):
    return {**datos, 'intro': Parrafos(), 'subapartados': []}


def extraer(doc):
    presentacion = Parrafos()
    bloques = [apartado(titulo=t, pagina=p) for t, p, _ in BLOQUES]
    pendientes = [(b, *s) for b, (_, _, lista) in enumerate(BLOQUES, 1) for s in lista]
    secciones, puntos = [], []
    seccion, punto, texto_en, sub = None, None, presentacion, None
    sueltos = 0

    for numero in range(3, PAGINAS):
        for fila in filas(doc, numero):
            texto, x = fila['texto'], fila['x']
            if fila['tam'] >= 12.5 and fila['negrita']:
                if texto.startswith('INTRODUCCIÓN'):
                    continue
                if texto.startswith('ELEGIMOS CANARIAS'):
                    punto, sub, texto_en = None, None, bloques[0]['intro']
                    continue
                if texto == 'Brecha digital':
                    seccion['subapartados'].append({'titulo': texto, 'intro': Parrafos()})
                    punto, sub, texto_en = None, 0, seccion['subapartados'][0]['intro']
                    continue
                assert pendientes and pendientes[0][1] == numero and texto.startswith(pendientes[0][2]), \
                    f'Página {numero}: título inesperado: {texto}'
                b, pagina, _, titulo, categoria = pendientes.pop(0)
                seccion = apartado(bloque=b, pagina=pagina, titulo=titulo, categoria=categoria)
                secciones.append(seccion)
                punto, sub, texto_en = None, None, seccion['intro']
                continue

            letra = re.match(r'^([A-E]\))\s*', texto) if x < 45 else None
            marca = re.match(r'^·\s*', texto)
            if fila['negrita'] and letra:
                clave = letra.group(1)
                if clave in LETRAS:
                    seccion['subapartados'].append({'titulo': LETRAS[clave], 'intro': Parrafos()})
                    sub = len(seccion['subapartados']) - 1
                if clave in ('C)', 'D)'):
                    punto, texto_en = None, seccion['subapartados'][sub]['intro']
                    texto_en.linea(fila, texto[letra.end():])
                    continue
                punto = {'seccion': len(secciones) - 1, 'sub': sub, 'pagina': numero, 'cuerpo': Parrafos()}
                puntos.append(punto)
                punto['cuerpo'].linea(fila, texto[letra.end():])
                texto_en = secciones[-1]['intro']
                continue
            if fila['negrita'] and marca:
                if x > 95 and numero == 35:
                    punto['cuerpo'].linea(fila, '– ' + texto[marca.end():], nuevo=True)
                else:
                    assert seccion, f'Página {numero}: punto sin apartado'
                    punto = {'seccion': len(secciones) - 1, 'sub': sub, 'pagina': numero, 'cuerpo': Parrafos()}
                    puntos.append(punto)
                    punto['cuerpo'].linea(fila, texto[marca.end():])
                continue
            if fila['negrita']:
                suelto = numero == 7 and x < 45 and (texto.startswith('Además,') or texto.startswith('También,'))
                if suelto:
                    sueltos += 1
                    punto = {'seccion': len(secciones) - 1, 'sub': sub, 'pagina': numero, 'cuerpo': Parrafos()}
                    puntos.append(punto)
                    punto['cuerpo'].linea(fila)
                    continue
                if punto is None:
                    # Sigue el encabezado de las listas C) y D).
                    texto_en.linea(fila)
                    continue
                if texto.startswith('- '):
                    punto['cuerpo'].linea(fila, '– ' + texto[2:], nuevo=True)
                else:
                    punto['cuerpo'].linea(fila)
                continue
            if texto.startswith(COMPROMISO):
                punto = {'seccion': len(secciones) - 1, 'sub': sub, 'pagina': numero, 'cuerpo': Parrafos()}
                puntos.append(punto)
                punto['cuerpo'].linea(fila)
                texto_en = None
                continue
            if texto_en is None:
                punto['cuerpo'].linea(fila)
                continue
            punto = None
            if re.match(r'^[1-3]\) ', texto):
                texto_en.linea(fila, '– ' + texto[3:], nuevo=True)
            else:
                texto_en.linea(fila)

    assert not pendientes, f'Apartados sin encontrar: {[p[2] for p in pendientes]}'
    assert sueltos == 2, f'Esperados 2 párrafos en negrita sin punto, hay {sueltos}'
    return presentacion.texto(), bloques, secciones, puntos


def acortar(titulo):
    titulo = titulo.rstrip(' .:;,')
    if len(titulo) <= 120:
        return titulo
    return titulo[:117].rsplit(' ', 1)[0].rstrip(',;:') + '…'


def construir(pdf):
    doc = fitz.open(pdf)
    assert len(doc) == PAGINAS, f'Esperadas {PAGINAS} páginas, hay {len(doc)}'
    presentacion, bloques_raw, secciones_raw, puntos = extraer(doc)

    orden = Counter()
    secciones = []
    for s in secciones_raw:
        orden[s['bloque']] += 1
        secciones.append({
            'id': f"{s['bloque']}.{orden[s['bloque']]}", 'bloque': s['bloque'], 'titulo': s['titulo'],
            'tituloFrase': s['titulo'], 'intro': s['intro'].texto(), 'pagina': s['pagina'],
            'subapartados': [{'titulo': a['titulo'], 'intro': a['intro'].texto()} for a in s['subapartados']],
        })

    excepciones = {n: categoria for categoria, lista in EXCEPCIONES.items() for n in lista}
    assert len(excepciones) == sum(map(len, EXCEPCIONES.values())), 'Una propuesta tiene dos excepciones'
    medidas = []
    for n, p in enumerate(puntos, 1):
        completo = p['cuerpo'].texto()
        primero, *resto = completo.split('\n\n')
        corte = re.search(r'(?<=[.:])\s+(?=[A-ZÁÉÍÓÚ¿«“])', primero)
        primera = primero[:corte.start()] if corte else primero
        titulo = acortar(primera)
        if titulo.endswith('…'):
            texto = completo
        else:
            texto = '\n\n'.join(([primero[corte.end():]] if corte else []) + resto)
        seccion = secciones[p['seccion']]
        categoria = excepciones.get(n, secciones_raw[p['seccion']]['categoria'])
        medidas.append({
            'n': n, 'bloque': seccion['bloque'], 'seccion': seccion['id'], 'subapartado': p['sub'],
            'pagina': p['pagina'], 'titulo': titulo, 'tituloFrase': titulo, 'texto': texto, 'oculta': False,
            'categoria': categoria, 'colectivos': coincidencias(completo, COLECTIVOS),
            'palancas': coincidencias(completo, PALANCAS), 'territorios': coincidencias(completo, TERRITORIOS),
            'cifras': [], 'plazo': None, 'deroga': None, '_completo': completo,
        })
    assert len(medidas) == TOTAL, f'Esperadas {TOTAL} propuestas, hay {len(medidas)}'

    def buscar(prueba):
        halladas = [m for m in medidas if prueba in m['_completo']]
        assert len(halladas) == 1, f'«{prueba}» está en {len(halladas)} propuestas'
        return halladas[0]

    cifras, plazos = [], []
    for cifra in CIFRAS:
        m = buscar(cifra['contexto'])
        cita = frase_con(m['_completo'], cifra['contexto'])
        if cita not in m['cifras']:
            m['cifras'].append(cita)
        cifras.append({**cifra, 'medida': m['n']})
    for plazo in PLAZOS:
        m = buscar(plazo['prueba'])
        m['plazo'] = plazo['plazo']
        plazos.append({'plazo': plazo['plazo'], 'texto': plazo['texto'], 'medida': m['n']})
    for prueba, ley in DEROGA.items():
        m = buscar(prueba)
        assert 'derog' in m['_completo'].lower(), f"La propuesta {m['n']} no dice «derog»"
        m['deroga'] = ley
    for m in medidas:
        del m['_completo']

    return {
        'id': 'nc-bc', 'partido': 'Nueva Canarias - Bloque Canarista', 'siglas': 'NC-bc', 'comunidad': 'Canarias',
        'color': '#78be20', 'colorClaro': '#c9e5a6', 'vacio': False,
        'programa': 'Elegimos Canarias. Siempre',
        'subtitulo': 'Programa electoral para las elecciones generales del 23 de julio de 2023',
        'elecciones': 'Elecciones generales · 23 de julio de 2023',
        'pdf': PDF_PUBLICO, 'fuentePdf': FUENTE, 'paginas': PAGINAS, 'fechaPdf': '2023-07-07',
        'unidadMedida': 'propuesta', 'unidadMedidas': 'propuestas',
        'observaciones': [
            'El programa no numera sus propuestas: aquí cada punto en negrita es una propuesta, numerada por su '
            'orden. Los puntos secundarios son parte de la propuesta de la que cuelgan; en las listas C) y D) del '
            'REF, cada punto es una propuesta.',
            'El texto normal es la introducción de cada apartado. La excepción es el compromiso de formación contra '
            'la brecha digital, que no tiene punto y aquí cuenta como propuesta.',
            'La taxonomía común no tiene una categoría de protección animal. Esas propuestas van a la categoría más '
            'cercana.',
        ],
        'presentacion': {'titulo': 'Introducción', 'texto': presentacion},
        'cifras': cifras, 'plazos': plazos,
        'ordenPlazos': [p for p in ORDEN_PLAZOS if any(x['plazo'] == p for x in plazos)], 'verbos': [],
        'bloques': [{'id': i, 'titulo': b['titulo'], 'lema': '', 'cita': '', 'intro': b['intro'].texto(),
                     'pagina': b['pagina']} for i, b in enumerate(bloques_raw, 1)],
        'secciones': secciones, 'medidas': medidas,
    }


def main():
    args = sys.argv[1:]
    programa = construir(args[0])
    with open(args[1], 'w', encoding='utf-8', newline='\n') as salida:
        json.dump(programa, salida, ensure_ascii=False, indent=1)
        salida.write('\n')
    if '--depurar' in args:
        with open(args[args.index('--depurar') + 1], 'w', encoding='utf-8') as volcado:
            volcado.write(f"PRESENTACIÓN\n{programa['presentacion']['texto']}\n")
            for b in programa['bloques']:
                volcado.write(f"\n######## BLOQUE {b['id']} {b['titulo']}\n{b['intro']}\n")
                for s in (s for s in programa['secciones'] if s['bloque'] == b['id']):
                    volcado.write(f"\n==== {s['id']} {s['titulo']}\n{s['intro']}\n")
                    for i, a in enumerate(s['subapartados']):
                        volcado.write(f"  -- sub {i} {a['titulo']}: {a['intro']}\n")
                    for m in (m for m in programa['medidas'] if m['seccion'] == s['id']):
                        volcado.write(f"#{m['n']} p{m['pagina']} s{m['subapartado']} [{m['categoria']}] "
                                      f"{m['titulo']}\n{m['texto']}\n")
    print(f"{len(programa['medidas'])} propuestas, {len(programa['bloques'])} bloques, "
          f"{len(programa['secciones'])} apartados")


if __name__ == '__main__':
    main()
