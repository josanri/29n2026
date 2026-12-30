"""Extrae el programa de Teruel Existe, de la coalición Existe, para las generales del 23 de julio de 2023.

El PDF (29 páginas, LibreOffice, Arial) no numera sus propuestas:
- Página 2: portada e índice de catorce apartados. Páginas 3 y 4: el apartado «1.- Ser pocos no resta derechos»
  es una carta y va entero a la presentación.
- Apartados 2 a 14: título en 20 puntos («N.- …»). Cada uno es un bloque con un solo apartado.
- Propuestas: puntos «●». Los puntos «o» y los párrafos sin marca son detalles de la propuesta anterior.
- El número de página (y > 780) y la llamada «2» de «km²» (menos de 9 puntos) no son texto.

Uso: python scripts/extract_aragon_existe_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

from extract_junts import limpiar, titulo_y_texto, unir  # noqa: E402
from extract_pacma import COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias, frase_con  # noqa: E402

PAGINAS = 29
TOTAL = 119
FUENTE = ('https://teruelexiste.info/wp-content/uploads/2023/07/'
          'Programa_23J-2023-_Teruel_Existe_-elecciones-generales.pdf')
PDF_PUBLICO = '/programas/teruel-existe-programa-23j-2023.pdf'

# Número del apartado en el PDF: categoría base.
APARTADOS = {2: 'democracia', 3: 'territorio', 4: 'energia', 5: 'energia', 6: 'infraestructuras', 7: 'rural',
             8: 'sanidad', 9: 'social', 10: 'social', 11: 'rural', 12: 'infraestructuras', 13: 'innovacion',
             14: 'innovacion'}

# Excepciones a la categoría del apartado, por número de propuesta.
EXCEPCIONES = {
    'territorio': [6, 8],
    'fiscalidad': [7],
    'innovacion': [28],
    'rural': [33],
    'vivienda': [52, 70],
    'educacion': [68, 100],
    'familia': [71, 74],
    'seguridad': [75, 76, 86],
    'identidad': [88, 102],
    'empleo': [110, 111],
}

CIFRAS = [
    {'valor': '700.000', 'unidad': 'viviendas al año', 'texto': 'que debe alcanzar un fondo de eficiencia energética, con un 30 % para vivienda rural',
     'contexto': '700.000 viviendas al año'},
    {'valor': '20 %', 'unidad': 'de la capacidad', 'texto': 'de acceso a los nudos de transporte reservada a pequeñas instalaciones',
     'contexto': 'Reserva del 20% de la capacidad'},
    {'valor': '80 %', 'unidad': 'de rebaja', 'texto': 'en el impuesto de transmisiones al comprar vivienda en pueblos despoblados, para rentas bajas y medias',
     'contexto': 'para la compraventa de vivienda en un 80%'},
    {'valor': '100', 'unidad': 'megas', 'texto': 'simétricos de conexión a Internet en todos los municipios de España',
     'contexto': '100 megas simétricos'},
    {'valor': '30', 'unidad': 'minutos', 'texto': 'como máximo desde cualquier localidad a los servicios públicos básicos',
     'contexto': 'una distancia máxima de 30 minutos'},
    {'valor': '30', 'unidad': 'kilómetros', 'texto': 'como máximo desde un municipio despoblado hasta una vía de alta capacidad',
     'contexto': 'no supere los 30 kilómetros'},
    {'valor': '25 %', 'unidad': 'del presupuesto', 'texto': 'sanitario para la atención primaria',
     'contexto': 'hasta el 25% del presupuesto sanitario'},
    {'valor': '90 M€', 'unidad': 'de fondo', 'texto': 'para el Fondo de Inversiones de Teruel, sin actualizar desde 2005',
     'contexto': 'alcance los 90 millones de euros'},
]
CIFRAS_MEDIDA: list[str] = []

PLAZOS = [
    {'plazo': 'De inmediato', 'texto': 'Hacer las obras previstas en la N-330/420 entre Ademuz y Teruel',
     'prueba': 'Realización de manera inmediata'},
    {'plazo': 'De inmediato', 'texto': 'Poner en marcha el tren directo entre Teruel y Madrid',
     'prueba': 'Poner en funcionamiento de manera inmediata'},
    {'plazo': 'Con urgencia', 'texto': 'Reformar la financiación de los municipios pequeños',
     'prueba': 'Abordar de forma urgente'},
    {'plazo': 'Con urgencia', 'texto': 'Garantizar que todo el territorio tenga habitantes que lo cuiden',
     'prueba': 'de manera urgente las medidas'},
    {'plazo': 'A corto plazo', 'texto': 'Llevar fibra o acceso suficiente a Internet a los núcleos en zona blanca',
     'prueba': 'dispongan a corto plazo'},
    {'plazo': 'Para 2030 y 2050', 'texto': 'Cumplir el objetivo de emisiones en 2030 y la neutralidad climática en 2050',
     'prueba': 'neutralidad climática para 2050'},
]
ORDEN_PLAZOS = ['De inmediato', 'Con urgencia', 'A corto plazo', 'Para 2030 y 2050']
DEROGA: dict[str, str] = {}


def filas(doc, numero):
    piezas = [s for b in doc[numero - 1].get_text('dict')['blocks'] for linea in b.get('lines', [])
              for s in linea['spans'] if s['text'].strip() and s['origin'][1] < 780 and s['size'] >= 9]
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
        texto = limpiar(texto).replace('hab. / km .', 'hab. / km².').replace('habitantes Km .)', 'habitantes Km².)')
        yield {'pagina': numero, 'x': spans[0]['bbox'][0], 'y': y, 'texto': texto,
               'tamano': max(s['size'] for s in spans)}


class Parrafos:
    def __init__(self):
        self.grupos: list[list[str]] = []
        self.ultimo = None

    def linea(self, fila, texto=None, nuevo=False):
        texto = fila['texto'] if texto is None else texto
        if self.ultimo is None:
            salto = False
        elif self.ultimo[0] == fila['pagina']:
            salto = fila['y'] - self.ultimo[1] > 22
        else:
            salto = self.grupos[-1][-1].rstrip().endswith(('.', ':'))
        if not self.grupos or nuevo or salto:
            self.grupos.append([])
        self.grupos[-1].append(texto)
        self.ultimo = (fila['pagina'], fila['y'])

    def texto(self):
        return '\n\n'.join(p for p in (unir(g) for g in self.grupos) if p)


def extraer(doc):
    carta = Parrafos()
    for numero in (3, 4):
        for fila in filas(doc, numero):
            if fila['tamano'] < 18:
                carta.linea(fila)

    apartados, puntos, titulando, punto = [], [], False, None
    for numero in range(5, PAGINAS + 1):
        for fila in filas(doc, numero):
            texto = fila['texto']
            if fila['tamano'] > 18:
                inicio = re.match(r'^(\d{1,2})\.-\s*', texto)
                if inicio:
                    apartados.append({'numero': int(inicio[1]), 'titulo': [texto[inicio.end():]], 'pagina': numero})
                else:
                    assert titulando, f'Página {numero}: título inesperado: {texto}'
                    apartados[-1]['titulo'].append(texto)
                titulando, punto = True, None
                continue
            titulando = False
            if texto.startswith('●'):
                punto = {'apartado': len(apartados), 'pagina': numero, 'cuerpo': Parrafos()}
                puntos.append(punto)
                punto['cuerpo'].linea(fila, texto[1:].strip())
                continue
            assert punto is not None, f'Página {numero}: texto sin punto: {texto}'
            guion = re.match(r'^o\s*(?=[A-ZÁÉÍÓÚ])', texto) if 130 < fila['x'] < 150 else None
            if guion:
                punto['cuerpo'].linea(fila, '– ' + texto[guion.end():], nuevo=True)
            else:
                punto['cuerpo'].linea(fila)
    assert [a['numero'] for a in apartados] == list(APARTADOS), 'Los apartados no son los del índice'
    return carta.texto(), apartados, puntos


def construir(pdf):
    doc = fitz.open(pdf)
    assert len(doc) == PAGINAS, f'Esperadas {PAGINAS} páginas, hay {len(doc)}'
    presentacion, apartados, puntos = extraer(doc)
    bloques = [{'id': i, 'titulo': unir(a['titulo']).rstrip(' .'), 'lema': '', 'cita': '', 'intro': '',
                'pagina': a['pagina']} for i, a in enumerate(apartados, 1)]
    secciones = [{'id': f"{b['id']}.1", 'bloque': b['id'], 'titulo': b['titulo'], 'tituloFrase': b['titulo'],
                  'intro': '', 'pagina': b['pagina'], 'subapartados': []} for b in bloques]

    excepciones = {n: categoria for categoria, lista in EXCEPCIONES.items() for n in lista}
    assert len(excepciones) == sum(map(len, EXCEPCIONES.values())), 'Una propuesta tiene dos excepciones'
    medidas = []
    for n, p in enumerate(puntos, 1):
        completo = p['cuerpo'].texto()
        primero, *resto = completo.split('\n\n')
        titulo, sigue = titulo_y_texto(primero)
        titulo = titulo.rstrip(' .:')
        if len(titulo) > 125:
            titulo, texto = titulo[:122].rsplit(' ', 1)[0] + '…', completo
        else:
            texto = '\n\n'.join(([sigue] if sigue else []) + resto)
        medidas.append({
            'n': n, 'bloque': p['apartado'], 'seccion': f"{p['apartado']}.1", 'subapartado': None,
            'pagina': p['pagina'], 'titulo': titulo, 'tituloFrase': titulo, 'texto': texto, 'oculta': False,
            'categoria': excepciones.get(n, APARTADOS[apartados[p['apartado'] - 1]['numero']]),
            'colectivos': coincidencias(completo, COLECTIVOS), 'palancas': coincidencias(completo, PALANCAS),
            'territorios': coincidencias(completo, TERRITORIOS), 'cifras': [], 'plazo': None, 'deroga': None,
            '_completo': completo,
        })
    assert TOTAL is None or len(medidas) == TOTAL, f'Esperadas {TOTAL} propuestas, hay {len(medidas)}'

    def buscar(prueba):
        halladas = [m for m in medidas if prueba in m['_completo']]
        assert len(halladas) == 1, f'«{prueba}» está en {len(halladas)} propuestas'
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
    for m in medidas:
        del m['_completo']

    return {
        'id': 'aragon-existe', 'partido': 'Aragón Existe - Coalición Existe', 'siglas': 'EXISTE',
        'comunidad': 'Aragón', 'color': '#2b9348', 'colorClaro': '#a0cead', 'vacio': False,
        'programa': 'Ser pocos no resta derechos',
        'subtitulo': 'Programa electoral de Teruel Existe para las elecciones generales de 2023',
        'elecciones': 'Elecciones generales · 23 de julio de 2023',
        'pdf': PDF_PUBLICO, 'fuentePdf': FUENTE, 'paginas': PAGINAS, 'fechaPdf': '2023-07-09',
        'unidadMedida': 'propuesta', 'unidadMedidas': 'propuestas',
        'observaciones': [
            'Es el programa que publica Teruel Existe, parte de la coalición Existe. Se dirige a la provincia de '
            'Teruel y no nombra la coalición. No hemos encontrado un programa propio de la coalición para las '
            'generales.',
            'El programa no numera sus propuestas: aquí cada punto «●» es una propuesta, numerada por su orden. '
            'Los puntos secundarios y los párrafos sin marca son parte de la propuesta anterior.',
            'El primer apartado del índice, «Ser pocos no resta derechos», es una carta: está en la presentación. '
            'Por eso el bloque 1 de esta web es el apartado 2 del PDF.',
        ],
        'presentacion': {'titulo': 'Ser pocos no resta derechos', 'texto': presentacion},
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
            volcado.write(f"PRESENTACIÓN\n{programa['presentacion']['texto']}\n")
            for b in programa['bloques']:
                volcado.write(f"\n######## BLOQUE {b['id']} {b['titulo']}\n")
                for m in (m for m in programa['medidas'] if m['bloque'] == b['id']):
                    volcado.write(f"#{m['n']} p{m['pagina']} [{m['categoria']}] {m['titulo']}\n{m['texto']}\n")
    print(f"{len(programa['medidas'])} propuestas, {len(programa['bloques'])} bloques")


if __name__ == '__main__':
    main()
