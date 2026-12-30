"""Extract the 50 numbered proposals of the PCE manifesto for 28 October 1982.

The F39 scan from Archivo Histórico de CCOO de Andalucía has no text layer. The
input transcription was assembled from Windows OCR and checked against the scan.
The index on PDF pages 4–5 lists exactly 50 proposals. In the body, each starts
with an oversized number next to an underlined uppercase heading. The dash,
dot, letter and ordinal lists within those headings belong to the same proposal.
PDF page numbers include the cover and are one higher than the printed numbers.

The transcription labels each proposal with its number and first PDF page. The
unnumbered introduction, thematic leads and closing are marked separately.
"""

# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

import fitz

from clasificacion import COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias


ROOT = Path(__file__).resolve().parents[5]
PUBLIC = ROOT / 'public/1982/generales/programas'
PDF = PUBLIC / 'pce-programa-28o-1982-lectura.pdf'
TRANSCRIPTION = ROOT / 'scripts/data/1982/generales/pce-transcripcion.txt'
OUTPUT = ROOT / 'src/data/1982/generales/programas/pce.json'
CATALOG = 'https://biblioteca.andalucia.ccoo.es/cgi-bin/koha/opac-detail.pl?biblionumber=14909'
ARCHIVE = 'Archivo Histórico de CCOO de Andalucía'
PAGES = 50
PRINTED_INDEX_PAGES = [
    9, 10, 11, 12, 12, 13, 14, 14, 14, 15, 16, 17, 18, 18, 19, 20, 21, 22, 22, 23, 24,
    25, 26, 27, 27, 27, 28, 29, 30, 30, 31, 31, 33, 35, 35, 36, 37, 37, 38, 39, 40, 41,
    42, 43, 44, 44, 44, 45, 46, 47,
]

# Printed headings, in index order, with an editorial primary category.
PROPOSALS = [
    ('El eje de nuestro programa: 1.000.000 de puestos de trabajo', 'empleo'),
    ('Invertir más para crear empleo', 'empleo'),
    ('Fomento del empleo, especialmente el juvenil', 'empleo'),
    ('Trabajar menos tiempo para que trabaje más gente', 'empleo'),
    ('Por una mayor estabilidad en el empleo', 'empleo'),
    ('Defendamos nuestra industria', 'empleo'),
    ('Construir más viviendas', 'vivienda'),
    ('Apoyar las P. Y. M. E. y las cooperativas es crear empleo', 'empleo'),
    ('Sacar dinero de donde lo hay', 'fiscalidad'),
    ('Profundizar la reforma fiscal', 'fiscalidad'),
    ('Defender el salario solidariamente', 'empleo'),
    ('Dignidad para los pensionistas', 'social'),
    ('Plena protección a los parados', 'empleo'),
    ('Superar la discriminación de la mujer', 'empleo'),
    ('Proteger al emigrante y su familia', 'inmigracion'),
    ('Minusválidos y deficientes: ciudadanos de primera', 'social'),
    ('Una Seguridad Social pública, barata y eficaz', 'social'),
    ('Una sanidad al servicio de los ciudadanos', 'sanidad'),
    ('No más envenenamientos', 'sanidad'),
    ('Por una mejor calidad de vida', 'energia'),
    ('No descolgarse de la revolución técnica', 'innovacion'),
    ('Energía barata y no contaminante', 'energia'),
    ('La reforma agraria que el campo necesita', 'rural'),
    ('Defendamos a nuestra pesca', 'rural'),
    ('El turismo, una fuente de riqueza a proteger', 'empleo'),
    ('Una planificación democrática', 'administracion'),
    ('Extender las escuelas e institutos', 'educacion'),
    ('Mejor calidad de la enseñanza', 'educacion'),
    ('Participar en la enseñanza de nuestros hijos', 'educacion'),
    ('Una Universidad útil a la sociedad', 'educacion'),
    ('Investigar más para producir mejor', 'innovacion'),
    ('Acceso a la cultura y al deporte de todos los ciudadanos', 'identidad'),
    ('Una televisión pública y plural', 'democracia'),
    ('Acercar las decisiones a los ciudadanos', 'administracion'),
    ('Funcionarios eficientes al servicio de la sociedad', 'administracion'),
    ('Por unos Ayuntamientos controlados democráticamente', 'territorio'),
    ('Mejores leyes para ciudades habitables', 'vivienda'),
    ('Nueva Ley Electoral: cada ciudadano, un voto', 'democracia'),
    ('Una justicia barata y rápida', 'justicia'),
    ('Unas Fuerzas Armadas modernas para la independencia de España', 'defensa'),
    ('Una Policía con prestigio entre los ciudadanos', 'seguridad'),
    ('Construir el Estado autonómico', 'territorio'),
    ('Mayor libertad con más responsabilidad', 'justicia'),
    ('Extensión de los derechos sindicales', 'empleo'),
    ('Contra el aborto clandestino', 'sanidad'),
    ('Por la protección de la maternidad y la infancia', 'familia'),
    ('Erradicar el terrorismo. Acabar con el golpismo', 'seguridad'),
    ('Por una España neutral en un mundo en paz', 'exterior'),
    ('Por una España independiente: no a la O. T. A. N.', 'exterior'),
    ('Mercado Común: integración y defensa de los intereses de España', 'exterior'),
]

