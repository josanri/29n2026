"""Extrae el programa de Unión de Centro Democrático (UCD) para las generales del 1 de marzo de 1979.

El documento es el folleto «Programa electoral de UCD. Elecciones/79» (68 páginas impresas). El escaneo es de la
Biblioteca del Congreso de los Diputados (signatura CD 3367-15), que lo envió a este sitio en diciembre de 2026:
61 páginas sueltas sin capa de texto, de unos 209 ppp, con la ficha de la biblioteca en la página 2.

El PDF de este sitio tiene las mismas 61 páginas y se hace en dos pasos:

1. `python scripts/programas/split_spreads.py <original> <paginas.pdf> <carpeta> --dpi 209`: la cubierta en JPEG y
   las páginas de texto en blanco y negro (CCITT Group 4).
2. `scripts/programas/ocr_pages.ps1 <carpeta>` y `python scripts/programas/ocr_text_layer.py <paginas.pdf>
   scripts/data/1979/generales/ucd-ocr.json <transcripción sin «§ »> <salida> --conservar --dpi 209` añaden la
   capa de texto.

Estructura (páginas del PDF):
  1-5    Cubierta, ficha de la biblioteca, portadilla e índice.
  6-34   Primera parte, «Las opciones políticas de UCD»: I Introducción, II Unión de Centro Democrático (principios,
         sin propuestas), III Estado democrático y orden público, IV Política exterior, V Familia, VI Juventud,
         VII Cultura, VIII Investigación científica y técnica, IX Educación y X Emigración.
  35-58  Segunda parte, «Por una sociedad próspera y estable. Resumen de un Programa de Gobierno para cuatro
         años»: I Planteamiento general, II Reducción de la inflación, III Reforma y modernización del sistema
         económico (14 apartados) y IV Objetivo global: hacia el pleno empleo.
  59-61  «Todos prometen. UCD cumple» (cierre) y contraportada.

Los rótulos de apartado van en el margen, y la transcripción los marca con «§ ». Propuestas: cada punto de una
lista (raya) y cada párrafo en prosa que propone algo concreto. Las rayas que solo dan título a una sublista
(«— Vivienda:», «— Sectores en crisis:») no son propuestas. Los códigos son «b.s.k»: bloque, apartado y párrafo k
del apartado.

Uso:
  python scripts/programas/extract_ucd_1979.py [pdf] [out] [--depurar <archivo>] [--parrafos <archivo>]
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
import sys
from pathlib import Path

import fitz

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_ucd_comun import ROOT, construir, escribir, leer_transcripcion, trocear, unir, volcar_parrafos  # noqa: E402

DEFAULT_PDF = ROOT / 'public/1979/generales/programas/ucd-programa-1m-1979.pdf'
DEFAULT_OUT = ROOT / 'src/data/1979/generales/programas/ucd.json'
TRANSCRIPCION = ROOT / 'scripts/data/1979/generales/ucd-transcripcion.txt'
PAGINAS = 61

BLOQUES_TEXTO = ['INTRODUCCION', 'UNION DE CENTRO', 'III. ESTADO DEMOCRATICO Y', 'IV. POLITICA EXTERIOR', 'V. FAMILIA',
                 'VI. JUVENTUD', 'VII. CULTURA', 'VIII. INVESTIGACION CIENTIFICA', 'IX. EDUCACION', 'X. EMIGRACION',
                 'PLANTEAMIENTO GENERAL:', 'REDUCCION DE LA INFLACION', 'III. REFORMA Y MODERNIZACION', 'OBJETIVO GLOBAL:']
BLOQUES = [
    {'titulo': 'Introducción'},
    {'titulo': 'Unión de Centro Democrático'},
    {'titulo': 'Estado democrático y orden público'},
    {'titulo': 'Política exterior'},
    {'titulo': 'Familia'},
    {'titulo': 'Juventud'},
    {'titulo': 'Cultura'},
    {'titulo': 'Investigación científica y técnica'},
    {'titulo': 'Educación'},
    {'titulo': 'Emigración'},
    {'titulo': 'Un programa económico a medio plazo'},
    {'titulo': 'Reducción de la inflación'},
    {'titulo': 'Reforma y modernización del sistema económico'},
    {'titulo': 'Objetivo global: hacia el pleno empleo'},
]


def es_apartado(texto: str) -> str | None:
    if texto.startswith('§ '):
        return texto[2:].split('. ', 1)[-1] if texto[2:3].isdigit() else texto[2:]
    return None



def rango(apartado: str, desde: int, hasta: int) -> list[str]:
    return [f'{apartado}.{k}' for k in range(desde, hasta + 1)]


# Categoría de cada propuesta, por apartado y con excepciones. Un párrafo que no está aquí es contexto: principios,
# balance de la legislatura, la frase que abre una lista o una raya que solo da título a una sublista. Los bloques
# «Introducción» y «Unión de Centro Democrático» son principios sin propuestas y no aparecen en la ficha.
CATEGORIAS: dict[str, str] = {}


def poner(codigos: list[str], categoria: str) -> None:
    for codigo in codigos:
        CATEGORIAS[codigo] = categoria


poner(rango('3.1', 3, 4), 'seguridad')
poner(['3.1.5'], 'democracia')
poner(['3.1.6'], 'justicia')
poner(rango('3.2', 2, 5) + ['3.3.3'], 'justicia')
poner(rango('3.3', 6, 8) + rango('3.3', 10, 13) + ['3.3.16', '3.3.17'], 'seguridad')
poner(rango('3.4', 5, 7) + rango('3.4', 9, 11) + rango('3.4', 13, 14) + rango('3.4', 16, 31), 'defensa')
poner(['3.5.4', '3.5.6', '3.5.7'], 'territorio')
poner(['3.5.5'], 'administracion')
poner(['4.1.4', '4.1.5', '4.1.7', '4.1.9', '4.1.10', '4.1.11', '4.1.12', '4.1.13', '4.1.15', '4.1.16', '4.1.17'], 'exterior')
poner(rango('5.1', 3, 3) + rango('5.1', 6, 7) + rango('5.1', 10, 11) + rango('5.1', 13, 17) + ['5.1.21'], 'familia')
poner(['5.1.4'], 'vivienda')
poner(['5.1.5'], 'fiscalidad')
poner(['5.1.8'], 'social')
poner(['5.1.9'], 'educacion')
poner(['5.1.20'], 'justicia')
poner(['6.1.3', '6.1.5'], 'democracia')
poner(['6.1.4', '6.1.12', '6.1.13'], 'social')
poner(['6.1.6', '6.1.9'], 'empleo')
poner(['6.1.7', '6.1.10'], 'identidad')
poner(['6.1.8'], 'rural')
poner(['6.1.11'], 'exterior')
poner(rango('7.1', 2, 12), 'identidad')
poner(['7.1.5'], 'innovacion')
poner(rango('8.1', 4, 9), 'innovacion')
poner(rango('9.1', 4, 6) + rango('9.1', 8, 9) + rango('9.1', 11, 17) + ['9.1.19'], 'educacion')
poner(['9.1.18'], 'identidad')
poner(rango('10.1', 3, 7), 'inmigracion')
poner(['11.1.7'], 'empleo')
poner(['12.1.1'], 'administracion')
poner(['12.1.2'], 'empleo')
poner(['13.1.2', '13.1.3', '13.1.5', '13.1.6'], 'administracion')
poner(['13.1.7'], 'fiscalidad')
poner(['13.1.8'], 'territorio')
poner(['13.1.9'], 'social')
poner(rango('13.1', 10, 12), 'innovacion')
poner(['13.2.4'], 'social')
poner(['13.2.5'], 'educacion')
poner(rango('13.2', 7, 14) + rango('13.2', 16, 20) + ['13.2.19'], 'empleo')
poner(rango('13.3', 2, 5) + ['13.3.7'], 'empleo')
poner(['13.3.6'], 'educacion')
poner(rango('13.4', 2, 6), 'empleo')
poner(rango('13.5', 5, 18), 'rural')
poner(rango('13.6', 3, 7) + ['13.6.9', '13.6.11', '13.6.13', '13.6.15'], 'innovacion')
poner(['13.6.8', '13.6.16'], 'energia')
poner(rango('13.7', 3, 5), 'vivienda')
poner(rango('13.7', 7, 10), 'infraestructuras')
poner(['13.7.11'], 'energia')
poner(['13.8.1', '13.8.3', '13.8.4'] + rango('13.8', 6, 8) + rango('13.8', 13, 15), 'innovacion')
poner(['13.8.9'], 'empleo')
poner(rango('13.9', 1, 3), 'innovacion')
poner(['13.10.2', '13.10.4', '13.10.5'], 'social')
poner(rango('13.11', 2, 6) + rango('13.11', 8, 11), 'sanidad')
poner(rango('13.12', 3, 12), 'infraestructuras')
poner(['13.13.1'] + rango('13.13', 3, 14), 'rural')
poner(['13.14.1', '13.14.2'], 'territorio')
poner(['14.1.3'], 'empleo')

# Títulos escritos a mano, donde la primera frase de la propuesta no sirve de título.
TITULOS: dict[str, str] = {
    '3.1.3': 'Un Estado capaz de prevenir y reprimir las agresiones a la convivencia',
    '3.1.4': 'Una autoridad fortalecida por el respaldo activo de los ciudadanos',
    '3.1.5': 'Leyes del Tribunal Constitucional, el Poder Judicial, el Ministerio Fiscal y el Defensor del Pueblo',
    '3.1.6': 'Un nuevo Código Penal: el aborto sigue siendo delito y las penas se cumplen',
    '3.2.3': 'Leyes de enjuiciamiento más simples, para una justicia más rápida y barata',
    '3.2.4': 'Nueva organización del personal de la Justicia, con más dedicación y mejor sueldo',
    '3.2.5': 'Un Plan General de instalaciones y medios de la Justicia',
    '3.3.3': 'Protección jurisdiccional de los derechos fundamentales',
    '3.3.6': 'Fuerzas de seguridad profesionales',
    '3.3.7': 'Unidades especializadas de policía judicial: terrorismo, drogas, fraudes y otros delitos',
    '3.3.8': 'Un Director de la Seguridad del Estado al frente de la Policía y la Guardia Civil',
    '3.3.10': 'Radio-Patrullas en todas las capitales y en los municipios de más de 100.000 habitantes',
    '3.3.11': 'Más Patrullas Urbanas de la Policía Nacional',
    '3.3.12': 'Más Centros Operativos de Servicios de la Guardia Civil',
    '3.3.13': 'Más Grupo Especial Operativo (GEO) de la Policía Nacional',
    '3.3.16': 'Ninguna negociación con los terroristas',
    '3.3.17': 'Fuerzas de seguridad especializadas y cooperación internacional contra el terrorismo',
    '3.4.5': 'Concentrar las grandes unidades del Ejército de Tierra fuera de las ciudades',
    '3.4.6': 'Una estructura del Ejército de Tierra funcional, no territorial',
    '3.4.7': 'Reforzar la defensa del Estrecho y de Canarias',
    '3.4.11': 'Protección de la zona económica y la pesca con la Armada y el Ejército del Aire',
    '3.4.13': 'Defensa aérea del territorio nacional',
    '3.4.14': 'El Ejército del Aire, en apoyo del Ejército y la Armada',
    '3.4.17': 'Dedicación absoluta de los militares, bien retribuida, en cuatro años',
    '3.4.18': 'Una ley de ascensos y escalas en 1979',
    '3.4.21': 'Uso selectivo de la oficialidad y suboficialidad de complemento',
    '3.4.23': 'Mejorar el haber y la ración del soldado y marinero de reemplazo',
    '3.4.24': 'Formación humanística y técnica de los militares profesionales',
    '3.4.25': 'Nueva carrera del suboficial en los tres Ejércitos',
    '3.4.26': 'Coordinar e integrar los servicios comunes de las Fuerzas Armadas',
    '3.4.27': 'Más ISFAS y acción social para los militares y sus familias',
    '3.4.28': 'Plan de viviendas militares: 2.000 millones en 1979',
    '3.4.29': 'Plan de infraestructura para el apoyo y el adiestramiento de los Ejércitos',
    '3.4.30': 'Una industria de defensa de tipo medio, rentable para la economía',
    '3.4.31': 'Un Instituto Politécnico Militar',
    '3.5.4': 'Reconocer las singularidades de los pueblos de España dentro de la unidad de la Nación',
    '3.5.5': 'Acercar la Administración a los ciudadanos',
    '3.5.6': 'Más responsabilidad para la gestión municipal, provincial y regional',
    '3.5.7': 'Participación del pueblo en las instituciones a todos los niveles',
    '4.1.4': 'Una política exterior europea, democrática y occidental',
    '4.1.5': 'Integración en las Comunidades Europeas',
    '4.1.7': 'Renovar en 1981 el Tratado con Estados Unidos',
    '4.1.9': 'Entrada en la OTAN, tras un debate en las Cortes',
    '4.1.10': 'Cooperación con los países hispanoamericanos',
    '4.1.11': 'Una Comunidad Iberoamericana de naciones',
    '4.1.12': 'Distensión y cooperación con los países del Este y la Unión Soviética',
    '4.1.13': 'Solidaridad y cooperación con el Tercer Mundo',
    '4.1.15': 'La reivindicación de Gibraltar, nunca abandonada',
    '4.1.16': 'Una solución negociada con Gran Bretaña sobre Gibraltar',
    '4.1.17': 'Desarme, un orden económico internacional más justo y derechos humanos',
    '5.1.3': 'Un plan cuatrienal de ayuda familiar, con prestaciones más altas',
    '5.1.4': 'Más viviendas de protección oficial y crédito a largo plazo para quien va a casarse',
    '5.1.6': 'Participación de las asociaciones familiares',
    '5.1.7': 'Protección del trabajo de la mujer y Plan Nacional de Guarderías',
    '5.1.8': 'Seguridad social para el ama de casa',
    '5.1.9': 'Libertad de enseñanza y planes de urgencia para la educación especial',
    '5.1.10': 'Orientación familiar médica y social, con respeto a la libertad personal',
    '5.1.11': 'Las políticas de infancia y tercera edad, dentro de la política familiar',
    '5.1.13': 'Patria potestad compartida por el padre y la madre',
    '5.1.14': 'Administración conjunta de los bienes del matrimonio',
    '5.1.15': 'Mejores derechos sucesorios del cónyuge viudo',
    '5.1.16': 'Los hijos de fuera del matrimonio, sin discriminación',
    '5.1.17': 'El matrimonio canónico, con plenos efectos civiles',
    '5.1.20': 'Separación y divorcio, competencia exclusiva de los Tribunales del Estado',
    '5.1.21': 'Divorcio por causas tasadas y graves, nunca por mero acuerdo',
    '6.1.3': 'Participación de la juventud en la vida del país',
    '6.1.4': 'Fomento del asociacionismo juvenil',
    '6.1.5': 'Presencia de la juventud donde se tratan sus problemas',
    '6.1.6': 'Programas concretos contra el paro juvenil',
    '6.1.7': 'Cauces para las demandas culturales de los jóvenes',
    '6.1.8': 'Equiparar a los jóvenes del medio rural con los de las ciudades',
    '6.1.9': 'Una normativa para las jóvenes trabajadoras',
    '6.1.10': 'Deporte en la educación y el tiempo libre, con equipamientos en todas las ciudades',
    '6.1.11': 'Intercambio con las juventudes de otros países',
    '6.1.12': 'Ofertas permanentes a los jóvenes automarginados',
    '6.1.13': 'Igualdad de oportunidades para los jóvenes',
    '7.1.2': 'La cultura, contra la degradación de la enseñanza',
    '7.1.3': 'Más lectura de libros y periódicos y más interés del Estado por la ciencia',
    '7.1.4': 'Contra el abandono cultural de la juventud y la infancia',
    '7.1.5': 'Reformar a fondo la investigación española',
    '7.1.6': 'Contra la marginación cultural de los barrios y del mundo rural',
    '7.1.7': 'La cultura española, en la política exterior',
    '7.1.8': 'Defensa del patrimonio artístico, política del libro y apoyo a las industrias culturales',
    '7.1.9': 'Reforma de la Ley del Libro, protección del sector editorial y política de bibliotecas',
    '7.1.10': 'Cine español, teatro popular y educación musical',
    '7.1.11': 'Artesanía y formas culturales autóctonas',
    '7.1.12': 'Centros culturales de iniciativa social, y contra la pornografía y la violencia en los medios',
    '8.1.8': 'Apoyo a la investigación de las empresas',
    '9.1.4': 'Escolarización plena de los 4 a los 16 años',
    '9.1.5': 'Gratuidad de la EGB, el preescolar y la primera etapa de Enseñanza Media',
    '9.1.6': 'Más becas, por méritos y no por la situación económica',
    '9.1.8': 'Libertad para crear centros docentes privados',
    '9.1.9': 'Derecho de los padres a elegir la educación de sus hijos',
    '9.1.11': 'Un centro educativo participativo de profesores, alumnos y padres',
    '9.1.12': 'Dignificación profesional, social y económica del profesorado',
    '9.1.13': 'Universidades autónomas, públicas o privadas',
    '9.1.14': 'Educación permanente y enseñanza a distancia',
    '9.1.15': 'Escolarización plena de los niños con deficiencias, en aulas ordinarias',
    '9.1.16': 'Leyes de enseñanzas artísticas y educación física antes de julio de 1979',
    '9.1.17': 'Más inversión educativa en las zonas rurales y deprimidas',
    '9.1.18': 'El castellano para todos y el estudio de las demás lenguas españolas',
    '9.1.19': 'Religión católica como asignatura en todos los niveles anteriores a la universidad',
    '10.1.3': 'Asistencia económica, jurídica y social a los emigrantes',
    '10.1.4': 'Más centros asistenciales en el extranjero',
    '10.1.5': 'Educación de los hijos de los emigrantes y convalidación de sus estudios',
    '10.1.6': 'Ayuda a las familias de los emigrantes y reagrupamiento familiar',
    '10.1.7': 'Trabajo y vivienda para los emigrantes que vuelven',
    '11.1.7': 'Acercarse al pleno empleo en cuatro años, con una política en cuatro direcciones',
    '12.1.1': 'Bajar la inflación a la media de los países industrializados',
    '12.1.2': 'Moderar los salarios manteniendo su poder adquisitivo',
    '13.1.2': 'Gastar mejor: menos subvenciones a sectores sin interés general',
    '13.1.3': 'Un Estatuto General de la Función Pública en 1979',
    '13.1.5': 'Control de eficacia del gasto y Presupuestos por Programas',
    '13.1.6': 'Empresas públicas rentables: Estatuto de la Empresa Pública',
    '13.1.7': 'El IVA, en lugar de los impuestos indirectos, y menos Transmisiones Patrimoniales',
    '13.1.8': 'Régimen financiero de las Comunidades Autónomas y de los Ayuntamientos',
    '13.1.9': 'Que la Seguridad Social se pague más con el Presupuesto del Estado',
    '13.1.10': 'Banca privada, Cajas de Ahorro controladas y crédito oficial para la pequeña empresa',
    '13.1.11': 'Superar la crisis de la Bolsa y proteger a los accionistas',
    '13.1.12': 'Una ley de Ordenación del Seguro Privado',
    '13.2.4': 'Bajar poco a poco la edad de jubilación',
    '13.2.5': 'Escolarizar a los jóvenes de 14 a 16 años, sobre todo en formación profesional',
    '13.2.7': 'Impulso a la inversión privada que crea empleo',
    '13.2.8': 'Deducción en el Impuesto de Sociedades por crear empleo, hasta el 10 %',
    '13.2.9': 'Un plan de 9.500 millones para crear empleo en regiones en crisis y en el campo',
    '13.2.10': 'Bonificaciones a la Seguridad Social por contratar a parados con subsidio',
    '13.2.11': 'La inversión pública crece un 35 % en 1979',
    '13.2.12': 'Programas de empleo para jóvenes que buscan su primer trabajo',
    '13.2.13': 'Contratación temporal de parados sin que pierdan sus derechos',
    '13.2.14': 'Un Programa de Contratos de Trabajo a tiempo parcial en 1979',
    '13.2.16': 'Prórroga del subsidio de desempleo cuando se justifique socialmente',
    '13.2.17': 'Un 50 % más de fondos para el desempleo temporal agrícola en 1979',
    '13.2.18': 'Control de las prestaciones de desempleo por el Instituto Nacional del Empleo',
    '13.2.19': 'Reforma del Seguro de Desempleo: prestación según el tiempo trabajado',
    '13.2.20': 'Lucha contra el fraude en el Seguro de Desempleo',
    '13.3.2': 'Trabajadores y empresarios fijan las condiciones de trabajo',
    '13.3.3': 'Salario garantizado si la empresa quiebra',
    '13.3.4': 'Más seguridad en el trabajo',
    '13.3.6': 'Más centros de formación profesional, para trabajar desde los 16 años',
    '13.3.7': 'Mediación, arbitraje y conciliación en los conflictos laborales',
    '13.4.2': 'Más crédito bonificado para las cooperativas',
    '13.4.3': 'Sociedades de garantía recíproca para las cooperativas',
    '13.4.4': 'Estatuto fiscal de las cooperativas',
    '13.4.5': 'Un Instituto de Formación Cooperativa',
    '13.4.6': 'Escuelas de dirigentes cooperativos',
    '13.5.5': 'Más renta para la población agraria',
    '13.5.6': 'Precios justos para el agricultor y razonables para el consumidor',
    '13.5.8': 'Más exportación agroalimentaria y menos importaciones innecesarias',
    '13.5.9': 'Industrias en el medio rural, para que haya más trabajadores fijos',
    '13.5.10': 'Apoyo a la explotación familiar agraria y a las cooperativas',
    '13.5.11': 'Apoyo a la explotación familiar agraria (línea repetida en el impreso)',
    '13.5.12': 'Los mismos servicios en el campo que en la ciudad',
    '13.5.13': 'Equiparar la Seguridad Social Agraria con el régimen general',
    '13.5.14': 'Negociar con los agricultores los precios regulados',
    '13.5.15': 'Adaptar la política agraria a la de la Comunidad Económica Europea',
    '13.5.16': 'Financiación accesible para el agricultor',
    '13.5.17': 'Aplicar de inmediato la Ley de Seguros Agrarios',
    '13.5.18': 'Descentralización y una Conferencia anual de Agricultores y Ganaderos',
    '13.6.3': 'Liberalizar la industria y reducir la intervención burocrática',
    '13.6.4': 'Más apoyo a la pequeña y mediana industria',
    '13.6.5': 'Reestructurar las empresas del INI con austeridad y transparencia',
    '13.6.7': 'Las sociedades de desarrollo regional, para la promoción industrial',
    '13.6.11': 'Reconvertir los sectores industriales en crisis',
    '13.6.13': 'Promover la electrónica y la informática',
    '13.6.15': 'Una industria del automóvil capaz de competir en Europa',
    '13.6.16': 'Energía: hidráulica, carbón, uso racional de la nuclear, menos petróleo y energía solar',
    '13.7.3': 'Contra el chabolismo: más de 60.000 viviendas en 1979',
    '13.7.4': 'Créditos a catorce años y 300.000 viviendas al año',
    '13.7.5': 'Contra la especulación del suelo: planeamiento en todos los municipios y fiscalidad',
    '13.7.7': 'Obras públicas planificadas con participación ciudadana',
    '13.7.8': 'Terminar el Plan Nacional de Carreteras y Autopistas',
    '13.7.9': 'Planes de regadío, y abastecimiento y saneamiento de los núcleos urbanos',
    '13.7.10': 'Prioridad para los puertos y refugios pesqueros',
    '13.7.11': 'Más acción contra la contaminación',
    '13.8.1': 'Fin del Comercio de Estado y aranceles adaptados al Mercado Común',
    '13.8.3': 'Un programa de 32.000 millones para modernizar el comercio (1979-1982)',
    '13.8.4': 'Una ley de comercio interior',
    '13.8.6': 'Asistencia técnica y formación para el pequeño comercio',
    '13.8.7': 'Suelo y equipamientos comerciales donde falten',
    '13.8.9': 'Jubilación anticipada y retiro para los pequeños empresarios',
    '13.8.13': 'Una ley de derechos del consumidor',
    '13.8.14': 'Una Administración que vigile y reprima los abusos contra el consumidor',
    '13.8.15': 'Apoyo a las asociaciones de consumidores',
    '13.9.1': 'Proteger el medio ambiente de las zonas turísticas',
    '13.9.2': 'Libertad de precios en el turismo',
    '13.9.3': 'Coordinar las empresas públicas del turismo',
    '13.10.2': 'El Estado paga el 20 % de la Seguridad Social en 1983',
    '13.10.4': 'Pensiones que mantienen su poder adquisitivo',
    '13.10.5': 'Garantía de las demás prestaciones y nueva ayuda familiar',
    '13.11.2': 'Descentralizar la sanidad y coordinar la pública y la privada',
    '13.11.3': 'Medicina preventiva y educación sanitaria',
    '13.11.9': '1.226 Centros de Salud comarcales',
    '13.11.10': 'Hospitales comarcales de unas 150 camas',
    '13.11.11': 'Organización regional de la atención hospitalaria',
    '13.12.3': 'Infraestructuras de transporte del Estado y de los entes públicos',
    '13.12.4': 'Concurrencia entre las empresas de transporte, sin competencia desleal',
    '13.12.5': 'Más transporte colectivo',
    '13.12.6': 'Más seguridad en el transporte',
    '13.12.7': 'Licencias de calidad en el transporte por carretera',
    '13.12.8': 'Contratos-programa para el ferrocarril',
    '13.12.9': 'Una ley de Ordenación de la Marina Mercante',
    '13.12.10': 'Reestructurar la red de aeropuertos y el control aéreo',
    '13.12.11': 'Coordinar las inversiones en comunicaciones y Estatuto de su personal',
    '13.12.12': 'Teléfono en todos los núcleos rurales',
    '13.13.1': 'Ejecutar el Plan de Reestructuración del sector pesquero',
    '13.13.3': 'Prioridad a la flota artesanal y costera',
    '13.13.5': 'Evaluar los recursos pesqueros para evitar la sobrepesca',
    '13.13.6': 'Empleo en tierra: cultivos marinos y marisqueo',
    '13.13.7': 'Más vigilancia de la zona marítima',
    '13.13.8': 'Acuerdos bilaterales de pesca y empresas mixtas',
    '13.13.9': 'Investigación pesquera',
    '13.13.10': 'Mejor comercialización del pescado fresco',
    '13.13.11': 'Un Fondo de Regulación de los Mercados de la Pesca',
    '13.13.12': 'Cooperativas pesqueras y acceso de los pescadores a la propiedad',
    '13.13.13': 'Formación profesional náutico-pesquera',
    '13.13.14': 'Mejores condiciones de vida a bordo',
    '13.14.1': 'Aplicar el principio constitucional de solidaridad entre regiones',
    '13.14.2': 'Inversión pública para las regiones menos desarrolladas',
    '14.1.3': 'Crecer entre el 5 y el 6 % al año y acercarse al pleno empleo en cuatro años',
}

MEDIDAS: dict[str, tuple[str | None, str]] = {c: (TITULOS.get(c), cat) for c, cat in CATEGORIAS.items()}
UNIR = {'11.1.7': ['11.1.8', '11.1.9', '11.1.10', '11.1.11'], '4.1.5': ['4.1.6'], '4.1.7': ['4.1.8'],
        '13.6.11': ['13.6.12'], '13.6.13': ['13.6.14'], '13.6.16': ['13.6.17']}
TITULOS_APARTADO = {'3.3': 'Orden público', '13.6': 'Política industrial', '13.12': 'Política de transportes y comunicaciones',
                    '13.13': 'Política pesquera'}
TOTAL_MEDIDAS = len(MEDIDAS)
# Solo los compromisos cuantificados: (código, valor, unidad, texto, cita literal de la propuesta). Los datos de
# balance (las pensiones subieron un 50 % en 1978, 17 millones de parados en el mundo) no son compromisos.
CIFRAS = [
    ('14.1.3', '5-6', '% al año', 'Crecimiento real de la economía', 'entre el 5 y el 6 por 100 anual'),
    ('13.7.4', '300.000', 'viviendas al año', 'Viviendas protegidas y libres que se construyen cada año',
     'unas 300.000 viviendas anuales'),
    ('13.7.3', '60.000', 'viviendas', 'Viviendas que se inician en 1979 contra el chabolismo', 'más de 60.000 viviendas'),
    ('13.10.2', '20', '%', 'Parte de la financiación de la Seguridad Social que paga el Estado en 1983',
     'el 20 por 100 de la misma'),
    ('13.10.4', '750.000', 'millones de pesetas', 'Gasto en pensiones de la Seguridad Social en 1979',
     'en torno a los 750.000 millones de pesetas'),
    ('13.11.9', '1.226', 'centros de salud', 'Centros de Salud comarcales', 'Creación de 1.226 Centros de Salud'),
    ('13.11.10', '150', 'camas', 'Camas de cada hospital comarcal', 'alrededor de 150 camas'),
    ('13.2.11', '35', '%', 'Subida de la inversión pública en 1979', 'porcentaje del 35 por 100'),
    ('13.2.17', '50', '%', 'Más fondos para el desempleo temporal agrícola en 1979', 'un 50 por 100 superior'),
    ('13.2.9', '9.500', 'millones de pesetas', 'Plan de creación de puestos de trabajo iniciado en 1979',
     'una dotación de 9.500 millones de pesetas'),
    ('13.8.3', '32.000', 'millones de pesetas', 'Programa de modernización del comercio en 1979-1982',
     'un programa de 32 000 millones de pesetas'),
    ('3.4.28', '2.000', 'millones de pesetas', 'Plan de viviendas para militares en 1979',
     'dotado con 2.000 millones de pesetas para 1979'),
    ('13.2.8', '10', '%', 'Deducción máxima del Impuesto de Sociedades por los nuevos empleos', 'hasta un 10 por 100'),
    ('13.7.4', '11', '%', 'Interés máximo de los créditos de vivienda', 'no superior al 11 por 100'),
    ('9.1.4', '4-16', 'años', 'Edades de escolarización plena', 'entre los 4 y 16 años de edad'),
]
# (código, plazo, texto, cita literal de la propuesta).
PLAZOS = [
    ('13.5.17', 'Inmediato', 'Aplicar la Ley de Seguros Agrarios', 'con carácter inmediato'),
    ('5.1.8', 'Corto plazo', 'Seguridad social para el ama de casa', 'a corto plazo'),
    ('9.1.16', 'Julio de 1979', 'Leyes de enseñanzas artísticas y educación física', 'Antes de julio de 1979'),
    ('3.4.18', '1979', 'Ley de ascensos y escalas de las Fuerzas Armadas', 'Remitir a las Cortes en 1979'),
    ('13.1.3', '1979', 'Estatuto General de la Función Pública', 'UCD presentará en 1979'),
    ('13.2.11', '1979', 'La inversión pública sube un 35 %', 'crecerán en 1979'),
    ('13.2.14', '1979', 'Programa de Contratos de Trabajo a tiempo parcial', 'Iniciación en 1979'),
    ('13.7.3', '1979', 'Más de 60.000 viviendas contra el chabolismo', 'para 1979'),
    ('4.1.7', '1981', 'Renovar el Tratado con Estados Unidos', 'En 1981'),
    ('13.8.3', '1979-1982', 'Programa de 32.000 millones para modernizar el comercio', 'periodo 1979-82'),
    ('13.10.2', '1983', 'El Estado paga el 20 % de la Seguridad Social', 'para el ejercicio de 1983'),
    ('3.4.17', 'Cuatro años', 'Dedicación absoluta de los militares', 'en un período de cuatro años'),
    ('3.4.28', 'Cuatro años', 'Resolver el problema de la vivienda militar', 'en cuatro años'),
    ('5.1.3', 'Cuatro años', 'Plan cuatrienal de ayuda familiar', 'plan progresivo cuatrienal'),
    ('11.1.7', 'Cuatro años', 'Acercarse al pleno empleo', 'en el marco de los cuatro años venideros'),
    ('14.1.3', 'Cuatro años', 'Pasos decisivos hacia el pleno empleo', 'En un plazo de cuatro años'),
]
ORDEN_PLAZOS = ['Inmediato', 'Corto plazo', 'Julio de 1979', '1979', '1981', '1979-1982', '1983', 'Cuatro años']
DEROGA: dict[str, str] = {}

AGRADECIMIENTO = (
    'Este programa está en Electosfera gracias a la Biblioteca del Congreso de los Diputados, que digitalizó el '
    'folleto de su colección (signatura CD 3367-15) y nos lo envió. Le agradecemos sinceramente su ayuda, que hace '
    'posible que cualquier persona pueda leer hoy este documento.'
)


def cabecera(documento, apartados) -> dict:
    introduccion = [texto for a in apartados if a.bloque == 1 for _, texto in a.parrafos]
    return {
        'notaMetodo': (
            'El folleto procede de la Biblioteca del Congreso de los Diputados (signatura CD 3367-15), que lo escaneó '
            'para este sitio. El escaneo no tiene capa de texto: el PDF de este sitio ({pdf}) lleva como capa de texto '
            'invisible una transcripción del OCR de Windows revisada contra el escaneo, que conserva las erratas del '
            'impreso. El programa tiene dos partes, «Las opciones políticas de UCD» y «Por una sociedad próspera y '
            'estable», y está escrito en prosa con listas: aquí cada punto de una lista y cada párrafo en prosa que '
            'propone algo concreto es una propuesta, numeradas del 1 al {n} en el orden del documento, dentro de '
            '{sections} apartados. Los párrafos de principios o de balance del Gobierno no se cuentan; los que abren un '
            'apartado son su introducción. La introducción y el capítulo «Unión de Centro Democrático» son principios '
            'sin propuestas, y el cierre «Todos prometen. UCD cumple» tampoco se cuenta. Los títulos de las propuestas '
            'son frases cortas con las palabras del programa. La categoría principal de cada propuesta es una '
            'asignación editorial; la inflación y el gasto público van a «Administración y gasto», y el comercio, la '
            'banca, el turismo y el consumo a «Productividad e innovación», porque la taxonomía no tiene una categoría '
            'de política económica general. Los colectivos, las palancas y los territorios se detectan con palabras '
            'clave, por eso son una aproximación. El número de página es el del PDF de este sitio.'
        ),
        'id': 'ucd',
        'partido': 'Unión de Centro Democrático',
        'siglas': 'UCD',
        'color': '#147d31',
        'colorClaro': '#bfe3c8',
        'resultados': ['ucd'],
        'vacio': False,
        'programa': 'Todos prometen. UCD cumple',
        'subtitulo': 'Programa electoral de UCD. Elecciones/79, con un programa de gobierno para cuatro años',
        'elecciones': 'Elecciones generales · 1 de marzo de 1979',
        'pdf': '/programas/ucd-programa-1m-1979.pdf',
        'fuentePdf': 'https://www.congreso.es/es/cem/biblioteca',
        'fuenteNoOficial': True,
        'pdfOriginal': '/programas/originales/ucd-programa-1m-1979-congreso-cd-3367-15-original.pdf',
        'agradecimiento': AGRADECIMIENTO,
        'paginas': len(documento),
        'unidadMedida': 'propuesta',
        'unidadMedidas': 'propuestas',
        'observaciones': [
            'El folleto no viene de la web de un partido (UCD se disolvió en 1983): es el escaneo de la Biblioteca del '
            'Congreso de los Diputados (signatura CD 3367-15). El botón «Descargar programa completo» da una copia con '
            'texto que se puede buscar; «Escaneo original» da el escaneo sin cambios. La página 2 es la ficha de la '
            'biblioteca.',
            'El folleto no lleva fecha. Se imprimió para la campaña de las elecciones del 1 de marzo de 1979: cita la '
            'apertura de las negociaciones con la Comunidad Económica Europea «el día 6 de febrero».',
            'El escaneo salta de la página impresa 65 a la 67: la página 58 del PDF acaba a mitad de frase («el '
            'objetivo fundamental de pleno») y no se puede saber si falta una página o la frase quedó así.',
            'El impreso tiene dos erratas que la transcripción conserva: «pensable» por «indispensable» (página 13) y '
            'una línea repetida en la política agraria (página 46): «Apoyar a la explotación familiar agraria, así como '
            'a» aparece dos veces, y la segunda sustituye a una línea perdida. Por eso la propuesta {medida} empieza '
            'igual que la anterior y sigue con «tución de su patrimonio».',
        ],
        'presentacion': {'titulo': 'Introducción', 'texto': '\n\n'.join(introduccion)},
    }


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
    apartados = trocear(lineas, 'INTRODUCCION', 'Todos prometen. UCD cumple', BLOQUES_TEXTO, es_apartado)
    if args.parrafos:
        volcar_parrafos(apartados, args.parrafos)
        return

    programa, orden = construir(
        apartados=apartados, medidas_tabla=MEDIDAS, unir_tabla=UNIR, titulos_apartado=TITULOS_APARTADO,
        bloques_info=BLOQUES, cifras=CIFRAS, plazos=PLAZOS, orden_plazos=ORDEN_PLAZOS, deroga=DEROGA,
        total=TOTAL_MEDIDAS, cabecera=cabecera(documento, apartados))
    repetida = orden.index('13.5.11') + 1
    programa['observaciones'] = [o.replace('{medida}', str(repetida)) for o in programa['observaciones']]
    escribir(programa, orden, args.out, args.depurar)


if __name__ == '__main__':
    main()
