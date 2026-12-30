"""Extrae el programa electoral de Convergència i Unió (CiU) para las generales del 9 de marzo de 2008 (37 páginas).

Edición oficial en castellano («Nuestros compromisos — Programa Electoral 2008»), archivada en PADICAT
(ciu.cat/media/24130.pdf, creada el 26 de febrero de 2008). Tipografía uniforme Times New Roman de 12 pt
con viñetas principales en SymbolMT («•») y subviñetas («¾»).

Estructura:
- Página 1: portada.
- Página 2: presentación firmada por J. A. Duran Lleida.
- Páginas 3-35: 13 bloques con portadilla previa y propuestas encabezadas por viñeta («•»). Las subviñetas («¾»)
  se conservan dentro de su propuesta como «– ...». El bloque 12 tiene tres subtítulos en negrita.
- Páginas 36-37: bloque 14 («El compromiso con la calidad democrática») con 5 párrafos de compromiso («Queremos...»).

Uso: python scripts/programas/extract_ciu_2008.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
import prog_lib  # noqa: E402
from prog_lib import ejecutar  # noqa: E402

BLOQUES_META = [
    (3, 'Nuestro primer compromiso es Catalunya'),
    (6, 'Compromiso con la familia'),
    (9, 'Compromiso con la educación'),
    (11, 'Compromiso con la inmigración: integración y cohesión social'),
    (13, 'Compromiso con la vivienda'),
    (15, 'Compromiso con la seguridad y la justicia'),
    (18, 'Compromiso con las pensiones'),
    (20, 'Compromiso con los emprendedores, el tejido productivo, la economía creativa y la economía social de mercado'),
    (23, 'Compromiso para una ocupación plena y con lugares de trabajo de calidad'),
    (25, 'Compromiso con la sostenibilidad'),
    (27, 'Compromiso con la mejora de las infraestructuras'),
    (30, 'Compromiso con los ciudadanos y las ciudadanas'),
    (33, 'Compromiso con Europa y el mundo'),
    (36, 'El compromiso con la calidad democrática'),
]

SUBTITULOS_B12 = {
    'Una administración más eficiente',
    'Igualdad de género',
    'Atención a las necesidades de las personas',
}

ENCABEZADOS_IGNORAR = {
    'Nuestro primer compromiso es Catalunya',
    'Y por eso CiU se compromete a:',
    '1. Compromiso con la familia',
    '2. Compromiso con la educación',
    '3. Compromiso con la inmigración: integración y cohesión social',
    '4. Compromiso con la vivienda',
    '5. Compromiso con la seguridad y la justicia',
    '6. Compromiso con las pensiones',
    '7. Compromiso con los emprendedores, el tejido productivo, la economía creativa y la',
    'economía social de mercado',
    '8. Compromiso para una ocupación plena y con lugares de trabajo de calidad',
    '9. Compromiso con la sostenibilidad',
    '10. Compromiso con la mejora de las infraestructuras',
    '11. Compromiso con los ciudadanos y las ciudadanas',
    '12. Compromiso con Europa y el mundo',
    'El compromiso con la calidad democrática',
}

INTRO_FAMILIA = (
    'La familia tiene un valor como célula básica de la sociedad. Es también un núcleo de solidaridad '
    'intergeneracional. El país necesita fomentar la natalidad. Es necesario que quien quiera tener un hijo, '
    'lo pueda hacer. Otorgar más protección a la familia es una inversión de futuro.\n\n'
    'Nos proponemos impulsar una política integral de apoyo a la familia con hijos y/o abuelos a su cargo '
    'basada en más ayudas económicas y más apoyo para conciliar la vida familiar y laboral.'
)

PRESENTACION = (
    'El día 9 de marzo nos jugamos mucho. El Gobierno que salga vencedor intentará decidir nuestro futuro '
    'económico, nuestra cohesión social y nuestro prestigio. Sólo Convergència i Unió puede condicionar el '
    'futuro Gobierno y por eso nuestro papel será más decisivo que nunca.\n\n'
    'Sólo si somos decisivos Catalunya volverá a ser respetada. Queremos recuperar el respeto por nuestro país.\n\n'
    'Sólo si somos decisivos podremos aplicar las medidas que proponemos. Sólo si lo somos, podremos resolver '
    'las cuestiones que de verdad preocupan a la gente: educación, inmigración, infraestructuras, sanidad, '
    'ocupación... Si no nos esforzamos nosotros en todo esto, no nos lo resolverá nadie.\n\n'
    'Tienes en tus manos los compromisos que CiU y yo asumimos personalmente con Catalunya. También está en '
    'tus manos poder hacerlos realidad a partir del 9 de marzo.\n\n'
    'Juntos lo conseguiremos.\n\n'
    'J. A. Duran Lleida'
)


def _limpia_linea(texto):
    texto = texto.replace('\u00a0', ' ').replace('\u00ad', '')
    return re.sub(r'[ \t]+', ' ', texto).strip()


def _unir_lineas(lineas):
    res = ''
    for x in lineas:
        x = _limpia_linea(x)
        if not x:
            continue
        if res and re.search(r'[a-záéíóúñ]-$', res) and re.match(r'[a-záéíóúñ]', x):
            res = res[:-1] + x
        else:
            res = f'{res} {x}'.strip()
    return res


def _formatear_punto(piezas_principales, subpuntos):
    principal = _unir_lineas(piezas_principales)
    if not subpuntos:
        return principal
    subs = [f'– {_unir_lineas(sp)}' for sp in subpuntos if _unir_lineas(sp)]
    if principal:
        return principal + '\n\n' + '\n\n'.join(subs)
    return '\n\n'.join(subs)


def _titulo_desde_texto(completo, subtitulo_b12=None):
    # Si el punto tiene subviñetas y la línea principal es corta (p. ej. «Impulsar el ahorro»), esa línea es el título.
    if '\n\n' in completo:
        cab, resto = completo.split('\n\n', 1)
        cab_limpia = cab.rstrip(' .:')
        if len(cab_limpia) <= 125:
            return cab_limpia, resto
    m = re.match(r'^([^.?!]{10,125})[.?!]\s+(.*)$', completo, re.S)
    if m:
        return m.group(1).strip().rstrip(':'), m.group(2).strip()
    if len(completo) <= 125:
        return completo.rstrip(' .:'), ''
    corto = completo[:122].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
    return corto, completo


def parse(doc):
    assert len(doc) == 37, f'Esperadas 37 páginas, hay {len(doc)}'
    apartados = [{'titulo': titulo, 'pagina': pag, 'intro': [INTRO_FAMILIA] if i == 2 else []}
                 for i, (pag, titulo) in enumerate(BLOQUES_META, 1)]
    paginas_portadilla = {pag: idx for idx, (pag, _) in enumerate(BLOQUES_META, 1)}

    puntos = []
    bloque_actual = 0
    subtitulo_actual = None

    for pag in range(3, 38):
        if pag in paginas_portadilla:
            bloque_actual = paginas_portadilla[pag]
            subtitulo_actual = None
            continue

        lineas_raw = [_limpia_linea(l) for l in doc[pag - 1].get_text().splitlines()]
        lineas = [l for l in lineas_raw if l]
        # Primera línea suele ser el número de página.
        if lineas and lineas[0] == str(pag):
            lineas = lineas[1:]

        if bloque_actual == 14:
            # Página 37: 5 párrafos «Queremos...» separados por línea en blanco o inicio «Queremos».
            parrafos = []
            buf = []
            for l in lineas:
                if l in ENCABEZADOS_IGNORAR:
                    continue
                if l.startswith('Queremos ') and buf:
                    parrafos.append(_unir_lineas(buf))
                    buf = [l]
                else:
                    buf.append(l)
            if buf:
                parrafos.append(_unir_lineas(buf))
            for p_txt in parrafos:
                tit, txt = _titulo_desde_texto(p_txt)
                puntos.append({'apartado': 14, 'pagina': pag, 'titulo': tit, 'texto': txt})
            continue

        # Páginas 4-35: propuestas con viñeta «•» y posibles subviñetas «¾».
        actual = None  # {'pagina': int, 'main': [str], 'subs': [[str]]}

        def cerrar():
            nonlocal actual
            if actual is None:
                return
            completo = _formatear_punto(actual['main'], actual['subs'])
            tit, txt = _titulo_desde_texto(completo, subtitulo_actual)
            puntos.append({'apartado': bloque_actual, 'pagina': actual['pagina'], 'titulo': tit, 'texto': txt})
            actual = None

        en_intro_familia = (pag == 7)
        for l in lineas:
            if l in ENCABEZADOS_IGNORAR:
                continue
            if bloque_actual == 12 and l in SUBTITULOS_B12:
                cerrar()
                subtitulo_actual = l
                continue
            if l.startswith('•'):
                en_intro_familia = False
                cerrar()
                actual = {'pagina': pag, 'main': [l[1:].strip()], 'subs': []}
                continue
            if en_intro_familia:
                continue
            if l.startswith('¾'):
                assert actual is not None, f'Subviñeta sin viñeta en página {pag}: {l}'
                actual['subs'].append([l[1:].strip()])
                continue
            if actual is not None:
                if actual['subs']:
                    actual['subs'][-1].append(l)
                else:
                    actual['main'].append(l)
        cerrar()

    return apartados, puntos


POR_BLOQUE = {
    1: 'territorio',
    2: 'familia',
    3: 'educacion',
    4: 'inmigracion',
    5: 'vivienda',
    6: 'justicia',
    7: 'social',
    8: 'innovacion',
    9: 'empleo',
    10: 'energia',
    11: 'infraestructuras',
    12: 'administracion',
    13: 'exterior',
    14: 'democracia',
}

EXCEPCIONES = {
    'infraestructuras': [6, 88, 90],
    'democracia': [9],
    'identidad': [11, 117],
    'fiscalidad': [14, 15, 16, 17, 18, 47, 61, 68, 69],
    'familia': [29, 66, 84],
    'seguridad': [53, 54, 55, 56, 108],
    'empleo': [62, 64, 70, 74],
    'energia': [76],
    'administracion': [102],
    'social': [107, 109, 110, 111, 130],
    'sanidad': [112, 113],
    'territorio': [127],
}

CFG = {
    'id': 'ciu',
    'partido': 'Convergència i Unió',
    'siglas': 'CiU',
    'comunidad': 'Cataluña',
    'color': '#1b4f9c',
    'claro': '#b3c9e6',
    'programa': 'Nuestros compromisos',
    'subtitulo': 'Programa Electoral 2008 · Elecciones generales del 9 de marzo de 2008',
    'elecciones': 'Elecciones generales · 9 de marzo de 2008',
    'pdf': '/2008/generales/programas/ciu-nuestros-compromisos-9m-2008.pdf',
    'fuente': 'https://wayback.padicat.cat/wayback/20080309id_/http://www.ciu.cat/media/24130.pdf',
    'paginas': 37,
    'fecha': '2008-02-26',
    'total': 130,
    'unidad': 'propuesta',
    'presentacion_titulo': 'Presentación',
    'presentacion': PRESENTACION,
    'observaciones': [
        'Edición oficial en castellano («Nuestros compromisos — Programa Electoral 2008»), conservada en el archivo web '
        'PADICAT de la Biblioteca de Catalunya (copia de ciu.cat del 9 de marzo de 2008; PDF creado el 26 de febrero de 2008).',
        'Se cuentan las 125 propuestas con viñeta principal de los bloques 1 a 13 y los 5 párrafos de compromiso '
        '(«Queremos…») del bloque 14 sobre calidad democrática. Las subviñetas se conservan dentro de su propuesta.',
    ],
    'categorias': POR_BLOQUE,
    'excepciones': EXCEPCIONES,
    'cifras': [
        {'valor': '1.500 millones €', 'unidad': 'pendientes de 2007 y 2008',
         'texto': 'Abono de las inversiones del Estado pendientes en Cataluña (disposición adicional tercera)',
         'contexto': 'el abono de los 1.500 millones de euros'},
        {'valor': '235', 'unidad': 'nuevas competencias',
         'texto': 'Traspaso de las competencias que el nuevo Estatuto otorga a Cataluña',
         'contexto': 'traspaso de las 235 nuevas competencias'},
        {'valor': '1.000 € / 600 €', 'unidad': 'al año por hijo',
         'texto': 'Prestación universal de Seguridad Social (0-3 años y 3-18 años)',
         'contexto': '1.000 € al año por cada hijo de entre 0 a 3 años y de 600 €'},
        {'valor': '100 €', 'unidad': 'al mes',
         'texto': 'Ampliar la ayuda por hijo a todas las familias con menores de 6 años',
         'contexto': 'período de cobro de 100 euros al mes'},
        {'valor': '50 %', 'unidad': 'más en deducciones del IRPF',
         'texto': 'Aumentar las deducciones del tramo estatal por hijos y abuelos a cargo',
         'contexto': 'Aumentar un 50% las deducciones del tramo estatal del IRPF'},
        {'valor': '4 semanas', 'unidad': 'permiso de paternidad',
         'texto': 'Ampliar el permiso de paternidad de dos a cuatro semanas',
         'contexto': 'permiso de paternidad de dos a cuatro semanas'},
        {'valor': '50 %', 'unidad': 'del salario o SMI',
         'texto': 'Excedencia voluntaria remunerada hasta que el hijo cumpla un año',
         'contexto': 'cobrando el 50% del salario o bien el salario mínimo'},
        {'valor': '×4', 'unidad': 'recursos en vivienda',
         'texto': 'Suprimir el Ministerio de Vivienda y multiplicar por cuatro los recursos transferidos',
         'contexto': 'multiplicar por cuatro los recursos destinados a la vivienda'},
        {'valor': '4 %', 'unidad': 'de IVA',
         'texto': 'Reducir el IVA aplicable a cualquier vivienda protegida',
         'contexto': 'reducir al 4% el IVA que se aplica a cualquier vivienda protegida'},
        {'valor': '70 %', 'unidad': 'de la base reguladora',
         'texto': 'Subir las pensiones de viudedad desde el 52 % actual al final de la legislatura',
         'contexto': 'el 70% de la base reguladora, en lugar del 52% actual'},
        {'valor': '700 €', 'unidad': 'al mes',
         'texto': 'Cuantía mínima para cualquier pensión de viudedad al final de la legislatura',
         'contexto': 'por debajo de los 700 € mensuales'},
        {'valor': '15 % / 20 % / 25 %', 'unidad': 'Impuesto de Sociedades',
         'texto': 'Rebaja de tipos para microempresas y cooperativas (15 %), pymes (20 %) y general (25 %)',
         'contexto': 'Microempresas (creación de un nuevo tipo) 15%'},
        {'valor': '2 años', 'unidad': 'aplazamiento fiscal',
         'texto': 'Aplazamiento de impuestos para emprendedores',
         'contexto': 'Aplazamiento durante 2 años de los impuestos'},
        {'valor': '500', 'unidad': 'profesionales en origen',
         'texto': 'Contratación de promotores en países de destino para internacionalizar pymes',
         'contexto': 'contratación de 500 profesionales directamente en los países de origen'},
        {'valor': '60 %', 'unidad': 'del salario medio',
         'texto': 'Aumentar el salario mínimo interprofesional en los cuatro años siguientes',
         'contexto': 'alrededor del 60% del salario medio, en los 4 años venideros'},
        {'valor': '50 %', 'unidad': 'menos en publicidad',
         'texto': 'Recortar el gasto en publicidad institucional del Gobierno',
         'contexto': 'Reduciremos al menos un 50% los gastos en publicidad'},
        {'valor': '0,7 %', 'unidad': 'del PIB',
         'texto': 'Aumentar los recursos destinados a la cooperación al desarrollo',
         'contexto': 'destinan hasta el 0,7% del PIB'},
    ],
    'plazos': [
        {'plazo': 'Esta legislatura', 'texto': 'Pensiones de viudedad al 70 % de la base reguladora',
         'prueba': 'Al acabar la legislatura, las pensiones de viudedad'},
        {'plazo': 'Esta legislatura', 'texto': 'Pensión mínima de viudedad de 700 € y jubilación en el SMI',
         'prueba': 'Al final de la legislatura, ninguna pensión de viudedad'},
        {'plazo': 'En 4 años', 'texto': 'Subir el salario mínimo alrededor del 60 % del salario medio',
         'prueba': 'en los 4 años venideros'},
        {'plazo': '2008-2014', 'texto': 'Plan de inversiones del Estado en Cataluña con plan de choque inmediato',
         'prueba': 'definir un plan de inversiones 2008-2014 para Catalunya'},
        {'plazo': '2030', 'texto': 'Pacto de Estado sobre la energía con horizonte 2030',
         'prueba': 'fije como horizonte el año 2030'},
    ],
    'orden_plazos': ['Esta legislatura', 'En 4 años', '2008-2014', '2030'],
    'deroga': {},
}


def _con_intros(construir_original):
    def construir(cfg, apartados, puntos):
        programa = construir_original(cfg, apartados, puntos)
        for bloque, apartado in zip(programa['bloques'], apartados):
            bloque['intro'] = '\n\n'.join(apartado.get('intro', []))
        return programa
    return construir


if __name__ == '__main__':
    prog_lib.construir = _con_intros(prog_lib.construir)
    ejecutar(CFG, parse)
