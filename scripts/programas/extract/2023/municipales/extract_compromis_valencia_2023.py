"""Extrae el programa municipal de Compromís per València para el 28M de 2023 (73 páginas).

Maquetación del PDF (InDesign, tipografía Manrope):
- Página 2 y 3: índice de seis capítulos y 30 apartados. Las páginas 4 a 73 llevan el cuerpo.
- Capítulo: número grande (55,7 pt, ocre `0xe84b19`) y su lema (16 o 19 pt, mismo color) en la primera página del capítulo.
  Los títulos de los capítulos se escriben a mano (`CAPITULOS`), tal como los da el índice.
- Apartado: «N.N TÍTULO» en 15 pt `0xe84b19`. Dentro de cada apartado hay «Valores» y «Gestión» (16 pt, negro; son
  descripción y balance, no propuestas) y «Propuestas de futuro» (16 pt).
- Propuesta: línea de 10 pt `0xe84b19` que empieza con «N.» (numeración correlativa de todo el programa, 1 a 648);
  su texto sigue en líneas de 10 pt negras sangradas (x >= 70). Una línea con «•» al comienzo es un punto de lista.
  Un rótulo «A. EDUCACIÓN» (x ~ 61 a 72, mayúsculas) agrupa las propuestas de «Juventud» y no es una propuesta.
- Los párrafos en prosa de «Propuestas de futuro» (x = 52) resumen las propuestas y no se cuentan; tampoco el balance
  de «Gestión» ni los «Valores». Se quitan las cabeceras (y < 60).
- Hay apartados cuyas «propuestas de futuro» no están numeradas (alguno solo en prosa): no tienen medidas y se omiten.

Uso: python scripts/programas/extract_compromis_valencia_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
from prog_lib import ejecutar, titulo_y_texto, unir

TOTAL = 648
NARANJA = 0xe84b19
CAPITULOS = {
    1: 'València, ciudad de las personas',
    2: 'València, cultural i popular',
    3: 'València, Capital Verda Europea 2024 i ciutat neutra a 2030',
    4: 'València, ciutat de barris',
    5: 'València, ciudad viva, participativa y abierta',
    6: 'València, ciudad habitada',
}
SECCION = re.compile(r'^(\d)\.(\d)\.?\s+(\S.*)$')
NUMERADA = re.compile(r'^(\d{1,3})\.\s*(.*)$')
ROTULO = re.compile(r'^[A-D]\.\s+[A-ZÁÉÍÓÚÀÈÒÇ ,Y]+$')
VINETA = ('\u2022', '\uf0b7')


def lineas(doc):
    for numero in range(4, len(doc) + 1):
        filas = []
        for b in doc[numero - 1].get_text('dict')['blocks']:
            for l in b.get('lines', []):
                s = sorted(l['spans'], key=lambda x: x['bbox'][0])
                t = ''.join(x['text'] for x in s).replace('\xad', '').strip()
                if not t or l['bbox'][1] < 60 or l['bbox'][1] > 800:
                    continue
                filas.append({'pagina': numero, 'x': l['bbox'][0], 'y': l['bbox'][1], 'tamano': round(s[0]['size'], 1),
                              'color': s[0]['color'], 'texto': t})
        filas.sort(key=lambda f: f['y'])
        yield from filas


def parse(doc):
    apartados, puntos = [], []
    seccion = None   # apartado actual (dict), se añade al listarse su primera propuesta
    actual = None
    previa = 0
    for f in lineas(doc):
        t, tam = f['texto'], f['tamano']
        if tam == 15.0 and f['color'] == NARANJA:
            m = SECCION.match(t)
            assert m, t
            seccion = {'capitulo': int(m.group(1)), 'codigo': f'{m.group(1)}.{m.group(2)}', 'titulo': m.group(3),
                       'pagina': f['pagina'], 'n': 0}
            actual = None
            continue
        if tam >= 15.0 or seccion is None:
            actual = None
            continue
        if tam != 10.0:
            continue
        m = NUMERADA.match(t) if f['color'] == NARANJA else None
        if m:
            n = int(m.group(1))
            assert n == previa + 1, (previa, n, f['pagina'])
            previa = n
            if not seccion['n']:
                apartados.append(seccion)
            seccion['n'] += 1
            actual = {'apartado': len(apartados), 'pagina': f['pagina'], 'lineas': [m.group(2)], 'num': n}
            puntos.append(actual)
        elif actual is not None and f['color'] != NARANJA and f['x'] >= 70 and not ROTULO.match(t):
            actual['lineas'].append(t)
        else:
            actual = None
    for p in puntos:
        parrafos, trozo = [], []
        for l in p.pop('lineas'):
            if l.startswith(VINETA):
                if trozo:
                    parrafos.append(unir(trozo))
                trozo = [l.lstrip('•\uf0b7 ').strip()]
                trozo[0] = '\u0000' + trozo[0]
            else:
                trozo.append(l)
        if trozo:
            parrafos.append(unir(trozo))
        parrafos = [('– ' + x.lstrip('\u0000') if x.startswith('\u0000') else x) for x in parrafos]
        primero = parrafos[0]
        titulo, resto = titulo_y_texto(primero)
        titulo = titulo.rstrip(' .:')
        if len(titulo) > 125:
            titulo = titulo[:122].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
            resto = primero
        p['titulo'] = titulo
        p['texto'] = '\n\n'.join([x for x in [resto] + parrafos[1:] if x])
        if not p['texto']:
            p['texto'] = titulo
    assert previa == TOTAL, previa
    return apartados, puntos



def rango(a, b):
    return list(range(a, b + 1))


# Categoría de base de cada apartado (índice del apartado, 1 a 31) y excepciones propuesta a propuesta.
CATEGORIAS = {1: 'social', 2: 'educacion', 3: 'social', 4: 'social', 5: 'social', 6: 'identidad', 7: 'identidad',
              8: 'identidad', 9: 'identidad', 10: 'identidad', 11: 'energia', 12: 'energia', 13: 'energia',
              14: 'rural', 15: 'energia', 16: 'vivienda', 17: 'territorio', 18: 'infraestructuras', 19: 'empleo',
              20: 'empleo', 21: 'seguridad', 22: 'innovacion', 23: 'administracion', 24: 'administracion',
              25: 'democracia', 26: 'innovacion', 27: 'innovacion', 28: 'vivienda', 29: 'infraestructuras',
              30: 'infraestructuras', 31: 'exterior'}
EXCEPCIONES = {
    'empleo': [3, 50, 147] + rango(73, 86) + [133, 464],
    'educacion': [48, 450, 451] + rango(64, 72) + [90, 128, 392],
    'democracia': rango(87, 94) + [88, 89, 135, 562, 567, 605] + rango(560, 563),
    'identidad': rango(95, 100) + rango(102, 107) + [109, 136, 32, 34, 46, 54, 57, 49] + rango(137, 140)
                 + rango(178, 180) + [429, 431, 442, 447, 452, 453, 462, 463, 503, 362, 592, 591],
    'infraestructuras': [101, 173, 181, 182, 323, 342, 344, 345, 346, 367, 424, 425, 437, 439, 440, 443, 445, 454, 461,
                         466] + rango(115, 121),
    'vivienda': [10, 110, 111, 112, 113, 114, 175, 430, 446],
    'energia': rango(122, 125) + [14, 252, 253, 254, 255, 256, 257, 258, 343, 354, 371, 372, 373, 405, 427, 428, 435,
                                 436, 448, 579],
    'social': [108, 126, 127, 131, 132, 144, 145, 148, 160, 161, 162, 163, 164, 165, 166, 167, 169, 170, 171, 172,
               174, 176, 177, 422, 444, 511, 589, 30, 31, 33, 36, 38, 39, 40, 42, 43, 55, 56, 44, 51],
    'seguridad': [37, 41, 45, 130, 185, 223, 370, 525, 526, 527, 528],
    'inmigracion': [35, 58],
    'sanidad': [47, 52] + rango(141, 143) + [168, 458],
    'familia': [53] + rango(146, 146) + rango(149, 159) + [449],
    'emergencias': [375, 376, 529, 530, 531],
    'fiscalidad': [480, 496, 540, 623, 648],
    'administracion': [259, 411, 484, 487, 495, 483, 564, 565, 566, 568, 647, 331] + rango(546, 555) + [434],
    'territorio': [433, 456, 457, 556, 557, 558, 559, 561, 625, 626, 627, 632, 635],
    'rural': [374, 441],
    'innovacion': [488, 494, 498, 499, 512, 513, 532, 533, 534, 535, 536, 537, 538, 539, 541, 542, 543, 544, 545],
}
# Las excepciones se aplican por orden; si un número está en dos listas, gana la primera de arriba.
EXC_PLANA = {}
for _cat, _ns in EXCEPCIONES.items():
    for _n in _ns:
        EXC_PLANA.setdefault(_n, _cat)

CFG = {
    'id': 'compromis-valencia', 'partido': 'Compromís per València', 'siglas': 'Compromís València',
    'comunidad': 'Comunidad Valenciana', 'color': '#e84b19', 'claro': '#fbd5c6',
    'programa': 'Programa municipal',
    'subtitulo': 'Programa de gobierno de Compromís per València para las elecciones municipales de València del 28 de mayo de 2023',
    'elecciones': 'Elecciones municipales · 28 de mayo de 2023',
    'pdf': '/programas/compromis-valencia-programa-municipal-2023.pdf', 'paginas': 73, 'fecha': '2023-05-11',
    'fuente': 'https://s1.ppllstatics.com/lasprovincias/www/multimedia/2023/05/18/programa-compromis-valencia.pdf',
    'total': TOTAL, 'unidad': 'propuesta', 'presentacion': '', 'presentacion_titulo': 'Programa municipal',
    'observaciones': [
        'La fuente es el PDF del programa que publicó el diario Las Provincias, no la web de la coalición: no se ha localizado una copia en la web oficial del partido.',
        'Las propuestas llevan un número correlativo en todo el documento (1 a 648), recogido tal cual. Cada apartado tiene además «Valores» y «Gestión» (descripción y balance), que no se cuentan como propuestas, y algún párrafo en prosa que resume las propuestas siguientes, que tampoco.',
        'El PDF mezcla castellano y valenciano en los títulos de apartado y en algunas propuestas.',
        'La taxonomía no tiene una categoría de protección animal: el apartado 3.3 va a «Campo, mar y mundo rural», como en los demás programas. El deporte va a «Lengua, cultura y memoria».',
    ],
    'categorias': CATEGORIAS, 'excepciones': {},
    'cifras': [
        {'valor': '15 días', 'unidad': 'ayuda de emergencia simplificada', 'texto': 'ayuda de emergencia gestionada en menos de 15 días',
         'contexto': 'en menos de 15 días esté gestionada'},
        {'valor': '3 centros', 'unidad': 'centros sociales nuevos', 'texto': 'tres nuevos centros sociales',
         'contexto': 'Tres nuevos centros sociales'},
        {'valor': '100 %', 'unidad': 'autoconsumo en centros educativos', 'texto': 'autoconsumo del 100 % en los centros educativos',
         'contexto': '100% de autoconsumo en los centros educativos'},
        {'valor': '100', 'unidad': 'profesionales de salud mental', 'texto': 'más de 100 profesionales nuevos en salud mental grave',
         'contexto': 'más de 100 profesionales nuevos'},
        {'valor': '40 horas', 'unidad': 'ayuda a domicilio en el postparto', 'texto': 'hasta 40 horas de ayuda a domicilio tras el parto',
         'contexto': 'hasta 40 horas repartidas'},
        {'valor': '32 horas', 'unidad': 'jornada laboral semanal', 'texto': 'impulsar la jornada de 32 horas',
         'contexto': 'jornada de 32 horas'},
        {'valor': '32', 'unidad': 'profesionales de infancia', 'texto': '32 profesionales más en los equipos de infancia',
         'contexto': 'un total de 32 profesionales más'},
        {'valor': '3 centros', 'unidad': 'centros de mayores', 'texto': 'tres nuevos Centros de Mayores',
         'contexto': 'tres nuevos Centros de Mayores'},
        {'valor': '4 centros', 'unidad': 'centros de día para mayores', 'texto': 'cuatro nuevos centros de día para personas mayores',
         'contexto': 'cuatro nuevos centros de día para personas mayores'},
        {'valor': '100 %', 'unidad': 'ciudad accesible', 'texto': 'València 100 % accesible para toda la población en 2030',
         'contexto': '100% accesible para toda la población'},
        {'valor': '2 piscinas', 'unidad': 'piscinas municipales', 'texto': 'dos nuevas piscinas municipales, al norte y al sur',
         'contexto': 'dos nuevas piscinas municipales'},
        {'valor': '28 millones', 'unidad': 'euros en jardines de barrio', 'texto': '28 millones de euros hasta 2030 para 62 jardines de barrio nuevos',
         'contexto': '28 millones de euros en la construcción de 62 jardines'},
        {'valor': '20.000', 'unidad': 'árboles nuevos', 'texto': 'incrementar en 20.000 el número de árboles',
         'contexto': 'Incrementar en 20.000 el número de árboles'},
        {'valor': '2 centros', 'unidad': 'centros de acogida de animales', 'texto': 'dos centros nuevos de acogida de animales abandonados',
         'contexto': 'dos centros nuevos de acogida de animales abandonados'},
        {'valor': '100 %', 'unidad': 'alumbrado público LED', 'texto': 'el 100 % del alumbrado público en tecnología LED',
         'contexto': '100% del parque de alumbrado público'},
        {'valor': '100 %', 'unidad': 'vehículos municipales eléctricos', 'texto': 'el 100 % de la flota municipal eléctrica',
         'contexto': '100% en la transformación de todo el parque de vehículos'},
        {'valor': '176', 'unidad': 'cargadores de vehículos eléctricos', 'texto': '176 nuevos cargadores, con 1.199.985 euros',
         'contexto': 'con 176 nuevos'},
        {'valor': '3 cruceros', 'unidad': 'máximo de cruceros', 'texto': 'un máximo de tres cruceros, solo uno de más de 5.000 pasajeros',
         'contexto': 'máximo de tres cruceros'},
        {'valor': '2 plenos', 'unidad': 'plenos adicionales en los distritos', 'texto': 'dos plenos adicionales en cada Consejo de Distrito',
         'contexto': 'dos plenos adicionales'},
        {'valor': '100', 'unidad': 'personas en la asamblea ciudadana por el clima', 'texto': 'asamblea ciudadana de unas 100 personas elegidas al azar',
         'contexto': 'unas 100 personas mayores de 16 años'},
        {'valor': '200', 'unidad': 'viviendas públicas', 'texto': '200 viviendas públicas en tres parcelas municipales',
         'contexto': '200 viviendas en tres parcelas municipales'},
        {'valor': '2 proyectos', 'unidad': 'cooperativas de vivienda piloto', 'texto': 'dos proyectos piloto de cooperativas de vivienda',
         'contexto': 'dos proyectos piloto de cooperativas de vivienda'},
        {'valor': '0,7 %', 'unidad': 'presupuesto de cooperación', 'texto': 'presupuesto de cooperación del 0,7 %',
         'contexto': 'Presupuesto 0,7%'},
    ],
    'plazos': [
        {'prueba': 'Cero Muertes al 2027', 'plazo': '2027', 'texto': 'Objetivo de Cero Muertes en las calles en 2027'},
        {'prueba': 'con carácter inmediato espacios de diálogo', 'plazo': 'inmediato',
         'texto': 'Abrir de inmediato espacios de diálogo metropolitano'},
        {'prueba': 'al final de la legislatura', 'plazo': 'final de la legislatura',
         'texto': 'Dos proyectos piloto de cooperativas de vivienda al final de la legislatura'},
        {'prueba': 'Durante los próximos 4 años, necesitamos redactar', 'plazo': 'próximos 4 años',
         'texto': 'Redactar el nuevo Plan General de Ordenación Urbanística'},
        {'prueba': 'Plan Estratégico y de Derechos Culturales 2023-2028', 'plazo': '2023-2028',
         'texto': 'Plan Estratégico y de Derechos Culturales'},
        {'prueba': 'nuevo Plan Juventud València para el período 2024-2029', 'plazo': '2024-2029',
         'texto': 'Plan Juventud València'},
        {'prueba': 'comenzar ya a trabajar para el próximo 2025-2030', 'plazo': '2025-2030',
         'texto': 'Nuevo Plan Marco de Igualdad'},
        {'prueba': 'en 2030 València sea una ciudad 100% accesible', 'plazo': '2030', 'texto': 'València totalmente accesible'},
        {'prueba': 'logro en 2030 de unas Fallas', 'plazo': '2030', 'texto': 'Estudiar unas Fallas sostenibles y climáticamente neutras'},
        {'prueba': 'hasta 2030 tenemos previsto invertir', 'plazo': '2030', 'texto': 'Inversión en jardines de barrio'},
        {'prueba': 'nuevo plan de vivienda para 2030', 'plazo': '2030', 'texto': 'Nuevo plan de vivienda'},
    ],
    'orden_plazos': ['inmediato', '2027', 'final de la legislatura', 'próximos 4 años', '2023-2028', '2024-2029',
                     '2025-2030', '2030'],
    'deroga': {'la derogación de la Ley Mordaza': 'Ley Mordaza (Ley Orgánica 4/2015 de protección de la seguridad ciudadana)'},
}

NOTA = ('El texto se extrae del PDF del programa municipal de Compromís per València ({pdf}; la fecha es la de creación del archivo), '
        'publicado por el diario Las Provincias. Cada propuesta lleva en el documento un número correlativo, que se conserva: '
        'son {n} propuestas en 31 apartados y 6 capítulos. Los apartados incluyen también «Valores» y «Gestión» (descripción y balance de '
        'lo hecho), que no se cuentan como propuestas. La categoría sale del apartado, con ajustes propuesta a propuesta; la protección '
        'animal (apartado 3.3) va a «Campo, mar y mundo rural» y el deporte a «Lengua, cultura y memoria». El título es la primera frase de la propuesta. '
        'Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. '
        'El número de página es el del PDF.')


def reorganizar(datos, apartados):
    """Pasa de 31 bloques (uno por apartado) a 6 capítulos con sus apartados como secciones."""
    medidas = datos['medidas']
    bloques, secciones, previo = [], [], {}
    for i, a in enumerate(apartados, 1):
        c = a['capitulo']
        if c not in previo:
            previo[c] = {'id': c, 'titulo': CAPITULOS[c], 'lema': '', 'cita': '', 'intro': '', 'pagina': a['pagina']}
            bloques.append(previo[c])
        sub = 1 + sum(1 for s in secciones if s['bloque'] == c)
        original = datos['secciones'][i - 1]
        secciones.append({**original, 'id': f'{c}.{sub}', 'bloque': c})
        for m in medidas:
            if m['bloque'] == i:
                m['seccion'] = f'{c}.{sub}'
                m['bloque_nuevo'] = c
    for m in medidas:
        m['bloque'] = m.pop('bloque_nuevo')
    datos['bloques'], datos['secciones'] = bloques, secciones
    # La categoría de excepción propuesta a propuesta.
    for m in medidas:
        if m['n'] in EXC_PLANA:
            m['categoria'] = EXC_PLANA[m['n']]
        # La protección animal (apartado 3.3) va a «Campo, mar y mundo rural», como en los demás programas (PACMA, Compromís Alacant).
        if m['seccion'] == '3.3':
            m['categoria'] = 'rural'


if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    doc = __import__('fitz').open(sys.argv[1])
    reorganizar(datos, parse(doc)[0])
    datos['notaMetodo'] = NOTA
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
