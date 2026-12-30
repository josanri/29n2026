"""Extrae el programa del PCE para las generales del 1 de marzo de 1979 al esquema compartido.

El documento es un folleto de 32 páginas impresas (A5, grapado), aprobado por el Comité Central del PCE en su
reunión de los días 13 y 14 de enero de 1979 y editado por la Comisión Electoral Central. El escaneo es del
Archivo Histórico del PCE (Biblioteca Auxiliar, catálogo n.º 0986): pliegos abiertos de dos páginas, en color, sin
capa de texto. El PDF de este sitio (`scripts/split_spreads.py`) tiene una página por página impresa, sin las dos
caras interiores de las cubiertas, que están en blanco: la página impresa n es la página n + 1 del PDF. Su capa de
texto (`scripts/ocr_text_layer.py --conservar`) es la transcripción revisada contra el escaneo,
`scripts/data/1979/generales/pce-transcripcion.txt` (una línea por línea impresa, «## n» abre la página n del PDF
y una línea en blanco separa dos párrafos).

Estructura del folleto (páginas del PDF):
  1      Portada. 2 Portadilla. 3 Créditos.
  4-6    «El voto útil es el voto comunista» (presentación).
  7-19   «I.- Desarrollo de la Constitución y democratización del Estado»: apartados 1 a 13.
  20-32  Segundo capítulo, sin título impreso (la página deja el hueco): apartados 1 a 11 de economía, política
         social y exterior.
  32-33  «Un programa para consolidar y desarrollar la democracia» (cierre). 34 Contraportada: síntesis en 17 puntos.

Propuestas: cada punto de una lista (guion, letra, número u ordinal) y cada párrafo en prosa que propone algo
concreto. Los párrafos de diagnóstico o de balance no son propuestas: quedan fuera (`CONTEXTO`). Los códigos son
«b.s.k»: bloque, apartado y párrafo k del apartado.

Uso:
  python scripts/extract_pce_1979.py [pdf] [out] [--depurar <archivo>] [--parrafos <archivo>]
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
import json
import re
import sys
from pathlib import Path

import fitz

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract_2023_common import EXTRA_COLECTIVOS, EXTRA_PALANCAS, EXTRA_TERRITORIOS  # noqa: E402

ROOT = Path(__file__).resolve().parents[5]
DEFAULT_PDF = ROOT / 'public/1979/generales/programas/pce-programa-1m-1979.pdf'
DEFAULT_OUT = ROOT / 'src/data/1979/generales/programas/pce.json'
TRANSCRIPCION = ROOT / 'scripts/data/1979/generales/pce-transcripcion.txt'
PAGINAS = 34

BLOQUES = [
    {'id': 1, 'titulo': 'Desarrollo de la Constitución y democratización del Estado', 'lema': '', 'cita': ''},
    {'id': 2, 'titulo': 'Economía, trabajo y política exterior', 'lema': '', 'cita': ''},
]


# Títulos de los apartados en minúsculas (el folleto los imprime en mayúsculas y sin tildes).
TITULOS = {
    '1.1': 'Reforma del Estado', '1.2': 'La lucha contra el terrorismo',
    '1.3': 'Articulación de las autonomías y solidaridad de los pueblos de España', '1.4': 'Política municipal',
    '1.5': 'Por una televisión democrática y moderna', '1.6': 'Derechos y libertades de los ciudadanos',
    '1.7': 'Por la liberación de la mujer', '1.8': 'Jóvenes',
    '1.9': 'Plena escolarización gratuita y democratización de la enseñanza', '1.10': 'Universidad e investigación',
    '1.11': 'Política cultural para todos los ciudadanos', '1.12': 'Deporte', '1.13': 'Ley electoral',
    '2.1': 'Por un nuevo modelo de desarrollo', '2.2': 'Sanidad y Seguridad Social',
    '2.3': 'Minusválidos y subnormales', '2.4': 'Pensionistas, jubilados y política para la tercera edad',
    '2.5': 'Derechos sindicales efectivos y Estatuto de los Trabajadores',
    '2.6': 'Ante los problemas de los trabajadores emigrados', '2.7': 'Por una reforma democrática de la agricultura',
    '2.8': 'Política pesquera', '2.9': 'Ecología', '2.10': 'Urbanismo y vivienda',
    '2.11': 'Por una política exterior de paz y no alineamiento',
}

# Código del párrafo → (título, categoría) de cada propuesta. Un párrafo que no está aquí es contexto: diagnóstico,
# balance de la legislatura o la frase que abre una lista. `UNIR` añade a una propuesta los párrafos que la
# completan (los puntos de una sublista, la frase que sigue a un punto).
MEDIDAS = {
    '1.1.3': ('Leyes de la Función Pública: descentralización y derechos sindicales de los funcionarios', 'administracion'),
    '1.1.4': ('Ley orgánica de las Fuerzas Armadas y apoyo a la industria militar nacional', 'defensa'),
    '1.1.5': ('La Constitución, en la formación de las Academias militares', 'defensa'),
    '1.1.6': ('Una relación nueva entre el pueblo y las Fuerzas de Orden Público', 'seguridad'),
    '1.1.7': ('Reforma del Poder Judicial: Jurado y Juzgados de barrio', 'justicia'),
    '1.2.3': ('Movilización de los trabajadores y los ciudadanos contra el terrorismo', 'seguridad'),
    '1.2.4': ('Medidas que quiten al terrorismo todo apoyo social', 'seguridad'),
    '1.2.5': ('Democratizar los servicios de seguridad del Estado', 'seguridad'),
    '1.2.6': ('Medios humanos, legales y materiales para los servicios de seguridad', 'seguridad'),
    '1.3.4': ('Estatutos que afirmen la personalidad de cada nacionalidad o región', 'territorio'),
    '1.3.5': ('Estatutos que acerquen a los ciudadanos a los centros de decisión', 'territorio'),
    '1.3.6': ('Estatutos que fomenten la solidaridad entre los pueblos de España', 'territorio'),
    '1.3.8': ('Defender los Estatutos ya presentados por Euzkadi y Cataluña', 'territorio'),
    '1.3.9': ('Acuerdos sobre el ritmo de las autonomías y un Estatuto de Galicia más rápido', 'territorio'),
    '1.3.10': ('Acelerar los traspasos de competencias a los órganos preautonómicos', 'territorio'),
    '1.3.11': ('Financiación de las autonomías y Fondo de Compensación Interterritorial', 'territorio'),
    '1.4.2': ('Apoyo financiero a los nuevos ayuntamientos y reforma de las haciendas locales', 'administracion'),
    '1.4.3': ('Ley de Bases de Régimen Local y Cartas Municipales', 'democracia'),
    '1.5.2': ('Transformación radical de TVE', 'democracia'),
    '1.5.3': ('Estatuto de la Radio y la Televisión: control democrático y no a la privatización', 'democracia'),
    '1.5.4': ('Emisoras estatales propias de cada comunidad autónoma', 'democracia'),
    '1.5.5': ('Participación de los profesionales de RTVE y derecho de acceso a antena', 'democracia'),
    '1.5.6': ('Los periódicos del Movimiento y de la antigua organización sindical', 'democracia'),
    '1.6.5': ('Recurso de amparo y «habeas corpus»', 'justicia'),
    '1.6.6': ('Nuevo derecho de familia: patria potestad de los dos padres e igualdad de los hijos', 'familia'),
    '1.6.7': ('Ley de divorcio, también por mutuo acuerdo', 'familia'),
    '1.6.8': ('Centros de planificación familiar, anticonceptivos y regulación del aborto', 'sanidad'),
    '1.7.2': ('Adecuar las leyes al principio de igualdad de la Constitución', 'social'),
    '1.7.3': ('Igualdad salarial y leyes contra la discriminación por razón de sexo', 'empleo'),
    '1.7.4': ('Guarderías y servicios sociales para que la mujer pueda trabajar', 'familia'),
    '1.7.5': ('Igualdad de oportunidades en la enseñanza y la cultura', 'educacion'),
    '1.7.6': ('Fuera de la televisión y la radio lo degradante para la mujer', 'social'),
    '1.8.3': ('Listas especiales y planes de empleo contra el paro juvenil', 'empleo'),
    '1.8.4': ('Los jóvenes en los organismos del deporte y la cultura, y Consejos de la Juventud', 'social'),
    '1.9.2': ('Enseñanza en y de las lenguas cooficiales', 'identidad'),
    '1.9.3': ('Descentralizar la enseñanza según los Estatutos', 'educacion'),
    '1.9.5': ('Programa de construcción de centros estatales', 'educacion'),
    '1.9.6': ('Enseñanza obligatoria hasta los 16 años', 'educacion'),
    '1.9.7': ('Enseñanza obligatoria gratuita, transporte escolar y comedores', 'educacion'),
    '1.9.8': ('Subvenciones a los centros privados que sean gratuitos y acepten el control democrático', 'educacion'),
    '1.9.9': ('Profesores, material pedagógico y bibliotecas suficientes en cada centro', 'educacion'),
    '1.9.12': ('Preescolar para todos los niños de 4 a 6 años', 'educacion'),
    '1.9.14': ('Los padres y ciudadanos, en la planificación de los nuevos centros', 'educacion'),
    '1.9.15': ('Construcción y administración de los centros por las autonomías y los municipios', 'educacion'),
    '1.9.16': ('Gestión de cada centro por padres, profesores y alumnos', 'educacion'),
    '1.9.17': ('Pluralismo en la escuela y enseñanza religiosa para quien la pida', 'educacion'),
    '1.9.18': ('Formación permanente del profesorado', 'educacion'),
    '1.9.19': ('Coeducación y una escuela contra la discriminación', 'educacion'),
    '1.9.20': ('Más centros de Educación Especial', 'educacion'),
    '1.9.21': ('La Escuela Pública, con la reconversión gradual de los centros privados subvencionados', 'educacion'),
    '1.10.1': ('Una Universidad autónoma, democrática y abierta a todos los capacitados', 'educacion'),
    '1.10.2': ('Investigación: centros oficiales renovados y una Comisión del Congreso', 'innovacion'),
    '1.11.2': ('Democratizar y descentralizar los organismos culturales', 'identidad'),
    '1.11.3': ('Un Centro Cultural en cada municipio o barrio', 'identidad'),
    '1.11.4': ('Presupuestos suficientes para la cultura', 'identidad'),
    '1.11.5': ('Organismos culturales con partidos, sindicatos y especialistas', 'identidad'),
    '1.11.7': ('Consejos de Artes Plásticas y Estatuto del Artista Plástico', 'identidad'),
    '1.11.8': ('Centro Español Autónomo de Cinematografía, control de taquilla y cuota de pantalla', 'identidad'),
    '1.12.3': ('Ley de Educación Física', 'educacion'),
    '1.12.4': ('Ley de Cultura Física y Deporte', 'identidad'),
    '1.12.6': ('Uso inmediato de las instalaciones deportivas públicas', 'identidad'),
    '1.13.2': ('Un Congreso de 400 diputados en vez de 350', 'democracia'),
    '1.13.3': ('Un diputado por cada cien mil habitantes de la provincia', 'democracia'),
    '1.13.4': ('Voto efectivo de los emigrantes', 'democracia'),
    '2.1.5': ('Más sector público y 300.000 puestos de trabajo al año', 'empleo'),
    '2.1.6': ('Reforma fiscal: la presión fiscal sube cerca de un punto al año', 'fiscalidad'),
    '2.1.7': ('Inversión pública preferente y ayudas condicionadas al capital privado', 'innovacion'),
    '2.1.8': ('Planes de reconversión de los sectores en crisis', 'innovacion'),
    '2.1.9': ('Cajas de Ahorro regionales y bajo control democrático', 'innovacion'),
    '2.1.10': ('Control de las inversiones extranjeras y de las multinacionales', 'innovacion'),
    '2.1.11': ('Incautación de las empresas con crisis fraudulenta y jubilación anticipada', 'empleo'),
    '2.1.12': ('Empleo comunitario y formación profesional contra el paro rural', 'rural'),
    '2.1.13': ('Mantener el poder adquisitivo de los salarios y repartir la renta', 'social'),
    '2.1.14': ('Descentralización económica y Fondo de Compensación Interterritorial', 'territorio'),
    '2.1.15': ('Trato no discriminatorio para la pequeña y mediana empresa', 'empleo'),
    '2.1.16': ('Ingreso en el Mercado Común con igualdad para los obreros españoles', 'exterior'),
    '2.2.3': ('Servicio Nacional de Salud público y gratuito', 'sanidad'),
    '2.2.5': ('Centros de Salud en lugar de los ambulatorios', 'sanidad'),
    '2.2.7': ('Gestión democrática del Servicio Nacional de Salud', 'sanidad'),
    '2.2.8': ('Consejos de Salud desde el nivel local', 'sanidad'),
    '2.2.9': ('Seguridad Social con unidad de caja y gestión pública democrática', 'social'),
    '2.2.10': ('El Estado paga el 20 % del coste de la Sanidad y la Seguridad Social en 1983', 'sanidad'),
    '2.2.11': ('Los sindicatos, en la gestión de la Seguridad Social', 'social'),
    '2.2.12': ('El Parlamento controla el presupuesto de la Seguridad Social', 'social'),
    '2.3.3': ('Prevención e información sobre las minusvalías', 'sanidad'),
    '2.3.4': ('Asistencia social del Estado a los minusválidos y a sus familias', 'social'),
    '2.3.5': ('Rehabilitación, educación específica y asistencia a domicilio', 'sanidad'),
    '2.3.6': ('Reinserción social y trabajo para los minusválidos', 'social'),
    '2.4.2': ('Las pensiones suben un 25 % en 1979, con escala móvil después', 'social'),
    '2.4.3': ('Ninguna pensión por debajo del salario mínimo', 'social'),
    '2.4.4': ('Instituto Nacional del Pensionista', 'social'),
    '2.4.5': ('Los derechos de jubilados y pensionistas, en el Estatuto de los Trabajadores', 'social'),
    '2.4.6': ('Contra la marginación de la tercera edad: vida asociativa y residencias', 'social'),
    '2.5.2': ('Ley del Estatuto de los Trabajadores y más competencias para los Comités de Empresa', 'empleo'),
    '2.5.3': ('Retirar el proyecto de ley de Acción Sindical', 'empleo'),
    '2.5.4': ('Atribuciones reales para los comités de empresa y horas de asamblea retribuidas', 'empleo'),
    '2.5.5': ('Secciones sindicales en todas las empresas', 'empleo'),
    '2.5.6': ('Ley de negociación colectiva democrática', 'empleo'),
    '2.5.7': ('Los mismos derechos sindicales para los trabajadores de la Administración', 'empleo'),
    '2.5.8': ('Devolución del patrimonio sindical', 'empleo'),
    '2.6.2': ('Voto y derechos sociales y laborales de los emigrantes', 'inmigracion'),
    '2.6.3': ('No discriminación de los emigrantes en el trato, el empleo y la enseñanza', 'inmigracion'),
    '2.6.4': ('Equiparación con los emigrantes de la Comunidad Europea', 'inmigracion'),
    '2.6.5': ('Convenios de Seguridad Social para emigrantes, temporeros y fronterizos', 'inmigracion'),
    '2.6.6': ('Enseñanza bilingüe para los hijos de los emigrantes y convalidación de títulos', 'educacion'),
    '2.6.7': ('Exención del servicio militar para los emigrantes que vuelven', 'defensa'),
    '2.6.8': ('El ahorro emigrante, para crear empleo en sus regiones', 'inmigracion'),
    '2.6.9': ('Un Congreso democrático de los emigrados', 'inmigracion'),
    '2.7.2': ('Las organizaciones agrarias, en la política agraria', 'rural'),
    '2.7.4': ('Estatuto de Defensa de la Explotación familiar y cooperativismo', 'rural'),
    '2.7.5': ('Industrialización agrícola con cooperativas y el apoyo de ENDIASA', 'rural'),
    '2.7.6': ('Reforma Agraria y Fondo de Tierras', 'rural'),
    '2.7.7': ('Regadíos, repoblación forestal y zonas de montaña', 'rural'),
    '2.7.8': ('Plan de desarrollo ganadero', 'rural'),
    '2.7.9': ('Mercados en origen y reforma de la Comisaría de Abastecimientos', 'rural'),
    '2.7.10': ('Financiación del campo y gestión democrática de sus recursos', 'rural'),
    '2.7.11': ('Equiparar la Seguridad Social Agraria con el régimen general', 'social'),
    '2.7.12': ('Prioridad de los obreros agrícolas en el reparto de tierras de regadío', 'rural'),
    '2.8.2': ('Ley Básica de Pesca', 'rural'),
    '2.8.3': ('La pesca y la marina mercante, a la jurisdicción ordinaria', 'rural'),
    '2.8.4': ('Derogar el Decreto y la Orden de 1978 sobre Cofradías de Pescadores', 'rural'),
    '2.8.5': ('Defensa de las 200 millas, de los caladeros y de las rías', 'rural'),
    '2.8.6': ('Protección a la pesca de bajura y renovación de la flota', 'rural'),
    '2.8.7': ('Política exterior pesquera: licencias y cuotas de pesca', 'rural'),
    '2.8.8': ('Precios mínimos y de garantía y una red de frío para la pesca', 'rural'),
    '2.8.9': ('Seguro de desempleo para todos los pescadores y jubilación más temprana', 'rural'),
    '2.9.3': ('Ley General de Medio Ambiente y nuevos parques nacionales', 'energia'),
    '2.9.4': ('Una Secretaría de Estado para el medio ambiente', 'energia'),
    '2.9.5': ('Referéndums sobre la energía nuclear y una empresa pública de centrales', 'energia'),
    '2.10.1': ('Un organismo estatal de Ordenación del Territorio y Urbanismo', 'vivienda'),
    '2.10.2': ('Plan de Vivienda: 1,5 millones de viviendas dignas en cuatro años', 'vivienda'),
    '2.10.3': ('Fondos de las Cajas de Ahorro y del Crédito Oficial para la vivienda', 'vivienda'),
    '2.10.4': ('Alquiler con rentas moderadas y uso de las viviendas vacías', 'vivienda'),
    '2.11.2': ('No alineamiento: no a la OTAN y debate aplazado hasta 1986', 'exterior'),
    '2.11.3': ('Impulso del ingreso en el Mercado Común Europeo', 'exterior'),
    '2.11.4': ('Desarme y zonas desnuclearizadas en Europa y el Mediterráneo', 'exterior'),
    '2.11.5': ('Autodeterminación del Sáhara y reconocimiento del Frente Polisario', 'exterior'),
    '2.11.6': ('Oriente Medio: no reconocer a Israel y apoyo a Palestina', 'exterior'),
    '2.11.7': ('Recuperar la soberanía sobre Gibraltar', 'exterior'),
    '2.11.8': ('Relaciones fraternales con América Latina y derechos humanos', 'exterior'),
    '2.11.9': ('Fin del envío de armas a regímenes dictatoriales o racistas', 'exterior'),
}
UNIR = {
    '1.9.9': ['1.9.10', '1.9.11'],
    '1.10.2': ['1.10.3'],
    '1.12.4': ['1.12.5'],
    '2.2.5': ['2.2.6'],
    '2.7.2': ['2.7.3'],
}
TOTAL_MEDIDAS = 141

# Solo los compromisos cuantificados: (código, valor, unidad, texto, cita literal de la propuesta). Los datos de
# contexto (1.400.000 minusválidos, 300.000 abortos al año, un 10 % de paro) no son compromisos.
CIFRAS = [
    ('2.1.5', '300.000', 'empleos al año', 'Puestos de trabajo que se crean cada año', 'permita crear 300.000 puestos de trabajo anuales'),
    ('2.10.2', '1,5', 'millones de viviendas', 'Viviendas dignas en cuatro años', 'alcanzar en cuatro años 1,5 millones de viviendas dignas'),
    ('2.4.2', '25', '%', 'Subida de las pensiones en 1979', 'Aumento de las pensiones en un 25 % para 1979'),
    ('2.2.10', '20', '%', 'Parte del coste de la Sanidad y la Seguridad Social que paga el Estado en 1983', 'hasta lograr un 20 % en 1983'),
    ('2.1.6', '1', '% al año', 'Subida anual de la presión fiscal', 'aumentos anuales de la presión fiscal cercanos al 1 %'),
    ('1.13.2', '400', 'diputados', 'Diputados del Congreso, en vez de 350', 'el número de diputados en 400 en vez de 350'),
    ('1.13.3', '100.000', 'habitantes', 'Habitantes por cada diputado más de una provincia', 'un diputado más por cada cien mil habitantes'),
    ('1.9.6', '16', 'años', 'Edad hasta la que la enseñanza es obligatoria', 'hasta los 16 años'),
    ('1.9.12', '4 a 6', 'años', 'Edad de los niños con plaza de preescolar', 'acoger a todos los niños de 4 a 6 años'),
    ('2.5.4', '12', 'horas', 'Horas de asamblea al año retribuidas', '12 horas de asamblea anual retribuidas'),
    ('2.5.4', '40', 'horas', 'Horas para los delegados del personal', '40 horas para delegados del personal'),
]
PLAZOS = [
    ('1.12.6', 'Inmediata', 'Uso inmediato de las instalaciones deportivas públicas'),
    ('2.4.2', '1979', 'Las pensiones suben un 25 % en 1979, con escala móvil después'),
    ('2.1.8', 'Cuatro años', 'Planes de reconversión de los sectores en crisis'),
    ('2.10.2', 'Cuatro años', 'Plan de Vivienda: 1,5 millones de viviendas dignas en cuatro años'),
    ('2.2.10', '1983', 'El Estado paga el 20 % del coste de la Sanidad y la Seguridad Social en 1983'),
    ('2.11.2', '1986', 'No alineamiento: no a la OTAN y debate aplazado hasta 1986'),
]
ORDEN_PLAZOS = ['Inmediata', '1979', 'Cuatro años', '1983', '1986']
DEROGA = {
    '2.8.4': 'Decreto y Orden de 1978 sobre Cofradías de Pescadores',
}
TERRITORIOS = dict(EXTRA_TERRITORIOS)
TERRITORIOS.update({
    'País Vasco': r'\bEuzkadi\b|\bPa[ií]s Vasco\b',
    'Gibraltar': r'\bGibraltar\b',
    'Sáhara Occidental': r'\bsahara[uú]í\b|\bPolisario\b',
    'Oriente Medio': r'\bOriente Medio\b|\bIsrael\b|\bPalestina\b',
    'Mediterráneo': r'\bMediterr[aá]neo\b',
    'África': r'\bAfrica\b|\bÁfrica\b|\bafricanos\b',
    'Canarias': r'\bCanarias\b|\bcanarios\b',
})
# En 1979 el programa dice «minusválidos», «subnormales» y «disminuidos»: son el colectivo de la discapacidad.
COLECTIVOS = dict(EXTRA_COLECTIVOS)
COLECTIVOS['discapacidad'] += r'|\bminusv[aá]lid\w*|\bsubnormales\b|\bdisminuidos\b'
# Expresiones que las palabras clave leen mal.
FALSOS = [r'Comunidades Aut[oó]nomas', r'comunidades aut[oó]nomas', r'trabajadores aut[oó]nomos']


def coincidencias(texto: str, patrones: dict[str, str]) -> list[str]:
    for falso in FALSOS:
        texto = re.sub(falso, ' ', texto)
    return [nombre for nombre, patron in patrones.items() if re.search(patron, texto, re.IGNORECASE)]


def leer_transcripcion(path: Path) -> list[tuple[int, str]]:
    """Las líneas con su página; '' marca un cambio de párrafo."""
    lineas: list[tuple[int, str]] = []
    pagina = 0
    for bruta in path.read_text(encoding='utf-8').splitlines():
        marca = re.fullmatch(r'## (\d+)', bruta.strip())
        if marca:
            pagina = int(marca.group(1))
            continue
        if bruta.startswith('#'):
            continue
        lineas.append((pagina, bruta.strip()))
    return lineas


def unir(lineas: list[str]) -> str:
    """Une las líneas impresas en párrafos: guion de fin de línea, rayas «—» y puntos «·» de lista como «– »."""
    parrafos: list[str] = []
    actual = ''
    for linea in lineas + ['']:
        if not linea:
            if actual:
                parrafos.append(actual.strip())
            actual = ''
            continue
        linea = re.sub(r'^[—·]\s*', '– ', linea)
        if re.search(r'[A-Za-zÁÉÍÓÚÑáéíóúñ]-$', actual):
            actual = actual[:-1] + linea
        else:
            actual = f'{actual} {linea}' if actual else linea
    texto = '\n\n'.join(parrafos)
    texto = re.sub(r'(?<=[a-záéíóú]) —(?=[a-zA-Z])', ' – ', texto)
    texto = re.sub(r'(?<=[a-zA-Z])— ', ' – ', texto)
    return re.sub(r' {2,}', ' ', texto)


ENCABEZADO = re.compile(r'^(I{1,2})\.- |^(\d+)\.- (?=[A-ZÁÉÍÓÚÑ"])')


def es_titulo(texto: str) -> bool:
    letras = re.sub(r'[^A-Za-zÁÉÍÓÚÑáéíóúñ]', '', texto)
    return bool(letras) and letras.upper() == letras


def trocear(lineas: list[tuple[int, str]]):
    """La presentación, el cierre y los apartados: [(bloque, apartado, título, página, [(página, [líneas])])]."""
    inicio = next(k for k, (p, t) in enumerate(lineas) if t == 'EL VOTO UTIL ES EL VOTO COMUNISTA')
    capitulo = next(k for k, (p, t) in enumerate(lineas) if t.startswith('I.- DESARROLLO DE LA CONSTITUCION'))
    cierre = next(k for k, (p, t) in enumerate(lineas) if t.startswith('UN PROGRAMA PARA CONSOLIDAR'))
    fin = next(k for k, (p, t) in enumerate(lineas) if p == 34)
    presentacion = unir([t for _, t in lineas[inicio + 1:capitulo]])
    texto_cierre = unir([t for _, t in lineas[cierre + 2:fin]])

    apartados: list[dict] = []
    bloque = 1
    k = capitulo + 2  # el título del capítulo ocupa dos líneas
    actual = None
    while k < cierre:
        pagina, texto = lineas[k]
        numero = re.match(r'^(\d+)\.- (.*)', texto)
        if numero and es_titulo(numero.group(2)):
            n = int(numero.group(1))
            if actual and n <= actual['apartado']:
                bloque += 1
            titulo = [numero.group(2)]
            while k + 1 < cierre and lineas[k + 1][1] and es_titulo(lineas[k + 1][1]):
                k += 1
                titulo.append(lineas[k][1])
            actual = {'bloque': bloque, 'apartado': n, 'titulo': unir(titulo).rstrip('.'), 'pagina': pagina,
                      'parrafos': []}
            apartados.append(actual)
            k += 1
            continue
        if actual is None:
            if texto:
                raise SystemExit(f'Texto antes del primer apartado: {texto!r}')
        elif not texto:
            if actual['parrafos'] and actual['parrafos'][-1][1]:
                actual['parrafos'].append((pagina, []))
        else:
            if not actual['parrafos']:
                actual['parrafos'].append((pagina, []))
            if not actual['parrafos'][-1][1]:
                actual['parrafos'][-1] = (pagina, [])
            actual['parrafos'][-1][1].append(texto)
        k += 1
    for apartado in apartados:
        apartado['parrafos'] = [(p, unir(l)) for p, l in apartado['parrafos'] if l]
    return presentacion, texto_cierre, apartados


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
    presentacion, cierre, apartados = trocear(leer_transcripcion(TRANSCRIPCION))

    if args.parrafos:
        with open(args.parrafos, 'w', encoding='utf-8') as f:
            for a in apartados:
                f.write(f"=== {a['bloque']}.{a['apartado']} p.{a['pagina']} {a['titulo']}\n")
                for k, (pagina, texto) in enumerate(a['parrafos'], start=1):
                    f.write(f"[{a['bloque']}.{a['apartado']}.{k}] p.{pagina} {texto}\n")
            f.write(f'=== presentación\n{presentacion}\n=== cierre\n{cierre}\n')
        return

    parrafos = {f"{a['bloque']}.{a['apartado']}.{k}": (pagina, texto)
                for a in apartados for k, (pagina, texto) in enumerate(a['parrafos'], start=1)}
    unidos = {codigo for extra in UNIR.values() for codigo in extra}
    for codigo in list(MEDIDAS) + list(unidos):
        if codigo not in parrafos:
            raise SystemExit(f'El párrafo {codigo} no existe')
    if len(MEDIDAS) != TOTAL_MEDIDAS:
        raise SystemExit(f'Hay {len(MEDIDAS)} propuestas y se esperaban {TOTAL_MEDIDAS}')
    orden = [codigo for codigo in parrafos if codigo in MEDIDAS]
    numero = {codigo: n for n, codigo in enumerate(orden, start=1)}

    def limpio(texto: str) -> str:
        """Sin la marca de la lista («– », «a).- », «3.- », «2.º.- », «II.- ») y con mayúscula inicial."""
        texto = re.sub(r'^(?:– |[a-f]\)\.- |\d+\.(?:º\.)?- |I{1,2}\.- )', '', texto)
        return texto[:1].upper() + texto[1:]

    medidas = []
    for codigo in orden:
        bloque, apartado, _ = codigo.split('.')
        pagina, texto = parrafos[codigo]
        texto = '\n\n'.join([limpio(texto)] + [parrafos[extra][1] for extra in UNIR.get(codigo, [])])
        titulo, categoria = MEDIDAS[codigo]
        frases_cifra = [c[4] for c in CIFRAS if c[0] == codigo]
        plazo = next((p[1] for p in PLAZOS if p[0] == codigo), None)
        for cita in frases_cifra + [p[2] for p in PLAZOS if p[0] == codigo]:
            if cita not in texto:
                raise SystemExit(f'La cita {cita!r} no está en la propuesta {codigo}')
        if codigo in DEROGA and not re.search(r'[Dd]erog', texto):
            raise SystemExit(f'La propuesta {codigo} no dice «derog»')
        completo = f'{titulo} {texto}'
        medidas.append({
            'n': numero[codigo],
            'bloque': int(bloque),
            'seccion': f'{bloque}.{apartado}',
            'pagina': pagina,
            'subapartado': None,
            'titulo': titulo,
            'tituloFrase': titulo,
            'texto': texto,
            'oculta': False,
            'categoria': categoria,
            'colectivos': coincidencias(completo, COLECTIVOS),
            'palancas': coincidencias(completo, EXTRA_PALANCAS),
            'territorios': coincidencias(completo, TERRITORIOS),
            'cifras': list(dict.fromkeys(frases_cifra)),
            'plazo': plazo,
            'deroga': DEROGA.get(codigo),
        })

    secciones = []
    for a in apartados:
        clave = f"{a['bloque']}.{a['apartado']}"
        # La introducción del apartado: los párrafos de contexto antes de su primera propuesta.
        intro = []
        for k, (_, texto) in enumerate(a['parrafos'], start=1):
            if f'{clave}.{k}' in MEDIDAS:
                break
            intro.append(texto)
        secciones.append({'id': clave, 'bloque': a['bloque'], 'titulo': TITULOS[clave], 'tituloFrase': TITULOS[clave],
                          'intro': '\n\n'.join(intro), 'pagina': a['pagina'], 'subapartados': []})
    bloques = [dict(b, intro='', pagina=min(s['pagina'] for s in secciones if s['bloque'] == b['id'])) for b in BLOQUES]
    for bloque in bloques:
        if not any(m['bloque'] == bloque['id'] for m in medidas):
            raise SystemExit(f'El bloque {bloque["id"]} no tiene propuestas')
    for seccion in secciones:
        if not any(m['seccion'] == seccion['id'] for m in medidas):
            raise SystemExit(f'El apartado {seccion["id"]} no tiene propuestas')

    cifras = [{'valor': valor, 'unidad': unidad, 'texto': texto, 'contexto': cita, 'medida': numero[codigo]}
              for codigo, valor, unidad, texto, cita in CIFRAS]
    plazos = [{'plazo': plazo, 'texto': cita, 'medida': numero[codigo]} for codigo, plazo, cita in PLAZOS]

    programa = {
        'notaMetodo': (
            'El folleto procede del Archivo Histórico del PCE (Biblioteca Auxiliar, catálogo n.º 0986), que lo '
            'escaneó para este sitio. El escaneo son pliegos abiertos sin capa de texto: el PDF de este sitio ({pdf}) '
            'tiene una página por página impresa, sin las dos caras interiores de las cubiertas, que están en blanco, '
            'y lleva como capa de texto invisible una transcripción del OCR de Windows revisada contra el escaneo, '
            'que conserva las erratas del impreso. El programa es prosa con listas dentro de {sections} apartados '
            'numerados: aquí cada punto de una lista y cada párrafo en prosa que propone algo concreto es una '
            'propuesta, numeradas del 1 al {n} en el orden del documento. Los párrafos de diagnóstico o de balance '
            'no se cuentan; los que abren un apartado son su introducción. La presentación («El voto útil es el voto '
            'comunista»), el cierre y la síntesis de la contraportada tampoco se cuentan. Los títulos de las '
            'propuestas son frases cortas con las palabras del programa. La categoría principal de cada propuesta '
            'es una asignación editorial. Los colectivos, las palancas y los territorios se detectan con palabras '
            'clave, por eso son una aproximación. El número de página es el del PDF de este sitio (una página por '
            'delante de la numeración impresa, por la portada).'
        ),
        'id': 'pce',
        'partido': 'Partido Comunista de España',
        'siglas': 'PCE',
        'color': '#b91c1c',
        'colorClaro': '#f2b8b8',
        'resultados': ['pce'],
        'vacio': False,
        'programa': 'El voto útil es el voto comunista',
        'subtitulo': 'Programa electoral aprobado por el Comité Central del PCE (13 y 14 de enero de 1979)',
        'elecciones': 'Elecciones generales · 1 de marzo de 1979',
        'pdf': '/programas/pce-programa-1m-1979.pdf',
        'fuentePdf': 'https://archivohistoricopce.org/',
        'fuenteNoOficial': True,
        'pdfOriginal': '/programas/originales/pce-programa-1m-1979-ahpce-0986-original.pdf',
        'agradecimiento': (
            'Este programa está en Electosfera gracias al Archivo Histórico del Partido Comunista de España. Su '
            'Biblioteca Auxiliar digitalizó el folleto (catálogo n.º 0986) y nos permitió publicarlo. Les agradecemos '
            'sinceramente su ayuda y su generosidad, que hacen posible que cualquier persona pueda leer hoy este '
            'documento.'
        ),
        'paginas': len(documento),
        'fechaPdf': '1979-01-14',
        'unidadMedida': 'propuesta',
        'unidadMedidas': 'propuestas',
        'observaciones': [
            'El folleto no viene de la web del partido: es la digitalización del Archivo Histórico del PCE. El botón '
            '«Descargar programa completo» da una copia con una página por página impresa y texto que se puede '
            'buscar; «Escaneo original» da el escaneo sin cambios (pliegos abiertos, en color).',
            'Programa aprobado por el Comité Central del PCE en su reunión de los días 13 y 14 de enero de 1979 y '
            'editado por la Comisión Electoral Central (Depósito Legal M-4.222-1979, impreso en AGRESA). La fecha es '
            'la del segundo día de esa reunión.',
            'El folleto tiene 32 páginas impresas más la portada y la contraportada (34 páginas en total en el PDF). '
            'Como la portada ocupa la primera página, cada página del PDF va una por delante de la numeración del '
            'folleto.',
            'El segundo capítulo no tiene título impreso: la página 19 deja el hueco y empieza con «1.- Por un nuevo '
            'modelo de desarrollo». El título del bloque, «Economía, trabajo y política exterior», es de este sitio.',
            'La transcripción conserva las erratas del impreso («imprenscindible», «adquridos», «concoimientos», '
            '«dos prórro»).',
        ],
        'presentacion': {'titulo': 'El voto útil es el voto comunista', 'texto': presentacion},
        'cifras': cifras,
        'plazos': plazos,
        'ordenPlazos': ORDEN_PLAZOS,
        'verbos': [],
        'bloques': bloques,
        'secciones': secciones,
        'medidas': medidas,
    }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(programa, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'PCE 1979: {len(medidas)} propuestas, {len(bloques)} bloques, {len(secciones)} apartados -> {args.out}')

    if args.depurar:
        with open(args.depurar, 'w', encoding='utf-8') as f:
            for m in medidas:
                codigo = orden[m['n'] - 1]
                f.write(f"#{m['n']} [{codigo}] p.{m['pagina']} {m['categoria']} | {m['titulo']}\n"
                        f"  colectivos={m['colectivos']} palancas={m['palancas']} territorios={m['territorios']}\n"
                        f"  cifras={m['cifras']} plazo={m['plazo']} deroga={m['deroga']}\n{m['texto']}\n\n")


if __name__ == '__main__':
    main()
