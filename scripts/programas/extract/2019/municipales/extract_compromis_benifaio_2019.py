"""Extrae el programa de Compromís per Benifaió para las elecciones municipales del 26 de mayo de 2019 (16 páginas).

Maquetación del PDF (Adobe InDesign, fuentes FixtureUltra-Regular y Akkurat):
- Página 1 portada («programa d’actuació municipal 2019 · 26Maig»).
- Página 2 presentación en valenciano de Edu Gómez Signes (y balance «QUÈ HEM FET ?»); página 3 misma presentación en castellano.
- Páginas 4 a 14 cuerpo del programa: 13 apartados en valenciano (`FixtureUltra-Regular` 79,8 pt).
  Las páginas 9 y 14 contienen dos apartados cada una.
- Cada propuesta va numerada desde 1 dentro de su apartado (`Akkurat` / `Akkurat-Bold` 11-12 pt, x ≈ 68-74) con líneas de continuación sangradas (x ≈ 82-88).
- Página 15 candidatura; página 16 contraportada.

Uso: python scripts/programas/extract_compromis_benifaio_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

APARTADOS_TOTAL = 13

PRESENTACION = (
    'Fa quatre anys, a Benifaió, el resultat de les votacions va possibilitar un canvi de govern que des de Compromís '
    'enteníem necessari, per això contribuírem a eixe canvi fent una oposició constructiva amb aportacions que han '
    'permés millorar la vida de la gent i que alhora donaven una major estabilitat a la governabilitat del nostre poble.\n\n'
    'QUÈ HEM FET ?\n\n'
    '– Petició del Bé d’Interés Cultural Immaterial per a la Processó del Foc, per ficar en valor una festa tan arrelada al nostre poble.\n\n'
    '– Creació d’un Hort Urbà, per a l’aprenentatge i estudi de l’agricultura ecològica.\n\n'
    '– Ajudes al transport per a estudiants.\n\n'
    '– Ascensor per al col·legi Trullàs, facilitant l’accés a les plantes superiors a persones amb mobilitat reduïda.\n\n'
    '– Obres de millora de l’Institut Enric Soler i Godes, per actuar en instal·lacions molt deteriorades.\n\n'
    '– Pla d’Accessibilitat per a que les obres contemplen la millora de les condicions de mobilitat per a totes les persones als nostres carrers i edificis.\n\n'
    '– Bonificació per als vehicles no contaminants.\n\n'
    'Aquestes son algunes de les propostes fetes des de Compromís i aprovades pel Ple de l’Ajuntament al llarg d’aquesta legislatura.\n\n'
    'Ara, et torne a demanar la teua confiança per poder seguir treballant des de la política, ficant a les persones en el centre de les decisions. Omplim les urnes de somriures.\n\n'
    'Edu Gómez Signes · Candidat a l’alcaldia de Benifaió.'
)


def lineas_pagina(pagina):
    """Líneas de la página con su x, y, fuente, tamaño y texto, en orden de lectura."""
    resultado = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = sorted(l['spans'], key=lambda s: s['bbox'][0])
            texto = ''.join(s['text'] for s in spans).replace('\xa0', ' ').replace('\t', ' ')
            if not texto.strip():
                continue
            resultado.append({
                'x': l['bbox'][0], 'y': l['bbox'][1], 'texto': texto.strip(),
                'fuente': spans[0]['font'], 'tam': round(spans[0]['size'], 1),
            })
    return sorted(resultado, key=lambda f: (round(f['y']), f['x']))


def normalizar_texto(texto):
    texto = re.sub(r'([lL])•([lL])', r'\1·\2', texto)
    texto = re.sub(r"([dlDL][’'])\s+", r'\1', texto)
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

    for numero in range(4, 15):
        for l in lineas_pagina(doc[numero - 1]):
            t = l['texto']
            if 'FixtureUltra' in l['fuente'] and l['tam'] >= 50:
                cerrar()
                apartados.append({'titulo': t, 'pagina': numero})
                continue
            m = re.match(r'^(\d+)\.\s*(.+)$', t)
            if m and l['x'] < 80:
                cerrar()
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [m.group(2).strip()]}
                continue
            if actual is not None:
                actual['piezas'].append(t)
    cerrar()
    assert len(apartados) == APARTADOS_TOTAL, f'Esperados {APARTADOS_TOTAL} apartados, hay {len(apartados)}'
    return apartados, puntos


CFG = {
    'id': 'compromis-benifaio', 'partido': 'Compromís per Benifaió', 'siglas': 'Compromís Benifaió',
    'comunidad': 'Comunidad Valenciana', 'color': '#f0861e', 'claro': '#fbe1c7',
    'programa': 'Programa d’actuació municipal 2019',
    'subtitulo': 'Programa d’actuació municipal de Compromís per Benifaió per a les eleccions del 26 de maig de 2019',
    'elecciones': 'Elecciones municipales · 26 de mayo de 2019',
    'pdf': '/programas/compromis-benifaio-programa-municipal-2019.pdf', 'paginas': 16, 'fecha': '2019-05-15',
    'fuente': 'https://benifaio.compromis.net/files/2019/05/COMPROMIS_BEN_programa_19-DIGITAL.pdf',
    'unidad': 'propuesta', 'total': 63,
    'presentacion': PRESENTACION, 'presentacion_titulo': 'Presentació',
    'observaciones': [
        'Programa de la candidatura de Compromís al Ayuntamiento de Benifaió (en valenciano; la presentación de las páginas 2 y 3 figura en valenciano y en castellano).',
        'El PDF reinicia la numeración desde 1 en cada uno de los 13 apartados; aquí las 63 propuestas se numeran de forma correlativa.',
    ],
    'categorias': {
        1: 'infraestructuras',   # Urbanisme
        2: 'administracion',     # Economia
        3: 'empleo',             # Desenvolupament local i comerç
        4: 'energia',            # Medi ambient
        5: 'rural',              # Agricultura
        6: 'identidad',          # Memòria històrica
        7: 'social',             # Benestar social
        8: 'educacion',          # Educació
        9: 'identidad',          # Cultura i festes
        10: 'identidad',         # Esports
        11: 'social',            # Joventut
        12: 'social',            # Tercera edat
        13: 'infraestructuras',  # Urbanitzacions
    },
    'excepciones': {
        'vivienda': [3, 52],
        'democracia': [9, 15, 53],
        'rural': [10],
        'social': [11],
        'infraestructuras': [16, 42],
        'seguridad': [25],
        'educacion': [30],
        'sanidad': [31],
        'empleo': [51],
        'energia': [63],
    },
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

NOTA = (
    'El texto se extrae del PDF del programa d’actuació municipal de Compromís per Benifaió ({pdf}; la fecha es la de '
    'creación del archivo), redactado en valenciano (la presentación inicial aparece en valenciano y en castellano). '
    'Cada uno de los 13 apartados numera sus propuestas desde 1; aquí se numeran de forma correlativa ({n} en total). '
    'Los bloques son los 13 apartados del programa y la categoría es la de cada propuesta, leída una a una. '
    'Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. '
    'El número de página es el del PDF.'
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
