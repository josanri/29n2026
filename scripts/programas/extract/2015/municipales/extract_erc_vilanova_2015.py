"""Extrae «Línies bàsiques del programa electoral 2015» de ERC Vilanova i la Geltrú (9 páginas).

Maquetación del PDF (Word en Mac OS X, Verdana y Symbol):
- Página 1 portada e índice; página 2 presentación («Presentació»).
- Páginas 3 a 8 tres ejes (`Verdana-Bold` 18 pt): «Ciutat Cohesionada», «Ciutat Emprenedora» y «Ciutat sostenible».
- Cada eje tiene una introducción en prosa seguida de una lista de propuestas encabezadas por una viñeta «−»
  (`Symbol` 12 pt, x ≈ 72,6), cuyo texto empieza en la misma altura con sangría (x ≈ 108,6) y continúa en x ≈ 72,6.
- Página 9 cierre participativo («Digues la teva!»).

Uso: python scripts/programas/extract_erc_vilanova_2015.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import json
import sys
from prog_lib import ejecutar, unir

APARTADOS_TOTAL = 3

PRESENTACION = (
    'El present document és el resultat d’un cicle de debats oberts a la ciutadania que la secció local d’ERC de '
    'Vilanova i la Geltrú ha organitzat durant el 2014 sota el títol “Decidim junts Vilanova i la Geltrú”. Els debats '
    'van girar entorn al model de ciutat, la ciutat sostenible, la ciutat republicana i la ciutat de referència i '
    'd’oportunitats.\n\n'
    'Tots els debats van comptar amb persones especialistes que expressaven la seva visió professional des d’un punt de '
    'vista extern. A continuació, us presentem unes línies bàsiques d’actuació i de fer política de cara a desenvolupar '
    'en la propera legislatura 2015-2019. Sota el plantejament Ciutat Republicana, vénen estructurats en tres eixos:\n\n'
    '– Una Ciutat Cohesionada que lluiti contra la pobresa i les desigualtats i on la cultura sigui una eina motor de '
    'ciutadania lliure i compromesa amb la societat. Una ciutat que aposti pels serveis públics com a garantia per a la '
    'qualitat de vida i el benestar de les persones.\n\n'
    '– Una Ciutat Emprenedora que lluiti contra l’atur com a política social més urgent a prioritzar, que aposti per '
    'l’economia cooperativa i l’emprenedoria, que incentivi el comerç i que aprofiti les potencialitats de la ciutat '
    'per generar-ne oportunitats i ser referent en l’àmbit local i el nacional.\n\n'
    '– Una Ciutat Sostenible que potenciï l’espai públic com a espai de convivència i d’interrelació social, que '
    'protegeixi l’entorn natural i el patrimoni cultural i històric, que aposti per l’estalvi energètic, les energies '
    'netes i el residu zero.'
)


def lineas_pagina(pagina):
    """Agrupa los spans de la página por altura (y) y los ordena por x."""
    filas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = sorted(l['spans'], key=lambda s: s['bbox'][0])
            texto = ''.join(s['text'] for s in spans).replace('\xa0', ' ').strip()
            if not texto:
                continue
            filas.append({
                'x': l['bbox'][0], 'y': l['bbox'][1], 'texto': texto,
                'fuente': spans[0]['font'], 'tam': round(spans[0]['size'], 1),
            })
    filas.sort(key=lambda f: (round(f['y']), f['x']))
    return filas


def parse(doc):
    apartados, puntos = [], []
    actual = None

    def cerrar():
        nonlocal actual
        if actual and actual['piezas']:
            puntos.append({
                'apartado': actual['apartado'],
                'pagina': actual['pagina'],
                'piezas': [unir(actual['piezas'])],
            })
        actual = None

    for numero in range(3, 9):
        ls = lineas_pagina(doc[numero - 1])
        ys_bolo = [l['y'] for l in ls if l['fuente'] == 'Symbol' and l['texto'] in ('−', '-', '•')]
        en_lista = actual is not None
        for l in ls:
            t, x, y, tam, fuente = l['texto'], l['x'], l['y'], l['tam'], l['fuente']
            if fuente == 'Symbol' and t in ('−', '-', '•'):
                continue
            if tam == 18.0 and 'Bold' in fuente:
                cerrar()
                en_lista = False
                apartados.append({'titulo': t, 'pagina': numero})
                continue
            if tam >= 15.0:
                continue
            if x >= 100 and any(abs(y - yb) < 4 for yb in ys_bolo):
                cerrar()
                en_lista = True
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [t]}
                continue
            if en_lista and actual is not None:
                actual['piezas'].append(t)
    cerrar()
    assert len(apartados) == APARTADOS_TOTAL, f'Esperados {APARTADOS_TOTAL} apartados, hay {len(apartados)}'
    return apartados, puntos


CFG = {
    'id': 'erc-vilanova', 'partido': 'ERC Vilanova i la Geltrú', 'siglas': 'ERC Vilanova',
    'comunidad': 'Cataluña', 'color': '#ffb232', 'claro': '#ffdfa8',
    'programa': 'Línies bàsiques 2015',
    'subtitulo': 'Línies bàsiques del programa electoral 2015 d’ERC Vilanova i la Geltrú (24M)',
    'elecciones': 'Elecciones municipales · 24 de mayo de 2015',
    'pdf': '/programas/erc-vilanova-linies-basiques-2015.pdf', 'paginas': 9, 'fecha': '2014-12-08',
    'fuente': 'https://locals.esquerra.cat/documents//linies-basiques-del-programa-electoral-derc.pdf',
    'unidad': 'propuesta', 'total': 25,
    'presentacion': PRESENTACION, 'presentacion_titulo': 'Presentació',
    'observaciones': [
        'Documento de líneas básicas para elaborar el programa municipal de ERC Vilanova i la Geltrú de 2015 (en catalán, documento abierto a aportaciones ciudadanas).',
        'El PDF no numera sus propuestas: cada punto encabezado por guion en los tres ejes es una propuesta (25 en total).',
    ],
    'categorias': {
        1: 'social',            # Ciutat Cohesionada
        2: 'empleo',            # Ciutat Emprenedora
        3: 'infraestructuras',  # Ciutat sostenible
    },
    'excepciones': {
        'vivienda': [4],
        'sanidad': [6],
        'identidad': [8],
        'infraestructuras': [9, 10, 11],
        'innovacion': [12, 13],
        'territorio': [16],
        'energia': [23, 25],
    },
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

NOTA = (
    'El texto se extrae del PDF de líneas básicas de ERC Vilanova i la Geltrú ({pdf}; la fecha es la de creación del '
    'archivo), redactado en catalán. Se trata de un documento de bases abierto a aportaciones antes del programa '
    'definitivo. El original no numera sus propuestas: aquí cada punto de lista de los tres ejes es una propuesta y se '
    'numeran por orden ({n} en total). La categoría es la de cada propuesta, leída una a una. Los colectivos, las '
    'palancas y los territorios se detectan con palabras clave, por eso son una aproximación. El número de página es el '
    'del PDF.'
)

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