# Group consecutive proposals for browsing. Each section gives its first and last printed number.
BLOCKS = [
    ('Empleo, industria y política económica', None, [
        (1, 5, 'Creación y reparto del empleo'),
        (6, 8, 'Industria, vivienda y cooperativas'),
        (9, 11, 'Crédito, fiscalidad y salarios'),
    ]),
    ('Protección social y sanidad', 51, [
        (12, 14, 'Pensiones, paro e igualdad laboral'),
        (15, 17, 'Emigración, discapacidad y Seguridad Social'),
        (18, 19, 'Sanidad y protección alimentaria'),
    ]),
    ('Medio ambiente, sectores productivos y planificación', None, [
        (20, 22, 'Medio ambiente, tecnología y energía'),
        (23, 26, 'Agricultura, pesca, turismo y planificación'),
    ]),
    ('Educación, ciencia, cultura y medios', 52, [
        (27, 30, 'Enseñanza y Universidad'),
        (31, 33, 'Investigación, cultura y televisión'),
    ]),
    ('Administración, municipios y justicia', 53, [
        (34, 37, 'Administración y gobierno local'),
        (38, 39, 'Elecciones y justicia'),
    ]),
    ('Seguridad, autonomías y derechos', None, [
        (40, 42, 'Defensa, Policía y autonomías'),
        (43, 46, 'Libertades, sindicatos y derechos sociales'),
        (47, 47, 'Terrorismo y golpismo'),
    ]),
    ('Política exterior', None, [(48, 50, 'Neutralidad, OTAN y Mercado Común')]),
]

