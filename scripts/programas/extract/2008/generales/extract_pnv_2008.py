"""Extrae el Programa marco de EAJ-PNV para las generales del 9 de marzo de 2008 (43 páginas).

El PDF (InDesign, 17-19 de febrero de 2008) tiene portada y contraportada sin texto, un índice en las páginas 3 y 4 y
siete capítulos. Tipografía (todo Arial):
- Capítulo: negrita de 15,6 pt, en mayúsculas, a veces en varias líneas. El capítulo 6 no tiene título en el cuerpo.
- Apartado (un número del índice, «1.1.», «1.2.»…): negrita de 12,7 pt. El apartado 5.9 está en cuerpo normal.
- Texto: Arial de 10 pt; cada bloque de PyMuPDF es un párrafo. Las viñetas son Symbol o un guion.
- Pie de página: «––––– N» o «N –––––» (se descarta).
El programa no numera propuestas: cada uno de los 43 apartados del índice es una medida (unidad «apartado»), en orden.
Los subtítulos en negrita menores (Jubilación, Prejubilación…) quedan dentro del texto de su apartado.

Uso: python scripts/programas/extract_pnv_2008.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from prog_lib import ejecutar  # noqa: E402

INDICE = [
    (1, 'El conflicto político vasco'),
    (1, 'La imperiosa necesidad de abordar su solución'),
    (1, 'El diálogo y el acuerdo como vías hacia la normalización política'),
    (1, 'Es democráticamente inadmisible atribuir sólo a ETA la facultad de desencadenar procesos de normalización política'),
    (1, 'El pleno desarrollo de todas las opciones políticas como marco para la normalización política vasca'),
    (1, 'Normalización política y pacificación'),
    (2, 'Restauración de la calidad democrática'),
    (2, 'Adecuación de la Justicia a un Estado definido como autonómico'),
    (3, 'El Estado de las Autonomías en crisis'),
    (3, 'Defensa de nuestras competencias. El papel de Galeuscat'),
    (3, 'El caso del Tribunal Constitucional'),
    (3, 'El Senado'),
    (3, 'Europa'),
    (3, 'Una urgente necesidad: la defensa del Concierto Económico'),
    (4, 'Diagnóstico de la situación económica'),
    (4, 'Las claves de la política económica'),
    (4, 'Inversión del Estado en Euskadi'),
    (5, 'Políticas de empleo'),
    (5, 'Medidas para el fomento del empleo'),
    (5, 'Medidas específicas para el fomento del empleo juvenil'),
    (5, 'Algunos problemas vinculados al empleo'),
    (5, 'Marco autónomo de relaciones laborales'),
    (5, 'Perspectiva competencial en materia laboral'),
    (5, 'La negociación colectiva propia como expresión del marco autónomo'),
    (5, 'Propuestas electorales en el ámbito de la Seguridad Social'),
    (5, 'Reivindicación de la competencia sobre la gestión del régimen económico de la Seguridad Social'),
    (6, 'Fórmulas para la consolidación del Estado social'),
    (6, 'El fenómeno de la dependencia'),
    (6, 'Propuestas concretas en la lucha contra la dependencia'),
    (6, 'Exclusión social'),
    (6, 'Minusvalías'),
    (6, 'Protección de la familia'),
    (6, 'Políticas de protección de las personas mayores'),
    (7, 'Infraestructuras y transporte'),
    (7, 'Vivienda'),
    (7, 'Energía'),
    (7, 'Industria'),
    (7, 'Uso y gestión del suelo'),
    (7, 'Gestión de residuos'),
    (7, 'Preservación de espacios y gestión de recursos naturales'),
    (7, 'Educación y responsabilidad medioambiental'),
    (7, 'Directivas europeas: alcance y contenidos'),
    (7, 'Compromisos y protocolos internacionales'),
]

# Comienzo de cada título tal como está en el cuerpo (a veces difiere del índice), en el mismo orden.
CLAVES = [
    'El conflicto político vasco', 'La imperiosa e inaplazable', 'Hacia la normalización política vasca mediante',
    'No es democráticamente admisible', 'La normalización política vasca pasa por', 'Normalización política y pacificación',
    'Restauración de la calidad', 'Adecuación de la Justicia', 'El estado de las autonomías en crisis',
    'Defensa de nuestras competencias', 'El caso del Tribunal', 'El Senado', 'Europa', 'Una urgente necesidad',
    'Diagnóstico de la situación', 'Las claves de la política', 'Inversión del Estado', 'Políticas de empleo',
    'Medidas de actuación económica', 'Medidas específicas', 'Algunos problemas', 'Marco autónomo',
    'Perspectiva competencial', 'La negociación colectiva', 'Propuestas electorales', 'Reivindicación de la competencia',
    'Fórmulas para', 'El fenómeno de la dependencia', 'Propuestas concretas', 'Exclusión social', 'Minusvalías',
    'Protección a la familia', 'Políticas de futuro', 'Infraestructuras y transporte', 'Vivienda', 'Energía', 'Industria',
    'Uso y gestión', 'Gestión de Residuos', 'Preservación', 'Educación y responsabi', 'Directivas europeas',
    'Compromisos y protocolos',
]

CAPITULOS = [
    'Por un acuerdo sobre la normalización política de Euskadi con el gobierno que salga de las urnas',
    'Por un modelo de Estado respetuoso con la cultura de las garantías',
    'Por una reforma estructural del modelo de Estado',
    'Por una política económica volcada en la productividad y el pleno empleo',
    'Por unas políticas de empleo y Seguridad Social centradas en el ciudadano y en la búsqueda de la cohesión',
    'Por una política social basada en la solidaridad',
    'Por unas políticas medioambientales solidarias con las generaciones futuras',
]

# Categoría por apartado (código N.M del índice), cuando no es la del capítulo.
POR_CAPITULO = {1: 'territorio', 2: 'democracia', 3: 'territorio', 4: 'fiscalidad', 5: 'empleo', 6: 'social', 7: 'infraestructuras'}
POR_APARTADO = {
    '2.2': 'justicia', '3.5': 'exterior', '3.6': 'fiscalidad', '4.1': 'fiscalidad', '4.3': 'infraestructuras',
    '5.3': 'empleo', '5.8': 'social', '5.9': 'social', '6.3': 'social', '6.6': 'familia', '6.7': 'social',
    '7.2': 'vivienda', '7.3': 'energia', '7.4': 'innovacion', '7.5': 'vivienda', '7.6': 'energia', '7.7': 'energia',
    '7.8': 'educacion', '7.9': 'exterior', '7.10': 'exterior', '3.4': 'democracia', '3.3': 'democracia',
    '5.6': 'territorio', '5.7': 'territorio', '5.1': 'empleo', '6.1': 'social',
}


def norm(texto):
    texto = texto.replace('ﬁ ', 'fi').replace('ﬂ ', 'fl').replace('ﬁ', 'fi').replace('ﬂ', 'fl')
    return re.sub(r'[^a-z0-9áéíóúñü]', '', texto.lower())


def limpia(texto):
    texto = texto.replace('ﬁ ', 'fi').replace('ﬂ ', 'fl').replace('ﬁ', 'fi').replace('ﬂ', 'fl')
    texto = texto.replace('\u00ad', '').replace('\u00a0', ' ')
    return re.sub(r'[ \t]+', ' ', texto).strip()


def parrafos(doc):
    """Lista de (pagina, tipo, texto) con tipo 'capitulo', 'titulo' o 'p', de la página 5 a la 43."""
    salida = []
    for numero in range(5, len(doc) + 1):
        for b in doc[numero - 1].get_text('dict')['blocks']:
            lineas = []
            tamano = 0
            for l in b.get('lines', []):
                spans = sorted(l['spans'], key=lambda s: s['bbox'][0])
                lineas.append(''.join(s['text'] for s in spans))
                if spans:
                    tamano = max(tamano, max(s['size'] for s in spans if s['text'].strip()) if any(s['text'].strip() for s in spans) else 0)
            crudo = ' '.join(x.strip() for x in lineas)
            if not crudo.strip() or re.fullmatch(r'(?:–+ ?\d+|\d+ ?–+)', crudo.strip()):
                continue
            # Une palabras partidas con guion de final de línea.
            partes = []
            for x in lineas:
                x = x.strip()
                if partes and re.search(r'[a-záéíóúñ]-$', partes[-1]) and re.match(r'[a-záéíóúñ]', x):
                    partes[-1] = partes[-1][:-1] + x
                else:
                    partes.append(x)
            texto = limpia(' '.join(partes))
            texto = re.sub(r'^[•·\uf0b7]\s*', '– ', texto)
            tipo = 'capitulo' if tamano > 15 else 'titulo' if tamano > 12 else 'p'
            salida.append((numero, tipo, texto))
    return salida


def parse(doc):
    items = parrafos(doc)
    apartados = []
    puntos = []
    capitulo = 0
    esperado = 0
    # Fusión de capítulos en varias líneas (cada línea es un bloque o una sola).
    i = 0
    actual = None
    while i < len(items):
        pagina, tipo, texto = items[i]
        if tipo == 'capitulo':
            while i + 1 < len(items) and items[i + 1][1] == 'capitulo':
                i += 1
            capitulo += 1
            apartados.append({'titulo': CAPITULOS[capitulo - 1], 'pagina': pagina})
            actual = None
            i += 1
            continue
        if esperado < len(INDICE) and INDICE[esperado][0] in (capitulo, capitulo + 1):
            clave = norm(CLAVES[esperado])
            if not texto.startswith(('-', '–')) and norm(texto).startswith(clave) and (tipo == 'titulo' or len(texto) < 130) and (len(clave) > 12 or len(texto) < 60):
                j = i
                while j + 1 < len(items) and items[j + 1][1] == 'titulo':
                    j += 1
                if INDICE[esperado][0] == capitulo + 1:
                    # El capítulo 6 no tiene portadilla en el PDF: empieza directamente con su primer apartado.
                    capitulo += 1
                    apartados.append({'titulo': CAPITULOS[capitulo - 1], 'pagina': pagina})
                esperado += 1
                actual = {'apartado': capitulo, 'pagina': pagina, 'titulo': INDICE[esperado - 1][1], 'partes': []}
                puntos.append(actual)
                i = j + 1
                continue
        if actual is not None:
            actual['partes'].append(texto)
        elif tipo != 'titulo' or True:
            apartados[-1].setdefault('intro', []).append(texto)
        i += 1
    assert esperado == len(INDICE), f'Apartados encontrados: {esperado} de {len(INDICE)}'
    assert capitulo == len(CAPITULOS), f'Capítulos: {capitulo}'
    for p in puntos:
        p['texto'] = '\n\n'.join(t for t in p.pop('partes') if t.strip())
        assert p['texto'], f"Apartado vacío: {p['titulo']}"
    return apartados, puntos


def categorias():
    cats, exc = {}, {}
    n = 0
    contador = {}
    for capitulo, _ in INDICE:
        contador[capitulo] = contador.get(capitulo, 0) + 1
        n += 1
        codigo = f'{capitulo}.{contador[capitulo]}'
        cat = POR_APARTADO.get(codigo, POR_CAPITULO[capitulo])
        if cat != POR_CAPITULO[capitulo]:
            exc.setdefault(cat, []).append(n)
    return exc


CFG = {
    'id': 'pnv', 'partido': 'Partido Nacionalista Vasco', 'siglas': 'EAJ-PNV',
    'color': '#2e8b57', 'claro': '#cbe2d5', 'comunidad': 'País Vasco',
    'programa': 'Programa marco para las elecciones generales de 2008',
    'subtitulo': 'Programa marco de EAJ-PNV para las elecciones generales del 9 de marzo de 2008',
    'elecciones': 'Elecciones generales · 9 de marzo de 2008',
    'pdf': '/programas/pnv-programa-marco-9m-2008.pdf',
    'fuente': 'https://santurtzi.eaj-pnv.eus/es/adjuntos-documentos/7599/pdf/programa-electoral-generales-2008',
    'paginas': 43, 'fecha': '2008-02-19', 'total': 43, 'unidad': 'apartado',
    'presentacion_titulo': 'Programa marco',
    'presentacion': '',
    'observaciones': [
        'El documento es un programa marco en prosa, sin propuestas numeradas. Cada uno de los 43 apartados del índice '
        '(1.1 a 7.10) se recoge como una medida, con su texto íntegro; los bloques son los siete capítulos.',
        'La copia procede de la web de la agrupación de EAJ-PNV en Santurtzi, que enlaza el PDF del partido con el '
        'archivo de programas. La fecha es la de creación del archivo.',
    ],
    'categorias': POR_CAPITULO,
    'excepciones': categorias(),
    'cifras': [
        {'valor': '80 %', 'unidad': 'de la renta', 'texto': 'pensión de viudedad equivalente a la renta que percibía el cónyuge fallecido',
         'contexto': 'pensión equivalente al 80% de la renta'},
        {'valor': '750 €', 'unidad': 'al mes', 'texto': 'cuantía mínima de las pensiones mínimas',
         'contexto': 'no inferior a los 750 € mensuales'},
        {'valor': '60 %', 'unidad': 'de los salarios reales', 'texto': 'nivel de las pensiones mínimas contributivas y asistenciales',
         'contexto': 'hasta alcanzar el 60 % de la media de los salarios reales'},
        {'valor': '60 y 40 %', 'unidad': 'de la cuota', 'texto': 'reducciones de la cuota de Seguridad Social para aumentar la contratación fija',
         'contexto': 'reducciones de la cuota de Seguridad Social entre el 60 y 40%'},
        {'valor': '15 %', 'unidad': 'de la oferta de empleo público', 'texto': 'destinado a la contratación de jóvenes',
         'contexto': 'Destino del 15% de la oferta de empleo público a la contratación de jóvenes'},
        {'valor': '2 %', 'unidad': 'del PIB', 'texto': 'inversión en I+D+i al terminar la legislatura',
         'contexto': 'Llegar al 2% del PIB al finalizar la legislatura'},
    ],
    'plazos': [
        {'plazo': 'Inmediato', 'texto': 'Ejecutar las competencias del artículo 18 del Estatuto y la Disposición Transitoria V',
         'prueba': 'Se debe acometer de inmediato la ejecución práctica de las competencias previstas para la CAV'},
        {'plazo': 'Inmediato', 'texto': 'Gestión activa de los aeropuertos',
         'prueba': 'es necesario impulsar, de inmediato, el modelo alternativo de gestión activa'},
        {'plazo': 'Esta legislatura', 'texto': 'Que la inversión del Estado en Euskadi alcance el peso de su población o su PIB',
         'prueba': 'Exigiremos que el porcentaje de inversiones alcance el del peso de nuestra población o del PIB a lo largo de la próxima legislatura'},
    ],
    'orden_plazos': ['Inmediato', 'Esta legislatura'],
    'deroga': {},
}

def _con_intros(construir_original):
    # Los capítulos 5 y 7 tienen un texto previo a su primer apartado: va como introducción del bloque.
    def construir(cfg, apartados, puntos):
        programa = construir_original(cfg, apartados, puntos)
        for bloque, apartado in zip(programa['bloques'], apartados):
            bloque['intro'] = '\n\n'.join(apartado.get('intro', []))
        return programa
    return construir


if __name__ == '__main__':
    import prog_lib
    prog_lib.construir = _con_intros(prog_lib.construir)
    ejecutar(CFG, parse)
