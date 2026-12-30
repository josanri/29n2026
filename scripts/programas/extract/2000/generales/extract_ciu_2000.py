"""Extrae el programa electoral de CiU para las elecciones generales del 12 de marzo de 2000 (289 páginas).

El PDF (Word, 16 de febrero de 2000; archivo de la Unitat de Documentació General de la Generalitat Valenciana) tiene:
- Página 1: portada de la copia. Página 2: portada del programa («Barcelona, 8 de febrer de 2000»).
- Páginas 3 a 30: índice general (página 3) y, para cada capítulo, una portadilla (Arial negrita de 18 pt) y una o más
  páginas de índice del capítulo. En ellas el índice de cada capítulo marca en negrita sus apartados de primer nivel.
- Páginas 31 a ULTIMA: el programa, en doce capítulos (I a XII). Empiezan en las páginas CAPITULOS_PAGINAS.
- Las dos últimas páginas son publicidad de la Biblioteca de la Generalitat Valenciana.
Tipografía (Arial de 12 pt):
- Capítulo: negrita, «II. MODEL D’ESTAT…», en la primera página de su cuerpo.
- Apartados: líneas que empiezan por una numeración en negrita («1. », «2.3. », «6.2.1 »). El número a veces va solo
  en una línea («1.1.») y el título sigue en la siguiente. Un título en negrita puede seguir con texto normal en la
  misma línea. Los apartados de primer nivel se reconocen por el índice del capítulo (en el cuerpo no se distinguen
  de los demás: la numeración se reinicia dentro de cada uno).
- Texto: Arial normal. Las viñetas son un «•» en Symbol, o «- », y se escriben «– ». El número de página (y < 60) se
  descarta. Los párrafos se separan por un hueco de unos 41 pt (dentro del párrafo, 21 pt).
Medidas: cada apartado numerado con texto es una medida, salvo los «Introducció» y los apartados contenedor (menos de
150 caracteres y con apartados hijos). El texto del capítulo I (introducción) es la presentación; el texto de los
«Introducció» y el que precede al primer apartado de un capítulo van como introducción de la sección. Bloque =
capítulo II a XII; sección = apartado de primer nivel del índice (o el propio capítulo si el índice no los marca).
Las tablas del PDF (por ejemplo la del Pacto Fiscal) se leen como líneas sueltas dentro del texto.

Uso: python scripts/programas/extract_ciu_2000.py <pdf> <salida.json> [--depurar <volcado.txt>] [--secciones]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import difflib
import json
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fitz  # noqa: E402

from prog_lib import (  # noqa: E402
    COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias, frase_con, limpiar, titulo_y_texto, unir,
)

PAGINAS = 289
PRIMERA = 31
ULTIMA = 288
# Página donde empieza el cuerpo de cada capítulo (I a XIII).
CAPITULOS_PAGINAS = [31, 34, 58, 79, 124, 183, 223, 236, 241, 246, 266, 270, 285]
ROMANOS = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII']
HUECO_PARRAFO = 30
MAX_TITULO = 125
MIN_CONTENEDOR = 150
# Encabezado del cuerpo (normalizado) que abre una sección de primer nivel cuyo propio encabezado falta en el PDF.
EXTRA_PRIMER_NIVEL = {'un model educatiu propi': 'l ensenyament'}

RE_NUM = re.compile(r'^(\d+(?:\.\s?\d+)*)\.?\s+(\S.*)$')
RE_SOLO_NUM = re.compile(r'^(\d+(?:\.\s?\d+)*)\.?$')
RE_ROMANO = re.compile(r'^(XIII|XII|XI|X|IX|VIII|VII|VI|V|IV|III|II|I)\.\s*(.*)$')


def norm(texto):
    texto = unicodedata.normalize('NFD', texto.lower())
    texto = ''.join(c for c in texto if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9]+', ' ', texto).strip()


def filas_visuales(pagina, y_max=790):
    """Filas de una página: piezas a la misma altura ordenadas por x, sin el número de página."""
    piezas = []
    for b in pagina.get_text('dict')['blocks']:
        if b['type'] != 0:
            continue
        for l in b.get('lines', []):
            for s in l['spans']:
                if not s['text'].strip():
                    continue
                y = l['bbox'][1]
                if y < 60 or y > y_max:
                    continue
                piezas.append({'x': s['bbox'][0], 'y': y, 'texto': s['text'], 'fuente': s['font'], 'tam': s['size']})
    piezas.sort(key=lambda p: (round(p['y']), p['x']))
    filas = []
    for p in piezas:
        if filas and abs(p['y'] - filas[-1]['y']) < 4:
            filas[-1]['piezas'].append(p)
        else:
            filas.append({'y': p['y'], 'piezas': [p]})
    resultado = []
    for f in filas:
        f['piezas'].sort(key=lambda p: p['x'])
        vineta = f['piezas'][0]['fuente'].startswith('Symbol') and len(f['piezas']) > 1
        resto = f['piezas'][1:] if vineta else f['piezas']

        def unir_piezas(lista):
            texto = ''
            for p in lista:
                t = p['texto']
                if not texto:
                    texto = t
                elif texto[-1].isspace() or t[:1].isspace() or t[:1] in ',.;:?!)]»”' or texto[-1] in '([«“-–—':
                    texto += t
                else:
                    texto += ' ' + t
            return limpiar(texto)

        k = 0
        while k < len(resto) and 'Bold' in resto[k]['fuente']:
            k += 1
        negrita = unir_piezas(resto[:k])
        normal = unir_piezas(resto[k:])
        texto = limpiar(f'{negrita} {normal}'.strip())
        if not texto:
            continue
        if not vineta and texto.startswith(('• ', '- ', '– ')) and not negrita:
            vineta, texto, normal = True, texto[2:].strip(), normal[2:].strip()
        resultado.append({'x': resto[0]['x'], 'y': f['y'], 'texto': texto, 'negrita': negrita, 'normal': normal,
                          'vineta': vineta, 'tam': max(p['tam'] for p in resto)})
    return resultado


def es_cabecera(f):
    """¿La fila abre un apartado numerado? (negrita al principio, x a la izquierda)."""
    b = f['negrita']
    return bool(b) and f['x'] < 125 and bool(RE_NUM.match(b) or RE_SOLO_NUM.match(b))


def indice_primer_nivel(doc):
    """Apartados de primer nivel de cada capítulo, leídos de sus páginas de índice (páginas 4 a 30)."""
    resultado = {k: [] for k in range(len(ROMANOS))}
    capitulo = None
    for numero in range(4, PRIMERA):
        filas = filas_visuales(doc[numero - 1])
        i = 0
        while i < len(filas):
            f = filas[i]
            m = RE_ROMANO.match(f['negrita']) if f['negrita'] else None
            if m and f['x'] < 260:
                capitulo = ROMANOS.index(m.group(1))
            elif capitulo is not None and es_cabecera(f) and not f['normal'] and f['tam'] < 13:
                partes = [f['negrita']]
                while i + 1 < len(filas) and filas[i + 1]['negrita'] and not filas[i + 1]['normal'] \
                        and not es_cabecera(filas[i + 1]) and not RE_ROMANO.match(filas[i + 1]['negrita']) \
                        and filas[i + 1]['y'] - filas[i]['y'] < 24 and filas[i + 1]['tam'] < 13:
                    i += 1
                    partes.append(filas[i]['negrita'])
                texto = unir(partes)
                m2 = RE_NUM.match(texto)
                if m2:
                    resultado[capitulo].append((m2.group(1).replace(' ', '').rstrip('.'), m2.group(2).strip()))
            i += 1
    return resultado


def tokens(doc, primer=None):
    """Flujo ('cap'|'cabecera', pagina, numero, titulo) y ('p', pagina, texto)."""
    salida = []
    for numero in range(PRIMERA, ULTIMA + 1):
        filas = filas_visuales(doc[numero - 1])
        i = 0
        anterior = None
        while i < len(filas):
            f = filas[i]
            m_rom = RE_ROMANO.match(f['negrita']) if f['negrita'] else None
            if m_rom and numero in CAPITULOS_PAGINAS and f['x'] < 125 and f['tam'] < 13 \
                    and ROMANOS.index(m_rom.group(1)) == CAPITULOS_PAGINAS.index(numero):
                partes = [f['negrita']]
                while i + 1 < len(filas) and filas[i + 1]['negrita'] and not filas[i + 1]['normal'] \
                        and filas[i + 1]['y'] - filas[i]['y'] < 24 and not es_cabecera(filas[i + 1]):
                    i += 1
                    partes.append(filas[i]['negrita'])
                salida.append(('cap', numero, None, unir(partes)))
                anterior = None
                i += 1
                continue
            if es_cabecera(f):
                partes = [f['negrita']]
                resto = f['normal']
                if not resto:
                    while i + 1 < len(filas) and filas[i + 1]['negrita'] and not es_cabecera(filas[i + 1]) \
                            and not RE_ROMANO.match(filas[i + 1]['negrita']) and filas[i + 1]['y'] - filas[i]['y'] < 24 \
                            and filas[i + 1]['x'] < 170 and not filas[i + 1]['vineta']:
                        i += 1
                        partes.append(filas[i]['negrita'])
                        if filas[i]['normal']:
                            resto = filas[i]['normal']
                            break
                texto = unir(partes)
                m = RE_NUM.match(texto)
                if m:
                    salida.append(('cabecera', numero, m.group(1).replace(' ', '').rstrip('.'), m.group(2).strip()))
                else:
                    sm = RE_SOLO_NUM.match(texto)
                    salida.append(('cabecera', numero, sm.group(1).replace(' ', '').rstrip('.'), ''))
                if resto:
                    salida.append(('p', numero, [resto], False))
                    anterior = f
                else:
                    anterior = None
                i += 1
                continue
            capitulo = max(k for k, p in enumerate(CAPITULOS_PAGINAS) if p <= numero)
            titulos_primer = [norm(t)[:30] for _, t in (primer or {}).get(capitulo, [])]
            if f['negrita'] and not f['normal'] and f['x'] < 125 and len(f['negrita']) < 110 and (
                    (f['negrita'].isupper() and len(f['negrita']) < 60 and anterior is None)
                    or (capitulo == 12 and norm(f['negrita'])[:30] in titulos_primer)):
                partes = [f['negrita']]
                while i + 1 < len(filas) and filas[i + 1]['negrita'] and not filas[i + 1]['normal'] \
                        and filas[i + 1]['y'] - filas[i]['y'] < 24 and filas[i + 1]['x'] < 125 \
                        and not es_cabecera(filas[i + 1]):
                    i += 1
                    partes.append(filas[i]['negrita'])
                salida.append(('cabecera', numero, None, unir(partes)))
                anterior = None
                i += 1
                continue
            nueva = anterior is None or f['vineta'] or f['y'] - anterior['y'] >= HUECO_PARRAFO
            if nueva:
                salida.append(('p', numero, [f['texto']], f['vineta']))
            else:
                salida[-1][2].append(f['texto'])
            anterior = f
            i += 1
    resultado = []
    for tk in salida:
        if tk[0] == 'p':
            texto = unir(tk[2])
            resultado.append(('p', tk[1], ('– ' if tk[3] else '') + texto))
        else:
            resultado.append((tk[0], tk[1], tk[2], limpiar(tk[3])))
    return resultado


def unidades(tk):
    """Agrupa: [{'tipo': 'cap'|'cabecera'|'previo', 'numero', 'titulo', 'pagina', 'textos'}]."""
    resultado = []
    for t in tk:
        if t[0] in ('cap', 'cabecera'):
            resultado.append({'tipo': t[0], 'numero': t[2], 'titulo': t[3], 'pagina': t[1], 'textos': []})
        else:
            if not resultado:
                resultado.append({'tipo': 'previo', 'numero': None, 'titulo': '', 'pagina': t[1], 'textos': []})
            resultado[-1]['textos'].append(t[2])
    return resultado


# ---------------------------------------------------------------------------------------------------------
# Estructura y clasificación
# ---------------------------------------------------------------------------------------------------------

TITULOS_BLOQUE = [
    'Model d’Estat i enfortiment de l’Estat de les autonomies',
    'Ocupació de qualitat per a tothom. Cap a la plena ocupació',
    'L’Estat del benestar. Polítiques socials transversals i de solidaritat',
    'Polítiques de futur per a una societat sostenible i amb qualitat de vida',
    'Consolidar el creixement econòmic',
    'Infraestructures per al segle que comença',
    'Les administracions públiques',
    'Interior: una política d’interior al servei de les persones',
    'Per a la millora de la justícia',
    'Política de seguretat i defensa',
    'Catalunya a Europa i al món',
    'Enfortiment de la democràcia parlamentària i de l’ètica de la vida política',
]

# Categoría por defecto de cada capítulo (II a XIII), la de una sección (regex sobre su título) y la de una medida
# (regex sobre su título). Se aplica la primera que coincide: medida, sección, capítulo.
CATEGORIA_CAPITULO = ['territorio', 'empleo', 'social', 'social', 'empleo', 'infraestructuras', 'administracion',
                      'seguridad', 'justicia', 'defensa', 'exterior', 'democracia']
CATEGORIA_SECCION = {
    2: [(r'formaci', 'educacion')],
    3: [(r'fam[ií]lia', 'familia'), (r'habitatge', 'vivienda'), (r'sanitat', 'sanidad'), (r'immigraci', 'inmigracion')],
    4: [(r'informaci|audiovisual', 'innovacion'), (r'sostenibilitat', 'energia'), (r'ensenyament|universitats', 'educacion'),
        (r'cultura', 'identidad'), (r'joventut|esport|societat civil', 'social')],
    5: [(r'agricultura', 'rural'), (r'ind[uú]stria', 'innovacion'), (r'consum', 'social')],
    6: [(r'cablejament', 'innovacion')],
    8: [(r'cooperaci', 'exterior'), (r'asil|estrangeria', 'inmigracion')],
    9: [(r'inf[aà]ncia', 'familia')],
}
CATEGORIA_MEDIDA = [
    (1, r'Pacte Fiscal|Ag[eè]ncia Tribut', 'fiscalidad'),
    (1, r'Senat|Tribunal Constitucional|Llei Electoral', 'democracia'),
    (1, r'policial', 'seguridad'),
    (1, r'presència exterior', 'exterior'),
    (1, r'plurinacionalitat|llengua|cultura', 'identidad'),
    (4, r'recerca|innovació|transferència tecnològica', 'innovacion'),
    (4, r'habitatge', 'vivienda'),
    (4, r'mili', 'defensa'),
    (4, r'Treball jove|Treball', 'empleo'),
    (5, r'energia', 'energia'),
]


def categoria_de(capitulo, seccion, titulo):
    for c, patron, cat in CATEGORIA_MEDIDA:
        if c == capitulo and re.search(patron, titulo, re.I):
            return cat
    for patron, cat in CATEGORIA_SECCION.get(capitulo, []):
        if re.search(patron, seccion, re.I):
            return cat
    return CATEGORIA_CAPITULO[capitulo - 1]


def titulo_frase(texto):
    texto = limpiar(texto).strip().rstrip('.:').strip()
    if texto.isupper():
        texto = texto.lower()
        for mal, bien in (('catalunya', 'Catalunya'), ('europa', 'Europa'), ('estat', 'Estat'), ('espanya', 'Espanya'),
                          ('generalitat', 'Generalitat'), ('mediterrània', 'Mediterrània')):
            texto = re.sub(r'\b%s\b' % mal, bien, texto)
    return texto[:1].upper() + texto[1:]


def extraer(doc):
    """Devuelve (presentación, secciones, medidas crudas)."""
    primer = indice_primer_nivel(doc)
    todas = unidades(tokens(doc, primer))
    presentacion = ''
    capitulo = None                 # índice 1..12 (capítulos II a XIII)
    secciones = []                  # {'bloque', 'numero', 'titulo', 'pagina', 'intro': [], 'propio': [], 'medidas': []}
    actual = None
    candidatas = []

    def cerrar_capitulo():
        pass

    for u in todas:
        tipo, titulo, numero = u['tipo'], u['titulo'], u['numero']
        texto = '\n\n'.join(u['textos']).strip()
        if tipo == 'cap':
            m = RE_ROMANO.match(titulo)
            indice = ROMANOS.index(m.group(1))
            if indice == 0:
                capitulo = 0
                presentacion = texto
                continue
            capitulo = indice
            lista = primer[indice] or [('1', TITULOS_BLOQUE[indice - 1])]
            for k, (n, t) in enumerate(lista, 1):
                secciones.append({'bloque': capitulo, 'numero': n, 'titulo': t, 'pagina': u['pagina'],
                                  'intro': [], 'propio': [], 'medidas': [], 'usada': False,
                                  'indice_propio': bool(primer[indice])})
            actual = next(s for s in secciones if s['bloque'] == capitulo)
            if texto:
                actual['intro'].append(texto)
            continue
        if capitulo == 0:
            if texto:
                presentacion += ('\n\n' if presentacion else '') + texto
            continue
        if tipo == 'previo':
            if texto:
                actual['intro'].append(texto)
            continue
        propias = [s for s in secciones if s['bloque'] == capitulo]
        n_titulo = norm(titulo)
        # Introducción
        if n_titulo.startswith('introduccio'):
            if texto:
                actual['intro'].append(texto)
            continue
        # ¿Es un apartado de primer nivel del índice del capítulo?
        coincide = next((s for s in propias if not s['usada'] and norm(s['titulo'])[:30] == n_titulo[:30]), None)
        if not coincide:
            # Títulos algo distintos en el índice y en el cuerpo («Foment»/«Fomentar», «a la»/«de la»): mismo número y
            # texto parecido; o un encabezado de primer nivel que falta en el cuerpo (EXTRA_PRIMER_NIVEL).
            clave = EXTRA_PRIMER_NIVEL.get(n_titulo)
            coincide = next((s for s in propias if not s['usada'] and (
                (clave and norm(s['titulo']).startswith(clave))
                or (numero == s['numero'] and difflib.SequenceMatcher(None, norm(s['titulo'])[:50], n_titulo[:50]).ratio() >= 0.7))), None)
            if coincide and clave:
                # El encabezado que falta no aporta texto; el apartado actual es el primero de la sección.
                coincide['usada'] = True
                actual = coincide
                actual['medidas'].append({'numero': numero, 'titulo': titulo, 'texto': texto, 'pagina': u['pagina']})
                continue
        if coincide and propias[0]['indice_propio']:
            coincide['usada'] = True
            actual = coincide
            if texto:
                actual['propio'].append((u['pagina'], texto))
            continue
        if not titulo:
            if texto:
                actual['intro'].append(texto)
            continue
        actual['medidas'].append({'numero': numero, 'titulo': titulo, 'texto': texto, 'pagina': u['pagina']})
    return presentacion, secciones


def medidas_de(secciones):
    """Secciones y medidas finales: [(seccion, [medida cruda])], con las secciones vacías fusionadas o eliminadas."""
    resultado = []
    sobrante = []                     # introducciones de secciones sin medidas, para la siguiente
    for s in secciones:
        candidatas = s['medidas']
        crudas = []
        for k, c in enumerate(candidatas):
            siguiente = candidatas[k + 1] if k + 1 < len(candidatas) else None
            tiene_hijos = bool(siguiente) and bool(c['numero']) and (siguiente['numero'] or '').startswith(c['numero'] + '.')
            if not c['texto'] or (tiene_hijos and len(c['texto']) < MIN_CONTENEDOR):
                continue
            crudas.append(c)
        propio = [t for _, t in s['propio']]
        if crudas:
            intro = s['intro'] + propio
        elif propio:
            pagina = s['propio'][0][0]
            crudas = [{'numero': None, 'titulo': s['titulo'], 'texto': '\n\n'.join(propio), 'pagina': pagina}]
            intro = s['intro']
        else:
            sobrante += s['intro']
            continue
        resultado.append((s, sobrante + intro, crudas))
        sobrante = []
    return resultado


NOTA = 'ciu2000'

CFG = {
    'id': 'ciu', 'partido': 'Convergència i Unió', 'siglas': 'CiU', 'comunidad': 'Cataluña',
    'resultados': ['ciu'], 'color': '#1b4f9c', 'colorClaro': '#c9d8ef',
    'programa': 'Programa electoral 2000',
    'subtitulo': 'Programa electoral de CiU para las elecciones generales del 12 de marzo de 2000',
    'elecciones': 'Elecciones generales · 12 de marzo de 2000',
    'pdf': '/programas/ciu-programa-12m-2000.pdf',
    'fuentePdf': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/ciu2000.pdf',
    'fechaPdf': '2000-02-16',
    'paginas': PAGINAS, 'unidadMedida': 'apartado', 'unidadMedidas': 'apartados',
    'presentacion_titulo': 'Introducció',
    'observaciones': [
        'El PDF procede del archivo de programas electorales de la Biblioteca de la Generalitat Valenciana (portada del '
        'programa en la página 2: «Barcelona, 8 de febrer de 2000»; la fecha del archivo es la de creación del PDF). '
        'Está escrito en catalán y no tiene traducción al castellano.',
        'El programa no numera propuestas y se presenta en trece capítulos. Se recoge como medida cada apartado numerado con '
        'texto (con su título en negrita), y como medida de una sección sin apartados, el texto de la propia sección. '
        'Los apartados «Introducció» y el texto que precede a los apartados de una sección van como introducción de la '
        'sección. El capítulo I (introducción) es la presentación. Los bloques son los capítulos II a XIII y las '
        'secciones, los apartados de primer nivel del índice de cada capítulo.',
        'Las tablas del PDF (por ejemplo, el reparto de impuestos del Pacto Fiscal) se leen como líneas sueltas dentro del '
        'texto. Los dos últimos folios del archivo son publicidad de la Biblioteca y no cuentan.',
    ],
    'cifras': [
        {'valor': '75 %', 'unidad': 'de la base reguladora', 'texto': 'Pensions de viduïtat: del 45 % al 75 % de la base reguladora',
         'contexto': 'passar de l’actual prestació, equivalent al 45% de la base reguladora, a una altra equivalent al 75%'},
        {'valor': '50 %', 'unidad': 'de la base reguladora', 'texto': 'Pensions d’orfenesa: del 20 % al 50 % de la base reguladora',
         'contexto': 'des de l’actual 20% de la base reguladora fins al 50%'},
        {'valor': '80 %', 'unidad': 'de la cotització', 'texto': 'Bonificació de fins a un 80 % de la cotització per ajornar la jubilació',
         'contexto': 'establirem una bonificació de fins a un 80% de la cotització'},
        {'valor': '1.000 places', 'unidad': 'de jutges i magistrats', 'texto': 'Crear 1.000 places de jutges i magistrats en 5 anys',
         'contexto': 'Promourem la creació de 1000 places de jutges i magistrats'},
        {'valor': '3.000 ptes', 'unidad': 'al mes', 'texto': 'Tarifa plana d’Internet de 3.000 pessetes al mes com a màxim',
         'contexto': 'Caldrà situar la tarifa plana en un màxim de 3.000 pessetes al mes'},
        {'valor': '0,7 %', 'unidad': 'del PNB', 'texto': 'Destinar el 0,7 % del PNB a l’Ajut Oficial al Desenvolupament',
         'contexto': 'de destinar el 0,7% del PNB a l’Ajut Oficial al Desenvolupament'},
        {'valor': '3 %', 'unidad': 'dels llocs del sector públic', 'texto': 'Ocupació de persones amb discapacitat al sector públic',
         'contexto': 'per a aquest col·lectiu del 3%'},
        {'valor': '60 %', 'unidad': 'del PIB', 'texto': 'Endeutament públic per sota del 60 % del PIB',
         'contexto': 'Reduir l’endeutament públic per sota del 60% del PIB'},
        {'valor': '10 %', 'unidad': 'anual', 'texto': 'Inversió pública creixent a un ritme del 10 % anual',
         'contexto': 'Incrementar la inversió pública a un ritme del 10% anual'},
        {'valor': '7 %', 'unidad': 'd’IVA', 'texto': 'IVA de la plaça d’aparcament del 16 % al 7 %',
         'contexto': 'Es reduirà, del 16% al 7%, l’IVA que grava l’adquisició de la plaça d’aparcament'},
        {'valor': '35 %', 'unidad': 'de deducció', 'texto': 'Deducció pels donatius a entitats no lucratives del 20 % al 35 %',
         'contexto': 'Elevar des del 20% al 35% el percentatge de deducció pels donatius'},
        {'valor': '75 %', 'unidad': 'del SMI', 'texto': 'Subsidi per als aturats de llarga durada equivalent al 75 % del SMI',
         'contexto': 'un subsidi equivalent al 75% del SMI'},
        {'valor': '100.000 ptes', 'unidad': 'de deducció per família', 'texto': 'Deducció de 100.000 pessetes per a determinades famílies',
         'contexto': 'S’establirà una deducció de 100.000 pessetes per a les famílies'},
        {'valor': '250.000 milions', 'unidad': 'de ptes l’any', 'texto': 'Inversió anual del sector energètic en renovació d’infraestructures',
         'contexto': 'inverteixi anualment un mínim de 250.000 milions de pessetes'},
        {'valor': '10 ptes/km', 'unidad': 'de peatge', 'texto': 'Tarifes de peatge de 10 pessetes per quilòmetre',
         'contexto': 'tarifes de 10 pessetes/km'},
        {'valor': '8 anys', 'unidad': 'd’edat dels adoptats', 'texto': 'Elevar del 6 als 8 anys el límit d’edat per a la suspensió del contracte per adopció',
         'contexto': 'Elevarem des del 6 fins als 8 anys el límit d’edat'},
    ],
    'cifras_medida': [
        'Controlar la inflació en taxes a l’entorn del 2%',
        'que passi de l’actual prestació, equivalent al 45% de la base reguladora',
        'Afavorirem l’ajornament voluntari de la jubilació, bonificant fins a un 80%',
    ],
    'plazos': [
        {'prueba': 'al llarg de la propera legislatura, promourem una profunda reforma', 'plazo': 'Próxima legislatura',
         'texto': 'Al llarg de la propera legislatura, promourem una profunda reforma per afavorir els treballadors autònoms'},
        {'prueba': 'en el termini de temps més breu possible, per tal de crear un nou organisme', 'plazo': 'Lo antes posible',
         'texto': 'Traspàs dels òrgans de prevenció de riscos laborals en el termini de temps més breu possible'},
        {'prueba': 'En els propers quatre anys, s’incrementarà el volum de recursos', 'plazo': 'Cuatro años',
         'texto': 'En els propers quatre anys, s’incrementarà el volum de recursos del Fons de Reserva per a les Pensions'},
        {'prueba': 'En els propers quatre anys, des de Convergència i Unió treballarem per:', 'plazo': 'Cuatro años',
         'texto': 'En els propers quatre anys, impuls a vies alternatives de protecció social complementàries'},
        {'prueba': 'En els propers anys, Convergència i Unió impulsarà la revisió del Pacte de Toledo', 'plazo': 'Próximos años',
         'texto': 'En els propers anys, impulsarem la revisió del Pacte de Toledo'},
        {'prueba': 'plantejarà en aquesta legislatura la formulació d’un nou Pla de l’Habitatge 2002-2005', 'plazo': 'Próxima legislatura',
         'texto': 'Formular en aquesta legislatura un nou Pla de l’Habitatge 2002-2005'},
        {'prueba': 'En els propers quatre anys, amb l’impuls de Convergència i Unió', 'plazo': 'Cuatro años',
         'texto': 'En els propers quatre anys, potenciar la prevenció de la malaltia i la promoció de la salut'},
        {'prueba': 'durant la propera legislatura, serà apropar la informàtica', 'plazo': 'Próxima legislatura',
         'texto': 'Apropar la informàtica i els audiovisuals a tots els ciutadans durant la propera legislatura'},
        {'prueba': 'pla de transports i de desenvolupament ferroviari a mitjà termini', 'plazo': 'Medio plazo',
         'texto': 'Impulsarem un pla de transports i de desenvolupament ferroviari a mitjà termini'},
        {'prueba': 'En la propera legislatura convindrà revisar en profunditat la legislació', 'plazo': 'Próxima legislatura',
         'texto': 'En la propera legislatura, revisar la legislació per atorgar una nova funció social a les ETT'},
        {'prueba': 'al llarg de la propera legislatura, des de Convergència i Unió impulsarem les actuacions següents', 'plazo': 'Próxima legislatura',
         'texto': 'Al llarg de la propera legislatura, impulsarem actuacions de millora de la fiscalitat agrària'},
        {'prueba': 'eliminar el dèficit l’any 2002', 'plazo': 'En 2002',
         'texto': 'Sanejar les finances públiques per eliminar el dèficit l’any 2002'},
        {'prueba': 'implantar l’euro l’any 2002', 'plazo': 'En 2002',
         'texto': 'Deduccions per a les petites empreses per implantar l’euro l’any 2002'},
        {'prueba': 'posada en marxa del TGV, frontera francesa –Barcelona– Madrid, l’any 2004 sense retards', 'plazo': 'En 2004',
         'texto': 'Garantirem la posada en marxa del TGV l’any 2004 sense retards'},
        {'prueba': 'Durant aquesta legislatura cal assegurar i tancar les aportacions de l’Estat', 'plazo': 'Próxima legislatura',
         'texto': 'Durant aquesta legislatura cal assegurar les aportacions de l’Estat als projectes de transport públic'},
        {'prueba': 'en els propers 5 anys (per apropar-nos a la mitjana europea)', 'plazo': 'Cinco años',
         'texto': 'Crear 1000 places de jutges i magistrats en els propers 5 anys'},
        {'prueba': 'en el termini més curt, amb una dotació financera', 'plazo': 'Lo antes posible',
         'texto': 'Que el Govern posi tots els mitjans per establir el Tribunal Penal Internacional en el termini més curt'},
        {'prueba': 'caldria que en l’any 2004 es destinés el 0,5% del PNB', 'plazo': 'En 2004',
         'texto': 'Que l’any 2004 es destini el 0,5 % del PNB a programes de l’AOD'},
    ],
    'ordenPlazos': ['Lo antes posible', 'Próximos años', 'Cuatro años', 'Próxima legislatura', 'Cinco años', 'Medio plazo',
                    'En 2002', 'En 2004'],
    'deroga': {
        'tot derogant la Llei General de Defensa dels consumidors i usuaris del 1984':
            'Llei General de Defensa dels consumidors i usuaris (1984)',
    },
}

PAGINAS_BLOQUE = CAPITULOS_PAGINAS[1:]


def titulo_de(c):
    titulo = titulo_frase(c['titulo'])
    return titulo


def crear_programa(doc):
    presentacion, secciones = extraer(doc)
    finales = medidas_de(secciones)
    bloques = [{'id': k, 'titulo': TITULOS_BLOQUE[k - 1], 'lema': '', 'cita': '', 'intro': '', 'pagina': PAGINAS_BLOQUE[k - 1]}
               for k in range(1, len(TITULOS_BLOQUE) + 1)]
    lista, medidas = [], []
    contador = {}
    for s, intro, crudas in finales:
        b = s['bloque']
        contador[b] = contador.get(b, 0) + 1
        sid = f'{b}.{contador[b]}'
        lista.append({'id': sid, 'bloque': b, 'titulo': titulo_frase(s['titulo']), 'tituloFrase': titulo_frase(s['titulo']),
                      'intro': '\n\n'.join(intro), 'pagina': crudas[0]['pagina'], 'subapartados': []})
        for c in crudas:
            titulo = titulo_frase(c['titulo'])
            texto = c['texto']
            if len(titulo) > MAX_TITULO:
                texto = (titulo + '\n\n' + texto).strip()
                titulo = titulo[:MAX_TITULO - 1].rsplit(' ', 1)[0].rstrip(' ,;:') + '…'
            completo = f'{titulo}. {texto}'
            medidas.append({
                'n': len(medidas) + 1, 'bloque': b, 'seccion': sid, 'subapartado': None, 'pagina': c['pagina'],
                'titulo': titulo, 'tituloFrase': titulo, 'texto': texto, 'oculta': False,
                'categoria': categoria_de(b, s['titulo'], titulo),
                'colectivos': coincidencias(completo, COLECTIVOS), 'palancas': coincidencias(completo, PALANCAS),
                'territorios': coincidencias(completo, TERRITORIOS), 'cifras': [], 'plazo': None, 'deroga': None,
                '_completo': completo,
            })

    def buscar(prueba):
        halladas = [m for m in medidas if prueba in m['_completo']]
        assert len(halladas) == 1, f'«{prueba}» está en {len(halladas)} medidas'
        return halladas[0]

    cifras, plazos = [], []
    for cifra in CFG['cifras']:
        m = buscar(cifra['contexto'])
        c = frase_con(m['_completo'], cifra['contexto'])
        if c not in m['cifras']:
            m['cifras'].append(c)
        cifras.append({**cifra, 'medida': m['n']})
    for prueba in CFG['cifras_medida']:
        m = buscar(prueba)
        c = frase_con(m['_completo'], prueba)
        if c not in m['cifras']:
            m['cifras'].append(c)
    for plazo in CFG['plazos']:
        m = buscar(plazo['prueba'])
        assert not m['plazo'], f"La medida {m['n']} tiene dos plazos"
        m['plazo'] = plazo['plazo']
        plazos.append({'plazo': plazo['plazo'], 'texto': plazo['texto'], 'medida': m['n']})
    for prueba, ley in CFG['deroga'].items():
        m = buscar(prueba)
        assert 'derog' in m['_completo'].lower(), f"La medida {m['n']} no dice «derog»"
        m['deroga'] = ley
    for m in medidas:
        del m['_completo']

    vacios = [b['id'] for b in bloques if not any(m['bloque'] == b['id'] for m in medidas)]
    assert not vacios, f'Bloques sin medidas: {vacios}'
    programa = {
        'id': CFG['id'], 'partido': CFG['partido'], 'siglas': CFG['siglas'], 'comunidad': CFG['comunidad'],
        'resultados': CFG['resultados'], 'color': CFG['color'], 'colorClaro': CFG['colorClaro'], 'vacio': False,
        'programa': CFG['programa'], 'subtitulo': CFG['subtitulo'], 'elecciones': CFG['elecciones'],
        'pdf': CFG['pdf'], 'fuentePdf': CFG['fuentePdf'], 'paginas': CFG['paginas'], 'fechaPdf': CFG['fechaPdf'],
        'unidadMedida': CFG['unidadMedida'], 'unidadMedidas': CFG['unidadMedidas'],
        'observaciones': CFG['observaciones'],
        'presentacion': {'titulo': CFG['presentacion_titulo'], 'texto': presentacion},
        'cifras': cifras, 'plazos': plazos,
        'ordenPlazos': [p for p in CFG['ordenPlazos'] if any(x['plazo'] == p for x in plazos)],
        'verbos': [], 'bloques': bloques, 'secciones': lista, 'medidas': medidas,
    }
    return programa


def main(argv=None):
    args = argv if argv is not None else sys.argv[1:]
    doc = fitz.open(args[0])
    assert len(doc) == PAGINAS, f'Esperadas {PAGINAS} páginas, hay {len(doc)}'
    programa = crear_programa(doc)
    with open(args[1], 'w', encoding='utf-8', newline='\n') as salida:
        json.dump(programa, salida, ensure_ascii=False, indent=1)
        salida.write('\n')
    if '--depurar' in args:
        with open(args[args.index('--depurar') + 1], 'w', encoding='utf-8', newline='\n') as volcado:
            volcado.write(f"PRESENTACIÓN\n{programa['presentacion']['texto']}\n")
            for b in programa['bloques']:
                volcado.write(f"\n######## BLOQUE {b['id']} {b['titulo']}\n")
                for sec in (x for x in programa['secciones'] if x['bloque'] == b['id']):
                    volcado.write(f"\n==== SECCIÓN {sec['id']} {sec['titulo']}\n")
                    if sec['intro']:
                        volcado.write(f"[INTRO]\n{sec['intro']}\n")
                    for m in (m for m in programa['medidas'] if m['seccion'] == sec['id']):
                        volcado.write(f"#{m['n']} p{m['pagina']} [{m['categoria']}] {m['titulo']}\n{m['texto']}\n")
    print(f"{len(programa['medidas'])} medidas, {len(programa['bloques'])} bloques, {len(programa['secciones'])} secciones")


if __name__ == '__main__':
    main()