# Value, unit, description and verbatim fragment. Context statistics and impact estimates stay in the text.
FIGURES = [
    (2, '300.000 millones', 'de pesetas de 1982', 'Aumento anual de la inversión pública', '300.000 millones de pesetas constantes de 1982 en cada uno de los próximos cuatro años'),
    (2, '1.000.000', 'puestos de trabajo', 'Objetivo de nuevos empleos en el cuatrienio', '1.000.000 de puestos de trabajo nuevos en el cuatrienio'),
    (2, '250.000', 'puestos de trabajo al año', 'Ritmo anual del objetivo de empleo', '250.000 puestos de trabajo al año'),
    (3, '75 %', '', 'Exención de cotizaciones empresariales para contratos de al menos doce meses', '75 por 100 de las cotizaciones empresariales a la Seguridad Social para aquellos contratos que no tengan una duración inferior a doce meses'),
    (3, '500.000', 'pesetas', 'Financiación pública por cada empleo fijo creado en pymes', '500.000 pesetas, por puesto de trabajo creado fijo'),
    (4, '40 y 35', 'horas semanales', 'Jornada máxima de 40 horas en 1983, con objetivo de 35', 'cuarenta horas semanales en 1983 hasta alcanzar las treinta y cinco horas'),
    (4, '5', 'semanas', 'Vacaciones pagadas en un cuatrienio', 'Cinco semanas de vacaciones pagadas a conseguir en los próximos cuatro años'),
    (4, '64 y 60', 'años', 'Jubilación voluntaria a los 64 años en 1983, con objetivo de 60', 'sesenta y cuatro años en 1983 hasta alcanzar los sesenta años'),
    (5, '1/3', 'de la jornada', 'Duración mínima de la jornada en los contratos a tiempo parcial', 'no sean inferiores a un tercio de la jornada laboral'),
    (5, '181', 'días', 'Duración mínima de los contratos a tiempo cierto', 'no sean inferiores a ciento ochenta y un días'),
    (5, '2 %', 'de la plantilla', 'Contratos en formación en empresas con más de 500 trabajadores', 'suscribir contratos en formación equivalente al 2 por 100 de su plantilla'),
    (7, '10 %', 'del salario', 'Tope del alquiler en viviendas de propiedad pública', 'no podrán ser superiores al 10 por 100 del salario'),
    (10, '1', 'punto anual', 'Aumento de la presión fiscal por encima de su tendencia', 'Aumento de un punto sobre la tendencia actual de la presión fiscal anual durante los próximos cuatro años'),
    (11, '37.000', 'pesetas mensuales', 'Salario mínimo en 1983', 'Salario mínimo de 37.000 pesetas mensuales en 1983'),
    (11, '500.000', 'pesetas', 'Mínimo exento del impuesto sobre la renta', 'impuesto sobre el rendimiento de las personas físicas de 500.000 pesetas'),
    (12, '11.000', 'pesetas', 'Pensión social en 1983 para quienes carezcan de pensión y de medios', '11.000 pesetas en 1983'),
    (12, '1.000', 'pesetas mensuales', 'Aumento del subsidio por hijo', 'El subsidio por hijo se aumentará en mil pesetas mensuales'),
    (13, '12 + 12', 'meses', 'Seguro de desempleo y prórroga con seis meses cotizados en los cuatro últimos años', 'Doce meses de seguro de desempleo prorrogables otros doce'),
    (13, '1.400', 'pesetas diarias', 'Dotación transitoria para el empleo comunitario seis días a la semana', '1.400 pesetas diarias durante seis días a la semana'),
    (13, '80 %', 'del SMIG', 'Protección para mayores de 55 años con la prestación agotada', '80 por 100 del SMIG para los parados mayores de cincuenta y cinco años'),
    (13, '80 % y 70 %', 'del salario real', 'Cobertura del primer y segundo año de seguro de desempleo', '80 por 100 del salario real percibido durante el primer año y del 70 por 100 durante los siguientes doce meses'),
    (13, '9', 'meses', 'Subsidio complementario equivalente al SMIG', 'Nueve meses de subsidio complementario por cuantía equivalente al SMIG'),
    (13, '10 %', 'por dependiente', 'Complemento por persona a cargo', '10 por 100 por cada persona a cargo del trabajador'),
    (17, '20 %', 'del presupuesto', 'Aportación del Estado al presupuesto de la Seguridad Social', '20 por 100 del presupuesto global'),
    (17, '900.000 millones', 'de pesetas', 'Impagos que se propone recaudar para la Seguridad Social', 'novecientos mil millones de pesetas de impagos a la Seguridad Social'),
    (17, '1', 'mes', 'Tiempo máximo para reconocer y conceder prestaciones', 'Reducción a un mes de plazo máximo para reconocer y conceder las prestaciones'),
    (23, '1.000.000', 'de hectáreas', 'Superficie de los nuevos regadíos en el plan rural', 'nuevos regadíos hasta un millón de hectáreas'),
    (24, '3', 'millas', 'Franja costera en la que se impediría el arrastre', 'impidiendo el arrastre en las tres millas costeras'),
    (27, '25 %', 'del presupuesto', 'Cuota del presupuesto estatal para enseñanza, frente al 14 % de partida', 'desde el 14 por 100 actual hasta el 25 por 100 en los próximos cuatro años'),
    (27, '4–16', 'años de edad', 'Escolarización total y gratuita con perspectiva de extenderla hasta los 18', 'Escolarización total y gratuita desde los cuatro a los dieciséis años'),
    (27, '85 %', 'de las plazas escolares', 'Objetivo de red pública en los niveles obligatorios', 'hasta el 85 por 100 de las plazas escolares (media europea) en el cuatrienio'),
    (28, '30', 'alumnos por aula', 'Máximo por aula en la enseñanza pública', 'un número máximo de 30 alumnos por aula'),
    (31, '1,5 %', 'del PIB', 'Objetivo del presupuesto dedicado a investigación', '1,5 del Producto Interior Bruto'),
    (36, '16 %', 'del gasto público', 'Cuota municipal el primer año, frente al 8 % de partida', 'del 8 por 100 actual al 16 por 100'),
    (36, '30 %', 'del gasto público', 'Cuota municipal a los diez años', 'llegar en diez años hasta un 30 por 100 del total'),
    (40, '2', 'años', 'Formación humanística universitaria previa en los tres Ejércitos', 'formación humanística durante dos años'),
    (50, '5–7', 'años', 'Período de adaptación al Mercado Común', 'Un período largo de adaptación (de cinco a siete años)'),
    (50, '0,7 %', 'del PNB', 'Objetivo de la ayuda a los países más necesitados', 'alcanzar el 0,7 del PNB'),
]

