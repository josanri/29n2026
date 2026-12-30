"""Extrae las propuestas de Junts para el 14F.

El índice distingue el compromiso institucional y cinco ejes de gobierno.
Los títulos de sector usan Steradian Bold de 14 puntos. Las viñetas están
en una línea propia, con sangría 86–90 para las principales y mayor para
las anidadas. Se conserva la continuación al pasar de página.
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
    (11, 'El compromís de les institucions de la Generalitat amb la independència', 'territorio'),
    (25, 'Benestar, cohesió social i polítiques d’igualtat', 'social'),
    (168, 'Economia dinàmica i pròspera en transició', 'empleo'),
    (225, 'Cohesió territorial i medi ambient', 'territorio'),
    (270, 'Bon govern i nova governança', 'administracion'),
    (319, 'Amb vocació de lideratge internacional', 'exterior'),
]
ESTRATEGIA = (
    'Com a primer pas, Junts per Catalunya es compromet',
    'Proposarem un acord a la majoria independentista',
    'Per avançar, el procés d’independència',
    'Qualsevol negociació, a la qual',
    'Davant de l’escenari probable',
    'Finalment, quan la ciutadania',
)
INDICES = {25, 50, 109, 133, 168, 225, 240, 270, 292, 319}
PORTADILLAS = {167, 224, 269, 318}
NUMERADA = re.compile(r'^(?:[1-9]|10)\. (?=\S)')
TEMAS = [
    (r'formació professional', 'educacion'),
    (r'economia circular|aprofitaments forestals', 'energia'),
    (r'patrimoni turístic', 'empleo'),
    (r'seguretat, protecció civil', 'seguridad'),
    (r'diversitat religiosa', 'identidad'),
]


def lineas(pagina):
    filas = []
    for bloque in pagina.get_text('dict')['blocks']:
        if bloque['type'] != 0:
            continue
        for linea in bloque['lines']:
            spans = [s for s in linea['spans'] if s['text'].strip()]
            if not spans:
                continue
            x = min(s['bbox'][0] for s in spans)
            y = spans[0]['origin'][1]
            texto = re.sub(r'\s+', ' ', ''.join(s['text'] for s in linea['spans'])).strip()
            if 65 <= y < 790:
                filas.append((y, x, spans[0]['size'], spans[0]['font'], texto))
    return sorted(filas, key=lambda fila: (round(fila[0] / 4), fila[1]))


def sin_indice(filas):
    inicio = next(i for i, fila in enumerate(filas) if fila[-1] == '·')
    fin = next((i for i in range(inicio + 1, len(filas)) if filas[i][1] < 75), len(filas))
    return filas[:inicio] + filas[fin:]


def extraer(doc):
    bloques = [{'title': titulo, 'page': pagina, 'category': categoria} for pagina, titulo, categoria in BLOQUES]
    secciones, medidas = [], []
    textos = set()
    cuerpo = Text()
    pagina_medida = sangria_medida = None

    def cerrar_medida():
        nonlocal cuerpo, pagina_medida
        if pagina_medida:
            completo = cuerpo.value().removesuffix(' REPETIT')
            assert completo, f'Viñeta sin texto en la página {pagina_medida}'
            if completo not in textos:
                medidas.append({'section': len(secciones) - 1, 'page': pagina_medida,
                                'title': short(completo.split('\n')[0]), 'text': completo})
                textos.add(completo)
        cuerpo = Text()
        pagina_medida = None

    def abrir_seccion(encabezado, pagina):
        tema = ' '.join(encabezado)
        cat = next((cat for patron, cat in TEMAS + KEYWORDS if re.search(patron, tema, re.I)), None)
        secciones.append({'block': bloque, 'title': tema, 'page': pagina, 'category': cat})
        encabezado.clear()

    for bloque, (inicio, titulo, categoria) in enumerate(BLOQUES):
        fin = BLOQUES[bloque + 1][0] - 1 if bloque + 1 < len(BLOQUES) else 341
        if bloque == 0:
            fin = 15
        secciones.append({'block': bloque, 'title': titulo, 'page': inicio, 'category': categoria})
        for pagina in range(inicio, fin + 1):
            if pagina in PORTADILLAS:
                continue
            encabezado = []
            anterior_y = None
            filas = lineas(doc[pagina - 1])
            if pagina in INDICES:
                filas = sin_indice(filas)
            for y, x, tamano, fuente, texto in filas:
                titulo_sector = 65 <= x < 72 and 13.5 <= tamano < 15 and 'Bold' in fuente
                if titulo_sector:
                    cerrar_medida()
                    encabezado.append(texto)
                    continue
                if encabezado:
                    abrir_seccion(encabezado, pagina)
                if x < 75 and 'Bold' in fuente and texto.isupper() and len(texto) > 10:
                    cerrar_medida()
                    continue
                if texto == '·':
                    if x < 100:
                        cerrar_medida()
                        pagina_medida, sangria_medida = pagina, x
                    elif pagina_medida:
                        cuerpo.cut()
                        cuerpo.add('–')
                elif bloque == 0 and texto.startswith(ESTRATEGIA):
                    cerrar_medida()
                    pagina_medida, sangria_medida = pagina, x - 1
                    cuerpo.add(texto)
                elif 51 <= pagina <= 70 and x < 75 and NUMERADA.match(texto):
                    cerrar_medida()
                    pagina_medida, sangria_medida = pagina, x - 1
                    cuerpo.add(NUMERADA.sub('', texto))
                elif pagina_medida:
                    prosa = sangria_medida < 70
                    if (prosa and anterior_y is not None and y - anterior_y > 26) or x <= sangria_medida:
                        cerrar_medida()
                    else:
                        cuerpo.add(texto)
                anterior_y = y
            if encabezado:
                abrir_seccion(encabezado, pagina)
        cerrar_medida()
    return bloques, secciones, medidas


HEAD = {
    'id': 'junts', 'partido': 'Junts per Catalunya', 'siglas': 'Junts',
    'color': '#20c0b2', 'colorClaro': '#b7ebe7', 'comunidad': 'Cataluña',
    'programa': 'Junts per fer. Junts per ser.',
    'subtitulo': 'Programa electoral de Junts per Catalunya para el 14F',
    'elecciones': 'Elecciones al Parlament de Catalunya · 14 de febrero de 2021',
    'pdf': '/2021/autonomicas/cataluna/programas/junts-programa-14f-2021.pdf',
    'fuentePdf': 'https://junts.cat/wp-content/uploads/2026/10/Programa-Electoral-JUNTS-14F.pdf',
    'paginas': 342, 'fechaPdf': '2021-02-08',
    'presentacion': {'titulo': 'Presentació', 'texto': ''},
    'unidadMedida': 'propuesta', 'unidadMedidas': 'propuestas',
    'notaMetodo': 'Se reproduce el catalán del original. Se cuentan las viñetas principales y los diez compromisos numerados de sanidad, y se conservan las listas subordinadas en su texto. También se incluyen compromisos seleccionados en el capítulo de independencia. Se omiten el resumen de 50 medidas, los índices de capítulo y las repeticiones literales.',
}
FIGURAS = [
    ('5.000 M€', 'en cinco años', 'Presupuesto adicional para políticas sanitarias y sociales', '5.000 milions d’euros addicionals'),
    ('0,60%', 'del PIB', 'Objetivo de financiación de las universidades', '0,60% del PIB en cinc anys'),
    ('100%', 'de los impuestos en Cataluña', 'Capacidad de gestión de la Agència Tributària de Catalunya', 'gestionar el 100% dels impostos'),
    ('1.200 €', 'al mes', 'Objetivo inicial del salario mínimo interprofesional', '1.200 € mensuals'),
    ('50', 'habitantes', 'Umbral para extender la red pública de fibra óptica a los núcleos de población', 'totalitat de nuclis de població de més de 50 habitants'),
    ('50.000', 'habitantes', 'Umbral municipal de las zonas de bajas emisiones', 'zones de baixes emissions als municipis de més de 50.000 habitants'),
]
PLAZOS = [
    ('Antes de 2025', 'Completar la reforma horaria, con una actualización del plan a principios de 2022', 'reforma Horària abans del 2025'),
    ('En cinco años', 'Incrementar el presupuesto para políticas sanitarias y sociales', '5.000 milions d’euros addicionals'),
    ('En cinco años', 'Elevar la financiación universitaria al 0,60 % del PIB', '0,60% del PIB en cinc anys'),
]
DEROGACIONES = [
    ('Exigirem la derogació la Llei de Racionalització', 'Ley de Racionalización y Sostenibilidad de la Administración Local'),
]


if __name__ == '__main__':
    with fitz.open(sys.argv[1]) as doc:
        assert len(doc) == HEAD['paginas']
        bloques, secciones, medidas = extraer(doc)
    assert len(medidas) == 1355
    run(build(HEAD, bloques, secciones, medidas, TERRITORIES, FIGURAS, PLAZOS, DEROGACIONES), sys.argv)
