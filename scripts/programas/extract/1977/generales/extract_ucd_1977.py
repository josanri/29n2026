"""Extrae el programa de Unión de Centro Democrático (UCD) para las generales del 15 de junio de 1977.

El documento es el «Manual para 22 millones de electores» (depósito legal M. 22.405-1977), un librito de 40
páginas impresas que explica la Reforma Política y las elecciones, presenta la coalición y su programa, y da las
listas de candidatos y el procedimiento de votación. El escaneo es del Consello da Cultura Galega
(Fondo Miguel Gutiérrez. Propaganda política na Transición, SOLT-CAR9-14;
https://consellodacultura.gal/detalle-material.php?id=86873); lo localizó y lo envió la Biblioteca del Congreso
de los Diputados. Son 35 pliegos abiertos sin capa de texto, en color, de unos 96 ppp.

El PDF de este sitio tiene una página por página impresa (53 páginas) y se hace en tres pasos:

1. Cada pliego del original es dos imágenes (927 y 279 píxeles de ancho): se pintan como una sola imagen a 96 ppp
   en un PDF intermedio.
2. `python scripts/programas/split_spreads.py <intermedio> <paginas.pdf> <carpeta> --dpi 96 --gris --calidad 70`
   corta los pliegos por el lomo y guarda las páginas de texto en gris (en blanco y negro se pierden letras junto
   al lomo).
3. `scripts/programas/ocr_pages.ps1 <carpeta>` y `python scripts/programas/ocr_text_layer.py <paginas.pdf>
   scripts/data/1977/generales/ucd-ocr.json scripts/data/1977/generales/ucd-transcripcion.txt <salida> --conservar
   --dpi 96` añaden la capa de texto.

La página impresa n es la página n + 1 del PDF. Estructura (páginas del PDF):
  1-3    Cubierta, portadilla e índice.
  4      Prólogo (la presentación de la ficha).
  5-11   «Qué es la Reforma Política», «Qué son las Elecciones Generales», «Qué es una coalición electoral» y
         «La coalición electoral Unión de Centro Democrático»: explicación, no propuestas.
  12     «Estrategia política de UCD»: principios, sin propuestas.
  13-15  «Respuestas concretas a cuestiones concretas»: 14 apartados.
  16-21  «Temas económicos y sociales»: una lista de 8 puntos y 18 apartados.
  21-23  «Política exterior de España».
  24     Epílogo.
  25-53  Candidatos de UCD en toda España, procedimiento para elegir diputados y viñetas «Céntrese para votar».

Propuestas: cada párrafo que propone algo (en «Respuestas concretas», la postura de UCD sobre cada cuestión) y
cada punto de una lista. Los códigos son «b.s.k»: bloque, apartado y párrafo k del apartado.

Uso:
  python scripts/programas/extract_ucd_1977.py [pdf] [out] [--depurar <archivo>] [--parrafos <archivo>]
"""
from __future__ import annotations

# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import argparse
import re
import sys
from pathlib import Path

import fitz

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_ucd_comun import ROOT, construir, escribir, leer_transcripcion, trocear, unir, volcar_parrafos  # noqa: E402

DEFAULT_PDF = ROOT / 'public/1977/generales/programas/ucd-manual-22-millones-electores-1977.pdf'
DEFAULT_OUT = ROOT / 'src/data/1977/generales/programas/ucd.json'
TRANSCRIPCION = ROOT / 'scripts/data/1977/generales/ucd-transcripcion.txt'
PAGINAS = 53

BLOQUES_TEXTO = ['ESTRATEGIA POLITICA DE UCD', 'RESPUESTAS CONCRETAS A CUESTIONES CONCRETAS',
                 'TEMAS ECONOMICOS Y SOCIALES', 'POLITICA EXTERIOR DE ESPAÑA']
BLOQUES = [
    {'titulo': 'Estrategia política de UCD'},
    {'titulo': 'Respuestas concretas a cuestiones concretas'},
    {'titulo': 'Temas económicos y sociales'},
    {'titulo': 'Política exterior de España'},
]


def es_apartado(texto: str) -> str | None:
    if len(texto) < 70 and texto[:1] in '¿ABCDEFGHIJKLMNOPQRSTUVWXYZÁÉÍÓÚÑ' and not re.search(r'[.:;,]$', texto):
        return texto
    return None