DEADLINES = [
    (12, 'Inmediato', 'Pago inmediato de la pensión a los mutilados ex combatientes de la República'),
    (20, 'Inmediato', 'Ratificación inmediata de los convenios internacionales pertinentes'),
    (33, 'Inmediato', 'Autorización simultánea e inmediata a las comunidades autónomas de terceros canales de TV'),
    (33, 'Inmediato', 'Inmediato control público y democrático de la agencia estatal de noticias Efe'),
    (42, 'Inmediato', 'iniciar conversaciones inmediatas entre todas las fuerzas políticas'),
    (44, 'Inmediato', 'Devolución inmediata del patrimonio sindical'),
    (49, 'Inmediato', 'apertura inmediata de la verja'),
    (50, 'Inmediato', 'Reconocimiento inmediato de la igualdad de derechos de los trabajadores españoles'),
    (50, 'Inmediato', 'Reconocimiento inmediato por parte del Gobierno español de la RASD'),
    (43, '60 días', 'Promulgación, en el plazo de sesenta días, de la Ley de Asistencia del abogado al detenido'),
    (40, 'Antes del 31 de diciembre de 1982', 'previo debate parlamentario, que deberá celebrarse antes del 31 de diciembre de 1982'),
    (42, 'Antes del 31 de diciembre de 1982', 'todos los Estatutos de autonomía pendientes antes del 31 de diciembre de 1982'),
    (42, 'Antes del 31 de diciembre de 1982', 'antes del 31 de diciembre de la Ley de Fondo de Compensación Interterritorial'),
    (4, '1983', 'cuarenta horas semanales en 1983'),
    (4, '1983', 'sesenta y cuatro años en 1983'),
    (11, '1983', 'Salario mínimo de 37.000 pesetas mensuales en 1983'),
    (12, '1983', '11.000 pesetas en 1983'),
    (43, '6 meses', 'Ley de objeción de conciencia conforme a la Constitución y en plazo de seis meses'),
    (49, '6 meses', 'convocar en el plazo de seis meses un referéndum consultivo'),
    (20, 'Antes del 30 de junio de 1983', 'Promulgación de la Ley General del Medio Ambiente antes del 30 de junio de 1983'),
    (20, '1 año', 'elabore, en el plazo de un año, un Libro Blanco sobre los problemas del medio ambiente'),
    (36, 'Primer año', 'Para el primer año habría que duplicar, por este camino, la participación de los Ayuntamientos en el gasto público'),
    (43, '1 año', 'Promulgación en el plazo de un año del nuevo Código Penal'),
    (50, '1 de enero de 1984', 'Fecha de adhesión: 1 de enero de 1984'),
    (2, '4 años', '300.000 millones de pesetas constantes de 1982 en cada uno de los próximos cuatro años'),
    (4, '4 años', 'Cinco semanas de vacaciones pagadas a conseguir en los próximos cuatro años'),
    (6, '4 años', 'cuyos ejes esenciales serían para los próximos cuatro años'),
    (10, '4 años', 'Aumento de un punto sobre la tendencia actual de la presión fiscal anual durante los próximos cuatro años'),
    (12, '4 años', 'Equiparación progresiva, en cuatro años, de la pensión mínima al salario mínimo'),
    (13, '4 años', 'Establecimiento en el cuatrienio de un subsidio indefinido'),
    (27, '4 años', 'hasta el 25 por 100 en los próximos cuatro años'),
    (27, '4 años', 'hasta el 85 por 100 de las plazas escolares (media europea) en el cuatrienio'),
    (36, '10 años', 'llegar en diez años hasta un 30 por 100 del total'),
]

