"""Extrae el programa de Por un Mundo Más Justo (M+J) para las generales del 23 de julio de 2023.

El PDF (39 páginas, InDesign) numera sus «125 acciones y medidas»:
- Páginas 1 a 7: portada, presentación, índice, prioridades y candidata. Páginas 8 a 15: listas de candidatos.
- Desde la página 16: bloques en HelveticaNeue Bold de 17 puntos, apartados en 12 puntos y medidas numeradas en
  Canela. La introducción de cada bloque va en Canela de 11,5.
- Fuera: cabeceras de 6 puntos, pies de fotos en cursiva y rótulos de vídeo.
- Las líneas parten palabras con guion: se unen sin él cuando la línea siguiente empieza en minúscula.

Uso: python scripts/extract_pumj_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

PARTIDO = 'Por un Mundo Más Justo'
SIGLAS = 'PUM+J'
COMUNIDAD = None
COLOR = '#E7B88A'
CLARO = '#F3DCC4'
PAGINAS = 39
DESDE, HASTA = 16, 37
TOTAL = 125
FUENTE = ('https://www.porunmundomasjusto.es/wp-content/uploads/2023/07/'
          'Programa-Electoral-Por-Un-Mundo-Mas-Justo-Elecciones-Generales-2023.pdf')
PDF_PUBLICO = '/programas/pumj-programa-23j-2023.pdf'

# En el orden del PDF: categoría base de cada apartado.
CATEGORIAS = ['democracia', 'democracia', 'democracia', 'social', 'sanidad', 'familia', 'vivienda', 'justicia',
              'educacion', 'empleo', 'inmigracion', 'social', 'familia', 'social', 'empleo', 'social', 'empleo',
              'fiscalidad', 'social', 'innovacion', 'energia', 'exterior']
EXCEPCIONES = {
    'justicia': [2, 3, 4],
    'identidad': [10, 11, 52, 53, 89],
    'exterior': [17, 18],
    'democracia': [19],
    'defensa': [20],
    'social': [30, 31, 33, 54, 57],
    'sanidad': [32, 82],
    'seguridad': [68, 69, 70, 71],
    'educacion': [78, 79, 80],
    'vivienda': [83],
    'energia': [88],
    'fiscalidad': [91, 120],
    'territorio': [101],
    'administracion': [102],
    'rural': [116],
}
CIFRAS = [
    {'valor': '0,05 %', 'unidad': 'del censo', 'texto': 'en avales para presentarse a las generales, en lugar del 0,1 %',
     'contexto': 'del 0,1% del censo electoral al 0,05%'},
    {'valor': '24', 'unidad': 'semanas', 'texto': 'de permiso por nacimiento, acogimiento o adopción',
     'contexto': 'a 24 semanas'},
    {'valor': '35', 'unidad': 'horas', 'texto': 'de jornada laboral, con una reducción gradual',
     'contexto': 'Reducir la jornada laboral a 35 horas'},
    {'valor': '3 %', 'unidad': 'del PIB', 'texto': 'de inversión en ciencia e innovación',
     'contexto': 'hasta llegar al 3% del PIB'},
    {'valor': '25 %', 'unidad': 'mínimo global', 'texto': 'de impuesto a las multinacionales, en lugar del 15 %',
     'contexto': 'una tasa mínima global del 25%'},
    {'valor': '0,7 %', 'unidad': 'de la renta nacional', 'texto': 'para ayuda oficial al desarrollo en 2030',
     'contexto': 'destinar el 0,7% de la Renta Nacional Bruta'},
    {'valor': '2.000 M€', 'unidad': 'como mínimo', 'texto': 'de presupuesto para la agencia de cooperación (AECID)',
     'contexto': 'al menos, los 2.000 millones de euros'},
    {'valor': '5', 'unidad': 'años', 'texto': 'como mínimo sin fichar por empresas del sector tras dejar un alto cargo',
     'contexto': 'por, al menos, 5 años'},
]
CIFRAS_MEDIDA = ['más de dos tercios de las medidas', 'billetes superiores a 100€', 'un máximo de un mes para el pago']
PLAZOS = [
    {'plazo': 'En 3 años', 'texto': 'Implantar de forma gradual una Renta Básica Universal',
     'prueba': 'en un periodo de tres años'},
    {'plazo': 'En los próximos años', 'texto': 'Reducir de forma gradual la jornada laboral a 35 horas',
     'prueba': 'en los próximos años para favorecer'},
    {'plazo': 'En 2030', 'texto': 'Destinar el 0,7 % de la renta nacional a ayuda al desarrollo',
     'prueba': 'a Ayuda Oficial al Desarrollo en 2030'},
    {'plazo': 'En tres décadas', 'texto': 'Eliminar como máximo las fuentes de energía fósil',
     'prueba': 'como máximo en tres décadas'},
]
ORDEN_PLAZOS = ['En 3 años', 'En los próximos años', 'En 2030', 'En tres décadas']
DEROGA: dict[str, str] = {}


def unir(piezas):
    resultado = ''
    for pieza in piezas:
        pieza = pieza.strip()
        minusculas = re.search(r'[a-záéíóúñ]-$', resultado) and re.match(r'[a-záéíóúñ]', pieza)
        versales = re.search(r'[A-ZÁÉÍÓÚÑ]{2}-$', resultado) and re.match(r'[A-ZÁÉÍÓÚÑ]{2}', pieza)
        if minusculas or versales:
            resultado = resultado[:-1] + pieza
        else:
            resultado = f'{resultado} {pieza}'.strip()
    return limpiar(resultado)


def clase(span):
    fuente, tamano = span['font'], span['size']
    if fuente in ('CanelaText-Regular', 'CanelaText-Bold'):
        return 'intro' if 11.3 < tamano < 12 else 'texto'
    if fuente == 'HelveticaNeue-Bold' and span['color'] == 15762021 and 11 < tamano < 18:
        return 'bloque' if tamano > 15 else 'apartado'
    return None


def filas(doc, numero):
    piezas = [s for b in doc[numero - 1].get_text('dict')['blocks'] for linea in b.get('lines', [])
              for s in linea['spans'] if s['text'].strip() and clase(s)]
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
        principal = max(spans, key=lambda s: len(s['text'].strip()))
        yield {'pagina': numero, 'x': spans[0]['bbox'][0], 'y': y, 'texto': limpiar(texto), 'clase': clase(principal)}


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
    bloques, apartados, puntos, punto, ultimo = [], [], [], None, None
    for numero in range(DESDE, HASTA + 1):
        for fila in filas(doc, numero):
            texto, tipo = fila['texto'], fila['clase']
            # La nota final sobre las fuentes no es parte de la medida 125.
            if texto.startswith('Este programa electoral es principalmente'):
                return bloques, apartados, puntos
            if tipo in ('bloque', 'apartado'):
                lista = bloques if tipo == 'bloque' else apartados
                if ultimo == tipo:
                    lista[-1]['titulo'].append(texto)
                elif tipo == 'bloque':
                    bloques.append({'titulo': [texto], 'pagina': numero, 'intro': Parrafos()})
                else:
                    apartados.append({'titulo': [texto], 'pagina': numero, 'bloque': len(bloques)})
                punto, ultimo = None, tipo
                continue
            ultimo = tipo
            inicio = re.match(r'^(\d{1,3})\.\s*(?:\1\.)?\s*', texto)
            if inicio and int(inicio[1]) == len(puntos) + 1:
                punto = {'apartado': len(apartados), 'pagina': numero, 'cuerpo': Parrafos()}
                puntos.append(punto)
                punto['cuerpo'].linea(fila, texto[inicio.end():])
            elif punto is not None:
                punto['cuerpo'].linea(fila)
            else:
                bloques[-1]['intro'].linea(fila)
    return bloques, apartados, puntos


PRESENTACION = ('Ante la desigualdad, la crisis ecológica y la crispación, CONECTAMOS BUENA GENTE PARA HACER BUENA '
                'POLÍTICA. Necesitamos buena política para solucionar la crispación actual. Una política basada en el '
                'rigor, el respeto y la fraternidad. Convocamos a la buena gente que hay en todas partes para '
                'participar, conectar lo diverso y lograr que se prioricen decisiones políticas que solucionen la '
                'desigualdad de España y cuiden el planeta.\n\nNos necesitamos todos. Con tu participación, habrá más '
                'buena gente conectada. Con tu voto, habrá más buena política. Vota Por Un Mundo Más Justo.')


def construir(pdf):
    doc = fitz.open(pdf)
    assert len(doc) == PAGINAS, f'Esperadas {PAGINAS} páginas, hay {len(doc)}'
    bloques_raw, apartados, puntos = extraer(doc)

    def frase_titulo(piezas):
        texto = unir(piezas).lower().capitalize()
        return texto.replace('lgtbiq+', 'LGTBIQ+').replace('Lgtbiq+', 'LGTBIQ+')

    bloques = [{'id': i, 'titulo': frase_titulo(b['titulo']), 'lema': '', 'cita': '', 'intro': b['intro'].texto(),
                'pagina': b['pagina']} for i, b in enumerate(bloques_raw, 1)]
    secciones, orden = [], {}
    for a in apartados:
        orden[a['bloque']] = orden.get(a['bloque'], 0) + 1
        titulo = frase_titulo(a['titulo'])
        secciones.append({'id': f"{a['bloque']}.{orden[a['bloque']]}", 'bloque': a['bloque'], 'titulo': titulo,
                          'tituloFrase': titulo, 'intro': '', 'pagina': a['pagina'], 'subapartados': []})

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
        seccion = secciones[p['apartado'] - 1]
        medidas.append({
            'n': n, 'bloque': seccion['bloque'], 'seccion': seccion['id'], 'subapartado': None,
            'pagina': p['pagina'], 'titulo': titulo, 'tituloFrase': titulo, 'texto': texto, 'oculta': False,
            'categoria': excepciones.get(n, CATEGORIAS[p['apartado'] - 1]),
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
        'id': 'mundo-mas-justo', 'partido': PARTIDO, 'siglas': SIGLAS,
        **({'comunidad': COMUNIDAD} if COMUNIDAD else {}), 'color': COLOR, 'colorClaro': CLARO, 'vacio': False,
        'programa': 'Conectamos buena gente',
        'subtitulo': 'Programa de Por un Mundo Más Justo para las elecciones generales de 2023',
        'elecciones': 'Elecciones generales · 23 de julio de 2023',
        'pdf': PDF_PUBLICO, 'fuentePdf': FUENTE, 'paginas': PAGINAS, 'fechaPdf': '2023-07-16',
        'unidadMedida': 'medida', 'unidadMedidas': 'medidas',
        'observaciones': [
            'Las 125 medidas llevan la numeración del PDF. Las listas de candidaturas (páginas 8 a 15) no se recogen.',
            'El partido explica que 30 medidas vienen de organizaciones de la sociedad civil: sus fuentes van entre '
            'paréntesis en el texto.',
            'La taxonomía común no tiene protección animal: la medida 117 va a Energía y clima.',
        ],
        'presentacion': {'titulo': 'Conectamos buena gente', 'texto': PRESENTACION},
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
                volcado.write(f"\n######## BLOQUE {b['id']} {b['titulo']}\n{b['intro']}\n")
                for s in (s for s in programa['secciones'] if s['bloque'] == b['id']):
                    volcado.write(f"\n==== {s['id']} {s['titulo']}\n")
                    for m in (m for m in programa['medidas'] if m['seccion'] == s['id']):
                        volcado.write(f"#{m['n']} p{m['pagina']} [{m['categoria']}] {m['titulo']}\n{m['texto']}\n")
    print(f"{len(programa['medidas'])} medidas, {len(programa['bloques'])} bloques")


if __name__ == '__main__':
    main()