# Código del párrafo → (título, categoría). None como título: la primera frase de la propuesta. Un párrafo que no
# está aquí es contexto (la frase que abre una lista o una explicación). «Estrategia política de UCD» son
# principios sin propuestas, así que el bloque no aparece en la ficha.
MEDIDAS: dict[str, tuple[str | None, str]] = {
    '2.1.1': ('La Monarquía, la mejor forma de Gobierno para España', 'democracia'),
    '2.2.1': ('La democracia, única forma política que permite la libertad y la participación', 'democracia'),
    '2.3.1': ('La autoridad, para garantizar un orden justo basado en la moderación', 'seguridad'),
    '2.4.1': ('Convertir en realidad los derechos sociales y las libertades públicas', 'democracia'),
    '2.5.1': ('Una Constitución pactada y aceptada por todos los grupos de las Cortes', 'democracia'),
    '2.6.1': ('Institucionalizar las Regiones en la forma que decidan las Cortes', 'territorio'),
    '2.7.1': ('Matrimonio civil separado del religioso, contra el aborto y protección de la madre soltera', 'familia'),
    '2.8.1': ('Libertad de educación, EGB gratuita y control de las familias sobre los centros', 'educacion'),
    '2.9.2': ('Medios para la Justicia y procedimientos más sencillos', 'justicia'),
    '2.10.1': ('Libertad religiosa y ninguna discriminación por creencias', 'democracia'),
    '2.10.2': ('Separación de la Iglesia y del Estado, sin privilegios', 'democracia'),
    '2.10.3': ('Los sacerdotes, en la Seguridad Social', 'social'),
    '2.11.1': ('Prioridad a las necesidades materiales de las Fuerzas Armadas', 'defensa'),
    '2.12.1': ('Dignificación social de las Fuerzas de Orden Público', 'seguridad'),
    '3.1.3': ('Plena libertad y autonomía sindical', 'empleo'),
    '3.1.4': ('La huelga, reconocida como instrumento de defensa de los trabajadores', 'empleo'),
    '3.1.5': ('El trabajo como participación en la empresa', 'empleo'),
    '3.1.6': ('Más dinero del Presupuesto del Estado para la Seguridad Social', 'social'),
    '3.1.7': ('Fin de toda discriminación laboral', 'empleo'),
    '3.1.8': ('Mayor flexibilidad en la protección familiar', 'familia'),
    '3.1.9': ('Igualdad de derechos y deberes del hombre y la mujer', 'social'),
    '3.1.10': ('Pensiones suficientes y actualizadas periódicamente', 'social'),
    '3.2.1': ('Reducir la inflación a menos de la mitad en un año', 'administracion'),
    '3.3.1': ('Un sector público más amplio, al servicio de las grandes necesidades sociales', 'administracion'),
    '3.4.1': ('Reforma fiscal: delito fiscal contra el fraude y un impuesto sobre la renta más justo', 'fiscalidad'),
    '3.5.1': ('Mercados financieros, Cajas de Ahorros sin grupos de presión y reforma de la Bolsa', 'innovacion'),
    '3.6.1': ('Moderación de las rentas negociada y control de los precios básicos', 'empleo'),
    '3.7.1': ('El pleno empleo: inversión del Estado donde haya más paro e incentivos fiscales', 'empleo'),
    '3.8.1': ('Equilibrar la balanza de pagos y entrar en las Comunidades Europeas', 'exterior'),
    '3.9.1': ('Plan de ahorro energético de emergencia y más autoabastecimiento', 'energia'),
    '3.10.1': ('Una empresa agraria rentable y reforma de la Ordenanza Laboral del Campo', 'rural'),
    '3.11.1': ('Incompatibilidades estrictas, reforma del INI y control de las instituciones públicas', 'administracion'),
    '3.12.1': ('Sindicatos libres y fuertes', 'empleo'),
    '3.13.1': ('Una política coordinada, incluso represiva, contra las empresas contaminantes', 'energia'),
    '3.13.2': ('Una nueva política urbanística a la medida del hombre', 'vivienda'),
    '3.14.1': ('Contra la especulación: créditos a largo plazo y socialización del suelo urbanizable', 'vivienda'),
    '3.15.1': ('Plena libertad de los medios, sin una ley de prensa específica', 'democracia'),
    '3.15.2': ('Un nuevo estatuto jurídico para la televisión', 'democracia'),
    '3.16.1': ('Más estructura sanitaria, más camas y fin de la aglomeración en los centros del Estado', 'sanidad'),
    '3.16.2': ('Medicina preventiva y sanidad infantil', 'sanidad'),
    '3.17.1': ('Asistencia a los minusválidos e integración social de los marginados', 'social'),
    '3.18.1': ('Que la emigración desaparezca y, mientras tanto, atención a los emigrantes', 'inmigracion'),
    '3.19.1': ('Agilizar la Administración y asociación profesional de los funcionarios', 'administracion'),
    '4.1.2': ('Un amplio consenso de todas las fuerzas políticas en la política exterior', 'exterior'),
    '4.1.3': ('Tres prioridades: Occidente, Iberoamérica y el Mediterráneo', 'exterior'),
    '4.1.7': ('Una Europa unida, y España en su defensa', 'exterior'),
    '4.1.8': ('Cooperación estrecha con los Estados Unidos', 'exterior'),
    '4.1.9': ('Una Comunidad Hispánica de Naciones e integración de Iberoamérica', 'exterior'),
    '4.1.10': ('Un sistema regional de seguridad en el Mediterráneo y cooperación con el Magreb', 'exterior'),
    '4.1.11': ('Apoyo a las Naciones Unidas', 'exterior'),
    '4.1.13': ('Cooperación para reducir las diferencias entre los países', 'exterior'),
    '4.1.14': ('Seguridad, distensión y una política de desarme', 'exterior'),
    '4.1.15': ('Respeto a los derechos humanos en el mundo', 'exterior'),
    '4.1.16': ('Control parlamentario de la política exterior', 'exterior'),
}
UNIR = {'4.1.3': ['4.1.4', '4.1.5', '4.1.6']}
TITULOS_APARTADO = {'3.1': 'Fines sociales', '4.1': 'Política exterior de España'}
TOTAL_MEDIDAS = 54
# Solo los compromisos cuantificados: (código, valor, unidad, texto, cita literal de la propuesta).
CIFRAS = [
    ('3.2.1', '−50', '%', 'Inflación al final del primer año: menos de la mitad de la actual',
     'se reduzca a menos de la mitad el índice actual de inflación'),
]
# (código, plazo, texto, cita literal de la propuesta).
PLAZOS = [
    ('3.6.1', 'Inmediata', 'Aplicación inmediata de la reforma fiscal', 'la inmediata aplicación de la reforma fiscal'),
    ('3.2.1', 'Un año', 'La inflación, a menos de la mitad al final del primer año; precios como los de la CEE al final del segundo',
     'al final del primer año'),
    ('2.5.1', 'Próximas Cortes', 'Una Constitución pactada en las próximas Cortes', 'las próximas Cortes'),
]
ORDEN_PLAZOS = ['Inmediata', 'Un año', 'Próximas Cortes']
DEROGA: dict[str, str] = {}