DEADLINE_ORDER = [
    'Inmediato', '60 días', 'Antes del 31 de diciembre de 1982', '1983', '6 meses',
    'Antes del 30 de junio de 1983', 'Primer año', '1 año', '1 de enero de 1984', '4 años', '10 años',
]

REPEALS = {
    4: 'Ley de incompatibilidades del sector público',
    6: 'Real Decreto Ley de Reconversión Industrial',
    22: 'Plan Energético Nacional',
    27: 'Ley General de Educación',
    33: 'Ley que privatiza los periódicos de la CMCSE',
    41: 'Reglamentos y estatutos vigentes de los Cuerpos de Seguridad',
}


def read_transcription(path):
    parts = re.split(r'^## (\d+) · (\d+)\s*\n', path.read_text(encoding='utf-8'), flags=re.M)
    if parts[0].strip():
        raise ValueError('Texto antes de la primera entrada de la transcripción')
    entries = {}
    for number, page, body in zip(parts[1::3], parts[2::3], parts[3::3]):
        n = int(number)
        if n in entries or not body.strip():
            raise ValueError(f'Entrada duplicada o vacía: {n}')
        entries[n] = (int(page), body.strip())
    if list(entries) != list(range(55)):
        raise ValueError('Se esperaban 50 propuestas, la presentación, tres entradillas y el cierre')
    starts = [entries[n][0] for n in range(1, 51)]
    if starts != [page + 1 for page in PRINTED_INDEX_PAGES]:
        raise ValueError('Las páginas de inicio no coinciden con el índice del folleto')
    return entries


