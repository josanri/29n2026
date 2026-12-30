"""Extrae las propuestas en viñetas del programa de CiU para el 20N de 2011.

Los capítulos tienen portadillas y los epígrafes del cuerpo, numeración
decimal. Word separa los marcadores Symbol y Courier del texto en Verdana.
La posición horizontal permite conservar los puntos subordinados.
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
from itertools import groupby

import fitz

from regional_build import build, run
from regional_catalan import KEYWORDS, TERRITORIES
from regional_programs_lib import Text, clean, short

BLOQUES = [
    (7, 'Reactivar l’economia productiva i crear ocupació', 'empleo'),
    (48, 'Polítiques de benestar davant la crisi', 'social'),
    (81, 'Eixos de futur', 'innovacion'),
    (106, 'Qualitat democràtica', 'democracia'),
    (117, 'Europa i el món', 'exterior'),
    (126, 'Una nova etapa de la política catalana a Madrid', 'territorio'),
]
EPIGRAFE = re.compile(r'^\d\s*\.(?:\s*\d+(?:\s*\.\s*\d+)*)?\s*\.?\s*')
TEMAS = [
    (r'fiscal|tribut|finançament', 'fiscalidad'),
    (r'pension|gent gran|discapacitat|pobresa', 'social'),
    (r'sistema electoral|qualitat democràtica', 'democracia'),
    (r'emancipació|racionalització horària', 'familia'),
    (r'indústria|empresa|comerç|terciari', 'empleo'),
]
ROTULOS = {'Impost sobre la renda:', 'Reforma de l’Impost sobre Societats', 'De manera concreta:'}
PACTE_FISCAL = 'És per aquest motiu que CiU impulsarà un Pacte Fiscal'


def lineas(pagina):
    piezas = []
    for bloque in pagina.get_text('dict')['blocks']:
        if bloque['type'] != 0:
            continue
        for linea in bloque['lines']:
            spans = [s for s in linea['spans'] if s['text'].strip()]
            if not spans:
                continue
            x, y, *_ = linea['bbox']
            texto = ''.join(s['text'] for s in linea['spans']).strip()
            if 49 < y < 774 and not texto.isdigit():
                fuente = spans[0]['font']
                if fuente == 'CourierNewPSMT' and texto == 'o':
                    texto = '◦'
                piezas.append((round(spans[0]['origin'][1]), x, spans[0]['size'], fuente, texto))
    for y, grupo in groupby(sorted(piezas), key=lambda pieza: pieza[0]):
        fila = list(grupo)
        _, x, tamano, fuente, _ = fila[0]
        yield y, x, tamano, fuente, clean(' '.join(t for _, _, _, _, t in fila))


def extraer(doc):
    bloques = [{'page': p, 'title': t, 'category': c} for p, t, c in BLOQUES]
    secciones, medidas = [], []
    cuerpo = Text()
    pagina_medida = sangria = None
    prosa = False

    def cerrar_medida():
        nonlocal cuerpo, pagina_medida
        texto = cuerpo.value()
        if texto:
            medidas.append({'section': len(secciones) - 1, 'page': pagina_medida,
                            'title': short(texto.split('\n')[0]), 'text': texto})
        cuerpo = Text()
        pagina_medida = None

    def abrir_seccion(encabezado, pagina):
        tema = ' '.join(encabezado)
        cat = next((c for patron, c in TEMAS + KEYWORDS if re.search(patron, tema, re.I)), None)
        secciones.append({'block': bloque, 'page': pagina, 'title': tema, 'category': cat})
        encabezado.clear()

    for bloque, (inicio, titulo, categoria) in enumerate(BLOQUES):
        fin = BLOQUES[bloque + 1][0] if bloque + 1 < len(BLOQUES) else 139
        secciones.append({'block': bloque, 'page': inicio, 'title': titulo, 'category': categoria})
        for pagina in range(inicio + 1, fin):
            encabezado = []
            anterior_y = None
            for y, x, tamano, fuente, texto in lineas(doc[pagina - 1]):
                titulo_numerado = EPIGRAFE.match(texto)
                if titulo_numerado and (tamano >= 13 or ('.' in titulo_numerado[0][2:] and x < 100)
                                         or (bloque == 5 and 'Bold' in fuente and x < 65)):
                    cerrar_medida()
                    if encabezado:
                        abrir_seccion(encabezado, pagina)
                    encabezado.append(texto[titulo_numerado.end():])
                    titulo_y, titulo_x = y, x
                    continue
                if (encabezado and 0 < y - titulo_y <= 18 and x >= titulo_x - 2
                        and 'Bold' in fuente and not texto.startswith(('−', '•', '◦'))):
                    encabezado.append(texto)
                    titulo_y = y
                    continue
                if encabezado:
                    abrir_seccion(encabezado, pagina)
                if texto.startswith(('−', '•', '◦')):
                    detalle = texto[1:].strip()
                    if detalle in ROTULOS:
                        cerrar_medida()
                    elif pagina_medida is not None and (x > sangria + 13 or texto.startswith('◦') or detalle.startswith('o ')):
                        cuerpo.cut()
                        cuerpo.add('– ' + detalle.removeprefix('o '))
                    else:
                        cerrar_medida()
                        pagina_medida, sangria = pagina, x
                        prosa = False
                        cuerpo.add(detalle)
                elif pagina == 129 and texto.startswith(PACTE_FISCAL):
                    cerrar_medida()
                    pagina_medida, sangria, prosa = pagina, x, True
                    cuerpo.add(texto)
                elif pagina_medida is not None:
                    if (not prosa and x <= sangria + 2) or (prosa and anterior_y is not None and y - anterior_y > 20):
                        cerrar_medida()
                    else:
                        if texto.startswith(''):
                            cuerpo.cut()
                            texto = '– ' + texto[1:].lstrip()
                        cuerpo.add(texto)
                anterior_y = y
            if encabezado:
                abrir_seccion(encabezado, pagina)
        cerrar_medida()
    return bloques, secciones, medidas


HEAD = {
    'id': 'ciu', 'partido': 'Convergència i Unió', 'siglas': 'CiU', 'comunidad': 'Cataluña',
    'color': '#1b4f9c', 'colorClaro': '#b3c9e6',
    'programa': 'Programa electoral de CiU',
    'subtitulo': 'Programa de Convergència i Unió para las elecciones generales del 20 de noviembre de 2011',
    'elecciones': 'Elecciones generales · 20 de noviembre de 2011',
    'pdf': '/2011/generales/programas/ciu-programa-20n-2011.pdf',
    'fuentePdf': 'https://politica.elpais.com/especiales/2011/elecciones_20n/documentos/programa_ciu.pdf',
    'paginas': 138, 'fechaPdf': '2011-10-17',
    'presentacion': {'titulo': 'Introducció', 'texto': ''},
    'unidadMedida': 'propuesta', 'unidadMedidas': 'propuestas',
    'notaMetodo': 'Se reproduce la edición catalana conservada por El País. Se cuentan las viñetas principales de los capítulos y del anexo sobre la relación de Cataluña con el Estado, además del compromiso en prosa que define el pacto fiscal. Las viñetas subordinadas se conservan dentro de su propuesta, con la página del PDF.',
}
FIGURAS = [
    ('5.000 €', 'por contratación', 'Subvención directa por contratar en empresas de menos de 250 trabajadores', 'subvenció directa de 5.000 euros'),
    ('100%', 'de la prestación', 'Capitalización del paro en un pago único', 'pagament únic al 100% de la capitalització'),
    ('4%', 'de IVA', 'Prórroga del tipo superreducido para la compra de vivienda', "d’habitatge durant el 2012 i 2013"),
    ('6%', 'del PIB', 'Objetivo de gasto educativo', '6 % del PIB a despesa educativa'),
    ('2%', 'del PIB', 'Objetivo de gasto en investigación, desarrollo e innovación', '2% del PIB a activitats de R+D+i'),
    ('30%', 'de reducción de emisiones', 'Objetivo que propone para la UE en 2020', 'el situï en el 30%'),
]
PLAZOS = [
    ('2012–2013', 'Mantener el IVA superreducido para la compra de vivienda', "d’habitatge durant el 2012 i 2013"),
    ('2015', 'Alcanzar el 0,7 % en ayuda oficial al desarrollo', 'l’horitzó del 2015 com a compromís'),
    ('2020', 'Elevar el objetivo europeo de reducción de emisiones al 30 %', 'el situï en el 30%'),
]
DEROGACIONES = [
    ('derogació del paràgrafs segon i tercer de l’Annex III', 'Párrafos segundo y tercero del anexo III del Real Decreto 1513/2006'),
]


if __name__ == '__main__':
    with fitz.open(sys.argv[1]) as doc:
        assert len(doc) == HEAD['paginas']
        bloques, secciones, medidas = extraer(doc)
    assert len(medidas) == 966
    run(build(HEAD, bloques, secciones, medidas, TERRITORIES, FIGURAS, PLAZOS, DEROGACIONES), sys.argv)