AGRADECIMIENTO = (
    'Este programa está en Electosfera gracias a la Biblioteca del Congreso de los Diputados, que lo localizó en '
    'el Consello da Cultura Galega y nos lo envió, y al Consello da Cultura Galega, que conserva el ejemplar y lo '
    'digitalizó. Les agradecemos sinceramente su ayuda, que hace posible que cualquier persona pueda leer hoy este '
    'documento.'
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('pdf', nargs='?', type=Path, default=DEFAULT_PDF)
    parser.add_argument('out', nargs='?', type=Path, default=DEFAULT_OUT)
    parser.add_argument('--depurar', type=Path)
    parser.add_argument('--parrafos', type=Path)
    args = parser.parse_args()

    documento = fitz.open(args.pdf)
    if len(documento) != PAGINAS:
        raise SystemExit(f'El PDF tiene {len(documento)} páginas y se esperaban {PAGINAS}')
    lineas = leer_transcripcion(TRANSCRIPCION)
    apartados = trocear(lineas, 'ESTRATEGIA POLITICA DE UCD', 'EPILOGO', BLOQUES_TEXTO, es_apartado)
    if args.parrafos:
        volcar_parrafos(apartados, args.parrafos)
        return

    a = next(k for k, (p, t) in enumerate(lineas) if t == 'PROLOGO' and p == 4)
    b = next(k for k, (p, t) in enumerate(lineas) if t == 'QUE ES LA REFORMA POLITICA' and k > a)
    presentacion = '\n\n'.join(unir(p.split('\n')) for p in '\n'.join(t for _, t in lineas[a + 1:b]).strip().split('\n\n'))

    cabecera = {
        'notaMetodo': (
            'El «Manual para 22 millones de electores» es un librito de campaña de UCD (depósito legal M. 22.405-1977). '
            'El escaneo es del Consello da Cultura Galega y lo localizó la Biblioteca del Congreso de los Diputados. '
            'Son pliegos abiertos sin capa de texto: el PDF de este sitio ({pdf}) tiene una página por página impresa y '
            'lleva como capa de texto invisible una transcripción del OCR de Windows revisada contra el escaneo en las '
            'páginas del programa. Buena parte del librito explica la Reforma Política, las elecciones y la coalición, '
            'y da las listas de candidatos y la forma de votar: esas páginas no se cuentan, ni tampoco «Estrategia '
            'política de UCD» y el epílogo, que son principios sin propuestas. Se cuentan «Respuestas concretas a '
            'cuestiones concretas», «Temas económicos y sociales» y «Política exterior de España»: aquí cada párrafo '
            'que fija una postura o propone algo y cada punto de una lista es una propuesta, numeradas del 1 al {n} en '
            'el orden del documento, dentro de {sections} apartados. Los títulos de las propuestas son frases cortas con '
            'las palabras del programa. La categoría principal de cada propuesta es una asignación editorial; la '
            'inflación y el sector público van a «Administración y gasto», porque la taxonomía no tiene una categoría '
            'de política económica general. Los colectivos, las palancas y los territorios se detectan con palabras '
            'clave, por eso son una aproximación. El número de página es el del PDF de este sitio (una página por '
            'delante de la numeración impresa, por la cubierta).'
        ),
        'id': 'ucd',
        'partido': 'Unión de Centro Democrático',
        'siglas': 'UCD',
        'color': '#147d31',
        'colorClaro': '#bfe3c8',
        'resultados': ['ucd'],
        'vacio': False,
        'programa': 'Manual para 22 millones de electores',
        'subtitulo': 'El librito de campaña de la coalición de Adolfo Suárez para las primeras elecciones democráticas',
        'elecciones': 'Elecciones generales · 15 de junio de 1977',
        'pdf': '/programas/ucd-manual-22-millones-electores-1977.pdf',
        'fuentePdf': 'https://consellodacultura.gal/detalle-material.php?id=86873',
        'fuenteNoOficial': True,
        'pdfOriginal': '/programas/originales/ucd-manual-22-millones-electores-1977-original.pdf',
        'agradecimiento': AGRADECIMIENTO,
        'paginas': len(documento),
        'unidadMedida': 'propuesta',
        'unidadMedidas': 'propuestas',
        'observaciones': [
            'El documento no viene de la web de un partido (UCD se disolvió en 1983): es el escaneo del Consello da '
            'Cultura Galega (Fondo Miguel Gutiérrez. Propaganda política na Transición, SOLT-CAR9-14), que localizó '
            'y envió la Biblioteca del Congreso de los Diputados. El botón «Descargar '
            'programa completo» da una copia con una página por página impresa y texto que se puede buscar; «Escaneo '
            'original» da el escaneo sin cambios (pliegos abiertos, en color).',
            'El librito no lleva fecha. Por el depósito legal (M. 22.405-1977) y su contenido, se imprimió para la '
            'campaña de las elecciones del 15 de junio de 1977.',
            'Es un manual para el votante más que un programa: de sus 40 páginas impresas, el programa ocupa las '
            'páginas 12 a 22 («Respuestas concretas a cuestiones concretas», «Temas económicos y sociales» y '
            '«Política exterior de España»). El resto explica la Reforma Política, las elecciones y la coalición, y '
            'da las listas de candidatos de todas las provincias y el procedimiento de votación.',
            'La coalición reunía, según el propio manual, al Partido Demócrata Cristiano, el Partido Demócrata '
            'Popular, el Partido Popular, el Partido Social Demócrata, el Partido Socialdemócrata Independiente, la '
            'Federación de Partidos Demócratas Liberales, la Federación Socialdemócrata, Acción Regional Extremeña, '
            'el Partido Gallego Independiente, el Partido Social Liberal Andaluz, la Unión Canaria y la Unión '
            'Democrática Murciana, además de independientes como Adolfo Suárez.',
            'La capa de texto de las listas de candidatos y de las viñetas (páginas 25 a 53 del PDF) es el OCR sin '
            'revisar.',
        ],
        'presentacion': {'titulo': 'Prólogo', 'texto': presentacion},
    }
    programa, orden = construir(
        apartados=apartados, medidas_tabla=MEDIDAS, unir_tabla=UNIR, titulos_apartado=TITULOS_APARTADO,
        bloques_info=BLOQUES, cifras=CIFRAS, plazos=PLAZOS, orden_plazos=ORDEN_PLAZOS, deroga=DEROGA,
        total=TOTAL_MEDIDAS, cabecera=cabecera)
    escribir(programa, orden, args.out, args.depurar)


if __name__ == '__main__':
    main()
