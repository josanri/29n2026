"""Extrae el programa de Soria ¡Ya! para las generales del 23 de julio de 2023.

El programa es una página web (soriaya.org, 10 de julio de 2023), sin PDF. El extractor lee una copia del HTML:
- Empieza en «Programa para las Elecciones Generales 23J 2023» y termina en el lema «HECHO EN SORIA PARA SORIA».
- Bloques: ocho títulos en mayúsculas. Cada uno es un bloque con un solo apartado.
- Propuestas: numeradas del 1 al 73, con la puntuación irregular del original («1- », «6.- », «61-»).
- Las viñetas, los puntos «i)», «ii)» y los párrafos sin número forman parte de la propuesta anterior.
- Los párrafos entre el título de un bloque y su primera propuesta son la introducción.

Uso: python scripts/extract_soria_ya_2023.py <html> <salida.json> [--depurar <volcado.txt>]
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
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from extract_junts import limpiar, titulo_y_texto  # noqa: E402
from extract_pacma import COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias, frase_con  # noqa: E402

FUENTE = 'https://soriaya.org/programa-electoral-de-soria-ya-2023/'
TOTAL = 73
INICIO = 'Programa para las Elecciones Generales 23J 2023'
FIN = 'HECHO EN SORIA PARA SORIA'

# En el orden de la página: (título en la web, título, categoría base).
APARTADOS = [
    ('DECLIVE DEMOGRÁFICO Y ZONAS DESPOBLADAS', 'Declive demográfico y zonas despobladas', 'rural'),
    ('INFRAESTRUCTURAS', 'Infraestructuras', 'infraestructuras'),
    ('EMPRENDEDORES Y AUTÓNOMOS', 'Emprendedores y autónomos', 'empleo'),
    ('ADMINISTRACIÓN PÚBLICA', 'Administración pública', 'administracion'),
    ('AGRICULTURA, GANADERÍA Y MEDIOAMBIENTE', 'Agricultura, ganadería y medio ambiente', 'rural'),
    ('BIENESTAR SOCIAL', 'Bienestar social', 'social'),
    ('CULTURA, TURISMO, DEPORTE', 'Cultura, turismo y deporte', 'identidad'),
    ('SANIDAD Y EDUCACIÓN', 'Sanidad y educación', 'educacion'),
]

# Excepciones a la categoría del apartado, por número de propuesta.
EXCEPCIONES = {
    'vivienda': [5],
    'familia': [7],
    'infraestructuras': [23],
    'energia': [26, 51, 52, 53, 54, 55],
    'fiscalidad': [29, 36],
    'innovacion': [35, 45],
    'territorio': [37, 40, 41],
    'empleo': [38, 39, 70],
    'justicia': [42, 43],
    'seguridad': [44],
    'sanidad': [68, 69],
}
CIFRAS = [
    {'valor': '1 %', 'unidad': 'del PIB al año', 'texto': 'para la lucha contra la despoblación',
     'contexto': 'comprometiendo el 1% de PIB anual'},
    {'valor': '20 %', 'unidad': 'de los costes laborales', 'texto': 'en ayudas al funcionamiento para Soria, Teruel y Cuenca',
     'contexto': 'llegando al 20% de los costes laborales totales'},
    {'valor': '50 %', 'unidad': 'de reducción', 'texto': 'de la cuota íntegra de los principales impuestos en zonas despobladas',
     'contexto': 'Reducción efectiva del 50% de la Cuota Íntegra'},
    {'valor': '80 €', 'unidad': 'de tarifa plana', 'texto': 'para autónomos en territorios despoblados',
     'contexto': 'una tarifa plana de 80 euros para autónomos'},
    {'valor': '0 %', 'unidad': 'de interés', 'texto': 'en la financiación preferente para zonas escasamente pobladas',
     'contexto': 'al 0% de interés y mínimos avales'},
    {'valor': '30 min', 'unidad': 'como máximo', 'texto': 'de cada localidad a los servicios esenciales y a las vías rápidas',
     'contexto': 'a menos de treinta minutos de servicios esenciales'},
]
CIFRAS_MEDIDA: list[str] = []
PLAZOS = [
    {'plazo': 'Con urgencia', 'texto': 'Tramitar los tramos pendientes de la Autovía del Duero en Soria',
     'prueba': 'Tramitación urgente de tramos de la Autovía del Duero'},
    {'plazo': 'Con urgencia', 'texto': 'Tramitar la redacción y la construcción de la Autovía de Navarra (A-15)',
     'prueba': 'Tramitación urgente en redacción de proyecto'},
]
ORDEN_PLAZOS = ['Con urgencia']


class Texto(HTMLParser):
    """El texto visible de la página, una línea por párrafo; cada punto de lista empieza por «– »."""

    def __init__(self):
        super().__init__()
        self.trozos: list[str] = []
        self.oculto = 0

    def handle_starttag(self, tag, attrs):
        if tag in ('script', 'style', 'noscript', 'svg'):
            self.oculto += 1
        elif tag == 'li':
            self.trozos.append('\n– ')
        elif tag in ('p', 'br', 'div', 'ul', 'ol') or re.fullmatch(r'h\d', tag):
            self.trozos.append('\n')

    def handle_endtag(self, tag):
        if tag in ('script', 'style', 'noscript', 'svg'):
            self.oculto -= 1
        elif tag in ('p', 'li', 'div', 'ul', 'ol') or re.fullmatch(r'h\d', tag):
            self.trozos.append('\n')

    def handle_data(self, data):
        if not self.oculto:
            self.trozos.append(data.replace('\n', ' '))

    def lineas(self):
        todas = (limpiar(re.sub(r'\s+', ' ', linea)) for linea in ''.join(self.trozos).split('\n'))
        return [linea for linea in todas if linea and linea != '–']


def extraer(html):
    lector = Texto()
    lector.feed(html)
    lineas = lector.lineas()
    inicio = lineas.index(INICIO)
    fin = lineas.index(FIN)
    pendientes = list(APARTADOS)
    presentacion, apartados, puntos, punto = [], [], [], None
    for linea in lineas[inicio + 1:fin]:
        if pendientes and linea == pendientes[0][0]:
            _, titulo, categoria = pendientes.pop(0)
            apartados.append({'titulo': titulo, 'categoria': categoria, 'intro': []})
            punto = None
            continue
        if not apartados:
            presentacion.append(linea)
            continue
        numero = re.match(r'(\d{1,2})\.?\s*-\s*(.*)', linea)
        if numero:
            assert int(numero[1]) == len(puntos) + 1, f'Salto de numeración: {linea[:60]}'
            punto = {'apartado': len(apartados), 'parrafos': [numero[2]]}
            puntos.append(punto)
        elif punto:
            punto['parrafos'].append(linea)
        else:
            apartados[-1]['intro'].append(linea)
    assert not pendientes, f'Títulos sin encontrar: {pendientes[:3]}'
    return '\n\n'.join(presentacion), apartados, puntos


def construir(ruta):
    presentacion, apartados, puntos = extraer(Path(ruta).read_text(encoding='utf-8'))
    bloques = [{'id': i, 'titulo': a['titulo'], 'lema': '', 'cita': '', 'intro': '\n\n'.join(a['intro'])}
               for i, a in enumerate(apartados, 1)]
    secciones = [{'id': f"{b['id']}.1", 'bloque': b['id'], 'titulo': b['titulo'], 'tituloFrase': b['titulo'],
                  'intro': '', 'subapartados': []} for b in bloques]

    excepciones = {n: categoria for categoria, lista in EXCEPCIONES.items() for n in lista}
    assert len(excepciones) == sum(map(len, EXCEPCIONES.values())), 'Una propuesta tiene dos excepciones'
    medidas = []
    for n, p in enumerate(puntos, 1):
        completo = '\n\n'.join(p['parrafos'])
        primero, *resto = p['parrafos']
        titulo, sigue = titulo_y_texto(primero)
        titulo = titulo.rstrip(' .:')
        if len(titulo) > 125:
            titulo, texto = titulo[:122].rsplit(' ', 1)[0].rstrip(' ,;:') + '…', completo
        else:
            texto = '\n\n'.join(([sigue] if sigue else []) + resto)
        medidas.append({
            'n': n, 'bloque': p['apartado'], 'seccion': f"{p['apartado']}.1", 'subapartado': None,
            'titulo': titulo, 'tituloFrase': titulo, 'texto': texto, 'oculta': False,
            'categoria': excepciones.get(n, apartados[p['apartado'] - 1]['categoria']),
            'colectivos': coincidencias(completo, COLECTIVOS), 'palancas': coincidencias(completo, PALANCAS),
            'territorios': coincidencias(completo, TERRITORIOS), 'cifras': [], 'plazo': None, 'deroga': None,
            '_completo': completo,
        })
    assert len(medidas) == TOTAL, f'Esperadas {TOTAL} propuestas, hay {len(medidas)}'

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
    for m in medidas:
        del m['_completo']

    return {
        'id': 'soria-ya', 'partido': 'Soria ¡Ya!', 'siglas': 'SY', 'comunidad': 'Castilla y León',
        'color': '#c8102c', 'colorClaro': '#e693a0', 'vacio': False, 'programa': 'Hecho en Soria para Soria',
        'subtitulo': 'Programa electoral de Soria ¡Ya! para las elecciones generales del 23 de julio de 2023',
        'elecciones': 'Elecciones generales · 23 de julio de 2023',
        'tipoDocumento': 'web', 'origenMedidas': 'web', 'pdf': FUENTE, 'fuentePdf': FUENTE,
        'fechaFuente': '2023-07-10', 'unidadMedida': 'propuesta', 'unidadMedidas': 'propuestas',
        'observaciones': [
            'El programa se publica como una página de la web del partido, sin PDF, fechada el 10 de julio de 2023. '
            'Las propuestas están numeradas del 1 al 73 y se conserva su texto, con las erratas del original.',
        ],
        'presentacion': {'titulo': 'Presentación', 'texto': presentacion},
        'cifras': cifras, 'plazos': plazos, 'ordenPlazos': ORDEN_PLAZOS, 'verbos': [],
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
                volcado.write(f"\n######## BLOQUE {b['id']} {b['titulo']}\nINTRO {b['intro']}\n")
                for m in (m for m in programa['medidas'] if m['bloque'] == b['id']):
                    volcado.write(f"#{m['n']} [{m['categoria']}] {m['titulo']}\n{m['texto']}\n")
    print(f"{len(programa['medidas'])} propuestas, {len(programa['bloques'])} bloques")


if __name__ == '__main__':
    main()
