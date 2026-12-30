"""Extrae el programa de Más País para las generales del 10 de noviembre de 2019 («Reducido»).

El PDF (101 páginas, publicado por Verdes Equo, socio de la candidatura) es prosa sin numerar:
- Bloques: portadillas y títulos de 18 a 36 puntos. Aquí son doce (APARTADOS).
- Apartados: títulos de 13 puntos en verde oscuro (y los de 18 puntos dentro de «Políticas sociales»).
- Propuestas: cada rótulo en negrita verde de 11 puntos y el texto que le sigue. En el primer bloque no hay
  rótulos de 11 puntos: cada título de 13 puntos es una propuesta.
- El texto anterior a la primera propuesta de un bloque o de un apartado es su introducción.
- Cabeceras (y < 40) y pies (y > 800) fuera. Las palabras se parten con guion blando.

Uso: python scripts/extract_mas_pais_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fitz  # noqa: E402

from extract_junts import limpiar  # noqa: E402
from extract_pacma import COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias, frase_con  # noqa: E402

FUENTE = 'https://verdesequo.es/wp-content/uploads/2021/03/ProgramaVQ.pdf'
PDF_PUBLICO = '/programas/mas-pais-programa-10n-2019.pdf'
PAGINAS = 101
TOTAL = 340
PORTADILLAS = {1, 2, 3, 15, 25, 40, 65, 77, 86, 95}
VERDE_TITULO = '005b56'
VERDE_APARTADO = '004733'

# En el orden del PDF: (página donde empieza, título, categoría base).
APARTADOS = [
    (4, 'Un Acuerdo Verde para España', 'energia'),
    (16, 'Recursos naturales, biodiversidad y adaptación al cambio climático', 'energia'),
    (26, 'Un país más justo', 'empleo'),
    (41, 'Un país más feminista', 'familia'),
    (50, 'Un país más saludable', 'sanidad'),
    # «Más Educación» empieza a media página 55: lo abre su título, no la página.
    (None, 'Más educación', 'educacion'),
    (60, 'Más cultura', 'identidad'),
    (66, 'Políticas sociales', 'social'),
    (78, 'Un país más libre y democrático', 'democracia'),
    (87, 'Democracia, participación y eficacia de las instituciones', 'administracion'),
    (96, 'Por una Europa ecológica, justa y de paz', 'exterior'),
    (100, 'Cooperación internacional para el desarrollo sostenible', 'exterior'),
]
# Categoría base de un apartado, por el principio de su título.
CATEGORIA_APARTADO = {
    'Política del agua': 'infraestructuras', 'Pesca': 'rural', 'Contra el cambio': 'rural',
    'Unas pensiones': 'social', 'Derecho a una vivienda': 'vivienda', 'Un nuevo acuerdo fiscal': 'fiscalidad',
    'Una banca': 'innovacion', 'Fin a los monopolios': 'innovacion', 'Ciencia': 'innovacion',
    'España, País': 'innovacion', 'Cuidar el empleo': 'empleo', 'Cuidar a las mujeres': 'social',
    'Violencia': 'social', 'Un país para la infancia': 'familia', 'Reforma de la administración': 'territorio',
    'Reforzar las políticas': 'administracion', 'Modernizar y cuidar': 'administracion',
    'Defensa y fuerzas': 'defensa', 'Una administración más': 'democracia',
}
# Excepciones a la categoría del apartado, por número de propuesta.
EXCEPCIONES = {
    'innovacion': [2, 18, 269, 270, 271, 272, 273],
    'empleo': [3, 4, 16, 123],
    'vivienda': [8, 19, 219],
    'rural': [10, 11, 12, 20, 27],
    'infraestructuras': [13, 14],
    'fiscalidad': [22, 252],
    'exterior': [23, 281],
    'emergencias': [36, 51, 308],
    'democracia': [104, 129, 292, 293, 299],
    'identidad': [131, 253, 256, 276, 277, 278, 279, 280, 283],
    'educacion': [132, 134, 290],
    'justicia': [135, 136, 137, 138, 250, 251, 255, 261, 263, 264],
    'social': [122, 286, 287, 288, 291],
    'inmigracion': [213, 214, 262, 274, 275],
    'sanidad': [217, 257, 282, 284, 285],
    'administracion': [254, 319],
    'seguridad': [260, 309],
    'familia': [289],
}
CIFRAS = [
    {'valor': '32', 'unidad': 'horas', 'texto': 'de semana laboral sin pérdida de salario, o cuatro días',
     'contexto': 'Semana laboral de 32 horas o 4 días entre 2025 y 2030'},
    {'valor': '55 %', 'unidad': 'menos', 'texto': 'de emisiones de CO2 como objetivo para 2030',
     'contexto': 'de 55% de reducción de emisiones de CO2'},
    {'valor': '100 %', 'unidad': 'renovable', 'texto': 'de implantación de renovables en el consumo de energía en 2040',
     'contexto': 'el 100% en 2040'},
    {'valor': '700.000', 'unidad': 'viviendas al año', 'texto': 'que se podrán rehabilitar',
     'contexto': 'rehabilitar 700.000 viviendas al año'},
    {'valor': '1.200 €', 'unidad': 'de salario mínimo', 'texto': 'al final de la legislatura',
     'contexto': 'los 1.200€ a final de legislatura'},
    {'valor': '600 €', 'unidad': 'de renta garantizada', 'texto': 'para una persona sola sin ingresos',
     'contexto': 'siendo de 600 euros en el caso de una sola persona'},
    {'valor': '15 %', 'unidad': 'como mínimo', 'texto': 'de tipo efectivo en el Impuesto de Sociedades',
     'contexto': 'un tipo efectivo mínimo del 15%'},
    {'valor': '2 %', 'unidad': 'del PIB', 'texto': 'de inversión en I+D al final de la legislatura',
     'contexto': 'alcancemos al final de la legislatura una inversión del 2% del PIB'},
    {'valor': '1.200 €', 'unidad': 'al año por hijo', 'texto': 'de prestación por hijo a cargo, de forma progresiva',
     'contexto': 'prestación por hijo o hija a cargo de 1200€ al año'},
    {'valor': '5,5 %', 'unidad': 'del PIB', 'texto': 'de inversión educativa hasta 2023',
     'contexto': 'hasta el 5,5% del PIB la inversión educativa'},
    {'valor': '3', 'unidad': 'meses como máximo', 'texto': 'para recibir la ayuda a la dependencia desde la solicitud',
     'contexto': 'hasta que se reciba la ayuda sea de 3 meses'},
    {'valor': '0,7 %', 'unidad': 'de la renta nacional', 'texto': 'para la cooperación al desarrollo en 2027',
     'contexto': 'el 0,7% en dos legislaturas'},
]
CIFRAS_MEDIDA = [
    'al menos un 40% de la energía renovable', '60% de implantación de renovables', 'creando hasta 21.000 empleos',
    'hasta alcanzar el 20% al final', 'inversión en dicho transporte del 0,25% del PIB',
    'al menos del 10% de los residuos', 'España invertirá el 2% del PIB', '750.000 jóvenes',
    'La inversión pública será de 6.500', 'en un 50% en 2025', 'la depuración del 100% de todas',
    'un mínimo de 30 días', 'empiece con el 0,8%', 'recargo de IBI hasta 50%',
    'tipo efectivo del 15% para los beneficios no distribuidos por la entidad y reforzando',
    'del 25% al 23%', 'en 10 puntos el tipo impositivo', 'a los 50 000 euros', 'un 20% el número de medios',
    'superiores a 1.000 euros', 'la Industria suponga el 20% del PIB', 'hasta 5 años el periodo',
    '10.000 puestos de trabajo en I+D', 'cobertura al 80% de los menores', 'de 120 de Centros',
    'escolarización 0-3 del 80%', 'mayores de 70 años que viven solas', 'el 50% del coste de las prestaciones',
    'inferior a 30 horas semanales', 'plazo máximo de 15 días', 'del 21% al 10%', 'Al menos el 85%',
    'a intervenciones específicas de medioambiente',
]
PLAZOS = [
    {'plazo': 'De forma inmediata', 'texto': 'Derogar los coeficientes reductores de las pensiones tras 40 años cotizados',
     'prueba': 'derogación inmediata de los coeficientes reductores'},
    {'plazo': 'De forma inmediata', 'texto': 'Aprobar el Reglamento de Asilo',
     'prueba': 'aprobaremos de manera inmediata el Reglamento de Asilo'},
    {'plazo': 'En 180 días', 'texto': 'Revertir los recortes del Estado en la dependencia',
     'prueba': 'en los primeros 180 días de Gobierno'},
    {'plazo': 'En la legislatura', 'texto': 'Llegar al 20 % de compra pública de alimentos ecológicos de cercanía',
     'prueba': 'hasta alcanzar el 20% al final'},
    {'plazo': 'En la legislatura', 'texto': 'Invertir el 2 % del PIB en I+D',
     'prueba': 'España invertirá el 2% del PIB'},
    {'plazo': 'En la legislatura', 'texto': 'Construir al menos un barrio sostenible de referencia',
     'prueba': 'En la próxima legislatura se apostará'},
    {'plazo': 'En la legislatura', 'texto': 'Subir el salario mínimo hasta los 1.200 euros',
     'prueba': 'los 1.200€ a final de legislatura'},
    {'plazo': 'En la legislatura', 'texto': 'Aumentar un 20 % los medios contra el fraude fiscal',
     'prueba': 'a lo largo de la legislatura un 20%'},
    {'plazo': 'En la legislatura', 'texto': 'Aumentar la inversión educativa hasta el 5,5 % del PIB',
     'prueba': 'la inversión educativa hasta 2023'},
    {'plazo': 'En cinco años', 'texto': 'Dar cobertura educativa al 80 % de los menores de 0 a 3 años',
     'prueba': 'En el plazo de cinco años'},
    {'plazo': 'En 2025', 'texto': 'Reducir a la mitad el uso de pesticidas y plaguicidas',
     'prueba': 'en un 50% en 2025'},
    {'plazo': 'En 2027', 'texto': 'Depurar todas las aguas residuales en los planes hidrológicos',
     'prueba': 'en los planes hidrológicos 2021-2027'},
    {'plazo': 'En 10 años', 'texto': 'Extender la prestación por hijo a todas las familias',
     'prueba': 'el 100% de las familias en 10 años'},
    {'plazo': 'En 10 años', 'texto': 'Crear 120 centros de atención a la violencia sexual',
     'prueba': 'en el plazo de 10 años'},
    {'plazo': 'Entre 2025 y 2030', 'texto': 'Implantar la semana de 32 horas o cuatro días',
     'prueba': 'entre 2025 y 2030'},
    {'plazo': 'En 2030', 'texto': 'Hacer realidad el residuo cero',
     'prueba': 'una realidad en 2030'},
    {'plazo': 'En 2040', 'texto': 'Llegar al 100 % de renovables en el consumo de energía',
     'prueba': 'el 100% en 2040'},
]
ORDEN_PLAZOS = ['De forma inmediata', 'En 180 días', 'En la legislatura', 'En cinco años', 'En 2025', 'En 2027',
                'En 10 años', 'Entre 2025 y 2030', 'En 2030', 'En 2040']
DEROGA = {
    'derogando la Ley 7/2018': 'Ley 7/2018',
    'derogación de la Ley 27/2013': 'Ley 27/2013 de racionalización y sostenibilidad de la Administración Local',
    'derogación completa del Real Decreto-Ley 3/2012': 'Reforma laboral de 2012 (Real Decreto-ley 3/2012)',
    'derogaremos la reforma de las pensiones': 'Reforma de las pensiones de 2013',
    'Se derogará la Ley 15/1997': 'Ley 15/1997 de gestión del Sistema Nacional de Salud',
    'derogará la LOMCE': 'LOMCE',
    'derogación del Título II': 'Título II del Real Decreto-ley 14/2012',
    'derogación del artículo 71': 'Artículo 71 de la Ley de Propiedad Intelectual',
    'Derogación de la Ley 18/2013': 'Ley 18/2013 de la tauromaquia',
    'derogación de la actual Ley de seguridad ciudadana': 'Ley Orgánica 4/2015 («Ley Mordaza»)',
    'Derogaremos la Ley Orgánica 1/2014': 'Ley Orgánica 1/2014 (justicia universal)',
    'derogando además el artículo 143.4': 'Artículo 143.4 del Código Penal',
}
FRASES = {'Socimis': 'SOCIMIS', 'Sicavs': 'SICAV', 'por el estado': 'por el Estado'}


def unir(piezas):
    resultado = ''
    for pieza in piezas:
        pieza = pieza.replace('\t', ' ').strip()
        if resultado.endswith('\xad'):
            resultado = resultado[:-1] + pieza
        elif re.search(r'\w-$', resultado) and re.match(r'[0-9A-ZÁÉÍÓÚÑ]', pieza):
            resultado += pieza
        else:
            resultado = f'{resultado} {pieza}'.strip()
    return limpiar(re.sub(r'\s+', ' ', resultado.replace('\xad', '')))


def filas(doc, numero):
    piezas = [s for b in doc[numero - 1].get_text('dict')['blocks'] for linea in b.get('lines', [])
              for s in linea['spans'] if s['text'].strip() and 40 < s['origin'][1] < 800]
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
        primero = spans[0]
        yield {'pagina': numero, 'x': primero['bbox'][0], 'y': y, 'texto': texto.strip(),
               'cuerpo': round(primero['size']), 'color': f"{primero['color']:06x}",
               'negrita': 'Bold' in primero['font']}


def nivel(fila, bloque):
    if fila['cuerpo'] >= 17:
        return 'grande'
    if fila['cuerpo'] == 13 and fila['color'] == VERDE_APARTADO:
        return 'medida' if bloque == 1 else 'apartado'
    if fila['negrita'] and (fila['color'] == VERDE_TITULO or fila['texto'] == 'Lucha contra el fraude fiscal'):
        return 'medida'
    return 'texto'


class Parrafos:
    def __init__(self):
        self.grupos: list[list[str]] = []
        self.ultimo = None

    def linea(self, fila):
        texto = fila['texto']
        vineta = texto.startswith('•')
        if vineta:
            texto = '– ' + texto.lstrip('• \t')
        if self.ultimo is None:
            salto = False
        elif self.ultimo[0] == fila['pagina']:
            salto = fila['y'] - self.ultimo[1] > 22
        else:
            salto = self.grupos[-1][-1].rstrip().endswith(('.', ':'))
        if not self.grupos or vineta or salto:
            self.grupos.append([])
        self.grupos[-1].append(texto)
        self.ultimo = (fila['pagina'], fila['y'])

    def texto(self):
        return '\n\n'.join(p for p in (unir(g) for g in self.grupos) if p and p != '–')


def extraer(doc):
    bloques, secciones, medidas = [], [], []
    seccion = medida = titulo_abierto = None
    sueltas = Parrafos()
    inicios = {pagina: (titulo, categoria) for pagina, titulo, categoria in APARTADOS if pagina}

    def nueva_seccion(titulo, pagina):
        nonlocal seccion, medida
        seccion = {'bloque': len(bloques), 'titulo': titulo, 'pagina': pagina, 'intro': Parrafos(), 'medidas': 0}
        secciones.append(seccion)
        medida = None

    for numero in range(4, PAGINAS + 1):
        if numero in inicios:
            titulo, categoria = inicios[numero]
            bloques.append({'titulo': titulo, 'categoria': categoria, 'pagina': numero, 'intro': sueltas})
            sueltas = Parrafos()
            seccion = medida = titulo_abierto = None
        if numero in PORTADILLAS:
            continue
        for fila in filas(doc, numero):
            tipo = nivel(fila, len(bloques))
            if tipo != 'texto' and titulo_abierto and titulo_abierto[0] == (tipo, numero) \
                    and fila['y'] - titulo_abierto[1] < fila['cuerpo'] * 1.8:
                destino = titulo_abierto[2]
                if destino is not None:
                    destino['lineas'].append(fila['texto'])
                titulo_abierto = ((tipo, numero), fila['y'], destino)
                continue
            titulo_abierto = None
            if tipo == 'grande' and fila['texto'].strip() == 'Más Educación':
                _, titulo, categoria = next(a for a in APARTADOS if a[1] == 'Más educación')
                bloques.append({'titulo': titulo, 'categoria': categoria, 'pagina': numero, 'intro': Parrafos()})
                seccion = medida = None
                titulo_abierto = ((tipo, numero), fila['y'], None)
            elif tipo == 'grande':
                # Dentro de «Políticas sociales», cada título de 18 puntos es un apartado.
                destino = None
                if bloques[-1]['titulo'] == 'Políticas sociales' and fila['cuerpo'] == 18:
                    nueva_seccion(None, numero)
                    destino = seccion
                    destino['lineas'] = [fila['texto']]
                titulo_abierto = ((tipo, numero), fila['y'], destino)
            elif tipo == 'apartado':
                nueva_seccion(None, numero)
                seccion['lineas'] = [fila['texto']]
                titulo_abierto = ((tipo, numero), fila['y'], seccion)
            elif tipo == 'medida':
                if seccion is None or seccion['bloque'] != len(bloques):
                    nueva_seccion(bloques[-1]['titulo'], numero)
                medida = {'seccion': seccion, 'pagina': numero, 'lineas': [fila['texto']], 'cuerpo': Parrafos()}
                seccion['medidas'] += 1
                medidas.append(medida)
                titulo_abierto = ((tipo, numero), fila['y'], medida)
            elif medida is not None:
                medida['cuerpo'].linea(fila)
            elif seccion is not None and seccion['bloque'] == len(bloques):
                seccion['intro'].linea(fila)
            else:
                bloques[-1]['intro'].linea(fila)
    return bloques, secciones, medidas


def nombre(elemento):
    if elemento.get('titulo'):
        return elemento['titulo']
    titulo = unir(elemento['lineas']).strip().rstrip(' .:')
    if titulo.isupper():
        titulo = titulo.capitalize()
    for original, bueno in FRASES.items():
        titulo = titulo.replace(original, bueno)
    return titulo


def construir(pdf):
    doc = fitz.open(pdf)
    assert len(doc) == PAGINAS, f'Esperadas {PAGINAS} páginas, hay {len(doc)}'
    partes, apartados, puntos = extraer(doc)
    assert len(partes) == len(APARTADOS), f'Esperados {len(APARTADOS)} bloques, hay {len(partes)}'
    bloques = [{'id': i, 'titulo': b['titulo'], 'lema': '', 'cita': '', 'intro': b['intro'].texto(),
                'pagina': b['pagina']} for i, b in enumerate(partes, 1)]
    presentacion, bloques[0]['intro'] = bloques[0]['intro'], ''
    secciones, indice = [], {}
    for s in apartados:
        if not s['medidas']:
            # Un apartado sin rótulos es él mismo una propuesta: no ocurre sin avisar.
            raise AssertionError(f"Apartado sin propuestas: {nombre(s)} (p. {s['pagina']})")
        orden = sum(1 for x in secciones if x['bloque'] == s['bloque']) + 1
        titulo = nombre(s)
        secciones.append({'id': f"{s['bloque']}.{orden}", 'bloque': s['bloque'], 'titulo': titulo,
                          'tituloFrase': titulo, 'intro': s['intro'].texto(), 'pagina': s['pagina'],
                          'subapartados': []})
        indice[id(s)] = secciones[-1]

    excepciones = {n: categoria for categoria, lista in EXCEPCIONES.items() for n in lista}
    assert len(excepciones) == sum(map(len, EXCEPCIONES.values())), 'Una propuesta tiene dos excepciones'
    medidas = []
    for n, p in enumerate(puntos, 1):
        s = indice[id(p['seccion'])]
        titulo, texto = nombre(p), p['cuerpo'].texto()
        completo = f'{titulo}\n\n{texto}'.strip()
        base = next((c for t, c in CATEGORIA_APARTADO.items() if s['titulo'].startswith(t)),
                    partes[s['bloque'] - 1]['categoria'])
        medidas.append({
            'n': n, 'bloque': s['bloque'], 'seccion': s['id'], 'subapartado': None, 'pagina': p['pagina'],
            'titulo': titulo, 'tituloFrase': titulo, 'texto': texto, 'oculta': False,
            'categoria': excepciones.get(n, base),
            'colectivos': coincidencias(completo, COLECTIVOS), 'palancas': coincidencias(completo, PALANCAS),
            'territorios': coincidencias(completo, TERRITORIOS), 'cifras': [], 'plazo': None, 'deroga': None,
            '_completo': completo,
        })
    assert len(medidas) == TOTAL, f'Esperadas {TOTAL} propuestas, hay {len(medidas)}'

    def buscar(prueba):
        halladas = [m for m in medidas if prueba in m['_completo']]
        assert len(halladas) == 1, f'«{prueba}» está en {len(halladas)} propuestas: {[m["n"] for m in halladas]}'
        return halladas[0]

    def anotar(m, prueba):
        cita = frase_con(m['_completo'], prueba)
        if cita not in m['cifras']:
            m['cifras'].append(cita)

    cifras, plazos = [], []
    for cifra in CIFRAS:
        m = buscar(cifra['contexto'])
        anotar(m, cifra['contexto'])
        cifras.append({**cifra, 'medida': m['n']})
    for prueba in CIFRAS_MEDIDA:
        anotar(buscar(prueba), prueba)
    for plazo in PLAZOS:
        m = buscar(plazo['prueba'])
        assert not m['plazo'], f"La propuesta {m['n']} tiene dos plazos"
        m['plazo'] = plazo['plazo']
        plazos.append({'plazo': plazo['plazo'], 'texto': plazo['texto'], 'medida': m['n']})
    for prueba, ley in DEROGA.items():
        m = buscar(prueba)
        assert 'derog' in m['_completo'].lower(), f"La propuesta {m['n']} no dice «derog»"
        m['deroga'] = ley
    plazos.sort(key=lambda p: (ORDEN_PLAZOS.index(p['plazo']), p['medida']))
    for m in medidas:
        del m['_completo']

    return {
        'id': 'mas-pais', 'partido': 'Más País', 'siglas': 'Más País', 'color': '#00b7a8', 'colorClaro': '#bfede9',
        'vacio': False, 'programa': 'Un Acuerdo Verde para España',
        'subtitulo': 'Programa de Más País para las elecciones generales del 10 de noviembre de 2019 (versión reducida)',
        'elecciones': 'Elecciones generales · 10 de noviembre de 2019',
        'pdf': PDF_PUBLICO, 'fuentePdf': FUENTE, 'paginas': PAGINAS, 'fechaPdf': '2019-11-02',
        'unidadMedida': 'propuesta', 'unidadMedidas': 'propuestas',
        'observaciones': [
            'Es la versión «reducida» del programa de la candidatura de Más País y Equo, tomada de la web de Verdes '
            'Equo. El documento remite a versiones completas en maspais.es que ya no están disponibles.',
            'El programa no numera sus propuestas: aquí cada rótulo en negrita, con su texto, es una propuesta.',
        ],
        'presentacion': {'titulo': bloques[0]['titulo'], 'texto': presentacion},
        'cifras': cifras, 'plazos': plazos,
        'ordenPlazos': [p for p in ORDEN_PLAZOS if any(x['plazo'] == p for x in plazos)], 'verbos': [],
        'bloques': bloques, 'secciones': secciones, 'medidas': medidas,
    }


def main():
    args = sys.argv[1:]
    programa = construir(args[0])
    with open(args[1], 'w', encoding='utf-8', newline='\n') as salida:
        json.dump(programa, salida, ensure_ascii=False, indent=1)
        salida.write('\n')
    if '--depurar' in args:
        with open(args[args.index('--depurar') + 1], 'w', encoding='utf-8') as volcado:
            for b in programa['bloques']:
                volcado.write(f"\n######## BLOQUE {b['id']} {b['titulo']}\nINTRO {b['intro']}\n")
                for s in (s for s in programa['secciones'] if s['bloque'] == b['id']):
                    volcado.write(f"\n==== {s['id']} {s['titulo']}\nINTRO {s['intro']}\n")
                    for m in (m for m in programa['medidas'] if m['seccion'] == s['id']):
                        volcado.write(f"#{m['n']} p{m['pagina']} [{m['categoria']}] {m['titulo']}\n{m['texto']}\n")
    print(f"{len(programa['medidas'])} propuestas, {len(programa['bloques'])} bloques, "
          f"{len(programa['secciones'])} secciones")


if __name__ == '__main__':
    main()
