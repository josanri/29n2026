"""Extrae las propuestas de las páginas 4–27 del programa del PSC del 27S.

El cuerpo se lee por columnas. Interstate Bold y los rótulos en mayúsculas
marcan los temas. Cada viñeta principal o inciso del pacto fiscal es una
propuesta; las listas sangradas se conservan dentro de su viñeta.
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

from prog_lib import unir
from regional_build import build, run
from regional_catalan import KEYWORDS, TERRITORIES
from regional_programs_lib import Text, short

BLOQUES = [
    (4, 'Hacer crecer la economía, repartir la riqueza y crear ocupación', 'empleo'),
    (11, 'Una Agenda por la Igualdad', 'social'),
    (19, 'La regeneración institucional y democrática', 'democracia'),
    (26, 'Un nuevo acuerdo entre Cataluña y el resto de España', 'territorio'),
]
INCISO = re.compile(r'^([a-f]\))\s*')
ANIDADO = re.compile(r'^(?:\d+[.)]|[–—-])\s+')
PROSA = (
    'Por otra parte, es imprescindible llevar a cabo una evaluación',
    'Se procederá a la revisión urgente',
    'Defendemos una reforma federal de la Constitución',
)
TEMAS = [
    (r'vivienda|ninguna familia sin hogar', 'vivienda'),
    (r'sistema electoral', 'democracia'),
    (r'sistema centrado en las personas|profesionales y su reconocimiento|protección de la salud', 'sanidad'),
    (r'formación profesional|universidades', 'educacion'),
    (r'investigación', 'innovacion'),
    (r'fortaleciendo el catalán|medios públicos|el deporte', 'identidad'),
    (r'un solo pueblo', 'inmigracion'),
    (r'tercer sector|envejecimiento|derechos LGBT|cultura de las capacidades', 'social'),
    (r'país para jóvenes', 'familia'),
    (r'sector financiero', 'fiscalidad'),
    (r'giro económico necesario en la zona euro', 'exterior'),
]


def lineas(pagina):
    filas = []
    for bloque in pagina.get_text('dict')['blocks']:
        if bloque['type'] != 0:
            continue
        for linea in bloque['lines']:
            x, y, *_ = linea['bbox']
            spans = linea['spans']
            texto = re.sub(r'[^\S\n]+', ' ', ''.join(s['text'] for s in spans)).strip()
            if 65 <= y < 570 and texto and spans[0]['font'].startswith('Interstate'):
                filas.append((x >= 400, y, x, spans[0]['font'], texto))
    return sorted(filas)


def extraer(doc):
    bloques = [{'title': titulo, 'page': pagina, 'category': categoria} for pagina, titulo, categoria in BLOQUES]
    secciones, medidas = [], []
    cuerpo = Text()
    encabezado = []
    bloque = -1
    pagina_medida = None
    prosa = False

    def cerrar_medida():
        nonlocal cuerpo
        if cuerpo.value():
            completo = cuerpo.value()
            medidas.append({'section': len(secciones) - 1, 'page': pagina_medida,
                            'title': short(completo.split('\n')[0]), 'text': completo})
            cuerpo = Text()

    def abrir_seccion(titulo, pagina):
        titular = titulo.capitalize() if titulo.isupper() else titulo
        categoria = next((cat for patron, cat in TEMAS + KEYWORDS if re.search(patron, titulo, re.I)), None)
        secciones.append({'block': bloque, 'title': titular, 'page': pagina, 'category': categoria})

    for pagina in range(4, 28):
        if pagina in {b['page'] for b in bloques}:
            cerrar_medida()
            bloque += 1
            abrir_seccion(bloques[bloque]['title'], pagina)
            secciones[-1]['category'] = bloques[bloque]['category']
        for derecha, y, x, fuente, texto in lineas(doc[pagina - 1]):
            sangria = x - (449 if derecha else 57)
            if sangria < 4 and ('Bold' in fuente or (texto.isupper() and len(texto) > 10)):
                cerrar_medida()
                if encabezado and (derecha != previo[0] or y - previo[1] > 16):
                    abrir_seccion(unir(encabezado), pagina)
                    encabezado.clear()
                encabezado.append(texto)
            else:
                if encabezado:
                    abrir_seccion(unir(encabezado), pagina)
                    encabezado.clear()
                inciso = pagina >= 26 and INCISO.match(texto)
                if (texto.startswith('•') and sangria <= 4) or inciso or texto.startswith(PROSA):
                    cerrar_medida()
                    pagina_medida = pagina
                    prosa = texto.startswith(PROSA)
                    cuerpo.add(INCISO.sub('', texto).lstrip('• '))
                elif cuerpo.paragraphs:
                    sigue_prosa = prosa and derecha == previo[0] and 0 < y - previo[1] < 16
                    if sangria < 4 and not sigue_prosa and not texto.startswith(('–', '—')):
                        cerrar_medida()
                    else:
                        if ANIDADO.match(texto) or texto.startswith('•'):
                            cuerpo.cut()
                        cuerpo.add(texto)
            previo = derecha, y
        if encabezado:
            abrir_seccion(unir(encabezado), pagina)
            encabezado.clear()
    cerrar_medida()
    return bloques, secciones, medidas


HEAD = {
    'id': 'psc', 'partido': 'Partit dels Socialistes de Catalunya', 'siglas': 'PSC',
    'color': '#e30613', 'colorClaro': '#f5b5ba', 'comunidad': 'Cataluña',
    'programa': 'Soluciones justas y acordadas',
    'subtitulo': 'Nuestro compromiso · Elecciones al Parlament del 27 de septiembre de 2015',
    'elecciones': 'Elecciones al Parlament de Catalunya · 27 de septiembre de 2015',
    'pdf': '/2015/autonomicas/cataluna/programas/psc-soluciones-2015.pdf',
    'fuentePdf': 'https://www.gencat.cat/eapc/revistes/RCDP/Documents_interes/RCDP_54/03_03Prog_electoral_Partit_Socialista_Catalunya.pdf',
    'paginas': 28, 'fechaPdf': '2015-08-28',
    'presentacion': {'titulo': 'Nuestro compromiso', 'texto': ''},
    'unidadMedida': 'propuesta', 'unidadMedidas': 'propuestas',
    'notaMetodo': 'Se usa la edición castellana conservada por la Escola d’Administració Pública de Catalunya. Cada viñeta principal, inciso del pacto fiscal o párrafo con un compromiso explícito seleccionado cuenta como una propuesta. Se excluye el resumen inicial y se conserva la página del PDF.',
}
FIGURAS = [
    ('60%', 'de la remuneración media', 'Objetivo para el salario mínimo interprofesional', '60% de la remuneración media'),
    ('2%', 'del PIB', 'Objetivo de gasto público y privado en I+D', 'gasto en I+D del 2% del PIB'),
    ('100%', 'del coste', 'Cobertura máxima de las becas de comedor escolar', '100% del coste del comedor escolar'),
    ('95%', 'de las subvenciones', 'Subvenciones en concurrencia competitiva', '95% de las subvenciones a particulares y entidades'),
]
PLAZOS = [
    ('Durante la legislatura', 'Acreditación profesional de personas desempleadas o con contratos temporales', 'a lo largo de la legislatura'),
    ('2016–2020', 'Presupuestos suficientes para el objetivo de inversión en I+D', 'presupuestos para el período 2016-2020'),
    ('2050', 'Descarbonizar la economía', 'descarbonizar la economía para el año 2050'),
]
DEROGACIONES = [
    ('derogando las reformas que CiU', 'Reformas del impuesto de sucesiones y donaciones'),
    ('derogación de la reforma laboral del PP', 'Reforma laboral del PP'),
    ('Derogaremos la modificación de la ley de la CCMA', 'Modificación de la ley de la Corporació Catalana de Mitjans Audiovisuals'),
]


if __name__ == '__main__':
    with fitz.open(sys.argv[1]) as doc:
        assert len(doc) == HEAD['paginas']
        bloques, secciones, medidas = extraer(doc)
    assert len(medidas) == 404
    run(build(HEAD, bloques, secciones, medidas, TERRITORIES, FIGURAS, PLAZOS, DEROGACIONES), sys.argv)