def extract(pdf, transcription):
    with fitz.open(str(pdf)) as document:
        if len(document) != PAGES:
            raise ValueError(f'El PDF tiene {len(document)} páginas; se esperaban {PAGES}')
    entries = read_transcription(transcription)
    if len(PROPOSALS) != 50:
        raise ValueError('La tabla de títulos debe coincidir con las 50 propuestas del índice')

    figures_by_measure = defaultdict(list)
    deadlines_by_measure = defaultdict(list)
    for number, _, _, _, quote in FIGURES:
        if quote not in entries[number][1]:
            raise ValueError(f'Propuesta {number}: la cifra {quote!r} no es literal')
        figures_by_measure[number].append(quote)
    for number, deadline, quote in DEADLINES:
        if quote not in entries[number][1]:
            raise ValueError(f'Propuesta {number}: el plazo {quote!r} no es literal')
        deadlines_by_measure[number].append(deadline)
    if set(DEADLINE_ORDER) != {deadline for _, deadline, _ in DEADLINES}:
        raise ValueError('El orden debe incluir todos los plazos del programa')

    targets = {**COLECTIVOS, 'discapacidad': r'\b(?:minusval\w*|deficientes)\b'}
    territories = {**TERRITORIOS, 'Galicia': r'\bcostas gallegas\b', 'Gibraltar': r'\bGibraltar\b',
                   'América Latina': r'\bAmérica (?:Latina|Central)\b', 'Sahara': r'\bSahara\b',
                   'Líbano': r'\bLíbano\b'}
    blocks, sections, measures = [], [], []
    for block, (heading, lead, groups) in enumerate(BLOCKS, 1):
        page = entries[lead or groups[0][0]][0]
        intro = entries[lead][1].partition('\n\n')[2] if lead else ''
        blocks.append(dict(id=block, titulo=heading, lema='', cita='', intro=intro, pagina=page))
        for index, (first, last, title) in enumerate(groups, 1):
            if first > last:
                raise ValueError(f'Apartado sin propuestas: {title}')
            section = f'{block}.{index}'
            sections.append(dict(id=section, bloque=block, titulo=title, tituloFrase=title,
                                 intro='', pagina=entries[first][0], subapartados=[]))
            for number in range(first, last + 1):
                page, body = entries[number]
                proposal, category = PROPOSALS[number - 1]
                repeal = REPEALS.get(number)
                if repeal and 'derog' not in body.lower():
                    raise ValueError(f'Propuesta {number}: falta la derogación expresa')
                full_text = f'{proposal} {body}'
                deadlines = deadlines_by_measure[number]
                measures.append(dict(n=number, bloque=block, seccion=section, pagina=page,
                                     subapartado=None, titulo=proposal, tituloFrase=proposal, texto=body,
                                     oculta=False, categoria=category, colectivos=coincidencias(full_text, targets),
                                     palancas=coincidencias(full_text, PALANCAS), territorios=coincidencias(full_text, territories),
                                     cifras=figures_by_measure[number], plazo=deadlines[0] if deadlines else None, deroga=repeal))
    if [measure['n'] for measure in measures] != list(range(1, 51)):
        raise ValueError('Los bloques deben incluir todas las propuestas, una sola vez y en el orden del folleto')

    return {
        'id': 'pce', 'partido': 'Partido Comunista de España', 'siglas': 'PCE',
        'color': '#b91c1c', 'colorClaro': '#f2b8b8', 'resultados': ['pce'], 'vacio': False,
        'programa': 'Programa electoral del Partido Comunista de España',
        'subtitulo': 'Aprobado por el Comité Central del PCE en su reunión de los días 15 y 16 de septiembre de 1982.',
        'elecciones': 'Elecciones generales · 28 de octubre de 1982', 'pdf': f'/programas/{PDF.name}',
        'fuentePdf': CATALOG, 'fuenteNoOficial': True,
        'pdfOriginal': '/programas/pce-programa-28o-1982.pdf',
        'agradecimiento': f'Agradecemos al {ARCHIVE} la digitalización de este programa y su autorización para publicarlo en Electosfera. Fuente: {ARCHIVE}.',
        'paginas': PAGES, 'fechaPdf': '1982-09-16', 'unidadMedida': 'propuesta', 'unidadMedidas': 'propuestas',
        'notaMetodo': (
            f'El folleto procede del {ARCHIVE} (signatura F39). La transcripción parte del reconocimiento óptico '
            'del escaneo y se ha contrastado con él. Cada uno de los {n} números del índice es una propuesta, con '
            'sus listas y párrafos en el orden del original. Se conservan la presentación y las entradillas. '
            'El cierre «Votar al Partido Comunista» no entra en el recuento. El epígrafe sin numerar sobre '
            'relaciones internacionales y solidaridad se reproduce al final de la propuesta 50, donde figura '
            'en el folleto. Los bloques y secciones temáticos son editoriales. La categoría de cada propuesta '
            'se asigna por su tema principal. Los colectivos, palancas y territorios se detectan mediante '
            'palabras clave. Las páginas enlazadas son las del PDF, una por delante de las impresas.'
        ),
        'observaciones': [
            'El índice del impreso numera 50 propuestas. Los bloques y las secciones de navegación agrupan '
            'esos mismos números sin dividir los puntos internos de cada propuesta.',
            'La propuesta de retirar la LOAPA se reproduce como tal. El programa no la presenta como una derogación.',
        ],
        'presentacion': {'titulo': 'Presentación', 'texto': entries[0][1]},
        'cifras': [dict(valor=value, unidad=unit, texto=label, contexto=quote, medida=number)
                   for number, value, unit, label, quote in FIGURES],
        'plazos': [dict(plazo=deadline, texto=quote, medida=number) for number, deadline, quote in DEADLINES],
        'ordenPlazos': DEADLINE_ORDER, 'verbos': [], 'bloques': blocks, 'secciones': sections, 'medidas': measures,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pdf', type=Path, nargs='?', default=PDF)
    parser.add_argument('output', type=Path, nargs='?', default=OUTPUT)
    parser.add_argument('--transcripcion', type=Path, default=TRANSCRIPTION)
    parser.add_argument('--depurar', type=Path)
    args = parser.parse_args()
    program = extract(args.pdf, args.transcripcion)
    args.output.write_text(json.dumps(program, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    if args.depurar:
        args.depurar.write_text('\n\n'.join(
            f"#{m['n']} [{m['seccion']}] p. {m['pagina']} | {m['categoria']} | {m['titulo']}\n{m['texto']}"
            for m in program['medidas']
        ) + '\n', encoding='utf-8')
    print(f"PCE 1982: {len(program['medidas'])} proposals in {len(program['bloques'])} blocks")


if __name__ == '__main__':
    main()
