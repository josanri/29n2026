"""Extrae el programa de EAJ-PNV para las elecciones generales del 14 de marzo de 2004 (42 páginas).

El PDF (QuarkXPress, 17 de febrero de 2004; archivo de la Biblioteca de la Generalitat Valenciana) tiene:
- Páginas 1 a 6: portada, portadilla, índice.
- Páginas 7 a 9: Introducción («La revalidación de una histórica apuesta institucional»), pasa a `presentacion`.
- Páginas 10 a 42: diez capítulos (I a X). Los capítulos V, VI y VII llevan portadilla en las páginas 26, 28 y 30.
  El encabezado de capítulo va en negrita de 13 pt y mayúsculas al inicio de su primera página; el texto, en
  CentaurMT de 13 pt justificado. La primera línea de párrafo entra unos 14 pt (x ≈ 71) y las demás van a x ≈ 57;
  los párrafos se separan por un hueco de 21 pt (dentro del párrafo, 15–16 pt). Las viñetas empiezan por «*» o «-»
  (x ≈ 66). El pie de página (Univers-Bold, y > 790) se descarta.

Estructura de las medidas (lo confirma el índice de las páginas 5 y 6):
- Capítulos I (5 apartados), II (4) y VIII (5) marcan sus apartados con un número al inicio de párrafo
  («1. », «1.- », «5.-La ...»). Cada apartado es una medida: su primera frase es el título y el resto, el texto.
  Si esa primera frase pasa de 125 caracteres, el título se corta con puntos suspensivos y la frase completa abre el
  texto (misma regla que `prog_lib.construir`).
- Capítulos III, V, VI, VII, IX y X son prosa sin subdivisiones: cada capítulo es una medida con su texto íntegro.
  Como el PDF no trae subtítulo, el título es editorial (está en `TITULO_MEDIDA`) y el texto conserva la primera
  frase.
- El capítulo IV es la introducción narrativa a los seis ejes y no tiene medidas propias: su texto va como
  introducción del bloque 4 y los seis ejes son las secciones 4.1 a 4.6 (capítulos V a X).

Se conservan los párrafos (`\\n\\n`) y las viñetas se escriben como «– ».

Uso: python scripts/programas/extract_pnv_2004.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

from prog_lib import (  # noqa: E402
    COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias, frase_con, limpiar, titulo_y_texto, unir,
)

PAGINAS = 42
TOTAL_MEDIDAS = 20
MAX_TITULO = 125

# (bloque, sección, páginas, modo, apartados esperados, título del bloque o de la sección, categoría base)
TRAMOS = [
    (1, '1.1', (11, 16), 'numerado', 5,
     'Por la restauración de la calidad democrática seriamente deteriorada en el Estado español', 'democracia'),
    (2, '2.1', (17, 20), 'numerado', 4,
     'Por el pleno reconocimiento jurídico-político de la Nación vasca, incluido su derecho a decidir libre, pacífica '
     'y democráticamente su futuro', 'territorio'),
    (3, '3.1', (21, 22), 'prosa', 1,
     'Por la consecución de la paz y la plena normalización política en Euskadi y en el conjunto del Estado español',
     'territorio'),
    (4, '4.1', (27, 27), 'prosa', 1, 'La apuesta por un nuevo marco económico-administrativo', 'social'),
    (4, '4.2', (29, 29), 'prosa', 1, 'La apuesta por la europeización', 'social'),
    (4, '4.3', (31, 32), 'prosa', 1, 'La apuesta ante la globalización', 'social'),
    (4, '4.4', (33, 36), 'numerado', 5,
     'La apuesta por la innovación y la sociedad del conocimiento', 'social'),
    (4, '4.5', (37, 38), 'prosa', 1, 'La apuesta por el rejuvenecimiento de la sociedad', 'social'),
    (4, '4.6', (39, 42), 'prosa', 1, 'La apuesta por la integración y la solidaridad', 'social'),
]

# Título editorial de las medidas que son prosa continua (el PDF no las titula).
TITULO_MEDIDA = {
    (3, '3.1'): 'La paz y la normalización política en Euskadi',
    (4, '4.1'): 'Un nuevo marco económico-administrativo para Euskadi',
    (4, '4.2'): 'La apuesta europea de EAJ-PNV',
    (4, '4.3'): 'La globalización y el valor de lo local',
    (4, '4.5'): 'El envejecimiento de la población',
    (4, '4.6'): 'La integración y la solidaridad',
}

# Categorías que no coinciden con la del tramo: {medida: categoría}.
CATEGORIA_MEDIDA = {
    1: 'justicia',          # I.1 separación de poderes, Poder Judicial, CGPJ y Fiscalía
    11: 'territorio',       # 4.1 nuevo marco económico y competencial (Estatuto, Concierto)
    12: 'exterior',         # 4.2 europeización
    13: 'exterior',         # 4.3 globalización
    14: 'innovacion',       # 4.4.1 I+D+I
    15: 'innovacion',       # 4.4.2 TIC
    16: 'educacion',        # 4.4.3 formación a lo largo de la vida
    17: 'infraestructuras',  # 4.4.4 infraestructuras de transporte
    18: 'administracion',   # 4.4.5 administración al servicio de la sociedad
}

BLOQUES = [
    (1, 'Por la restauración de la calidad democrática seriamente deteriorada en el Estado español', 11),
    (2, 'Por el pleno reconocimiento jurídico-político de la Nación vasca, incluido su derecho a decidir libre, '
        'pacífica y democráticamente su futuro', 17),
    (3, 'Por la consecución de la paz y la plena normalización política en Euskadi y en el conjunto del Estado español',
     21),
    (4, 'Por una sociedad desarrollada y solidaria para el siglo XXI', 23),
]

RE_NUM = re.compile(r'^\d+\.(?:\s*-|\s)\s*')
RE_VINETA = re.compile(r'^[*-]\s*')
HUECO_PARRAFO = 18


def filas_visuales(pagina):
    """Líneas visuales de una página: agrupa por altura, ordena por x y quita el pie de página."""
    lineas = []
    for b in pagina.get_text('dict')['blocks']:
        if b['type'] != 0:
            continue
        for l in b.get('lines', []):
            spans = sorted((s for s in l['spans'] if s['text']), key=lambda s: s['bbox'][0])
            texto = ''.join(s['text'] for s in spans)
            if not texto.strip() or l['bbox'][1] > 790:
                continue
            lineas.append((l['bbox'][1], l['bbox'][0], texto))
    lineas.sort(key=lambda r: (r[0], r[1]))
    filas = []
    for y, x, texto in lineas:
        if filas and abs(y - filas[-1]['y']) < 3:
            filas[-1]['partes'].append((x, texto))
        else:
            filas.append({'y': y, 'partes': [(x, texto)]})
    resultado = []
    for f in filas:
        f['partes'].sort(key=lambda p: p[0])
        texto = ''
        for _, parte in f['partes']:
            if not texto:
                texto = parte
            elif texto[-1].isspace() or parte[:1].isspace() or parte[:1] in ',.;:?!)]»”' or texto[-1] in '([«“-–—':
                texto += parte
            else:
                texto += ' ' + parte
        texto = limpiar(texto)
        if texto:
            resultado.append({'x': f['partes'][0][0], 'y': f['y'], 'texto': texto})
    return resultado


def parrafos(doc, paginas, desde_y=None):
    """Párrafos de las páginas dadas: [{'pagina', 'texto'}]. `desde_y` omite lo que queda por encima en la primera página."""
    resultado = []
    for numero in paginas:
        filas = filas_visuales(doc[numero - 1])
        if numero == paginas[0] and desde_y is not None:
            filas = [f for f in filas if f['y'] >= desde_y]
        anterior = None
        for f in filas:
            if anterior is None:
                nueva = (
                    not resultado
                    or (numero == paginas[0])
                    or f['x'] >= 65
                    or bool(RE_VINETA.match(f['texto']))
                )
            else:
                nueva = f['y'] - anterior['y'] >= HUECO_PARRAFO
            if nueva:
                resultado.append({'pagina': numero, 'lineas': [f['texto']]})
            else:
                resultado[-1]['lineas'].append(f['texto'])
            anterior = f
    for p in resultado:
        texto = unir(p.pop('lineas'))
        texto = texto.replace('EAJ- PNV', 'EAJ-PNV')
        p['texto'] = RE_VINETA.sub('– ', texto) if RE_VINETA.match(texto) else texto
    return resultado


def presentacion(doc):
    """Introducción (páginas 7 a 9), sin el rótulo «INTRODUCCIÓN» ni el subtítulo."""
    return '\n\n'.join(p['texto'] for p in parrafos(doc, [7, 8, 9], desde_y=220))


def intro_bloque_4(doc):
    """Capítulo IV (páginas 23 a 25): la introducción narrativa a los seis ejes."""
    return '\n\n'.join(p['texto'] for p in parrafos(doc, [23, 24, 25], desde_y=190))


def medidas_numeradas(doc, bloque, seccion, paginas, esperadas, categoria):
    paras = parrafos(doc, list(range(paginas[0], paginas[1] + 1)), desde_y=190)
    assert paras, f'{bloque}.{seccion} sin texto'
    marcas = [i for i, p in enumerate(paras) if RE_NUM.match(p['texto'])]
    assert len(marcas) == esperadas, f'{bloque}.{seccion}: {len(marcas)} apartados, esperados {esperadas}'
    medidas = []
    for k, inicio in enumerate(marcas):
        fin = marcas[k + 1] if k + 1 < len(marcas) else len(paras)
        cuerpo = RE_NUM.sub('', paras[inicio]['texto'], count=1).strip()
        titulo, resto = titulo_y_texto(cuerpo)
        completo = '\n\n'.join([cuerpo] + [p['texto'] for p in paras[inicio + 1:fin]])
        if len(titulo) > MAX_TITULO:
            titulo = titulo[:MAX_TITULO - 3].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
            texto = completo
        else:
            texto = '\n\n'.join([resto] + [p['texto'] for p in paras[inicio + 1:fin]] if resto
                                else [p['texto'] for p in paras[inicio + 1:fin]])
        medidas.append({
            'bloque': bloque, 'seccion': seccion, 'pagina': paras[inicio]['pagina'],
            'titulo': titulo.rstrip(' .:'), 'texto': texto, 'categoria': categoria,
        })
    return medidas


def medidas_prosa(doc, bloque, seccion, paginas, categoria):
    paras = parrafos(doc, list(range(paginas[0], paginas[1] + 1)), desde_y=190)
    assert paras, f'{bloque}.{seccion} sin texto'
    return [{
        'bloque': bloque, 'seccion': seccion, 'pagina': paras[0]['pagina'],
        'titulo': TITULO_MEDIDA[(bloque, seccion)],
        'texto': '\n\n'.join(p['texto'] for p in paras), 'categoria': categoria,
    }]


def extraer(doc):
    crudas = []
    for bloque, seccion, paginas, modo, esperadas, _titulo, categoria in TRAMOS:
        if modo == 'numerado':
            crudas += medidas_numeradas(doc, bloque, seccion, paginas, esperadas, categoria)
        else:
            assert esperadas == 1
            crudas += medidas_prosa(doc, bloque, seccion, paginas, categoria)
    for n, m in enumerate(crudas, 1):
        m['categoria'] = CATEGORIA_MEDIDA.get(n, m['categoria'])
    assert len(crudas) == TOTAL_MEDIDAS, f'Medidas: {len(crudas)}'
    return crudas


CFG = {
    'id': 'pnv', 'partido': 'Partido Nacionalista Vasco', 'siglas': 'EAJ-PNV', 'comunidad': 'País Vasco',
    'resultados': ['pnv'], 'color': '#2e8b57', 'colorClaro': '#cbe2d5',
    'programa': 'Programa electoral 2004',
    'subtitulo': 'Programa electoral de EAJ-PNV para las elecciones generales del 14 de marzo de 2004',
    'elecciones': 'Elecciones generales · 14 de marzo de 2004',
    'pdf': '/programas/pnv-programa-14m-2004.pdf',
    'fuentePdf': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/pnv2004.pdf',
    'paginas': PAGINAS, 'fechaPdf': '2004-02-17', 'unidadMedida': 'medida', 'unidadMedidas': 'medidas',
    'presentacion': {'titulo': 'La revalidación de una histórica apuesta institucional', 'texto': ''},
    'observaciones': [
        'El PDF procede del archivo de programas electorales de la Biblioteca de la Generalitat Valenciana (portada '
        'en la página 1, índice en las páginas 5 y 6).',
        'El programa no numera sus medidas de forma correlativa. Se recogen como medidas los apartados numerados de '
        'los capítulos I (5), II (4) y VIII (5) y el texto íntegro de los capítulos III, V, VI, VII, IX y X, que son '
        'prosa sin subdivisiones: 20 medidas en total. El capítulo IV, que enumera los seis ejes del programa, es una '
        'introducción sin propuestas propias: su texto abre el bloque 4 y los capítulos V a X son sus secciones.',
    ],
    'cifras': [],
    'plazos': [
        {
            'prueba': 'uno de los principales focos de atención y trabajo',
            'plazo': 'Próxima legislatura',
            'texto': 'El desarrollo de la Sociedad de la Información y Comunicación será uno de los principales focos de '
                     'atención y trabajo que desarrollará el Grupo Parlamentario Vasco en la próxima legislatura '
                     'convencido, como está, de que ahí reside uno de los desafíos y uno de los factores de éxito más '
                     'claros de una Sociedad a la altura de los retos del Siglo XXI.',
        },
        {
            'prueba': 'requerirá de la Administración central, en la próxima legislatura',
            'plazo': 'Próxima legislatura',
            'texto': 'Por el lado de la oferta, el Grupo Parlamentario Vasco requerirá de la Administración central, '
                     'en la próxima legislatura, intervenciones decisivas en el campo ferroviario y portuario, como '
                     'las del Tren de Alta Velocidad, definido en su trazado como la Y vasca, y el Puerto exterior de '
                     'Pasaia y el apoyo al desarrollo de la actividad del Puerto de Bilbao.',
        },
    ],
    'ordenPlazos': ['Próxima legislatura'],
    'deroga': {},
}


def crear_programa(doc, con_presentacion=True):
    crudas = extraer(doc)
    bloques = [{'id': b, 'titulo': t, 'lema': '', 'cita': '',
                'intro': intro_bloque_4(doc) if b == 4 else '', 'pagina': p}
               for b, t, p in BLOQUES]
    secciones = []
    for bloque, seccion, _paginas, _modo, _esperadas, titulo, _categoria in TRAMOS:
        pagina = next(m['pagina'] for m in crudas if m['seccion'] == seccion)
        secciones.append({
            'id': seccion, 'bloque': bloque, 'titulo': titulo, 'tituloFrase': titulo,
            'intro': '', 'pagina': pagina, 'subapartados': [],
        })
    medidas = []
    for n, m in enumerate(crudas, 1):
        completo = f"{m['titulo']}. {m['texto']}".strip()
        medidas.append({
            'n': n, 'bloque': m['bloque'], 'seccion': m['seccion'], 'subapartado': None,
            'pagina': m['pagina'], 'titulo': m['titulo'], 'tituloFrase': m['titulo'], 'texto': m['texto'],
            'oculta': False, 'categoria': m['categoria'],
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
    for prueba in CFG.get('cifras_medida', []):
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

    programa = {
        'id': CFG['id'], 'partido': CFG['partido'], 'siglas': CFG['siglas'], 'comunidad': CFG['comunidad'],
        'resultados': CFG['resultados'], 'color': CFG['color'], 'colorClaro': CFG['colorClaro'], 'vacio': False,
        'programa': CFG['programa'], 'subtitulo': CFG['subtitulo'], 'elecciones': CFG['elecciones'],
        'pdf': CFG['pdf'], 'fuentePdf': CFG['fuentePdf'], 'paginas': CFG['paginas'], 'fechaPdf': CFG['fechaPdf'],
        'unidadMedida': CFG['unidadMedida'], 'unidadMedidas': CFG['unidadMedidas'],
        'observaciones': CFG['observaciones'],
        'presentacion': {'titulo': CFG['presentacion']['titulo'], 'texto': presentacion(doc) if con_presentacion else ''},
        'cifras': cifras, 'plazos': plazos,
        'ordenPlazos': [p for p in CFG['ordenPlazos'] if any(x['plazo'] == p for x in plazos)],
        'verbos': [], 'bloques': bloques, 'secciones': secciones, 'medidas': medidas,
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
                if b['intro']:
                    volcado.write(f"[INTRO]\n{b['intro']}\n")
                for m in (m for m in programa['medidas'] if m['bloque'] == b['id']):
                    volcado.write(f"#{m['n']} p{m['pagina']} [{m['categoria']}] {m['titulo']}\n{m['texto']}\n")
    print(f"{len(programa['medidas'])} medidas, {len(programa['bloques'])} bloques")


if __name__ == '__main__':
    main()
