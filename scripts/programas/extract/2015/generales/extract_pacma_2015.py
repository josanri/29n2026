"""Extrae el programa de PACMA de las generales de 2015 (20D) y 2016 (26J) al esquema compartido.

Los dos PDF oficiales tienen 56 páginas y la misma maqueta:
- Página 2: introducción. Páginas 3-6: índice. Cuerpo desde la página 8, en dos columnas.
- Bloque: Gobold de 24 pt («1 / DEFENSA DE LOS ANIMALES»). Apartado: código «1.1» en Gobold de 12 pt; subapartado
  «4.2.1» en Gobold de 10 pt. El título sigue en las líneas de la misma fuente.
- Texto MyriadPro de 11 pt; las listas llevan un icono como viñeta.
- La cabecera (por encima de y = 60) y el pie (por debajo de y = 780) se quitan.

Cada apartado de último nivel es una propuesta, como en los demás programas de PACMA. Las tablas del script (categoría,
cifras, plazos, derogaciones) usan el código del PDF.

Uso: python scripts/extract_pacma_2015.py <pdf> <salida.json> <2015|2016> [--depurar <volcado.txt>]
     npm run data -- 2015/generales pacma 2015
El programa del 26J se extrae llamando al script con `2016`.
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
from extract_pacma import COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias, frase, frase_con  # noqa: E402
from extract_pacma_2019 import limpiar, unir  # noqa: E402

PRIMERA_PAGINA = 8
CODIGO_RE = re.compile(r'^(\d\.\d{1,2}(?:\.\d{1,2})?)\.?\s*(.*)$')


def lineas(documento, paginas):
    """Las líneas de cada página, columna por columna y de arriba abajo."""
    for numero in paginas:
        piezas = []
        for bloque in documento[numero - 1].get_text('dict')['blocks']:
            for linea in bloque.get('lines', []):
                for span in linea['spans']:
                    y = span['origin'][1]
                    if span['text'].strip() and 60 < y < 780 and span['font'].startswith(('Gobold', 'Myriad')):
                        piezas.append(span)
        for columna in (0, 1):
            suyas = sorted((p for p in piezas if (p['bbox'][0] >= 290) == bool(columna)), key=lambda p: p['origin'][1])
            filas = []
            for pieza in suyas:
                titular = pieza['font'].startswith('Gobold')
                if filas and abs(filas[-1][0]['origin'][1] - pieza['origin'][1]) < 4 \
                        and filas[-1][0]['font'].startswith('Gobold') == titular:
                    filas[-1].append(pieza)
                else:
                    filas.append([pieza])
            for fila in filas:
                fila.sort(key=lambda p: p['bbox'][0])
                texto = ''
                for anterior, pieza in zip([None] + fila[:-1], fila):
                    if anterior and pieza['bbox'][0] - anterior['bbox'][2] > 1.5 and not texto.endswith(' '):
                        texto += ' '
                    texto += pieza['text']
                texto = texto.replace('­', '-')
                vineta = bool(re.match(r'^\s*[-•●▪]', texto))
                texto = limpiar(re.sub(r'[-•●▪\t]', ' ', texto))
                if texto:
                    yield {'pagina': numero, 'columna': columna, 'y': fila[0]['origin'][1], 'x': fila[0]['bbox'][0],
                           'fuente': fila[0]['font'], 'tam': round(fila[0]['size']), 'texto': texto, 'vineta': vineta}


class Parrafos:
    def __init__(self):
        self.hechos, self.abierto, self.previa = [], [], None

    def cerrar(self):
        if self.abierto:
            self.hechos.append(unir(self.abierto))
        self.abierto = []

    def anadir(self, linea):
        previa = self.previa
        junta = previa and (previa['pagina'], previa['columna']) == (linea['pagina'], linea['columna'])
        salto = linea['y'] - previa['y'] if junta else None
        texto = linea['texto']
        nuevo = (
            linea['vineta'] or previa is None
            or (salto is not None and salto > 21)
            or (salto is None and self.abierto and re.search(r'[.:;]$', self.abierto[-1]))
        )
        if nuevo and self.abierto != ['–']:
            self.cerrar()
        if linea['vineta']:
            texto = f'– {texto}'
        self.abierto.append(texto)
        self.previa = linea

    def texto(self):
        self.cerrar()
        return '\n\n'.join(self.hechos)


def extraer(pdf):
    documento = fitz.open(pdf)
    bloques, apartados = [], []
    actual = titulo = None
    for linea in lineas(documento, range(PRIMERA_PAGINA, len(documento) + 1)):
        texto = linea['texto']
        if linea['fuente'].startswith('Gobold') and linea['tam'] >= 20:
            numero = re.match(r'^(\d)\s*/\s*(.*)$', texto)
            if numero and int(numero.group(1)) == len(bloques) + 1:
                bloques.append({'id': int(numero.group(1)), 'pagina': linea['pagina'], 'partes': [numero.group(2)]})
                actual, titulo = None, None
            elif actual is None and bloques and not numero:
                bloques[-1]['partes'].append(texto)
            continue
        if not bloques:
            continue
        if linea['fuente'].startswith('Gobold') and linea['tam'] >= 10:
            codigo = CODIGO_RE.match(texto)
            if codigo:
                actual = {'codigo': codigo.group(1), 'partes': [codigo.group(2)], 'pagina': linea['pagina'],
                          'parrafos': Parrafos()}
                apartados.append(actual)
                titulo = linea
                continue
            if titulo and linea['columna'] == titulo['columna'] and linea['y'] - titulo['y'] < 20:
                actual['partes'].append(texto)
                titulo = linea
                continue
            if titulo is None:
                continue
        titulo = None
        if actual is not None:
            actual['parrafos'].anadir(linea)
    for apartado in apartados:
        apartado['titulo'] = unir([p for p in apartado.pop('partes') if p]).rstrip(' .')
        apartado['texto'] = apartado.pop('parrafos').texto()
    return documento, bloques, apartados


def presentacion(documento):
    parrafos = Parrafos()
    for linea in lineas(documento, [2]):
        if linea['fuente'].startswith('MyriadPro'):
            parrafos.anadir(linea)
    return parrafos.texto()


PAGINAS = 56
ELECCIONES = {
    '2015': {
        'fecha': '20 de diciembre de 2015', 'fechaPdf': '2015-11-26', 'apartados': 79,
        'pdf': '/programas/pacma-programa-20d-2015.pdf',
        'fuente': 'https://pacma.es/wp-content/uploads/2023/03/2015-12-Elecciones-generales.pdf',
    },
    '2016': {
        'fecha': '26 de junio de 2016', 'fechaPdf': '2016-06-07', 'apartados': 82,
        'pdf': '/programas/pacma-programa-26j-2016.pdf',
        'fuente': 'https://pacma.es/wp-content/uploads/2023/03/2016-06-Elecciones-generales.pdf',
    },
}

BLOQUES = {
    1: 'Defensa de los animales', 2: 'Medio ambiente', 3: 'Por un nuevo marco político',
    4: 'Economía, empleo y vivienda', 5: 'Sanidad y educación', 6: 'Cultura y nuevas tecnologías',
    7: 'Políticas de igualdad',
}
# El 3.6 solo tiene título en el índice: en el cuerpo empiezan sus dos subapartados.
SIN_ROTULO = {'3.6': 'Reforma de la Ley de Partidos y de la Ley de Transparencia'}

# Mismo criterio que los demás programas de PACMA: la taxonomía común no tiene una categoría de protección animal.
COMUNES = {
    '1.1': 'justicia', '1.2': 'justicia', '1.3': 'justicia', '1.4': 'justicia', '1.5': 'justicia', '1.6': 'justicia',
    '1.7': 'justicia', '1.8': 'justicia', '1.9': 'identidad', '1.10': 'rural', '1.11': 'rural',
    '1.12': 'administracion', '1.13': 'justicia', '1.14': 'justicia', '1.15': 'social', '1.16': 'seguridad',
    '1.17': 'sanidad', '1.18': 'rural', '1.19': 'rural', '1.20': 'rural', '1.21': 'rural', '1.22': 'rural',
    '1.23': 'rural', '1.24': 'emergencias', '1.25': 'rural', '1.26': 'justicia', '1.27': 'administracion',
    '1.28': 'educacion',
    '2.1': 'energia', '2.2': 'energia', '2.3': 'infraestructuras', '2.4': 'energia', '2.5': 'energia',
    '2.6': 'rural', '2.7': 'rural', '2.8': 'rural', '2.9': 'rural', '2.10': 'rural', '2.11': 'energia',
    '2.12': 'infraestructuras', '2.13': 'exterior',
    '3.1': 'democracia', '3.2': 'democracia', '3.3': 'democracia', '3.4': 'administracion', '3.5': 'democracia',
    '3.6.1': 'democracia', '3.6.2': 'democracia', '3.7': 'identidad', '3.8': 'seguridad',
    '4.1': 'innovacion', '4.2.1': 'fiscalidad', '4.2.2': 'empleo', '4.2.3': 'exterior', '4.2.4': 'exterior',
    '4.2.5': 'innovacion', '4.3': 'innovacion', '4.4': 'empleo', '4.5': 'innovacion', '4.6': 'rural',
    '4.7': 'fiscalidad', '4.8': 'administracion', '4.9': 'vivienda', '4.10': 'social', '4.11': 'social',
    '5.1': 'sanidad', '5.2': 'sanidad', '5.3': 'educacion', '6.1': 'identidad', '6.2': 'innovacion',
    '7.1': 'justicia', '7.2': 'empleo', '7.3': 'seguridad', '7.4': 'empleo', '7.5': 'social', '7.6': 'social',
    '7.7': 'inmigracion',
}
CATEGORIA = {
    '2015': {**COMUNES, '2.14': 'fiscalidad'},
    '2016': {**COMUNES, '1.29': 'rural', '2.14': 'exterior', '2.15': 'fiscalidad', '2.16': 'energia'},
}

DEROGA = {
    '1.14': 'Las leyes y los decretos sobre animales potencialmente peligrosos',
    '1.25': 'Los cupos de caza del lobo',
    '2.4': 'El Real Decreto del «impuesto al sol»',
    '2.5': 'Las licencias de prospección concedidas',
    '3.7': 'Acuerdos entre España y la Santa Sede',
    '3.8': 'Ley Orgánica de Seguridad Ciudadana («Ley mordaza»)',
    '4.2.2': 'La reforma laboral del Partido Popular',
    '5.3': 'La LOMCE',
}

# (valor, unidad, descripción, código, prueba literal)
CIFRAS_COMUNES = [
    ('100 %', 'electricidad renovable', 'como objetivo del sistema eléctrico en menos de una década', '2.4',
     'sistema eléctrico español 100 % renovable'),
    ('70 %', 'menos consumo energético', 'como mínimo en cada edificio rehabilitado', '2.4',
     'al menos el 70% del consumo energético de cada edificio'),
    ('30 %', 'de zonas verdes', 'de incremento en el suelo urbano, por ejemplo tras demoliciones', '2.4',
     'incremento de zonas verdes del 30% del suelo urbano'),
    ('16 años', 'para firmar iniciativas', 'al reformar la iniciativa legislativa popular', '3.5',
     'ampliar el derecho a mayores de 16 años'),
    ('45 días', 'por año trabajado', 'de indemnización por despido improcedente, como antes de la reforma laboral', '4.2.2',
     '45 días por año trabajado'),
    ('La mitad', 'de evasión fiscal', 'como objetivo de reducción de la evasión y la elusión, con una nueva ley', '4.7',
     'reducir a la mitad el nivel de evasión'),
]
CIFRAS = {
    '2015': [
        ('21 %', 'IVA veterinario', 'supresión de ese tipo y deducción de los gastos veterinarios', '1.17',
         'Supresión del 21 % de IVA veterinario'),
        ('400', 'diputados', 'el máximo que permite la Constitución', '3.2', 'Ampliar hasta 400 diputados'),
        *CIFRAS_COMUNES,
    ],
    '2016': CIFRAS_COMUNES,
}

PLAZOS_COMUNES = [
    ('1.21', 'De inmediato', 'Más controles e inspecciones en las explotaciones ganaderas', 'Implantar de forma inmediata'),
    ('2.11', 'De inmediato', 'Ayudas para la regeneración medioambiental, como en la marisma de Huelva', 'Ofrecer ayudas inmediatas'),
    ('1.1', 'En 3 meses', 'Pedir a las Cortes una mesa de trabajo para la ley marco de protección animal',
     'En el plazo máximo de 3 meses'),
    ('7.5', 'En 6 meses', 'Valorar con las administraciones la situación de la dependencia', 'en el plazo máximo de seis meses'),
    ('4.4', 'En un año', 'Poner en marcha un Plan Nacional de Empleo Verde', 'en el plazo máximo de un año'),
    ('4.9', 'En un año', 'Aprobar una nueva Ley Hipotecaria', 'en el plazo máximo de un año'),
    ('2.4', 'En menos de diez años', 'Un sistema eléctrico 100 % renovable', 'en menos de una década'),
]
PLAZOS = {
    '2015': [
        ('1.9', 'De inmediato', 'Retirar las subvenciones a los espectáculos con animales',
         'Retirada inmediata de las subvenciones'),
        ('1.25', 'De inmediato', 'Derogar los cupos de caza del lobo', 'Derogación inmediata de los cupos de caza del lobo'),
        *PLAZOS_COMUNES,
    ],
    '2016': [
        ('1.25', 'De inmediato', 'Derogar los cupos de caza del lobo', 'Derogar inmediatamente los cupos de caza del lobo'),
        ('2.14', 'De inmediato', 'Rechazar el TTIP en el proceso de ratificación', 'el inmediato rechazo de nuestro país'),
        ('2.16', 'De inmediato', 'Cerrar las centrales nucleares que superaron su vida útil',
         'Cerrar inmediatamente las centrales nucleares'),
        *PLAZOS_COMUNES,
    ],
}
ORDEN_PLAZOS = ['De inmediato', 'En 3 meses', 'En 6 meses', 'En un año', 'En menos de diez años']

NO_VERBOS = {'veremos', 'cansaremos'}


def en_frase(titulo):
    """El PDF escribe los títulos en mayúsculas."""
    texto = titulo.capitalize()
    for mal, bien in NOMBRES:
        texto = re.sub(rf'(?<![\w]){mal}(?![\w])', bien, texto, flags=re.I)
    return texto[:1].upper() + texto[1:]


NOMBRES = [
    ('españa', 'España'), ('estado español', 'Estado español'), ('estado', 'Estado'), ('cortes generales', 'Cortes Generales'),
    ('ministerio de medio ambiente', 'Ministerio de Medio Ambiente'), ('dirección general de bienestar animal', 'Dirección General de Bienestar Animal'),
    ('código penal', 'Código Penal'), ('fiscalía general', 'Fiscalía General'), ('santa sede', 'Santa Sede'),
    ('constitución', 'Constitución'), ('senado', 'Senado'), ('ley orgánica de seguridad ciudadana', 'Ley Orgánica de Seguridad Ciudadana'),
    ('ley de partidos', 'Ley de Partidos'), ('ley de transparencia', 'Ley de Transparencia'), ('ley de dependencia', 'Ley de Dependencia'),
    ('ley del bosque', 'Ley del Bosque'), ('iva', 'IVA'), ('ttip', 'TTIP'), ('i\\+d\\+i', 'I+D+i'),
]


def crear_programa(pdf, eleccion, actual):
    datos = ELECCIONES[eleccion]
    documento, leidos, apartados = extraer(pdf)
    if len(documento) != PAGINAS or len(leidos) != len(BLOQUES):
        raise ValueError(f'Se esperaban {PAGINAS} páginas y {len(BLOQUES)} bloques')
    codigos = [a['codigo'] for a in apartados]
    if len(codigos) != datos['apartados'] or len(set(codigos)) != len(codigos):
        raise ValueError(f"Se esperaban {datos['apartados']} apartados distintos; hay {len(codigos)}")
    tiene_hijos = {c: any(o.startswith(c + '.') for o in codigos) for c in codigos}

    bloques = [{'id': b['id'], 'titulo': BLOQUES[b['id']], 'lema': '', 'cita': '', 'intro': '', 'pagina': b['pagina']}
               for b in leidos]
    secciones, medidas, por_codigo = [], [], {}
    for apartado in apartados:
        codigo = apartado['codigo']
        partes = codigo.split('.')
        seccion = '.'.join(partes[:2])
        # Algunas viñetas son un guion pegado a la frase anterior.
        texto = re.sub(r'(?<=\.) -\s?(?=[A-ZÁÉÍÓÚ])', '\n\n', apartado['texto'])
        titulo = en_frase(apartado['titulo'])
        if len(partes) == 2:
            secciones.append({'id': seccion, 'bloque': int(partes[0]), 'titulo': titulo, 'tituloFrase': titulo,
                              'intro': texto if tiene_hijos[codigo] else '', 'pagina': apartado['pagina'],
                              'subapartados': []})
            if tiene_hijos[codigo]:
                continue
        elif not any(x['id'] == seccion for x in secciones):
            nombre = SIN_ROTULO[seccion]
            secciones.append({'id': seccion, 'bloque': int(partes[0]), 'titulo': nombre, 'tituloFrase': nombre,
                              'intro': '', 'pagina': apartado['pagina'], 'subapartados': []})
        if not texto:
            raise ValueError(f'El apartado {codigo} no tiene texto')
        completo = f'{titulo} {texto}'
        deroga = DEROGA.get(codigo)
        if deroga and not re.search('derog', completo, re.I):
            raise ValueError(f'El apartado {codigo} no dice «derogar»')
        medida = {
            'n': len(medidas) + 1, 'bloque': int(partes[0]), 'seccion': seccion, 'pagina': apartado['pagina'],
            'subapartado': None, 'titulo': titulo, 'tituloFrase': titulo, 'texto': texto, 'oculta': False,
            'categoria': CATEGORIA[eleccion][codigo],
            'colectivos': coincidencias(completo, COLECTIVOS), 'palancas': coincidencias(completo, PALANCAS),
            'territorios': coincidencias(completo, TERRITORIOS), 'cifras': [], 'plazo': None, 'deroga': deroga,
        }
        medidas.append(medida)
        por_codigo[codigo] = medida
    sobran = sorted(set(CATEGORIA[eleccion]) - set(por_codigo))
    if sobran:
        raise ValueError(f'Categorías sin propuesta: {sobran}')

    cifras, plazos = [], []
    for valor, unidad, descripcion, codigo, prueba in CIFRAS[eleccion]:
        medida = por_codigo[codigo]
        if prueba not in medida['texto']:
            raise ValueError(f'La cifra «{valor}» no aparece en el apartado {codigo}: «{prueba}»')
        cifras.append({'valor': valor, 'unidad': unidad, 'texto': descripcion, 'contexto': prueba, 'medida': medida['n']})
        entera = frase_con(medida['texto'], prueba)
        if entera not in medida['cifras']:
            medida['cifras'].append(entera)
    for codigo, plazo, descripcion, prueba in PLAZOS[eleccion]:
        medida = por_codigo[codigo]
        if prueba not in medida['texto']:
            raise ValueError(f'El plazo «{plazo}» no aparece en el apartado {codigo}: «{prueba}»')
        medida['plazo'] = plazo
        plazos.append({'plazo': plazo, 'texto': descripcion, 'medida': medida['n']})
    plazos.sort(key=lambda p: (ORDEN_PLAZOS.index(p['plazo']), p['medida']))

    verbos = Counter(
        v for m in medidas for v in re.findall(r'\b([a-záéíóúñ]{3,}(?:aremos|eremos|iremos))\b', m['texto'].lower())
        if v not in NO_VERBOS
    )
    programa = {clave: actual[clave] for clave in ('id', 'partido', 'siglas', 'color', 'colorClaro', 'resultados')
                if clave in actual}
    programa.update({
        'vacio': False, 'programa': 'Su voz, tu voto',
        'subtitulo': 'Por los animales, el medio ambiente y la justicia social',
        'elecciones': f"Elecciones generales · {datos['fecha']}",
        'observaciones': [
            'La taxonomía común no tiene una categoría de protección animal. Cada propuesta va a la categoría más '
            'cercana: el marco legal y penal a «Justicia», la caza, la ganadería y la fauna a «Campo, mar y mundo '
            'rural», y los espectáculos con animales a «Lengua, cultura y memoria».',
        ],
        'pdf': datos['pdf'], 'fuentePdf': datos['fuente'], 'paginas': len(documento), 'fechaPdf': datos['fechaPdf'],
        'unidadMedida': 'propuesta', 'unidadMedidas': 'propuestas',
        'presentacion': {'titulo': 'Introducción', 'texto': presentacion(documento)},
        'cifras': cifras, 'plazos': plazos, 'ordenPlazos': ORDEN_PLAZOS,
        'verbos': [{'verbo': v, 'n': c} for v, c in verbos.most_common(15)] if sum(verbos.values()) >= 60 else [],
        'bloques': bloques, 'secciones': secciones, 'medidas': medidas,
    })
    return programa, por_codigo


def main():
    pdf, salida, eleccion = sys.argv[1:4]
    documento, bloques, apartados = extraer(pdf)
    if '--esquema' in sys.argv:
        for b in bloques:
            print('#', b['id'], ' '.join(b['partes']))
        for a in apartados:
            print(f"{a['codigo']} p{a['pagina']} {a['titulo']} [{len(a['texto'])}] {a['texto'][:90]!r}")
        return
    actual = json.loads(Path(salida).read_text(encoding='utf-8'))
    programa, por_codigo = crear_programa(pdf, eleccion, actual)
    Path(salida).write_text(json.dumps(programa, ensure_ascii=False, indent=1), encoding='utf-8')
    if '--depurar' in sys.argv:
        with open(sys.argv[sys.argv.index('--depurar') + 1], 'w', encoding='utf-8') as archivo:
            for codigo, m in por_codigo.items():
                archivo.write(f"\n### {m['n']} [{codigo}] p.{m['pagina']} {m['categoria']} | {m['titulo']}\n{m['texto']}\n")
    print('secciones', len(programa['secciones']), 'propuestas', len(programa['medidas']))
    print('categorías', Counter(m['categoria'] for m in programa['medidas']).most_common())


if __name__ == '__main__':
    main()
