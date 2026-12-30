"""Extrae el programa de Esquerra Unida i Alternativa (EUiA) para el Parlament de Catalunya del 17 de octubre de 1999.

Es un escaneo de 71 páginas sin capa de texto (Arxiu Josep Serradell). El texto sale de la transcripción
`scripts/data/1999/autonomicas/cataluna/euia-transcripcion.txt` (OCR de Tesseract en catalán con corrección automática y
revisión parcial; «## n» abre la página n del PDF y una línea en blanco separa dos párrafos). El PDF publicado tiene esa
transcripción como capa de texto invisible (`scripts/programas/ocr_text_layer.py`).

Estructura (páginas del PDF):
  1-2    Portada e índice.
  3-9    I. La plena ocupació. Treball digne per a tothom.
  10-31  II. Prestacions socials dignes (serveis socials, ensenyament, universitat, sanitat, cultura).
  32-41  III. Pau, solidaritat i drets humans.
  42-44  IV. Fiscalitat progressiva. Un sector públic al servei de la majoria.
  45-56  V. Acció sobre el medi ambient i territori.
  57-60  VI. Pel desenvolupament democràtic a Catalunya.
  61-68  VII. Aprofundiment de la democràcia.
  69-71  Annex (conclusions de la jornada sobre el Pla del Delta del Llobregat): no se cuenta.

Propuestas: cada viñeta («•»), cada punto numerado de la universidad («3.1)», «4.2)»…) y cada párrafo que contiene un
compromiso (verbo de acción en primera persona del plural o «cal»). Las notas explicativas que empiezan por «*», los
títulos, las cabeceras de página y los números de página no se cuentan.

Uso: python scripts/programas/extract_euia_1999.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

from prog_lib import ejecutar, titulo_y_texto, unir

RAIZ = Path(__file__).resolve().parents[6]
TRANSCRIPCION = RAIZ / 'scripts/data/1999/autonomicas/cataluna/euia-transcripcion.txt'

SECCIONES = [
    (3, 'La plena ocupació. Treball digne per a tothom', 'empleo'),
    (10, 'Prestacions socials dignes', 'social'),
    (32, 'Pau, solidaritat i drets humans', 'exterior'),
    (42, 'Fiscalitat progressiva. Un sector públic al servei de la majoria', 'fiscalidad'),
    (45, 'Acció sobre el medi ambient i territori', 'energia'),
    (57, "Pel desenvolupament democràtic a Catalunya, en el marc d'una Espanya federal i una Europa dels ciutadans i dels pobles", 'democracia'),
    (61, 'Aprofundiment de la democràcia', 'democracia'),
]
ULTIMA = 68
RECHAZADOS = []

COMPROMISO = re.compile(
    r"\b(?:\w+(?:arem|irem|erem)|proposem|exigim|volem|defensem|reclamem|demanem|promovem|reivindiquem|"
    r"ens oposem|rebutgem|creiem|considerem|pensem|cal|caldrà|caldria|hem de|farem|treballarem|aplicarem)\b", re.I)
CABECERA = re.compile(r'^(?:\d{1,2}\s+Programa per les eleccions aut\w*\.?|Programa per les eleccions aut\w*\.?\s*\d{0,2}|\d{1,2})$', re.I)
MARCA = re.compile(r"^(?:•|(?:[A-Za-z0-9\"»«“”*¢©®■¥.]{1,3}[.\s]{0,3})?[—–]\s*\S|(?:4|z|u|mu)[\"'.\s]+[A-ZÀ-Ú]|4a\s+[A-ZÀ-Ú]|\d{1,2}\.\s?\d{1,2}\)\s)")
ENCABEZADO_PAGINA = re.compile(r'^\d{0,2}\s*Programa per les eleccions', re.I)


def leer_paginas():
    paginas = {}
    actual = None
    for linea in TRANSCRIPCION.read_text(encoding='utf-8').split('\n'):
        if linea.startswith('## '):
            actual = int(linea[3:])
            paginas[actual] = []
        elif actual is not None and not linea.startswith('#'):
            paginas[actual].append(linea.rstrip())
    return paginas


def parrafos_de(lineas):
    """Párrafos de una página (separados por línea en blanco), sin cabecera ni número de página."""
    resultado, actual = [], []
    for linea in lineas:
        texto = linea.strip()
        if not texto:
            if actual:
                resultado.append(actual)
                actual = []
            continue
        if ENCABEZADO_PAGINA.match(texto) or re.fullmatch(r'\d{1,2}', texto) or re.fullmatch(r'[\W_]*', texto):
            continue
        if MARCA.match(texto) and actual:
            resultado.append(actual)
            actual = []
        actual.append(texto)
    if actual:
        resultado.append(actual)
    return resultado


def es_titulo(texto):
    letras = re.sub(r'[^A-Za-zÀ-ÿ]', '', texto)
    if len(letras) >= 6 and sum(c.isupper() for c in letras) / len(letras) > 0.85:
        return True
    return bool(re.match(r'^(?:[IVX]+\.|\d{1,2}\.)\s+\S', texto)) and len(texto) < 110 and not COMPROMISO.search(texto)


def parse(doc):
    paginas = leer_paginas()
    apartados = [{'titulo': t, 'pagina': p} for p, t, _ in SECCIONES]
    puntos = []
    seccion = 0
    anterior = None  # último párrafo del PDF, por si continúa en la página siguiente
    for pno in range(SECCIONES[0][0], ULTIMA + 1):
        while seccion + 1 < len(SECCIONES) and pno >= SECCIONES[seccion + 1][0]:
            seccion += 1
        for lineas in parrafos_de(paginas[pno]):
            texto = unir(lineas)
            # Marca de viñeta mal leída por el OCR («4 —», «4. —», «a —», «z . .»): se normaliza a «•».
            texto = re.sub(r"^(?:[A-Za-z0-9\"»«“”*¢©®■¥.]{1,3}[.\s]{0,3})?[—–]\s*(?=\S)", '• ', texto)
            texto = re.sub(r"^(?:4|z|u|mu|4a)[\"'.\s]+(?=[A-ZÀ-Ú])", '• ', texto)
            # Un párrafo que empieza en minúscula sigue al de la página anterior.
            if re.match(r'[a-zà-ú]', texto) and not texto.startswith('•'):
                destino = anterior or (puntos[-1] if puntos and puntos[-1]['pagina'] >= pno - 1 else None)
                if destino is not None:
                    destino['piezas'].append(texto)
                    anterior = destino if not re.search(r'[.!?:;)]$', texto) else None
                    continue
            anterior = None
            if texto.startswith('*') or es_titulo(texto):
                continue
            viñeta = texto.startswith('•')
            numerada = bool(re.match(r'^\d{1,2}(?:\.\d{1,2})?\)\s', texto))
            if not (viñeta or numerada or (len(texto) > 60 and COMPROMISO.search(texto))):
                RECHAZADOS.append((pno, texto))
                continue
            texto = re.sub(r'^(?:•|["»«“”*¢©®■¥])\s*', '', texto)
            punto = {'apartado': seccion + 1, 'pagina': pno, 'piezas': [texto], 'abierto': not re.search(r'[.!?:;)]$', texto)}
            puntos.append(punto)
            anterior = punto if punto['abierto'] else None
    resultado = []
    for p in puntos:
        completo = unir(p['piezas'])
        completo = re.sub(r'^\d{1,2}(?:\.\d{1,2})?\)\s*', '', completo)
        if len(completo) < 25:
            continue
        resultado.append({'apartado': p['apartado'], 'pagina': p['pagina'], 'piezas': [completo]})
    return apartados, resultado


CFG = {
    'id': 'euia',
    'partido': 'Esquerra Unida i Alternativa',
    'siglas': 'EUiA',
    'comunidad': 'Cataluña',
    'color': '#e61d00',
    'claro': '#f7c4bb',
    'programa': 'Programa per les eleccions autonòmiques 1999',
    'subtitulo': "Programa de Esquerra Unida i Alternativa para las elecciones al Parlament de Catalunya del 17 de octubre de 1999: «Ara! Catalunya d'esquerres»",
    'elecciones': 'Elecciones al Parlament de Catalunya · 17 de octubre de 1999',
    'pdf': '/programas/euia-programa-1999.pdf',
    'paginas': 71,
    'fuente': 'https://arxiujosepserradell.cat/wp-content/uploads/2026/10/1999-Programa-electoral-autonomiques-EUiA.pdf',
    'unidad': 'propuesta',
    'presentacion': '',
    'observaciones': [
        'Escaneo de 71 páginas sin texto, en catalán. El texto de este sitio es una transcripción por OCR (Tesseract, catalán) con corrección automática y revisión parcial: puede tener erratas. Para citar, comprueba el PDF.',
        'Cada una de las siete partes del programa es un bloque. Cuenta como propuesta cada viñeta, cada punto numerado y cada párrafo con un compromiso; no se cuentan las notas explicativas, los títulos ni el anexo sobre el Pla del Delta del Llobregat (páginas 69-71).',
    ],
    'categorias': {i: c for i, (_, _, c) in enumerate(SECCIONES, 1)},
    'excepciones': {},
    'cifras': [
        {'valor': '35 horas', 'unidad': 'jornada máxima semanal',
         'texto': 'impulsar la jornada máxima de 35 horas semanales en instituciones públicas y privadas',
         'contexto': "impulsarem l'opció de les 35 hores"},
        {'valor': '30 %', 'unidad': 'contratación mínima de mujeres',
         'texto': 'obligar a contratar un mínimo del 30 % de mujeres en las empresas de más de 50 trabajadores',
         'contexto': "Establir un 30% mínim d'obligada contractació de dones"},
        {'valor': '6 % PIB', 'unidad': 'gasto educativo',
         'texto': 'alcanzar en la legislatura un gasto educativo de al menos el 6 % del PIB',
         'contexto': 'al menys, el 6% del PIB'},
        {'valor': '1,75 % PIB', 'unidad': 'financiación pública de las universidades',
         'texto': 'subir la financiación pública de las universidades hasta el 1,75 % del PIB',
         'contexto': "fins arribar a l'1,75% del PIB"},
        {'valor': '45.479', 'unidad': 'plazas universitarias públicas',
         'texto': 'crear 45.479 plazas públicas en la universidad, nuevas o por conversión de plazas privadas',
         'contexto': 'Creació de 45.479 places públiques'},
        {'valor': '33 %', 'unidad': 'peso de las finanzas locales',
         'texto': 'llevar al 33 % el peso de las finanzas locales en la administración',
         'contexto': 'situar en un 33%'},
        {'valor': '50.000 millones', 'unidad': 'fondo de cooperación local (pesetas)',
         'texto': 'dotar con 50.000 millones el fondo de cooperación local, frente a los 4.000 actuales',
         'contexto': 'dotació inicial de 50.000 milions'},
        {'valor': '20 %', 'unidad': 'reducción de CO2 en 2005',
         'texto': 'reducir un 20 % el dióxido de carbono vertido a la atmósfera',
         'contexto': "d'un 20% del biòxid de carboni"},
    ],
    'plazos': [
        {'prueba': "Reducció, per al 2005, dels contaminants vessats a l'atmosfera",
         'plazo': '2005', 'texto': 'Reducir un 20 % el dióxido de carbono vertido a la atmósfera'},
        {'prueba': "duplicació per l'any 2005 de l'energia obtinguda",
         'plazo': '2005', 'texto': 'Duplicar la energía obtenida de fuentes renovables'},
    ],
    'orden_plazos': ['2005'],
    'deroga': {},
}

NOTA = (
    'El PDF ({pdf}) es un escaneo sin texto; el texto sale de su transcripción por OCR (Tesseract en catalán), con corrección automática y revisión parcial. '
    'Cada una de las siete partes del programa es un bloque y cada viñeta, punto numerado o párrafo con un compromiso cuenta como propuesta ({n} en total); '
    'el título es su primera frase. Las notas explicativas, los títulos y el anexo no se cuentan. '
    'La categoría es la de la parte. Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. '
    'El número de página es el del PDF.'
)

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA.replace('{pdf}', CFG['pdf']).replace('{n}', str(len(datos['medidas'])))
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
