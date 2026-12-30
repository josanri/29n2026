"""Extrae el programa de VOX para las generales del 20 de diciembre de 2015.

Estructura del PDF (106 páginas, Word, LFTEtica Light 12 pt):
- Páginas 2-3: «Nuestros valores» (la presentación). Página 4: índice. Cuerpo desde la página 5.
- Capítulo: Leviathan negra verde de 18 pt. Los 15 capítulos son los mismos del programa del 26J de 2016.
- Grupo: rótulo verde de 18 pt («PRINCIPIOS», «PROPUESTAS», «ACUERDO NACIONAL SOBRE…»).
- Apartado: «1.», «1.-» seguido de un título en mayúsculas (en el capítulo 6, también de 16 pt).
- El documento casi no numera sus propuestas. Aquí cada punto del primer nivel de una lista (guion, «•», «Ø»,
  «1.» o «1ª/») es una propuesta; los puntos más sangrados van dentro de ella. Un apartado sin lista es una sola
  propuesta.

Uso: python scripts/extract_vox_2015.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
from extract_pacma import COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias, frase_con  # noqa: E402
from extract_vox_2016 import BLOQUES, filas, limpiar, parrafos  # noqa: E402

import fitz  # noqa: E402

PAGINAS = 106
PRIMERA_PAGINA = 5

MARCA = re.compile(r'^(?P<marca>-(?!\w{2,}-)|•|▪|Ø|||\d{1,2}ª\s?/|\d{1,2}\s?\.\s?-?(?!\d))\s*(?P<resto>.*)$')


def marcada(fila):
    """La marca de lista que abre la línea; la «o» solo es una marca en la fuente Courier."""
    if fila['fuente'].startswith('Courier'):
        suelta = re.match(r'^(?P<marca>o)(?:\s+|$)(?P<resto>.*)$', fila['texto'])
        if suelta:
            return suelta
    return MARCA.match(fila['texto'])


def en_mayusculas(texto):
    letras = [c for c in texto if c.isalpha()]
    return len(letras) > 3 and sum(c.isupper() for c in letras) / len(letras) > 0.85


def leer(pdf):
    """Capítulos → apartados; cada apartado guarda sus líneas, sin partir todavía en propuestas."""
    documento = fitz.open(pdf)
    capitulos = []
    modo = None
    abierto = None  # el título (de apartado o de grupo) que aún puede seguir en la línea siguiente
    for fila in filas(documento, PRIMERA_PAGINA):
        texto = fila['texto']
        if 'Leviathan' in fila['fuente'] and fila['tam'] >= 16:
            nuevo = re.match(r'^(\d{1,2})\.', texto)
            if nuevo and int(nuevo.group(1)) == len(capitulos) + 1:
                capitulos.append({'n': len(capitulos) + 1, 'pagina': fila['pagina'], 'principios': [],
                                  'apartados': []})
                modo, abierto = 'principios', None
            continue
        if not capitulos:
            continue
        capitulo = capitulos[-1]
        numerado = re.match(r'^(\d{1,2})\s?\.\s?-?\s*(.*)$', texto)
        es_apartado = numerado and fila['x'] < 95 and en_mayusculas(numerado.group(2))
        if fila['verde'] and fila['tam'] >= 16 and not numerado:
            if abierto and abierto['grupo'] and not abierto['lineas'] and abierto['pagina'] == fila['pagina'] \
                    and fila['y'] - abierto['y'] < 30:
                abierto['titulo'] += f' {texto}'
                abierto['y'] = fila['y']
            elif texto.startswith('PRINCIPIOS'):
                modo, abierto = 'principios', None
            elif abierto and not abierto['grupo'] and not abierto['lineas']:
                abierto['titulo'] += f' {texto}'  # segunda línea de un apartado de 16 pt
            else:
                modo = 'propuestas'
                abierto = {'titulo': texto, 'grupo': True, 'padre': True, 'pagina': fila['pagina'], 'y': fila['y'],
                           'lineas': []}
                capitulo['apartados'].append(abierto)
            continue
        if es_apartado:
            modo = 'propuestas'
            abierto = {'titulo': numerado.group(2), 'grupo': False, 'padre': fila['tam'] >= 16,
                       'pagina': fila['pagina'], 'y': fila['y'], 'lineas': []}
            capitulo['apartados'].append(abierto)
            continue
        if modo == 'principios':
            # El capítulo 5 numera sus propuestas sin apartado: «PROPUESTAS» ya cambió el modo.
            capitulo['principios'].append(fila)
            continue
        if abierto and not abierto['grupo'] and not abierto['lineas'] and en_mayusculas(texto) \
                and not MARCA.match(texto) and abierto['pagina'] == fila['pagina'] and fila['y'] - abierto['y'] < 22:
            abierto['titulo'] += f' {texto}'
            abierto['y'] = fila['y']
            continue
        if not capitulo['apartados']:
            capitulo['apartados'].append({'titulo': 'PROPUESTAS', 'grupo': True, 'padre': True,
                                          'pagina': fila['pagina'], 'y': fila['y'], 'lineas': []})
        capitulo['apartados'][-1]['lineas'].append(fila)
    return documento, capitulos


def partir(apartado):
    """(introducción, propuestas) de un apartado; cada propuesta es su lista de líneas."""
    marcas = [f for f in apartado['lineas'] if marcada(f)]
    if not marcas:
        return apartado['lineas'], []
    nivel = min(f['x'] for f in marcas)
    intro, propuestas, sueltas = [], [], []
    for fila in apartado['lineas']:
        marca = marcada(fila)
        if marca and fila['x'] <= nivel + 8:
            propuestas.append(sueltas + [dict(fila, texto=marca.group('resto'))])
            sueltas = []
        elif not propuestas:
            intro.append(fila)
        elif nivel >= 95 and fila['x'] < 95:
            sueltas.append(fila)  # un rótulo entre dos listas («Enseñanza no obligatoria:»)
        else:
            if marca:
                fila = dict(fila, texto=f"• {marca.group('resto')}".strip())
            propuestas[-1].extend(sueltas + [fila])
            sueltas = []
    if sueltas:
        propuestas[-1].extend(sueltas)
    return intro, propuestas


def titulo_y_texto(lineas):
    """El primer párrafo, si es un rótulo, es el título; sin él, la primera frase, cortada."""
    entero = parrafos([linea for linea in lineas if linea['texto']])
    trozos = entero.split('\n\n', 1)
    cabeza = trozos[0].strip().lstrip('– ')
    if len(trozos) > 1 and len(cabeza) <= 130 and not cabeza.endswith(':') and not trozos[0].startswith('–'):
        return cabeza.rstrip(' .;,'), trozos[1].strip()
    plano = limpiar(entero).lstrip('– ')
    primera = re.split(r'(?<=[a-záéíóúñ”\)»])[.:;](?=\s|$)', plano)[0].rstrip(' .:;,')
    if len(primera) > 100:
        primera = primera[:100].rsplit(' ', 1)[0].rstrip(' ,;:') + '…'
    return primera, entero


# Títulos de apartado que el PDF escribe sin tildes o que no quedan bien en frase.
TITULOS_APARTADO = {
    '1.3': 'Autonomía local',
    '2.4': 'La capacidad operativa de las FAS de España debe basarse en el mayor grado posible de autonomía',
    '2.9': 'Fortalecimiento de la Guardia Civil y el Cuerpo Nacional de Policía',
    '6.4': 'Política de igualdad',
    '6.13': 'Liquidación de los gananciales en el mismo acto',
    '6.15': 'Necesidad de creación del servicio de orientación a la coparentalidad',
    '6.17': 'Proteger el derecho de los menores a relacionarse con ambos progenitores en determinadas situaciones de '
            'violencia de género o intrafamiliar',
    '6.19': 'Nueva regulación del Fondo de Garantía Social para situación de impago de pensiones alimenticias',
    '6.20': 'Potenciación de los mecanismos procesales, mantenimiento del artículo 158 del Código Civil',
    '6.22': 'Modificación del artículo 92 bis',
    '8.4': 'Defensa del derecho de los padres a educar en sus convicciones',
    '8.12': 'El deporte toda la vida. Saludable, viable y profesional',
    '11.1': 'Simplificación del sistema. Eliminación o reducción de todos los impuestos',
    '13.2': 'Un modelo mixto de capitalización y reparto',
    '15.1': 'Nuevo modelo energético. Sostenible, limpio, libre y democrático',
    '15.2': 'Plan nacional de la gestión del agua. Equilibrado, de calidad, seguro y con garantías',
    '15.5': 'Plan de gestión del mar para asegurar un futuro sostenible de los recursos pesqueros y proteger el '
            'ecosistema marino',
}


def frase_normal(titulo):
    titulo = limpiar(titulo).rstrip(' .,:;')
    if not en_mayusculas(titulo):
        return titulo
    titulo = titulo.capitalize()
    for mal, bien in NOMBRES:
        titulo = re.sub(rf'\b{mal}\b', bien, titulo, flags=re.I)
    return titulo[:1].upper() + titulo[1:]


NOMBRES = [
    ('españa', 'España'), ('estado', 'Estado'), ('fas', 'FAS'), ('fcse', 'FCSE'), ('europa', 'Europa'),
    ('gobierno', 'Gobierno'), ('guardia civil', 'Guardia Civil'), ('cuerpo nacional de policía', 'Cuerpo Nacional de Policía'),
    ('unión europea', 'Unión Europea'), ('ministerio de defensa', 'Ministerio de Defensa'),
]


def estructura(pdf):
    documento, capitulos = leer(pdf)
    if len(documento) != PAGINAS or len(capitulos) != len(BLOQUES):
        raise ValueError(f'Se esperaban {PAGINAS} páginas y {len(BLOQUES)} capítulos; hay {len(documento)} y {len(capitulos)}')
    for capitulo in capitulos:
        salida, pendiente = [], []
        apartados = capitulo['apartados']
        for i, apartado in enumerate(apartados):
            intro, propuestas = partir(apartado)
            siguiente = apartados[i + 1] if i + 1 < len(apartados) else None
            # Un rótulo de grupo o un apartado de 16 pt con solo texto, seguido de sus apartados, es su introducción.
            if not propuestas and (not intro or (apartado['padre'] and siguiente and not siguiente['grupo'])):
                pendiente += intro
                continue
            unico = not propuestas
            salida.append({
                'id': f"{capitulo['n']}.{len(salida) + 1}", 'titulo': frase_normal(apartado['titulo']),
                'pagina': apartado['pagina'], 'intro': pendiente + ([] if unico else intro),
                'propuestas': [intro] if unico else propuestas, 'unico': unico,
            })
            pendiente = []
        if pendiente:
            salida[-1]['intro'] += pendiente
        for apartado in salida:
            apartado['titulo'] = TITULOS_APARTADO.get(apartado['id'], apartado['titulo'])
        capitulo['apartados'] = salida
    return documento, capitulos


def propuestas_de(capitulos):
    """(n, capítulo, apartado, página, título, texto) de cada propuesta."""
    n = 0
    for capitulo in capitulos:
        for apartado in capitulo['apartados']:
            for lineas in apartado['propuestas']:
                n += 1
                if apartado['unico']:
                    titulo, texto = apartado['titulo'], parrafos(lineas)
                else:
                    titulo, texto = titulo_y_texto(lineas)
                yield n, capitulo, apartado, lineas[0]['pagina'], titulo, texto


NOMBRE_PDF = 'vox-tu-voz-en-el-congreso-2015.pdf'
FUENTE = ('https://web.archive.org/web/20151228004737/'
          'http://www.voxespana.es/wp-content/uploads/2015/12/VOX-Programa-Generales-2015.pdf')
TOTAL = 544


def _apartados(capitulo, *categorias):
    return {f'{capitulo}.{i}': categoria for i, categoria in enumerate(categorias, start=1)}


# La categoría de cada apartado; las propuestas que se salen de ella van en EXCEPCIONES.
CATEGORIA_SECCION = {
    **_apartados(1, 'democracia', 'territorio', 'administracion', 'democracia', 'democracia'),
    **_apartados(2, *['defensa'] * 7, *['seguridad'] * 4),
    **_apartados(3, 'exterior'), **_apartados(4, 'inmigracion'), **_apartados(5, 'justicia'),
    **_apartados(6, 'familia', 'familia', 'familia', 'social', 'justicia', 'seguridad', 'administracion',
                 *['familia'] * 15, 'social'),
    **_apartados(7, 'justicia', 'justicia', 'identidad', 'seguridad'),
    **_apartados(8, *['educacion'] * 10, 'social', 'identidad'),
    **_apartados(9, 'sanidad'),
    **_apartados(10, 'democracia', 'administracion'),
    **_apartados(11, *['fiscalidad'] * 5),
    **_apartados(12, 'identidad', 'administracion', 'infraestructuras', 'innovacion'),
    **_apartados(13, 'social', 'social', 'social', 'fiscalidad'),
    **_apartados(14, 'empleo'),
    **_apartados(15, 'energia', 'infraestructuras', 'energia', 'energia', 'rural', 'rural', 'energia'),
}


def _en(categoria, *numeros):
    return {n: categoria for n in numeros}


EXCEPCIONES = {
    **_en('territorio', 1, 425, 427, 468, 469),
    **_en('administracion', 7, 8, 10, 134, 153, 382, 390, 391, 394, 433, 434, 435, 461),
    **_en('fiscalidad', 15, 418, 445, 482),
    **_en('emergencias', 58),
    **_en('sanidad', 95, 348),
    **_en('social', 104, 119, 123),
    **_en('seguridad', 135, 136, 143, 148, 202, 209, 235, 244),
    **_en('justicia', 137, 152, 169, 236, 252, 386, 389, 475),
    **_en('educacion', 157, 233, 234, 239),
    **_en('vivienda', 192, 193, 204, 205, 335, 336, 477, 478),
    **_en('democracia', 207, 208, 213),
    **_en('exterior', 240, 241, 243, 245, 246, 247, 248, 253, 254, 256),
    **_en('defensa', 242, 249),
    **_en('inmigracion', 251, 255),
    **_en('familia', 326),
    **_en('empleo', 334),
    **_en('infraestructuras', 337),
    **_en('rural', 531),
}

# (valor, unidad, descripción, número de propuesta, prueba literal)
CIFRAS = [
    ('50 %', 'menos diputados', 'parlamentarios autonómicos, mientras existan las autonomías', 8, 'en un 50%'),
    ('2 %', 'del PIB', 'presupuesto de defensa, a medida que la situación económica lo permita', 42, 'hasta el 2%'),
    ('2,2 %', 'del PIB', 'prestaciones familiares, hasta la media europea', 129, 'hasta alcanzar el 2,2% del PIB'),
    ('8 %', 'del PIB', 'meta para la educación, con las competencias devueltas al Estado', 263, 'un PIB del 8%'),
    ('20', 'alumnos', 'ratio máxima por aula', 302, 'ratios a 20 alumnos'),
    ('200 €', 'al año por niño', 'cheque dental infantil', 366, 'al menos 200 euros por niño'),
    ('15 %', 'de temporalidad', 'tasa máxima de temporalidad e interinidad en el Sistema Nacional de Salud', 372,
     'a un 15% la tasa de temporalidad'),
    ('21 %', 'tipo único', 'IRPF al final del periodo de transición', 411, 'se establecerá en el 21%'),
    ('12.000 €', 'de mínimo exento', 'en el IRPF', 415, 'se fija en 12.000 euros'),
    ('3.000 €', 'por hijo', 'exención en el IRPF por cada descendiente', 416, 'ascenderá a 3.000 euros'),
    ('5 a 15', 'puntos menos', 'rebaja gradual de las cotizaciones sociales', 495, 'entre 5 y 15 puntos porcentuales'),
    ('50 €', 'al mes', 'cuota mínima de autónomos los tres primeros años', 511, 'cuota mínima en 50 euros/mes'),
]
PLAZOS = [
    (44, 'De inmediato', 'Crear un órgano central más profesional en el Ministerio de Defensa', 'de forma inmediata'),
    (138, 'De inmediato', 'Reformar la ley electoral para que la discapacidad no prive del voto', 'Reforma inmediata'),
    (250, 'De inmediato', 'Cerrar las mezquitas fundamentalistas', 'Cierre inmediato'),
    (364, 'De inmediato', 'Regular la prescripción enfermera', 'regulación inmediata'),
    (401, 'De inmediato', 'Suprimir las subvenciones a partidos, sindicatos y patronales', 'con carácter inmediato'),
    (363, 'En 6 meses', 'Poner en marcha el sistema de información sanitaria', 'en 6 meses'),
    (377, 'Primer año', 'Llevar al Congreso la ley de cuidados paliativos', 'En el primer año de legislatura'),
    (484, 'Segundo año', 'Empezar el sistema de capitalización de las pensiones', 'en el segundo año de legislatura'),
    (379, '3 años', 'Implantar el modelo ambulatorio de salud mental', 'cerrado a 3 años'),
    (124, '4 años', 'Igualar a España en teletrabajo con el resto de Europa', 'en un plazo de 4 años'),
]
ORDEN_PLAZOS = ['De inmediato', 'En 6 meses', 'Primer año', 'Segundo año', '3 años', '4 años']
DEROGA = {
    85: 'Las cargas económicas que obstruyan el acceso a la Justicia',
    86: 'Ley Aído del aborto',
    209: 'La autorización del Congreso para negociar con ETA',
    440: 'Las leyes de inmersión lingüística',
}

OBSERVACIONES = [
    'La web de VOX ya no publica este programa: el PDF es la copia que Internet Archive guardó el 28 de diciembre de '
    '2015.',
    f'El documento casi no numera sus propuestas: aquí cada punto del primer nivel de una lista es una propuesta, y un '
    f'apartado sin lista es una sola, numeradas del 1 al {TOTAL}. En ellas el título es su encabezamiento o sus '
    'primeras palabras.',
]


def crear_programa(pdf):
    documento, capitulos = estructura(pdf)
    apartados = {a['id'] for c in capitulos for a in c['apartados']}
    if apartados != set(CATEGORIA_SECCION):
        raise ValueError(f'Apartados sin categoría o de más: {apartados ^ set(CATEGORIA_SECCION)}')

    bloques, secciones, medidas = [], [], []
    for capitulo, nombre in zip(capitulos, BLOQUES):
        bloques.append({'id': capitulo['n'], 'titulo': nombre, 'lema': '', 'cita': '',
                        'intro': parrafos(capitulo['principios']), 'pagina': capitulo['pagina']})
        for apartado in capitulo['apartados']:
            secciones.append({'id': apartado['id'], 'bloque': capitulo['n'], 'titulo': apartado['titulo'],
                              'tituloFrase': apartado['titulo'], 'intro': parrafos(apartado['intro']),
                              'pagina': apartado['pagina'], 'subapartados': []})
    for n, capitulo, apartado, pagina, titulo, texto in propuestas_de(capitulos):
        completo = limpiar(texto if texto.startswith(titulo.rstrip('…')) else f'{titulo}. {texto}')
        deroga = DEROGA.get(n)
        if deroga and not re.search('derog', completo, re.I):
            raise ValueError(f'La propuesta {n} no dice «derogar»')
        medidas.append({
            'n': n, 'bloque': capitulo['n'], 'seccion': apartado['id'], 'pagina': pagina, 'subapartado': None,
            'titulo': titulo, 'tituloFrase': titulo, 'texto': texto, 'oculta': False,
            'categoria': EXCEPCIONES.get(n, CATEGORIA_SECCION[apartado['id']]),
            'colectivos': coincidencias(completo, COLECTIVOS), 'palancas': coincidencias(completo, PALANCAS),
            'territorios': coincidencias(completo, TERRITORIOS), 'cifras': [], 'plazo': None, 'deroga': deroga,
        })
    if len(medidas) != TOTAL:
        raise ValueError(f'Se esperaban {TOTAL} propuestas y hay {len(medidas)}')

    por_n = {m['n']: m for m in medidas}
    cifras = []
    for valor, unidad, descripcion, n, prueba in CIFRAS:
        texto = por_n[n]['texto']
        if prueba not in texto:
            raise ValueError(f'La cifra «{valor}» no aparece en la propuesta {n}: «{prueba}»')
        cifras.append({'valor': valor, 'unidad': unidad, 'texto': descripcion, 'contexto': prueba, 'medida': n})
        entera = frase_con(texto, prueba)
        if entera not in por_n[n]['cifras']:
            por_n[n]['cifras'].append(entera)
    plazos = []
    for n, plazo, descripcion, prueba in PLAZOS:
        if prueba not in f"{por_n[n]['titulo']}. {por_n[n]['texto']}":
            raise ValueError(f'El plazo «{plazo}» no aparece en la propuesta {n}: «{prueba}»')
        por_n[n]['plazo'] = plazo
        plazos.append({'plazo': plazo, 'texto': descripcion, 'medida': n})
    plazos.sort(key=lambda p: (ORDEN_PLAZOS.index(p['plazo']), p['medida']))

    valores = parrafos([f for f in filas(documento, 2) if f['pagina'] < 4])
    return {
        'programa': 'Tu voz en el Congreso',
        'subtitulo': 'Elecciones generales del 20 de diciembre de 2015',
        'elecciones': 'Elecciones generales · 20 de diciembre de 2015',
        'vacio': False, 'pdf': f'/programas/{NOMBRE_PDF}', 'fuentePdf': FUENTE,
        'paginas': len(documento), 'fechaPdf': '2015-12-07', 'unidadMedida': 'propuesta',
        'unidadMedidas': 'propuestas', 'observaciones': OBSERVACIONES,
        'presentacion': {'titulo': 'Nuestros valores', 'texto': valores.removeprefix('NUESTROS VALORES').strip()},
        'cifras': cifras, 'plazos': plazos, 'ordenPlazos': ORDEN_PLAZOS, 'verbos': [],
        'bloques': bloques, 'secciones': secciones, 'medidas': medidas,
    }


def main():
    pdf, salida = Path(sys.argv[1]), Path(sys.argv[2])
    base = json.loads(salida.read_text(encoding='utf-8'))
    datos = {clave: base[clave] for clave in ('id', 'partido', 'siglas', 'color', 'colorClaro', 'resultados') if clave in base}
    datos.update(crear_programa(pdf))
    salida.write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding='utf-8')
    if '--depurar' in sys.argv:
        with open(sys.argv[sys.argv.index('--depurar') + 1], 'w', encoding='utf-8') as archivo:
            for m in datos['medidas']:
                archivo.write(f"{m['n']} {m['seccion']} p.{m['pagina']} {m['categoria']} | {m['titulo']} | "
                              f"{limpiar(m['texto'])}\n")
    reparto = Counter(m['categoria'] for m in datos['medidas']).most_common()
    print('propuestas', len(datos['medidas']), 'cifras', len(datos['cifras']), 'plazos', len(datos['plazos']))
    print(reparto)


if __name__ == '__main__':
    main()
