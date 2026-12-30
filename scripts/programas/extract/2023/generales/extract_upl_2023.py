"""Extrae el programa de Unión del Pueblo Leonés (UPL) para las generales del 23 de julio de 2023.

El PDF (8 páginas, versión del 14 de julio) no numera sus propuestas:
- Página 1: portada. Página 2: presentación. Pie repetido (y > 800).
- Apartados: títulos centrados en mayúsculas, en 12 puntos. Cada uno es un bloque con un solo apartado.
- Propuestas: puntos con una viñeta de símbolos (se lee como «a»).
- Las líneas parten palabras con guion: se unen sin él cuando la línea siguiente empieza en minúscula.

Uso: python scripts/extract_upl_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

from extract_junts import limpiar, titulo_y_texto  # noqa: E402
from extract_pacma import COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias, frase_con  # noqa: E402

PARTIDO = 'Unión del Pueblo Leonés'
SIGLAS = 'UPL'
COMUNIDAD = 'Castilla y León'
COLOR = '#8b1d41'
CLARO = '#d1a5b3'
PAGINAS = 8
TOTAL = 70
FUENTE = 'https://www.upl.es/wp-content/uploads/2023/07/programa_upl_140723.pdf'
PDF_PUBLICO = '/programas/upl-programa-23j-2023.pdf'

# En el orden del PDF: (principio del título, título, categoría base).
APARTADOS = [
    ('RECONOCIMIENTO', 'Reconocimiento público de la Región Leonesa', 'territorio'),
    ('PROPUESTAS LEGISLATIVAS', 'Propuestas legislativas', 'territorio'),
    ('FUERZAS', 'Fuerzas de orden público y defensa', 'seguridad'),
    ('CARRETERAS', 'Carreteras', 'infraestructuras'),
    ('FERROCARRILES', 'Ferrocarriles', 'infraestructuras'),
    ('AEROPUERTOS', 'Aeropuertos', 'infraestructuras'),
    ('GASODUCTOS', 'Gasoductos', 'energia'),
    ('PROMOCIÓN', 'Promoción económica', 'innovacion'),
    ('ENERGÍAS', 'Energías renovables', 'energia'),
    ('TRANSICIÓN', 'Transición energética justa y real, sin olvidar CIUDEN', 'energia'),
    ('BANDA', 'Banda ancha', 'infraestructuras'),
    ('UNIDADES', 'Unidades estadísticas europeas', 'territorio'),
    ('CIBERSEGURIDAD', 'Ciberseguridad', 'innovacion'),
    ('CENTROS CIENTÍFICOS', 'Centros científicos', 'innovacion'),
    ('CENTROS ESTATALES', 'Centros estatales', 'territorio'),
    ('DESPOBLACION', 'Despoblación', 'rural'),
    ('INVERSIÓN', 'Inversión en I+D+i', 'innovacion'),
    ('REIVINDICAREMOS', 'Reivindicaremos', 'territorio'),
]

# Excepciones a la categoría del apartado, por número de propuesta.
EXCEPCIONES = {
    'democracia': [4],
    'defensa': [35, 54],
    'fiscalidad': [37, 40],
    'rural': [38],
    'empleo': [39, 46],
    'social': [60, 64],
    'identidad': [63, 70],
    'educacion': [65],
    'sanidad': [66, 67],
    'vivienda': [68, 69],
}
CIFRAS = [
    {'valor': '250 km/h', 'unidad': 'en tren', 'texto': 'de velocidad alta entre León, Ponferrada y Monforte',
     'contexto': 'Ferrocarril de Velocidad Alta (250kms/hora)'},
    {'valor': '1.000 m', 'unidad': 'de apartadero', 'texto': 'en la línea de mercancías entre León y Venta de Baños',
     'contexto': 'Apartaderos de 1000 metros'},
    {'valor': '2 M m²', 'unidad': 'como mínimo', 'texto': 'de polígono industrial para grandes empresas en Compostilla',
     'contexto': 'con dos millones de metros cuadrados al menos'},
]
CIFRAS_MEDIDA = ['apartaderos de trenes de 1000 metros']
PLAZOS = [
    {'plazo': 'Con urgencia', 'texto': 'Establecer medidas transversales para fijar población',
     'prueba': 'Es urgente el establecimiento'},
]
ORDEN_PLAZOS = ['Con urgencia']
DEROGA: dict[str, str] = {}


def unir(piezas):
    resultado = ''
    for pieza in piezas:
        pieza = pieza.strip()
        if re.search(r'[a-záéíóúñ]-$', resultado) and re.match(r'[a-záéíóúñ]', pieza):
            resultado = resultado[:-1] + pieza
        else:
            resultado = f'{resultado} {pieza}'.strip()
    return limpiar(resultado)


def filas(doc, numero):
    piezas = [s for b in doc[numero - 1].get_text('dict')['blocks'] for linea in b.get('lines', [])
              for s in linea['spans'] if s['text'].strip() and s['origin'][1] < 800]
    grupos = []
    for s in sorted(piezas, key=lambda s: s['origin'][1]):
        if grupos and s['origin'][1] - grupos[-1][0] < 4:
            grupos[-1][1].append(s)
        else:
            grupos.append((s['origin'][1], [s]))
    for y, spans in grupos:
        spans.sort(key=lambda s: s['bbox'][0])
        marca = 'ding' in spans[0]['font'].lower()
        texto, anterior = '', None
        for s in spans[1 if marca else 0:]:
            if anterior and s['bbox'][0] - anterior['bbox'][2] > 1 and not texto.endswith(' ') \
                    and not s['text'].startswith(' '):
                texto += ' '
            texto += s['text']
            anterior = s
        yield {'pagina': numero, 'x': spans[0]['bbox'][0], 'y': y, 'texto': limpiar(texto), 'marca': marca}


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
    for fila in filas(doc, 2):
        carta.linea(fila, nuevo=carta.ultimo is not None and fila['y'] - carta.ultimo[1] > 17)

    apartados, puntos, punto = [], [], None
    pendientes = list(APARTADOS)
    for numero in range(3, PAGINAS + 1):
        for fila in filas(doc, numero):
            texto = fila['texto']
            if not fila['marca'] and fila['x'] > 100:
                assert pendientes and texto.startswith(pendientes[0][0]), f'Página {numero}: título inesperado: {texto}'
                _, titulo, categoria = pendientes.pop(0)
                apartados.append({'titulo': titulo, 'categoria': categoria, 'pagina': numero})
                punto = None
                continue
            if fila['marca']:
                punto = {'apartado': len(apartados), 'pagina': numero, 'cuerpo': Parrafos()}
                puntos.append(punto)
                punto['cuerpo'].linea(fila)
                continue
            assert punto is not None, f'Página {numero}: texto sin punto: {texto}'
            punto['cuerpo'].linea(fila)
    assert not pendientes, f'Títulos sin encontrar: {pendientes[:3]}'
    return carta.texto(), apartados, puntos


def construir(pdf):
    doc = fitz.open(pdf)
    assert len(doc) == PAGINAS, f'Esperadas {PAGINAS} páginas, hay {len(doc)}'
    presentacion, apartados, puntos = extraer(doc)
    bloques = [{'id': i, 'titulo': a['titulo'], 'lema': '', 'cita': '', 'intro': '',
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
            'categoria': excepciones.get(n, apartados[p['apartado'] - 1]['categoria']),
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
        'id': 'upl', 'partido': PARTIDO, 'siglas': SIGLAS, 'comunidad': COMUNIDAD, 'color': COLOR,
        'colorClaro': CLARO, 'vacio': False, 'programa': '¡Ahora, León!',
        'subtitulo': 'Programa electoral de UPL por León para las Cortes Generales de 2023',
        'elecciones': 'Elecciones generales · 23 de julio de 2023',
        'pdf': PDF_PUBLICO, 'fuentePdf': FUENTE, 'paginas': PAGINAS, 'fechaPdf': '2023-07-13',
        'unidadMedida': 'propuesta', 'unidadMedidas': 'propuestas',
        'observaciones': [
            'Es el programa de la candidatura de UPL por la provincia de León. La web del partido tiene una versión '
            'anterior, de 7 páginas; aquí está la última, del 14 de julio.',
            'El programa no numera sus propuestas: aquí cada punto es una propuesta, numerada por su orden. Las '
            'erratas del original se conservan.',
        ],
        'presentacion': {'titulo': 'Presentación', 'texto': presentacion},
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
