"""Extrae el programa de Compromís per Vilamarxant para las elecciones municipales del 24 de mayo de 2015 (7 páginas).

Maquetación del PDF (Adobe InDesign CS4, fuente Akkurat):
- Página 1 portada y presentación a dos columnas («PREPARATS PER A GOVERNAR», Voro Golfe Cervera).
- Páginas 2 a 7 cuerpo del programa en valenciano: 6 apartados (`Akkurat-Bold` 12 pt blanco, color 0xffffff,
  con el número de bloque en negro debajo y un lema naranja en `Akkurat-Bold` 11 pt).
- 69 medidas numeradas correlativamente (`1.` a `69.`) en `Akkurat-Light` / `Akkurat-Bold` 10 pt (x ≈ 34).
- Cabecera («Programa Electoral 2015 / per Vilamarxant», y < 90) y pie (y > 780) repetidos.

Uso: python scripts/programas/extract_compromis_vilamarxant_2015.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
from prog_lib import ejecutar, unir

APARTADOS_TOTAL = 6

PRESENTACION = (
    'Està a punt de concloure una legislatura que, per a Vilamarxant, tornarà a ser un període d’oportunitats perdudes. '
    '16 anys després de l’arribada al poder del PP, ens trobem un poble amb una agricultura en clar retrocés, amb unes '
    'indústries que sobreviuen com poden i amb l’activitat urbanística sota mínims. El grandiós poble que somiava el '
    'megalòman alcalde Betoret s’ha desfet com una tempesta d’estiu. I que n’ha quedat? Desenes de cases sense ocupar, '
    'camps sense cultivar, finques sense acabar de construir, gent obligada a deixar les seues cases per no poder fer front '
    'a la hipoteca, solars abandonats, xicotetes empreses enfonsades, un miler de persones sense treball, la tristesa i la '
    'mort en els pins de les Rodanes…\n\n'
    'Per desgràcia no exagerem, però no ens resignem al que tenim. Ens presentem a les eleccions de maig amb la il·lusió i '
    'la valentia de reviscolar Vilamarxant. Tenim ganes de treballar pel poble, amb honestedat i transparència, i de donar '
    'sol·lucions als xicotets i als grans problemes de la ciutadania.\n\n'
    'Estem convençuts que els habitants de Vilamarxant reviscolaran i apostaran pel canvi, perquè la gent ja sap que Betoret '
    'és un alcalde cansat, desprestigiat i “cremat”, una persona que passa poques hores al poble i que està més preocupada '
    'pel seu futur polític autonòmic que no pel nostre poble.\n\n'
    'Per tot açò, des de COMPROMÍS PER VILAMARXANT proposem una bateria d’accions que milloraran la qualitat de vida de la '
    'gent perquè crearan ocupació i atendran les necessitats de tot tipus dels nostres veïns i veïnes.\n\n'
    'Les persones que estem en COMPROMÍS PER VILAMARXANT volem sentir-nos orgullosos del nostre poble i treballar pel futur '
    'de la nostra gent. Ens comprometem a xafar el carrer i a treballar colze a colze amb els nostres veïns i veïnes. Estem '
    'convençuts que l’activitat política és necessària per al progrés de les societats, sempre que s’allunye de '
    'l’autoritarisme, la falta de participació, la dilapidació de recursos, el clientelisme i la mentida com a raó '
    'd’existència. Apostem, per consegüent, per una política basada en l’honradesa, l’administració sensata dels diners '
    'públics, la planificació, l’entusiasme, la participació i la transparència.\n\n'
    'Voro Golfe Cervera, cap de llista.'
)


def lineas_pagina(pagina):
    """Líneas de la página con su x, y, fuente, tamaño, color y texto, en orden de lectura."""
    resultado = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = sorted(l['spans'], key=lambda s: s['bbox'][0])
            texto = ''.join(s['text'] for s in spans).replace('\xa0', ' ').replace('\t', ' ')
            if not texto.strip():
                continue
            resultado.append({
                'x': l['bbox'][0], 'y': l['bbox'][1], 'texto': texto.strip(),
                'fuente': spans[0]['font'], 'tam': round(spans[0]['size'], 1), 'color': spans[0]['color'],
            })
    return sorted(resultado, key=lambda f: (round(f['y']), f['x']))


def normalizar_texto(texto):
    texto = re.sub(r'([lL])•([lL])', r'\1·\2', texto)
    texto = texto.replace('escolestaller', 'escoles-taller')
    return texto


def parse(doc):
    apartados, puntos = [], []
    actual = None

    def cerrar():
        nonlocal actual
        if actual and actual['piezas']:
            completo = normalizar_texto(unir(actual['piezas']))
            puntos.append({
                'apartado': actual['apartado'],
                'pagina': actual['pagina'],
                'piezas': [completo],
            })
        actual = None

    for numero in range(2, len(doc) + 1):
        for l in lineas_pagina(doc[numero - 1]):
            t, y, tam, color = l['texto'], l['y'], l['tam'], l['color']
            if y < 100 or y > 775:
                continue
            if tam == 12.0 and color == 0xffffff and not t.isdigit():
                cerrar()
                apartados.append({'titulo': t, 'pagina': numero})
                continue
            if tam >= 11.0 or (numero == 7 and y > 420):
                cerrar()
                continue
            m = re.match(r'^(\d{1,2})\.\s+(.+)$', t)
            if m:
                cerrar()
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [m.group(2).strip()]}
                continue
            if actual is not None:
                actual['piezas'].append(t)
    cerrar()
    assert len(apartados) == APARTADOS_TOTAL, f'Esperados {APARTADOS_TOTAL} apartados, hay {len(apartados)}'
    return apartados, puntos


CFG = {
    'id': 'compromis-vilamarxant', 'partido': 'Compromís per Vilamarxant', 'siglas': 'Compromís Vilamarxant',
    'comunidad': 'Comunidad Valenciana', 'color': '#f0861e', 'claro': '#fbe1c7',
    'programa': 'Programa electoral 2015',
    'subtitulo': 'Programa electoral de Compromís per Vilamarxant per a les eleccions municipals del 24 de maig de 2015',
    'elecciones': 'Elecciones municipales · 24 de mayo de 2015',
    'pdf': '/programas/compromis-vilamarxant-programa-municipal-2015.pdf', 'paginas': 7, 'fecha': '2015-05-11',
    'fuente': 'https://vilamarxant.compromis.net/files/2015/05/programa_complet.pdf',
    'unidad': 'propuesta', 'total': 69,
    'presentacion': PRESENTACION, 'presentacion_titulo': 'Preparats per a governar',
    'observaciones': [
        'Programa de la candidatura de Compromís al Ayuntamiento de Vilamarxant, redactado en valenciano.',
        'Recoge 69 compromisos numerados correlativamente en 6 bloques temáticos.',
    ],
    'categorias': {
        1: 'empleo',            # Economia local
        2: 'social',            # Sanitat, serveis socials i polítiques d’igualtat
        3: 'democracia',        # Responsabilitat pressupostària, informació i participació
        4: 'energia',           # Desenvolupament sostenible
        5: 'infraestructuras',  # Accesibilitat i mobilitat sostenible
        6: 'identidad',         # Educació, cultura, esport i vida social
    },
    'excepciones': {
        'administracion': [1, 26, 30, 33],
        'energia': [4, 9],
        'innovacion': [5, 43],
        'rural': [6, 7, 8, 55],
        'sanidad': [13, 14],
        'familia': [21, 62],
        'vivienda': [23, 36],
        'seguridad': [25],
        'infraestructuras': [34, 35, 38],
        'fiscalidad': [37],
        'emergencias': [48],
        'educacion': [60, 61, 63],
    },
    'cifras': [
        {
            'valor': '3',
            'unidad': 'comidas al día',
            'texto': 'tres comidas al día durante todo el año en comedores escolares para el alumnado que lo necesite',
            'contexto': 'tinguen tres menjades al dia al llarg de tot l’any',
        },
    ],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

NOTA = (
    'El texto se extrae del PDF del programa electoral de Compromís per Vilamarxant ({pdf}; la fecha es la de creación '
    'del archivo), redactado en valenciano. Conserva las {n} propuestas numeradas del original y sus 6 bloques temáticos. '
    'La categoría es la de cada propuesta, leída una a una. Los colectivos, las palancas y los territorios se detectan con '
    'palabras clave, por eso son una aproximación. El número de página es el del PDF.'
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
