"""Extrae el programa de VOX para las generales del 26 de junio de 2016 («Hacer España grande otra vez»).

Estructura del PDF (86 páginas, Word, Times New Roman 12 pt):
- Páginas 2-5: índice. Cuerpo desde la página 6.
- Capítulo: Arial negrita verde de 16 o 18 pt («1. REFORMA CONSTITUCIONAL…»), con «PRINCIPIOS» y «PROPUESTAS».
- Sección: «1.1.», en negrita; su título puede seguir en la línea de abajo.
- Medida: «N.» en el margen (x = 85) y su texto sangrado, con listas dentro. La numeración del PDF repite del 8 al
  13 en el capítulo 1, así que `n` es correlativo.
- Una sección sin medidas numeradas es ella misma una medida.
- El número de página está al pie; el cuadro de tramos de la página 79 (10 pt) no se transcribe.

Uso: python scripts/extract_vox_2016.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

PRIMERA_PAGINA = 6
PAGINAS = 86
NOMBRE_PDF = 'vox-hacer-espana-grande-otra-vez-2016.pdf'
FUENTE = ('https://web.archive.org/web/20160705173916/'
          'http://www.voxespana.es/wp-content/uploads/2015/12/Programa-electoral-VOX-26-J.pdf')

# El PDF escribe los capítulos en mayúsculas: aquí van en frase.
BLOQUES = [
    'Reforma constitucional y un nuevo modelo de Estado',
    'Compromiso en la defensa de España y su seguridad interior',
    'Los intereses de España como clave de nuestra política exterior',
    'Una política inmigratoria responsable',
    'Una justicia independiente',
    'Un compromiso con la vida y los valores',
    'Lucha contra el terrorismo y atención a las víctimas',
    'Un compromiso con la educación, con la juventud y con el deporte',
    'Una concepción integral de la sanidad',
    'Un compromiso con la transparencia y la reducción del gasto público innecesario',
    'Reducción o eliminación de todos los impuestos y lucha contra el fraude',
    'Acuerdos nacionales en sectores clave',
    'Compromiso con las pensiones',
    'Compromiso con el empleo',
    'Compromiso con la energía y el medio ambiente',
]


def _apartados(capitulo, *categorias):
    return {f'{capitulo}.{i}': categoria for i, categoria in enumerate(categorias, start=1)}


# La categoría de cada apartado; las medidas que se salen de ella van en EXCEPCIONES.
CATEGORIA_SECCION = {
    **_apartados(1, 'territorio', 'territorio', 'territorio', 'administracion', 'democracia', 'democracia'),
    **_apartados(2, 'defensa', 'defensa', 'defensa', 'defensa', 'defensa', 'defensa', 'seguridad', 'seguridad',
                 'seguridad'),
    **_apartados(3, 'exterior', 'exterior', 'exterior'),
    **_apartados(4, 'inmigracion', 'inmigracion'),
    **_apartados(5, 'justicia', 'justicia', 'justicia'),
    **_apartados(6, 'familia', 'familia', 'familia', 'familia', 'familia', 'familia', 'social', 'social', 'seguridad',
                 'familia', 'social'),
    **_apartados(7, 'justicia', 'justicia', 'identidad', 'educacion', 'exterior', 'seguridad', 'exterior'),
    **_apartados(8, 'educacion', 'educacion', 'educacion', 'educacion', 'educacion', 'educacion', 'educacion',
                 'educacion', 'educacion', 'educacion', 'social', 'identidad'),
    **_apartados(9, 'sanidad', 'sanidad', 'sanidad', 'sanidad', 'sanidad', 'sanidad'),
    **_apartados(10, 'administracion', 'democracia', 'democracia', 'administracion', 'administracion',
                 'administracion'),
    **_apartados(11, 'fiscalidad', 'fiscalidad', 'fiscalidad', 'fiscalidad', 'fiscalidad', 'administracion'),
    **_apartados(12, 'identidad', 'identidad', 'administracion', 'administracion', 'infraestructuras',
                 'infraestructuras', 'innovacion', 'vivienda'),
    **_apartados(13, 'social', 'social', 'social', 'fiscalidad'),
    **_apartados(14, 'empleo', 'empleo', 'empleo', 'empleo'),
    **_apartados(15, 'energia', 'infraestructuras', 'energia', 'energia', 'rural', 'rural', 'energia'),
}

EXCEPCIONES = {
    2: 'democracia', 10: 'administracion',
    45: 'emergencias',
    55: 'inmigracion',
    94: 'sanidad',
    138: 'administracion', 139: 'seguridad', 140: 'seguridad', 141: 'justicia',
    143: 'justicia', 144: 'justicia', 145: 'justicia', 146: 'justicia', 149: 'administracion', 150: 'familia',
    151: 'familia', 152: 'educacion', 153: 'empleo',
    175: 'seguridad', 176: 'vivienda', 177: 'vivienda',
    181: 'democracia', 182: 'democracia', 183: 'seguridad', 187: 'democracia',
    209: 'seguridad', 210: 'justicia', 211: 'identidad', 212: 'identidad',
    216: 'defensa', 218: 'seguridad',
    223: 'defensa', 225: 'inmigracion', 226: 'justicia', 227: 'inmigracion',
    283: 'familia', 292: 'empleo', 293: 'vivienda', 294: 'vivienda', 295: 'infraestructuras', 306: 'sanidad',
    341: 'administracion', 342: 'administracion', 343: 'administracion', 344: 'democracia', 345: 'justicia',
    349: 'justicia', 351: 'administracion', 360: 'democracia',
    392: 'territorio',
    409: 'fiscalidad', 426: 'administracion',
    433: 'territorio', 434: 'territorio', 441: 'vivienda',
    451: 'innovacion', 459: 'innovacion',
    493: 'rural',
}

# Títulos escritos a mano donde el principio de la medida no sirve de título.
TITULOS = {
    7: 'Soberanía y unidad nacional',
    142: 'Corregir la falsa detección de causas (machismo) y el «delito de autor»',
    148: 'Planes para resolver la ineficacia en la resolución del problema',
    410: 'Política de protección del español',
}

# (valor, unidad, descripción, número de medida, prueba literal)
CIFRAS = [
    ('2 %', 'del PIB', 'presupuesto de defensa, a medida que la situación económica lo permita', 32, 'hasta el 2%'),
    ('2,2 %', 'del PIB', 'prestaciones familiares, hasta la media europea', 120, 'hasta alcanzar el 2,2% del PIB'),
    ('8 %', 'del PIB', 'meta para la educación, con las competencias devueltas al Estado', 232, 'un PIB del 8%'),
    ('20', 'alumnos', 'ratio máxima por aula', 259, 'ratios a 20 alumnos'),
    ('200 €', 'al año por niño', 'cheque dental para los menores de 14 años', 325, 'al menos 200 euros por niño'),
    ('15 %', 'de temporalidad', 'tasa máxima de temporalidad e interinidad en el Sistema Nacional de Salud', 335,
     'a un 15% la tasa de temporalidad'),
    ('50 %', 'menos cargos', 'representantes locales y autonómicos', 360, 'Reducción del 50%'),
    ('21 %', 'tipo único', 'IRPF al final del periodo de transición', 377, 'se establecerá en el 21%'),
    ('12.000 €', 'de mínimo exento', 'en el IRPF', 381, 'se fija en 12.000 euros'),
    ('3.000 €', 'por hijo', 'exención en el IRPF por cada descendiente', 382, 'ascenderá a 3.000 euros'),
    ('5 a 15', 'puntos menos', 'rebaja gradual de las cotizaciones sociales', 452, 'entre 5 y 15 puntos porcentuales'),
    ('50 €', 'al mes', 'cuota mínima de autónomos los tres primeros años', 472, 'cuota mínima en 50 euros/mes'),
]
PLAZOS = [
    (8, 'De inmediato', 'Aplicar el artículo 155 a las normas autonómicas que frenen la libre circulación',
     'Aplicación inmediata'),
    (38, 'De inmediato', 'Crear un órgano central más profesional en el Ministerio de Defensa', 'de forma inmediata'),
    (129, 'De inmediato', 'Reformar la ley electoral para que la discapacidad no prive del voto', 'Reforma inmediata'),
    (224, 'De inmediato', 'Cerrar las mezquitas fundamentalistas', 'Cierre inmediato'),
    (330, 'De inmediato', 'Regular la prescripción enfermera', 'regulación inmediata'),
    (353, 'De inmediato', 'Suprimir las subvenciones a partidos, sindicatos y patronales', 'con carácter inmediato'),
    (329, 'En 6 meses', 'Poner en marcha el sistema de información sanitaria', 'en 6 meses'),
    (322, 'Primer año', 'Llevar al Congreso la ley de cuidados paliativos', 'En el primer año de legislatura'),
    (447, 'Segundo año', 'Empezar el sistema de capitalización de las pensiones', 'en el segundo año de legislatura'),
    (338, '3 años', 'Implantar el modelo ambulatorio de salud mental', 'cerrado a 3 años'),
    (115, '4 años', 'Igualar a España en teletrabajo con el resto de Europa', 'en un plazo de 4 años'),
]
ORDEN_PLAZOS = ['De inmediato', 'En 6 meses', 'Primer año', 'Segundo año', '3 años', '4 años']
DEROGA = {
    86: 'Ley Aído del aborto',
    183: 'La autorización del Congreso para negociar con ETA',
    410: 'Las leyes de inmersión lingüística',
}

OBSERVACIONES = [
    'La web de VOX ya no publica este programa: el PDF es la copia que Internet Archive guardó el 5 de julio de 2016.',
    'El documento numera sus propuestas del 1 al 500, pero en el primer capítulo repite los números 8 a 13: aquí van '
    'numeradas seguidas, del 1 al 506. Los apartados 12.7 y 12.8 repiten la propuesta de liberalizar el suelo (441 y '
    '442). Los cuadros de ejemplos del PDF no se transcriben.',
]


def limpiar(texto):
    for ligadura, letras in (('ﬁ', 'fi'), ('ﬂ', 'fl'), ('­', '')):
        texto = texto.replace(ligadura, letras)
    return re.sub(r'\s+', ' ', unicodedata.normalize('NFC', texto)).strip()


def filas(documento, primera):
    """Las líneas del cuerpo: las piezas de la misma altura, de izquierda a derecha."""
    for numero, pagina in enumerate(documento, start=1):
        if numero < primera:
            continue
        piezas = []
        for bloque in pagina.get_text('dict')['blocks']:
            for linea in bloque.get('lines', []):
                for span in linea['spans']:
                    if span['text'].strip() and span['bbox'][1] < 770 and span['size'] >= 10.5:
                        piezas.append(span)
        piezas.sort(key=lambda s: s['origin'][1])
        grupos = []
        for pieza in piezas:
            if grupos and abs(grupos[-1][0]['origin'][1] - pieza['origin'][1]) < 4:
                grupos[-1].append(pieza)
            else:
                grupos.append([pieza])
        for grupo in grupos:
            grupo.sort(key=lambda s: s['bbox'][0])
            texto, negrita, abierta = '', '', True
            for anterior, span in zip([None] + grupo[:-1], grupo):
                trozo = span['text']
                if anterior and span['bbox'][0] - anterior['bbox'][2] > 1.5:
                    trozo = f' {trozo}'
                texto += trozo
                abierta = abierta and ('Bold' in span['font'] or bool(re.fullmatch(r'\s*\d{1,3}\.\s*', span['text'])))
                if abierta:
                    negrita += trozo
            primero = grupo[0]
            color = primero['color']
            yield {
                'pagina': numero, 'y': primero['origin'][1], 'x': primero['bbox'][0], 'tam': round(primero['size']),
                'fuente': primero['font'], 'texto': limpiar(texto), 'negrita': limpiar(negrita),
                'verde': ((color >> 8) & 255) > ((color >> 16) & 255) + 40,
                'alguna_negrita': any('Bold' in s['font'] for s in grupo),
            }


def parrafos(lineas):
    """Une las líneas en párrafos; cada viñeta es un párrafo que empieza por «– »."""
    salida, actual, previa = [], '', None
    for linea in lineas:
        texto = linea['texto']
        vineta = re.match(r'^(?:[•▪]|-(?=\s)|o(?=\s))\s*(.*)$', texto)
        if vineta:
            texto = f'– {vineta.group(1)}'.strip()
        salto = linea['y'] - previa['y'] if previa and previa['pagina'] == linea['pagina'] else None
        nuevo = bool(vineta) or (salto is not None and salto > 21) or (
            previa is not None and salto is None and re.search(r'[.:;]$', actual))
        if nuevo and actual and actual != '–':
            salida.append(actual)
            actual = ''
        if actual.endswith('-') and len(actual) > 1 and actual[-2].isalpha() and texto[:1].islower():
            actual = actual[:-1] + texto
        else:
            actual = f'{actual} {texto}'.strip()
        previa = linea
    if actual and actual != '–':
        salida.append(actual)
    return '\n\n'.join(limpiar(p) for p in salida)


def extraer(pdf):
    documento = fitz.open(pdf)
    capitulos = []
    capitulo = seccion = medida = None
    modo = None
    titulo_abierto = None
    for fila in filas(documento, PRIMERA_PAGINA):
        texto = fila['texto']
        grande = fila['tam'] >= 16 and fila['verde'] and fila['fuente'].startswith('Arial')
        if grande:
            nuevo = re.match(r'^(\d{1,2})\.\s*(.*)$', texto)
            if nuevo and int(nuevo.group(1)) == len(capitulos) + 1:
                capitulo = {'n': int(nuevo.group(1)), 'titulo': nuevo.group(2), 'pagina': fila['pagina'],
                            'principios': [], 'secciones': []}
                capitulos.append(capitulo)
                seccion = medida = None
                modo, titulo_abierto = 'principios', capitulo
            elif texto.startswith('PRINCIPIOS'):
                modo, titulo_abierto = 'principios', None
            elif texto.startswith('PROPUESTAS') or texto.startswith('MEDIDAS'):
                modo, titulo_abierto, seccion, medida = 'propuestas', None, None, None
            elif titulo_abierto is capitulo and modo == 'principios' and not capitulo['principios']:
                capitulo['titulo'] = f"{capitulo['titulo']} {texto}"
            else:
                titulo_abierto = None  # rótulos de grupo («ACUERDO NACIONAL SOBRE…»)
                medida = None
            continue
        if capitulo is None:
            continue
        apartado = re.match(r'^(\d{1,2})\.(\d{1,2})\.?\s*(\D.*)$', texto)
        if apartado and int(apartado.group(1)) == capitulo['n'] and fila['alguna_negrita'] and fila['x'] < 95:
            seccion = {'id': f'{apartado.group(1)}.{apartado.group(2)}', 'titulo': apartado.group(3),
                       'pagina': fila['pagina'], 'intro': [], 'medidas': []}
            capitulo['secciones'].append(seccion)
            medida, modo, titulo_abierto = None, 'propuestas', seccion
            previa_titulo = fila
            continue
        if titulo_abierto is not None and titulo_abierto is seccion and fila['x'] < 112 \
                and fila['texto'] == fila['negrita'] and not re.match(r'^\d+\.', texto) \
                and fila['pagina'] == previa_titulo['pagina'] \
                and fila['y'] - previa_titulo['y'] < 19 and not seccion['intro'] and medida is None:
            seccion['titulo'] = f"{seccion['titulo']} {texto}"
            previa_titulo = fila
            continue
        titulo_abierto = None if titulo_abierto is seccion else titulo_abierto
        numerada = re.match(r'^(\d{1,3})\.(?!\d)\s*(.*)$', texto)
        if numerada and modo == 'propuestas' and fila['x'] < 90 and seccion is not None:
            negrita = re.sub(r'^\d{1,3}\.\s*', '', fila['negrita'])
            medida = {'impreso': int(numerada.group(1)), 'pagina': fila['pagina'],
                      'lineas': [dict(fila, texto=numerada.group(2), negrita=negrita)] if numerada.group(2) else []}
            seccion['medidas'].append(medida)
            continue
        if medida is not None:
            medida['lineas'].append(fila)
        elif modo == 'propuestas' and seccion is not None:
            seccion['intro'].append(fila)
        else:
            capitulo['principios'].append(fila)
    return documento, capitulos


def titulo_y_texto(lineas):
    """La entradilla en negrita es el título; sin ella, el título es la primera frase, cortada."""
    entero = parrafos(lineas)
    negrita = []
    for linea in lineas:
        negrita.append(linea['negrita'])
        if linea['negrita'] != linea['texto'] or linea['texto'].endswith(('.', ':')):
            break
    entradilla = limpiar(' '.join(negrita))
    plano = limpiar(entero)
    if 4 <= len(entradilla) <= 160 and entero.startswith(entradilla):
        detras = entero[len(entradilla):]
        resto = detras.lstrip(' .:;,\n').removeprefix('– ' if detras.startswith('-') else '')
        corta = entradilla[-1] in '.:' or detras.lstrip(' ')[:1] in ('.', ':', ';', '\n')
        if not resto or corta or resto[0].isupper():
            return entradilla.rstrip(' .:;,'), resto or entero
    primera = re.split(r'(?<=[a-záéíóúñ\)»])[.:;](?=\s|$)', plano)[0].rstrip(' .:;,')
    if len(primera) > 100:
        primera = primera[:100].rsplit(' ', 1)[0].rstrip(' ,;:') + '…'
    return primera, entero


def categoria(n, seccion):
    if n in EXCEPCIONES:
        return EXCEPCIONES[n]
    return CATEGORIA_SECCION[seccion]


def crear_programa(pdf):
    documento, capitulos = extraer(pdf)
    if len(documento) != PAGINAS or len(capitulos) != len(BLOQUES):
        raise ValueError(f'Se esperaban {PAGINAS} páginas y {len(BLOQUES)} capítulos; hay {len(documento)} y {len(capitulos)}')
    impresos = [m['impreso'] for c in capitulos for s in c['secciones'] for m in s['medidas']]
    esperados = list(range(1, 14)) + list(range(8, 501))
    if impresos != esperados:
        raise ValueError(f'La numeración de las medidas no es la del documento: {len(impresos)} medidas')
    apartados = {s['id'] for c in capitulos for s in c['secciones']}
    if apartados != set(CATEGORIA_SECCION):
        raise ValueError(f'Apartados sin categoría o de más: {apartados ^ set(CATEGORIA_SECCION)}')

    bloques, secciones, medidas = [], [], []
    for capitulo, nombre in zip(capitulos, BLOQUES):
        bloques.append({'id': capitulo['n'], 'titulo': nombre, 'lema': '', 'cita': '',
                        'intro': parrafos(capitulo['principios']), 'pagina': capitulo['pagina']})
        for seccion in capitulo['secciones']:
            titulo = seccion['titulo'].rstrip(' .,;')
            secciones.append({'id': seccion['id'], 'bloque': capitulo['n'], 'titulo': titulo, 'tituloFrase': titulo,
                              'intro': parrafos(seccion['intro']), 'pagina': seccion['pagina'], 'subapartados': []})
            for leida in seccion['medidas']:
                n = len(medidas) + 1
                titulo_medida, texto = titulo_y_texto(leida['lineas'])
                titulo_medida = TITULOS.get(n, titulo_medida)
                for cabecera in (f'{titulo_medida}\n', f'{titulo_medida}.\n'):
                    if texto.startswith(cabecera):
                        texto = texto[len(cabecera):].strip()
                completo = limpiar(texto if texto.startswith(titulo_medida.rstrip('…')) else f'{titulo_medida}. {texto}')
                deroga = DEROGA.get(n)
                if deroga and not re.search('derog', completo, re.I):
                    raise ValueError(f'La medida {n} no dice «derogar»')
                medidas.append({
                    'n': n, 'bloque': capitulo['n'], 'seccion': seccion['id'], 'pagina': leida['pagina'],
                    'subapartado': None, 'titulo': titulo_medida, 'tituloFrase': titulo_medida, 'texto': texto,
                    'oculta': False, 'categoria': categoria(n, seccion['id']),
                    'colectivos': coincidencias(completo, COLECTIVOS), 'palancas': coincidencias(completo, PALANCAS),
                    'territorios': coincidencias(completo, TERRITORIOS), 'cifras': [], 'plazo': None, 'deroga': deroga,
                })

    por_n = {m['n']: m for m in medidas}
    cifras = []
    for valor, unidad, descripcion, n, prueba in CIFRAS:
        texto = por_n[n]['texto']
        if prueba not in texto:
            raise ValueError(f'La cifra «{valor}» no aparece en la medida {n}: «{prueba}»')
        cifras.append({'valor': valor, 'unidad': unidad, 'texto': descripcion, 'contexto': prueba, 'medida': n})
        entera = frase_con(texto, prueba)
        if entera not in por_n[n]['cifras']:
            por_n[n]['cifras'].append(entera)
    plazos = []
    for n, plazo, descripcion, prueba in PLAZOS:
        if prueba not in f"{por_n[n]['titulo']}. {por_n[n]['texto']}":
            raise ValueError(f'El plazo «{plazo}» no aparece en la medida {n}: «{prueba}»')
        por_n[n]['plazo'] = plazo
        plazos.append({'plazo': plazo, 'texto': descripcion, 'medida': n})
    plazos.sort(key=lambda p: (ORDEN_PLAZOS.index(p['plazo']), p['medida']))

    return {
        'programa': 'Hacer España grande otra vez',
        'subtitulo': 'Elecciones generales del 26 de junio de 2016',
        'elecciones': 'Elecciones generales · 26 de junio de 2016',
        'vacio': False, 'pdf': f'/programas/{NOMBRE_PDF}', 'fuentePdf': FUENTE,
        'paginas': len(documento), 'fechaPdf': '2016-06-10', 'unidadMedida': 'medida', 'unidadMedidas': 'medidas',
        'observaciones': OBSERVACIONES,
        'presentacion': {'titulo': BLOQUES[0], 'texto': bloques[0]['intro']},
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
                archivo.write(f"{m['n']} {m['seccion']} p.{m['pagina']} {m['categoria']} | {m['titulo']} | {m['texto']}\n")
    reparto = Counter(m['categoria'] for m in datos['medidas']).most_common()
    print('medidas', len(datos['medidas']), 'cifras', len(datos['cifras']), 'plazos', len(datos['plazos']))
    print(reparto)


if __name__ == '__main__':
    main()
