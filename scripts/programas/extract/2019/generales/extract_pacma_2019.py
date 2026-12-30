"""Extrae el programa de PACMA de las dos generales de 2019 (28A y 10N) al esquema compartido.

Los PDF oficiales del 28 de abril (92 páginas) y del 10 de noviembre (91 páginas) tienen el mismo texto: este script
lee los dos. Estructura (tipografía Lato, 12 pt, sin pie de página):
- Páginas 2-7: índice. Su numeración tiene errores (los apartados 1.1.8.x figuran como 1.1.9.x), así que la
  referencia es el cuerpo.
- Cuerpo (desde la página 8): bloques en BebasNeue 25 pt («1. NUESTRO COMPROMISO…»). Los apartados empiezan con su
  código en x = 72: el segundo nivel en Lato-Bold, el tercero en Lato-Regular y el cuarto en Lato-Italic. El título
  sigue en las líneas pegadas (menos de 22 pt) y una línea en blanco lo separa del texto.
- Las listas llevan «●» en x = 90 y el texto en x = 108.

La fuente guarda las ligaduras «ti», «tí» y «fí» con el código de otra letra («deporNva», «empabﬁa»). El script las
corrige por el identificador del glifo, no por la palabra.

Uso: python scripts/extract_pacma_2019.py <pdf> <salida.json> <28a|10n> [--depurar <volcado.txt>]
     npm run data -- 2019/generales pacma 28a
El programa del 10N se extrae llamando al script con `10n` (el lanzador no admite `repeticiones/…`).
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
from extract_pacma import COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias, frase, frase_con  # noqa: E402

# (fuente, glifo) → texto real.
LIGADURAS = {
    ('Lato-Regular', 105): 'ti',
    ('Lato-Regular', 106): 'tí',
    ('Lato-Regular', 101): 'fí',
    ('Lato-Regular', 36): 'ft',
    ('Lato-Bold', 92): 'ti',
    ('Lato-Bold', 88): 'fí',
    ('Lato-Italic', 73): 'ti',
}
CODIGO_RE = re.compile(r'^(\d\.\d{1,2}(?:\.\d{1,2}){0,2})\.?\s+(.*)$')


def lineas(documento):
    """Las líneas del cuerpo, de arriba abajo, con las ligaduras corregidas."""
    for numero, pagina in enumerate(documento, start=1):
        if numero < 8:
            continue
        arreglos = {}
        for span in pagina.get_texttrace():
            for caracter in span['chars']:
                real = LIGADURAS.get((span['font'], caracter[1]))
                if real:
                    arreglos[(round(caracter[2][0]), round(caracter[2][1]))] = real
        piezas = []
        for bloque in pagina.get_text('rawdict')['blocks']:
            for linea in bloque.get('lines', []):
                for span in linea['spans']:
                    texto = ''.join(
                        arreglos.get((round(c['origin'][0]), round(c['origin'][1])), c['c']) for c in span['chars']
                    )
                    if texto.strip():
                        piezas.append({
                            'y': span['origin'][1], 'x': span['bbox'][0], 'x1': span['bbox'][2], 'texto': texto,
                            'fuente': span['font'], 'tam': span['size'],
                        })
        piezas.sort(key=lambda p: p['y'])
        filas = []
        for pieza in piezas:
            if filas and abs(filas[-1][0]['y'] - pieza['y']) < 4:
                filas[-1].append(pieza)
            else:
                filas.append([pieza])
        for fila in filas:
            fila.sort(key=lambda p: p['x'])
            texto = ''
            for anterior, pieza in zip([None] + fila[:-1], fila):
                if anterior and pieza['x'] - anterior['x1'] > 1.5 and not texto.endswith(' '):
                    texto += ' '
                texto += pieza['texto']
            yield {'pagina': numero, 'y': fila[0]['y'], 'x': fila[0]['x'], 'fuente': fila[0]['fuente'],
                   'tam': fila[0]['tam'], 'texto': limpiar(texto)}


def limpiar(texto):
    for ligadura, letras in (('ﬁ', 'fi'), ('ﬂ', 'fl'), ('ﬀ', 'ff'), ('ﬃ', 'ffi'), (' ', ' ')):
        texto = texto.replace(ligadura, letras)
    return re.sub(r'\s+', ' ', unicodedata.normalize('NFC', texto)).strip()


def unir(partes):
    texto = ''
    for parte in partes:
        if texto.endswith('-') and len(texto) > 1 and texto[-2].isalpha() and parte[:1].islower():
            texto = texto[:-1] + parte
        else:
            texto = f'{texto} {parte}' if texto else parte
    return limpiar(texto)


def extraer(pdf):
    """(presentación, apartados): cada apartado con su código, su título, su página y sus párrafos."""
    documento = fitz.open(pdf)
    apartados = []
    parrafo = []
    previa = None
    en_titulo = False

    def cerrar():
        nonlocal parrafo
        if parrafo and apartados:
            apartados[-1]['parrafos'].append(unir(parrafo))
        parrafo = []

    for linea in lineas(documento):
        salto = linea['y'] - previa['y'] if previa and previa['pagina'] == linea['pagina'] else None
        texto = linea['texto']
        if not texto:
            continue
        if 'Bebas' in linea['fuente'] and linea['tam'] > 20:
            bloque = re.match(r'^(\d)\.\s*(.*)$', texto)
            if bloque:
                cerrar()
                apartados.append({'codigo': bloque.group(1), 'titulo': bloque.group(2), 'pagina': linea['pagina'],
                                  'parrafos': [], 'lineas_titulo': []})
            else:
                apartados[-1]['titulo'] = unir([apartados[-1]['titulo'], texto])
            en_titulo, previa = False, linea
            continue
        if not apartados:
            continue
        codigo = CODIGO_RE.match(texto)
        # «3.3.1. Por una educación pública…» está sangrado hasta x = 108.
        if codigo and (linea['x'] < 76 or (codigo.group(1) == '3.3.1' and linea['x'] < 112)):
            cerrar()
            apartados.append({'codigo': codigo.group(1), 'titulo': codigo.group(2), 'pagina': linea['pagina'],
                              'parrafos': [], 'fuente': linea['fuente']})
            en_titulo, previa = True, linea
            continue
        # A veces no hay línea en blanco: un título que ya acabó en punto no sigue en una línea de texto normal.
        if en_titulo and salto is not None and salto < 22 and linea['fuente'] == apartados[-1]['fuente'] \
                and linea['x'] < 76 and (texto.isupper() or not apartados[-1]['titulo'].endswith('.')):
            apartados[-1]['titulo'] = unir([apartados[-1]['titulo'], texto])
            previa = linea
            continue
        en_titulo = False
        vineta = re.match(r'^[●•○▪]\s*(.*)$', texto)
        if vineta:
            texto = f'– {vineta.group(1)}'.strip()
        nuevo = (
            bool(vineta)
            or previa is None
            or (salto is not None and salto > 22)
            or (salto is None and re.search(r'[.:;]$', parrafo[-1] if parrafo else '.'))
            or (previa['x'] > 85 and linea['x'] < 76)
        )
        if nuevo and not (parrafo and parrafo[-1] == '–'):
            cerrar()
        parrafo.append(texto)
        previa = linea
    cerrar()
    return documento, apartados


ELECCIONES = {
    '28a': {
        'carpeta': '2019/generales', 'fecha': '28 de abril de 2019', 'paginas': 92, 'fechaPdf': '2019-04-08',
        'pdf': '/programas/pacma-reevolucion-28a-2019.pdf',
        'fuente': 'https://pacma.es/wp-content/uploads/2023/03/2019-04-Elecciones-generales.pdf',
    },
    '10n': {
        'carpeta': 'repeticiones/2019/generales', 'fecha': '10 de noviembre de 2019', 'paginas': 91,
        'fechaPdf': '2019-10-24',  # fecha de modificación en los metadatos del PDF
        'pdf': '/programas/pacma-reevolucion-10n-2019.pdf',
        'fuente': 'https://pacma.es/wp-content/uploads/2023/03/2019-11-Elecciones-generales.pdf',
    },
}

BLOQUES = {
    1: ('Animales', 'Nuestro compromiso con el bienestar y la protección de los animales'),
    2: ('Medio ambiente', 'Nuestro compromiso con el medio ambiente'),
    3: ('Personas', 'Nuestro compromiso con la justicia social'),
}

# Mismo criterio que los programas de PACMA de 2023 y 2026: la taxonomía común no tiene una categoría de protección
# animal y cada propuesta va a la más cercana.
CATEGORIA = {
    '1.1.1': 'justicia', '1.1.2': 'justicia', '1.1.3': 'justicia', '1.1.4': 'justicia', '1.1.5': 'justicia',
    '1.1.6': 'identidad', '1.1.7': 'identidad', '1.1.8': 'rural', '1.1.8.1': 'rural', '1.1.8.2': 'rural',
    '1.1.8.3': 'rural', '1.1.9': 'rural', '1.1.10': 'justicia', '1.1.11': 'justicia', '1.1.12': 'administracion',
    '1.1.13': 'justicia', '1.1.14': 'emergencias', '1.1.15': 'seguridad', '1.1.16': 'administracion',
    '1.1.17': 'justicia', '1.1.18': 'rural', '1.1.19': 'emergencias', '1.1.20': 'emergencias', '1.1.21': 'rural',
    '1.1.22': 'justicia', '1.1.23': 'social', '1.1.24': 'sanidad', '1.1.25': 'rural', '1.1.26': 'justicia',
    '1.1.27': 'justicia', '1.2': 'educacion', '1.3.1': 'rural', '1.3.2': 'rural', '1.3.3': 'rural',
    '1.3.4': 'rural', '1.4': 'rural', '1.5': 'justicia', '1.6': 'sanidad', '1.7': 'rural', '1.8': 'rural',
    '1.9': 'innovacion', '1.10': 'administracion',
    '2.1.1': 'energia', '2.1.2': 'educacion', '2.1.3': 'energia', '2.1.4': 'energia', '2.1.5': 'infraestructuras',
    '2.1.6': 'energia', '2.1.7': 'energia', '2.2': 'infraestructuras', '2.3': 'energia', '2.4': 'rural',
    '2.5': 'rural', '2.6': 'rural', '2.7': 'rural', '2.8': 'rural', '2.9': 'energia', '2.10': 'energia',
    '2.11': 'rural', '2.12': 'infraestructuras', '2.13': 'exterior', '2.14': 'innovacion', '2.15': 'fiscalidad',
    '2.16': 'rural', '2.17': 'energia', '2.18': 'educacion', '2.19': 'energia',
    '3.1': 'social', '3.2.1': 'sanidad', '3.2.2': 'sanidad', '3.2.3': 'sanidad', '3.2.4': 'sanidad',
    '3.2.5': 'empleo', '3.2.6': 'sanidad', '3.2.7': 'sanidad', '3.2.8': 'sanidad', '3.2.9': 'exterior',
    '3.2.10': 'sanidad', '3.3.1': 'educacion', '3.3.1.1': 'educacion', '3.3.1.2': 'educacion',
    '3.3.1.3': 'educacion', '3.3.1.4': 'identidad', '3.3.1.5': 'educacion', '3.3.1.6': 'identidad',
    '3.4.1': 'identidad', '3.5.1': 'empleo', '3.5.1.1': 'familia', '3.5.1.2': 'empleo', '3.5.1.3': 'empleo',
    '3.5.1.4': 'empleo', '3.5.1.5': 'innovacion', '3.5.1.6': 'innovacion', '3.5.1.7': 'rural',
    '3.5.1.8': 'vivienda', '3.5.1.9': 'empleo', '3.6.1': 'vivienda', '3.6.2': 'vivienda', '3.6.3': 'vivienda',
    '3.7': 'fiscalidad', '3.8': 'innovacion', '3.9': 'fiscalidad', '3.10.1': 'justicia', '3.10.2': 'democracia',
    '3.10.2.1': 'democracia', '3.10.2.2': 'democracia', '3.10.3': 'democracia', '3.10.4': 'democracia',
    '3.10.5': 'democracia', '3.10.5.1': 'social', '3.10.6': 'identidad', '3.10.7': 'seguridad',
    '3.11': 'democracia', '3.12.1': 'seguridad', '3.12.2': 'social', '3.12.3': 'social', '3.12.4': 'social',
    '3.12.5': 'inmigracion', '3.12.6': 'seguridad',
}

DEROGA = {
    '1.5': 'Ley 50/1999, de tenencia de animales potencialmente peligrosos, y las normas que la desarrollan',
    '3.10.6': 'Acuerdos entre España y la Santa Sede y con otras religiones',
    '3.10.7': 'Ley Orgánica de Protección de la Seguridad Ciudadana de 2015 («Ley mordaza»)',
}

CIFRAS = [
    ('100 %', 'electricidad renovable', 'como objetivo del sistema eléctrico en menos de una década', '2.1.3',
     'sistema eléctrico español 100% renovable'),
    ('70 %', 'menos consumo energético', 'como mínimo en cada edificio rehabilitado', '2.1.3',
     'al menos el 70% del consumo energético de cada edificio'),
    ('30 %', 'de zonas verdes', 'más en el suelo urbano, por ejemplo tras demoliciones', '2.1.3',
     'incremento de zonas verdes del 30% del suelo urbano'),
    ('4 %', 'IVA veterinario', 'tipo superreducido para la atención, los tratamientos y los medicamentos', '1.6',
     'al tipo superreducido del 4%'),
    ('50 %', 'menos emisiones del transporte', 'al menos, en 2030, con planes de movilidad obligatorios', '2.12',
     'se hayan reducido, al menos, a la mitad'),
    ('24 h', 'unidades policiales', 'especializadas en violencia machista, los 365 días del año', '3.12.1',
     'disponibles las 24 horas, los 365 días del año'),
]

PLAZOS = [
    ('1.1.7', 'De inmediato', 'Retirar toda subvención pública a los espectáculos y festejos con animales',
     'la retirada inmediata de toda subvención pública'),
    ('1.3.4', 'De inmediato', 'Más controles e inspecciones en las instalaciones ganaderas',
     'Implantar de forma inmediata un mayor número de controles'),
    ('2.1.6', '2021', 'Una ley de residuos que recoja la desaparición de los plásticos de un solo uso',
     'desaparición de los plásticos de un solo uso en 2021'),
    ('2.1.3', '2030', 'Más del 40 % de energía renovable en toda la energía consumida',
     'en 2030 toda la energía consumida supere el 40% de energía renovable'),
    ('2.12', '2030', 'Reducir al menos a la mitad las emisiones del transporte',
     'para que en 2030 las emisiones de gases de efecto invernadero del transporte'),
]
ORDEN_PLAZOS = ['De inmediato', '2021', '2030']

# El PDF escribe en mayúsculas los títulos del segundo nivel: aquí van en frase.
TITULOS = {
    '1.1': 'Elaboración de una Ley General de Bienestar y Protección de los Animales',
    '1.2': 'Programas de información y educación sobre el respeto, el bienestar y la protección de los animales',
    '1.3': 'Mejora del bienestar animal en las explotaciones ganaderas',
    '1.4': 'Piscifactorías',
    '1.5': 'Derogación de todas las leyes y decretos sobre animales potencialmente peligrosos',
    '1.6': 'Creación de un sistema público de sanidad para los animales',
    '1.7': 'Prohibición del exterminio de animales como método de control poblacional',
    '1.8': 'Medidas para garantizar la protección de especies',
    '1.9': 'Fin de la experimentación con animales',
    '1.10': 'Opción de menú sin alimentos de origen animal',
    '2.1': 'Lucha contra el cambio climático',
    '2.2': 'Ley de protección de los ríos y sus ecosistemas',
    '2.3': 'Prohibición del fracking y de las prospecciones petrolíferas en las costas',
    '2.4': 'Protección legal de los parques naturales y las costas',
    '2.5': 'Nueva Ley del Bosque',
    '2.6': 'Preservación de los bosques, freno a la deforestación y lucha contra los incendios',
    '2.7': 'No a las macrogranjas',
    '2.8': 'Protección de la figura del agente medioambiental',
    '2.9': 'Restricción a los productos químicos, prohibición del glifosato y fomento de la producción ecológica',
    '2.10': 'Gestión de los productos químicos peligrosos y residuos radiactivos, y prohibición del poliestireno',
    '2.11': 'En defensa de la agricultura',
    '2.12': 'Ley de movilidad sostenible y transporte',
    '2.13': 'Impulso de las políticas comerciales basadas en la justicia ambiental y social',
    '2.14': 'Turismo sostenible y respetuoso con la naturaleza, los animales, las ciudades y sus vecinos',
    '2.15': 'Fiscalidad sostenible',
    '2.16': 'Impulso y apoyo al mundo rural',
    '2.17': 'Protección frente a la contaminación acústica y prohibición de los artificios pirotécnicos',
    '2.18': 'Políticas efectivas de educación ambiental',
    '2.19': 'Objetivos de Desarrollo Sostenible (ODS) de la ONU',
    '3.1': 'Acceso a bienes y suministros básicos',
    '3.2': 'Protección y promoción de la salud',
    '3.3': 'Educación y cultura para todos y todas',
    '3.4': 'Cultura accesible y asequible',
    '3.5': 'Por un empleo justo y de calidad',
    '3.6': 'Por una vivienda digna',
    '3.7': 'Justicia redistributiva',
    '3.8': 'I+D+i con fines sociales',
    '3.9': 'Lucha contra el fraude fiscal',
    '3.10': 'Regeneración democrática',
    '3.11': 'Acceso a la información',
    '3.12': 'Más justicia social',
}

NO_VERBOS = {'veremos', 'cansaremos'}


def crear_programa(pdf, eleccion, actual):
    datos = ELECCIONES[eleccion]
    documento, apartados = extraer(pdf)
    if len(documento) != datos['paginas']:
        raise ValueError(f"Se esperaban {datos['paginas']} páginas; el PDF tiene {len(documento)}")
    codigos = [a['codigo'] for a in apartados]
    if len(codigos) != 132 or len(set(codigos)) != 132:
        raise ValueError(f'Se esperaban 132 apartados distintos; hay {len(codigos)}')
    tiene_hijos = {c: any(o.startswith(c + '.') for o in codigos) for c in codigos}

    bloques, secciones, medidas, por_codigo = [], [], [], {}
    for apartado in apartados:
        codigo = apartado['codigo']
        partes = codigo.split('.')
        bloque = int(partes[0])
        texto = '\n\n'.join(apartado['parrafos'])
        titulo = TITULOS.get(codigo) or apartado['titulo'].rstrip(' .')
        if len(partes) == 1:
            nombre, lema = BLOQUES[bloque]
            bloques.append({'id': bloque, 'titulo': nombre, 'tituloMayus': nombre.upper(), 'lema': lema,
                            'cita': '', 'intro': texto, 'pagina': apartado['pagina']})
            continue
        seccion = '.'.join(partes[:2])
        if len(partes) == 2:
            secciones.append({'id': seccion, 'bloque': bloque, 'titulo': titulo, 'tituloFrase': frase(titulo),
                              'intro': texto if tiene_hijos[codigo] else '', 'pagina': apartado['pagina'],
                              'subapartados': []})
            if tiene_hijos[codigo]:
                continue
        if not texto:
            if tiene_hijos[codigo]:
                continue
            raise ValueError(f'El apartado {codigo} no tiene texto')
        completo = f'{titulo} {texto}'
        medida = {
            'n': len(medidas) + 1, 'bloque': bloque, 'seccion': seccion, 'pagina': apartado['pagina'],
            'subapartado': None, 'titulo': titulo, 'tituloFrase': frase(titulo), 'texto': texto, 'oculta': False,
            'categoria': CATEGORIA[codigo],
            'colectivos': coincidencias(completo, COLECTIVOS),
            'palancas': coincidencias(completo, PALANCAS),
            'territorios': coincidencias(completo, TERRITORIOS),
            'cifras': [], 'plazo': None, 'deroga': None,
        }
        if codigo in DEROGA:
            if not re.search(r'derog', completo, re.I):
                raise ValueError(f'El apartado {codigo} no dice «derogar»')
            medida['deroga'] = DEROGA[codigo]
        medidas.append(medida)
        por_codigo[codigo] = medida
    sobran = sorted(set(CATEGORIA) - set(por_codigo))
    if sobran:
        raise ValueError(f'Categorías sin propuesta: {sobran}')

    cifras = []
    for valor, unidad, descripcion, codigo, prueba in CIFRAS:
        medida = por_codigo[codigo]
        if prueba not in medida['texto']:
            raise ValueError(f'La cifra «{valor}» no aparece en el apartado {codigo}: «{prueba}»')
        cifras.append({'valor': valor, 'unidad': unidad, 'texto': descripcion, 'contexto': prueba,
                       'medida': medida['n']})
        entera = frase_con(medida['texto'], prueba)
        if entera not in medida['cifras']:
            medida['cifras'].append(entera)

    plazos = []
    for codigo, plazo, descripcion, prueba in PLAZOS:
        medida = por_codigo[codigo]
        if prueba not in medida['texto']:
            raise ValueError(f'El plazo «{plazo}» no aparece en el apartado {codigo}: «{prueba}»')
        medida['plazo'] = plazo
        plazos.append({'plazo': plazo, 'texto': descripcion, 'medida': medida['n']})

    verbos = Counter(
        v for m in medidas for v in re.findall(r'\b([a-záéíóúñ]{3,}(?:aremos|eremos|iremos))\b', m['texto'].lower())
        if v not in NO_VERBOS
    )
    programa = {
        'id': 'pacma', 'partido': actual['partido'], 'siglas': 'PACMA', 'vacio': False,
        'color': actual['color'], 'colorClaro': actual['colorClaro'],
        'programa': '¡Únete a la reevolución!',
        'subtitulo': f'{len(medidas)} propuestas en tres compromisos: los animales, el medio ambiente y las personas',
        'elecciones': f"Elecciones generales · {datos['fecha']}",
        'observaciones': [
            'La taxonomía común no tiene una categoría de protección animal. Cada propuesta va a la categoría más '
            'cercana: el marco legal y penal a «Justicia», la caza, la ganadería y la fauna a «Campo, mar y mundo '
            'rural», y la tauromaquia y los espectáculos a «Lengua, cultura y memoria».',
            'PACMA presentó el mismo texto el 28 de abril y el 10 de noviembre de 2019.',
        ],
        'pdf': datos['pdf'], 'fuentePdf': datos['fuente'], 'paginas': len(documento), 'fechaPdf': datos['fechaPdf'],
        'unidadMedida': 'propuesta', 'unidadMedidas': 'propuestas',
        # El documento no tiene presentación: la ficha usa la introducción del primer compromiso.
        'presentacion': {'titulo': BLOQUES[1][1], 'texto': bloques[0]['intro']},
        'cifras': cifras, 'plazos': plazos, 'ordenPlazos': ORDEN_PLAZOS,
        'verbos': [{'verbo': v, 'n': c} for v, c in verbos.most_common(15)],
        'bloques': bloques, 'secciones': secciones, 'medidas': medidas,
    }
    if 'resultados' in actual:
        programa['resultados'] = actual['resultados']
    return programa, por_codigo


def main():
    pdf, salida, eleccion = sys.argv[1:4]
    actual = json.loads(Path(salida).read_text(encoding='utf-8'))
    programa, por_codigo = crear_programa(pdf, eleccion, actual)
    Path(salida).write_text(json.dumps(programa, ensure_ascii=False, indent=1), encoding='utf-8')
    if '--depurar' in sys.argv:
        with open(sys.argv[sys.argv.index('--depurar') + 1], 'w', encoding='utf-8') as archivo:
            for codigo, m in por_codigo.items():
                archivo.write(f"\n### {m['n']} [{codigo}] p.{m['pagina']} {m['categoria']} | {m['titulo']}\n{m['texto']}\n")
    print('páginas', programa['paginas'], 'bloques', len(programa['bloques']), 'secciones', len(programa['secciones']),
          'propuestas', len(programa['medidas']))
    print('categorías', Counter(m['categoria'] for m in programa['medidas']).most_common())
    mayusculas = [x['titulo'] for x in programa['medidas'] + programa['secciones'] if x['titulo'].isupper()]
    if mayusculas:
        raise ValueError(f'Títulos en mayúsculas: {mayusculas}')


if __name__ == '__main__':
    main()
