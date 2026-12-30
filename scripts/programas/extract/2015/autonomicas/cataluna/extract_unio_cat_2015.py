"""Extrae las propuestas de La força del seny, el programa de Unió del 27S.

El índice agrupa el documento en nación, personas y economía. Los títulos
de sección están en Helvetica de color. Las viñetas del cuerpo van en Arial
y las de mayor sangría forman listas dentro de la propuesta principal.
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

import fitz

from regional_build import build, run
from regional_catalan import KEYWORDS, TERRITORIES
from regional_programs_lib import Text, short

BLOQUES = [
    (9, 'Nació', 'territorio'),
    (41, 'Persones i família', 'social'),
    (103, 'Ocupació i economia', 'empleo'),
]
TEMAS = [
    (r'participació|transparència|regeneració', 'democracia'),
    (r'eficiència i eficàcia|administració oberta|funció pública', 'administracion'),
    (r'sector i voluntariat|gent gran|discapacitat|afers religiosos', 'social'),
    (r'ensenyament|formació professional|escoles bressol|eixos de la política educativa', 'educacion'),
    (r'comerç|consum|economia social', 'empleo'),
    (r'^aigua$|biodiversitat|medi natural', 'energia'),
]
CONSTITUCIONAL = (
    'Davant el futur de Catalunya i els fets',
    'Així mateix, UNIÓ considera que l’actual situació',
    'La obligació de la política és donar resposta als problemes',
    'En aquesta disposició addicional a la Constitució',
)


def lineas(pagina):
    filas = []
    for bloque in pagina.get_text('dict')['blocks']:
        if bloque['type'] != 0:
            continue
        for linea in bloque['lines']:
            spans = linea['spans']
            x, y, *_ = linea['bbox']
            texto = ''.join(s['text'] for s in spans).strip()
            if 120 <= y < 782 and texto and spans[0]['size'] < 20:
                filas.append((y, x, spans[0]['font'], spans[0]['color'], texto))
    return sorted(filas)


def extraer(doc):
    bloques = [{'page': p, 'title': t, 'category': c} for p, t, c in BLOQUES]
    secciones, medidas = [], []
    cuerpo = Text()
    pagina_medida = sangria = None

    def cerrar_medida():
        nonlocal cuerpo, pagina_medida
        texto = cuerpo.value()
        if pagina_medida is not None and texto:
            medidas.append({'section': len(secciones) - 1, 'page': pagina_medida,
                            'title': short(texto.split('\n')[0]), 'text': texto})
        cuerpo = Text()
        pagina_medida = None

    def abrir_seccion(titulo_pendiente, pagina):
        tema = ' '.join(titulo_pendiente)
        cat = next((c for patron, c in TEMAS + KEYWORDS if re.search(patron, tema, re.I)), None)
        secciones.append({'block': bloque, 'page': pagina, 'title': tema, 'category': cat})
        titulo_pendiente.clear()

    for bloque, (inicio, titulo, categoria) in enumerate(BLOQUES):
        fin = BLOQUES[bloque + 1][0] if bloque + 1 < len(BLOQUES) else 160
        secciones.append({'block': bloque, 'page': inicio, 'title': titulo, 'category': categoria})
        for pagina in range(inicio, fin):
            titulo_pendiente = []
            anterior_y = None
            for y, x, fuente, color, texto in lineas(doc[pagina - 1]):
                titulo_azul = x < 65 and color and 'Bold' in fuente
                if titulo_azul:
                    cerrar_medida()
                    if titulo_pendiente and y - titulo_y > 23:
                        abrir_seccion(titulo_pendiente, pagina)
                    if not texto.casefold().startswith('propostes'):
                        titulo_pendiente.append(texto)
                        titulo_y = y
                    continue
                if titulo_pendiente:
                    abrir_seccion(titulo_pendiente, pagina)
                if texto.startswith('•'):
                    if pagina_medida is None or x <= sangria + 3 or sangria < 65:
                        cerrar_medida()
                        pagina_medida, sangria = pagina, x
                    else:
                        cuerpo.cut()
                        cuerpo.add('– ')
                    cuerpo.add(texto.removeprefix('•').strip())
                elif pagina == 10 and texto.startswith(CONSTITUCIONAL):
                    cerrar_medida()
                    pagina_medida, sangria = pagina, x - 1
                    cuerpo.add(texto)
                elif pagina_medida is not None:
                    if x <= sangria or (sangria < 65 and anterior_y is not None and y - anterior_y > 23):
                        cerrar_medida()
                    else:
                        cuerpo.add(texto)
                anterior_y = y
            if titulo_pendiente:
                abrir_seccion(titulo_pendiente, pagina)
        cerrar_medida()
    return bloques, secciones, medidas


HEAD = {
    'id': 'unio-cat', 'partido': 'Unió Democràtica de Catalunya', 'siglas': 'Unió.cat',
    'color': '#3670a2', 'colorClaro': '#b3cde3', 'comunidad': 'Cataluña',
    'programa': 'La força del seny',
    'subtitulo': 'Programa electoral de Unió para las elecciones al Parlament del 27 de septiembre de 2015',
    'elecciones': 'Elecciones al Parlament de Catalunya · 27 de septiembre de 2015',
    'pdf': '/2015/autonomicas/cataluna/programas/unio-cat-la-forca-del-seny-2015.pdf',
    'fuentePdf': 'https://mdc.csuc.cat/digital/api/collection/eleccionsprog/id/25079/download',
    'paginas': 161, 'fechaPdf': '2015-09-13',
    'presentacion': {'titulo': 'Introducció', 'texto': ''},
    'unidadMedida': 'propuesta', 'unidadMedidas': 'propuestas',
    'notaMetodo': 'Se reproduce la edición catalana de Memòria Digital de Catalunya. Cada viñeta principal cuenta como propuesta y las viñetas subordinadas se conservan en su texto. También se incluyen los párrafos seleccionados sobre la propuesta constitucional. La página es la del PDF.',
}
FIGURAS = [
    ('0,7%', 'del PIB catalán', 'Objetivo de financiación de la cooperación', '0,7% del PIB català a cooperació'),
    ('0,4%', 'del PIB catalán', 'Mínimo de ayuda oficial al desarrollo al final de la legislatura', '0,4 % del PIB de Catalunya al final'),
    ('10 días', 'como máximo', 'Tiempo de respuesta a las consultas ciudadanas', 'un màxim de 10 dies entre la realització'),
    ('15%', 'en el impuesto de sociedades', 'Tipo propuesto para las microempresas', "dirigit a microempreses, així com la rebaixa"),
    ('25%', 'del PIB', 'Objetivo para el peso de la industria en 2020', '25% del PIB industrial pel 2020'),
]
PLAZOS = [
    ('Al final de la legislatura', 'Recuperar la ayuda oficial al desarrollo hasta al menos el 0,4 % del PIB catalán', '0,4 % del PIB de Catalunya al final'),
    ('2020', 'Elevar el peso de la industria al 25 % del PIB', '25% del PIB industrial pel 2020'),
]
DEROGACIONES = [
    ('derogació de la llicència única', 'Licencia deportiva única'),
]


if __name__ == '__main__':
    with fitz.open(sys.argv[1]) as doc:
        assert len(doc) == HEAD['paginas']
        bloques, secciones, medidas = extraer(doc)
    assert len(medidas) == 911
    run(build(HEAD, bloques, secciones, medidas, TERRITORIES, FIGURAS, PLAZOS, DEROGACIONES), sys.argv)
