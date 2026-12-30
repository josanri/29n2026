"""Genera el programa de Solidaridad y Autogestión Internacionalista (SAIn) para el 20N de 2011.

El PDF oficial archivado (`Programa-Elecciones-Generales-2011.pdf`, 2 páginas, ModDate 2011-10-26)
es un folleto rasterizado sin capa de texto (Adobe Illustrator CS4 / Photoshop Image Conversion Plug-in,
0 caracteres extraíbles y 7 imágenes por página):
- Página 1: 10 puntos breves del programa electoral (idénticos a los de `?page_id=139`).
- Página 2: 8 denuncias políticas y el lema «Solidaridad, por principio».

Los puntos 1, 2 y 3 se cotejan con los tres apartados ampliados de la web de campaña archivada:
- 1. Hambre: `?page_id=293` (6 propuestas).
- 2. Paro y explotación laboral: `?page_id=295` (4 propuestas).
- 3. Esclavitud infantil: `?page_id=297` (5 propuestas).

Los puntos 4 a 10 se transcriben literalmente desde la página 1 del folleto (7 declaraciones breves).

Uso:
  python scripts/programas/extract_sain_2011.py <pdf> <salida.json> [--depurar <archivo.txt>]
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
from pathlib import Path

import fitz

from clasificacion import COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias

URL_PDF = (
    'https://web.archive.org/web/20111123075038id_/'
    'http://generales2011.partidosain.es/wp-content/uploads/2011/10/Programa-Elecciones-Generales-2011.pdf'
)
URL_WEB_PROGRAMA = 'https://web.archive.org/web/20111123074636/http://generales2011.partidosain.es/?page_id=139'
URL_P1 = 'https://web.archive.org/web/20111123074636/http://generales2011.partidosain.es/?page_id=293'
URL_P2 = 'https://web.archive.org/web/20111123074636/http://generales2011.partidosain.es/?page_id=295'
URL_P3 = 'https://web.archive.org/web/20111123074636/http://generales2011.partidosain.es/?page_id=297'

EXPECTED_PAGES = 2
TOTAL_MEDIDAS = 22

EXTRA_COLECTIVOS = {
    **COLECTIVOS,
    'inmigrantes': COLECTIVOS['inmigrantes'] + r'|\bemigra\w*',
}
EXTRA_PALANCAS = {
    **PALANCAS,
    'organizacion': PALANCAS['organizacion'] + r'|\bdisoluci[oó]n\b|\bcierre\b',
}
EXTRA_TERRITORIOS = {
    'España': TERRITORIOS['España'],
    'Unión Europea': TERRITORIOS['Unión Europea'] + r'|\bEuropa\b',
}

BLOQUES = [
    {
        'id': 1,
        'titulo': 'Desaparición del hambre y solidaridad con los inmigrantes empobrecidos',
        'lema': '',
        'cita': '',
        'intro': (
            'Nos proponemos que la sociedad española luche contra el genocidio político del hambre '
            'que asesina a 100.000 personas al día y obliga a millones de personas a emigrar.'
        ),
        'pagina': 1,
    },
    {
        'id': 2,
        'titulo': 'Desaparición del paro y la explotación laboral',
        'lema': '',
        'cita': '',
        'intro': (
            'Exigimos pleno empleo permanente para todos los trabajadores y un salario justo y digno. '
            'El trabajo debe estar por encima del capital.'
        ),
        'pagina': 1,
    },
    {
        'id': 3,
        'titulo': 'Desaparición de la esclavitud infantil',
        'lema': '',
        'cita': '',
        'intro': (
            'Trabajamos para denunciar y erradicar una de las mayores vergüenzas de nuestro tiempo '
            'ante la complicidad y el silencio de los organismos internacionales.'
        ),
        'pagina': 1,
    },
    {'id': 4, 'titulo': 'Democracia real (Autogestión)', 'lema': '', 'cita': '', 'intro': '', 'pagina': 1},
    {'id': 5, 'titulo': 'Lucha contra la corrupción política', 'lema': '', 'cita': '', 'intro': '', 'pagina': 1},
    {'id': 6, 'titulo': 'Por una España solidaria', 'lema': '', 'cita': '', 'intro': '', 'pagina': 1},
    {
        'id': 7,
        'titulo': 'Promoción de la familia como fuente y escuela de solidaridad',
        'lema': '',
        'cita': '',
        'intro': '',
        'pagina': 1,
    },
    {
        'id': 8,
        'titulo': 'Promoción de una educación solidaria y autogestionaria',
        'lema': '',
        'cita': '',
        'intro': '',
        'pagina': 1,
    },
    {'id': 9, 'titulo': 'Defensa de la vida humana', 'lema': '', 'cita': '', 'intro': '', 'pagina': 1},
    {
        'id': 10,
        'titulo': 'Luchar contra la especulación de la vivienda',
        'lema': '',
        'cita': '',
        'intro': '',
        'pagina': 1,
    },
]

SECCIONES = [
    {
        'id': '1.1',
        'bloque': 1,
        'titulo': 'Acabar con el hambre hoy',
        'tituloFrase': 'Acabar con el hambre hoy',
        'intro': (
            'Propuestas ampliadas en la web de campaña de 2011 (apartado 1, Hambre), tras el diagnóstico '
            'del partido sobre el hambre mundial, las guerras, las transnacionales, la deuda externa y la política fronteriza.'
        ),
        'pagina': 1,
        'subapartados': [],
    },
    {
        'id': '2.1',
        'bloque': 2,
        'titulo': 'La autogestión, la justicia y la solidaridad de los trabajadores del mundo',
        'tituloFrase': 'Autogestión, justicia y solidaridad laboral',
        'intro': (
            'Propuestas ampliadas en la web de campaña de 2011 (apartado 2, Paro y explotación laboral), tras el '
            'diagnóstico del partido sobre desempleo, temporalidad, paro juvenil, siniestralidad y sindicatos subvencionados.'
        ),
        'pagina': 1,
        'subapartados': [],
    },
    {
        'id': '3.1',
        'bloque': 3,
        'titulo': 'Erradicación de la esclavitud infantil',
        'tituloFrase': 'Erradicación de la esclavitud infantil',
        'intro': (
            'Propuestas ampliadas en la web de campaña de 2011 (apartado 3, Esclavitud infantil), tras la '
            'denuncia del partido sobre explotación laboral infantil, niños soldados y turismo sexual.'
        ),
        'pagina': 1,
        'subapartados': [],
    },
    {
        'id': '4.1',
        'bloque': 4,
        'titulo': 'Democracia real (Autogestión)',
        'tituloFrase': 'Democracia real (Autogestión)',
        'intro': '',
        'pagina': 1,
        'subapartados': [],
    },
    {
        'id': '5.1',
        'bloque': 5,
        'titulo': 'Lucha contra la corrupción política',
        'tituloFrase': 'Lucha contra la corrupción política',
        'intro': '',
        'pagina': 1,
        'subapartados': [],
    },
    {
        'id': '6.1',
        'bloque': 6,
        'titulo': 'Por una España solidaria',
        'tituloFrase': 'Por una España solidaria',
        'intro': '',
        'pagina': 1,
        'subapartados': [],
    },
    {
        'id': '7.1',
        'bloque': 7,
        'titulo': 'Promoción de la familia como fuente y escuela de solidaridad',
        'tituloFrase': 'Promoción de la familia solidaria',
        'intro': '',
        'pagina': 1,
        'subapartados': [],
    },
    {
        'id': '8.1',
        'bloque': 8,
        'titulo': 'Promoción de una educación solidaria y autogestionaria',
        'tituloFrase': 'Educación solidaria y autogestionaria',
        'intro': '',
        'pagina': 1,
        'subapartados': [],
    },
    {
        'id': '9.1',
        'bloque': 9,
        'titulo': 'Defensa de la vida humana',
        'tituloFrase': 'Defensa de la vida humana',
        'intro': '',
        'pagina': 1,
        'subapartados': [],
    },
    {
        'id': '10.1',
        'bloque': 10,
        'titulo': 'Luchar contra la especulación de la vivienda',
        'tituloFrase': 'Contra la especulación de la vivienda',
        'intro': '',
        'pagina': 1,
        'subapartados': [],
    },
]

RAW_MEDIDAS = [
    # Punto 1 — web de campaña (?page_id=293)
    {
        'bloque': 1,
        'seccion': '1.1',
        'fuente': URL_P1,
        'titulo': 'Cese de los mecanismos de explotación y derecho a emigrar',
        'tituloFrase': 'Cesar los mecanismos de robo y garantizar el derecho a emigrar',
        'texto': (
            'Principio General: Cese inmediato de todos los mecanismos de robo a los empobrecidos. '
            'Restitución de lo robado. Garantizar el derecho a emigrar y a no tener que emigrar.'
        ),
        'categoria': 'exterior',
        'deroga': None,
    },
    {
        'bloque': 1,
        'seccion': '1.1',
        'fuente': URL_P1,
        'titulo': 'Investigación y denuncia de negocios de grandes empresas y gobiernos',
        'tituloFrase': 'Investigar y denunciar los negocios a costa de países empobrecidos',
        'texto': (
            'Investigación, publicación y denuncia de las condiciones en que las grandes empresas '
            'y los gobiernos hacen los negocios a costa de los países empobrecidos.'
        ),
        'categoria': 'exterior',
        'deroga': None,
    },
    {
        'bloque': 1,
        'seccion': '1.1',
        'fuente': URL_P1,
        'titulo': 'Eliminación de la deuda externa de los países empobrecidos',
        'tituloFrase': 'Eliminar la deuda externa, sus intereses y sus condicionantes',
        'texto': (
            'Eliminación de la mal llamada deuda externa con los países empobrecidos, '
            'de sus intereses y de todos los condicionantes que de ella provengan.'
        ),
        'categoria': 'exterior',
        'deroga': None,
    },
    {
        'bloque': 1,
        'seccion': '1.1',
        'fuente': URL_P1,
        'titulo': 'Fin de la especulación alimentaria y de las subvenciones a la exportación agrícola',
        'tituloFrase': 'Impedir la especulación alimentaria y las ayudas a la exportación agrícola',
        'texto': (
            'De cara al cambio de la regulación del comercio internacional, comenzar por impedir '
            'la especulación con los alimentos y por la desaparición de las subvenciones a la '
            'exportación de productos agrícolas de los países enriquecidos.'
        ),
        'categoria': 'exterior',
        'deroga': None,
    },
    {
        'bloque': 1,
        'seccion': '1.1',
        'fuente': URL_P1,
        'titulo': 'Eliminación de Frontex y SIVE y cierre de los CIE',
        'tituloFrase': 'Eliminar Frontex y SIVE y cerrar los CIE en España y el Norte de África',
        'texto': (
            'Eliminación de los sistemas de control de fronteras: Frontex, SIVE,…. y cierre de los CIE '
            '(Centros de Internamiento para Extranjeros) tanto en España como los que hemos construido '
            'en el Norte de África.'
        ),
        'categoria': 'inmigracion',
        'deroga': None,
    },
    {
        'bloque': 1,
        'seccion': '1.1',
        'fuente': URL_P1,
        'titulo': 'Derogación de toda ley de Extranjería',
        'tituloFrase': 'Derogar toda ley de Extranjería',
        'texto': 'Derogación de toda ley de Extranjería.',
        'categoria': 'inmigracion',
        'deroga': 'Ley de Extranjería',
    },
    # Punto 2 — web de campaña (?page_id=295)
    {
        'bloque': 2,
        'seccion': '2.1',
        'fuente': URL_P2,
        'titulo': 'Pleno empleo, socialización tecnológica y reparto del trabajo',
        'tituloFrase': 'Buscar el pleno empleo mediante el reparto del trabajo y la socialización tecnológica',
        'texto': (
            'No aceptamos otro horizonte que el del pleno empleo y no aceptamos la política de subsidios. '
            'Hoy las posibilidades técnicas lo hacen posible. Ello exigirá tanto la socialización de los '
            'beneficios que producen los avances técnicos que deben corresponder al trabajo y no al capital, '
            'como el reparto del trabajo. Transformar las formas de producción y de ganancia enemigas del '
            'hombre (armamento, especulación,…) en otras formas productivas para el bien común.'
        ),
        'categoria': 'empleo',
        'deroga': None,
    },
    {
        'bloque': 2,
        'seccion': '2.1',
        'fuente': URL_P2,
        'titulo': 'Asociación internacionalista de trabajadores y fin de subvenciones a sindicatos',
        'tituloFrase': 'Eliminar las subvenciones a los sindicatos para que se autofinancien',
        'texto': (
            'Es imprescindible impulsar la asociación militante y solidaria de los trabajadores que hoy '
            'debe ser, más que nunca, internacionalista para ser respuesta a la nueva división internacional '
            'del trabajo. Eliminar las subvenciones a los sindicatos y que éstos se autofinancien.'
        ),
        'categoria': 'empleo',
        'deroga': None,
    },
    {
        'bloque': 2,
        'seccion': '2.1',
        'fuente': URL_P2,
        'titulo': 'Salario mínimo justo y digno',
        'tituloFrase': 'Fijar un salario mínimo que permita a una familia vivir de forma digna',
        'texto': (
            'Salario justo. Establecimiento de un Salario Mínimo que, al contrario que el que aprueba '
            'nuestro gobierno, permita a una familia vivir de forma digna e independiente.'
        ),
        'categoria': 'empleo',
        'deroga': None,
    },
    {
        'bloque': 2,
        'seccion': '2.1',
        'fuente': URL_P2,
        'titulo': 'Legislación laboral internacional vinculante e inspección laboral',
        'tituloFrase': 'Crear una legislación laboral internacional vinculante e inspección de trabajo',
        'texto': (
            'Se debe establecer una legislación laboral internacional vinculante y una inspección laboral '
            'que garantice unas condiciones de trabajo dignas mediante la eliminación de las jornadas '
            'esclavizantes que recuerdan al siglo XIX, la economía sumergida, la explotación a través de '
            'las cadenas de subcontratación (incluyendo la subcontratación encubierta a autónomos), los '
            'contratos basura, la legislación opresora de los inmigrantes, el trabajo a destajo el '
            'pluriempleo y las horas extras… en definitiva, la esclavitud.'
        ),
        'categoria': 'empleo',
        'deroga': None,
    },
    # Punto 3 — web de campaña (?page_id=297)
    {
        'bloque': 3,
        'seccion': '3.1',
        'fuente': URL_P3,
        'titulo': 'Persecución del tráfico de niños y sanción a empresas explotadoras',
        'tituloFrase': 'Perseguir el tráfico infantil y cerrar las empresas que explotan niños',
        'texto': (
            'Perseguir eficazmente el tráfico de niños y la esclavitud. Que se lleve a cabo inspección '
            'de trabajo nacional e internacional. Cerrar y penalizar aquellas empresas que explotan niños, '
            'sea directamente o a través de subcontratas. Que se asuman también responsabilidades políticas.'
        ),
        'categoria': 'familia',
        'deroga': None,
    },
    {
        'bloque': 3,
        'seccion': '3.1',
        'fuente': URL_P3,
        'titulo': 'Dignidad del trabajo adulto para sostener a las familias',
        'tituloFrase': 'Promover internacionalmente la dignidad y salarios del trabajo adulto',
        'texto': (
            'Legislar y promover internacionalmente la dignidad del trabajo adulto, con condiciones '
            'y salarios que permitan sostener a sus familias.'
        ),
        'categoria': 'empleo',
        'deroga': None,
    },
    {
        'bloque': 3,
        'seccion': '3.1',
        'fuente': URL_P3,
        'titulo': 'Disolución de la OIT y UNICEF',
        'tituloFrase': 'Disolver la OIT y UNICEF por ineficacia frente a la explotación infantil',
        'texto': (
            'La disolución de la OIT y UNICEF que deberían luchar contra la explotación laboral de niños '
            'y adultos. Sus objetivos posibilistas (“que para 2015 haya la mitad de “niños trabajadores”) '
            'y su burocracia ineficaz son estorbo a la lucha contra la esclavitud infantil y anestesia '
            'para las conciencias.'
        ),
        'categoria': 'exterior',
        'deroga': None,
    },
    {
        'bloque': 3,
        'seccion': '3.1',
        'fuente': URL_P3,
        'titulo': 'Fin de la esclavitud sexual y persecución del turismo sexual',
        'tituloFrase': 'Perseguir el turismo sexual y a quienes se benefician de la prostitución',
        'texto': (
            'Acabar con toda esclavitud sexual. Condenar y perseguir a plano internacional el turismo sexual '
            'y a todo el que se beneficia de la prostitución de otro (incluidos los medios de comunicación '
            'que se enriquecen anunciándola).'
        ),
        'categoria': 'seguridad',
        'deroga': None,
    },
    {
        'bloque': 3,
        'seccion': '3.1',
        'fuente': URL_P3,
        'titulo': 'Día Mundial contra la Esclavitud Infantil el 16 de abril',
        'tituloFrase': 'Impulsar el 16 de abril como Día Mundial contra la Esclavitud Infantil',
        'texto': (
            'Impulsar el 16 de Abril como día Mundial contra la Esclavitud Infantil, en memoria de '
            'Iqbal Masih, el niño pakistaní asesinado en 1995, mártir de esta lucha.'
        ),
        'categoria': 'familia',
        'deroga': None,
    },
    # Puntos 4–10 — folleto PDF (pág. 1), sin desarrollo adicional en la web
    {
        'bloque': 4,
        'seccion': '4.1',
        'pagina': 1,
        'titulo': 'Poder popular, libertad religiosa y papel de la Iglesia católica',
        'tituloFrase': 'Defender la autogestión, la libertad religiosa y la aportación de la Iglesia católica',
        'texto': (
            'Poder del pueblo, por el pueblo y para el pueblo. Defensa de la libertad religiosa y '
            'reconocimiento de la aportación de la Iglesia Católica a la promoción integral y colectiva '
            'de la persona, especialmente de los empobrecidos, a la cultura solidaria de Europa y a la '
            'lucha por la justicia.'
        ),
        'categoria': 'democracia',
        'deroga': None,
    },
    {
        'bloque': 5,
        'seccion': '5.1',
        'pagina': 1,
        'titulo': 'Salarios de cargos electos al SMI y autofinanciación de partidos',
        'tituloFrase': 'Bajar los salarios de los cargos electos al SMI y financiar los partidos con militantes',
        'texto': (
            'Bajada de los salarios de los cargos políticos electos al salario mínimo interprofesional '
            'y financiación de los partidos con las aportaciones de sus militantes.'
        ),
        'categoria': 'democracia',
        'deroga': None,
    },
    {
        'bloque': 6,
        'seccion': '6.1',
        'pagina': 1,
        'titulo': 'Rechazo al nacionalismo y al terrorismo; solidaridad e internacionalismo',
        'tituloFrase': 'Rechazar el nacionalismo y el terrorismo y promover la solidaridad entre regiones y pueblos',
        'texto': (
            'No al nacionalismo. No al terrorismo. Sí a la solidaridad entre las regiones de España '
            'y entre los pueblos de la Tierra, especialmente con los más empobrecidos. Sí al internacionalismo.'
        ),
        'categoria': 'territorio',
        'deroga': None,
    },
    {
        'bloque': 7,
        'seccion': '7.1',
        'pagina': 1,
        'titulo': 'La familia solidaria como célula básica de organización política',
        'tituloFrase': 'Situar la familia solidaria como célula básica de la organización política',
        'texto': (
            'La familia solidaria debe ser la célula básica del edificio social y desde ahí debe '
            'organizarse políticamente.'
        ),
        'categoria': 'familia',
        'deroga': None,
    },
    {
        'bloque': 8,
        'seccion': '8.1',
        'pagina': 1,
        'titulo': 'Educación solidaria con los padres como primeros responsables',
        'tituloFrase': 'Reconocer a los padres como primeros responsables en la educación',
        'texto': (
            'Frente al actual sistema educativo subordinado al estado y al mercado. Defendemos que '
            'son los padres los primeros responsables en la educación de los niños.'
        ),
        'categoria': 'educacion',
        'deroga': None,
    },
    {
        'bloque': 9,
        'seccion': '9.1',
        'pagina': 1,
        'titulo': 'Oposición al aborto, a la manipulación de embriones y a la eutanasia',
        'tituloFrase': 'Rechazar el aborto, la manipulación de embriones y la eutanasia',
        'texto': (
            'Desde la concepción hasta la muerte natural: no al aborto, no a la manipulación de '
            'embriones humanos, no a la eutanasia.'
        ),
        'categoria': 'sanidad',
        'deroga': None,
    },
    {
        'bloque': 10,
        'seccion': '10.1',
        'pagina': 1,
        'titulo': 'Derecho a una vivienda digna y adecuada',
        'tituloFrase': 'Defender el derecho a una vivienda digna y adecuada para todos',
        'texto': 'El derecho a una vivienda digna y adecuada debe ser defendido para todos.',
        'categoria': 'vivienda',
        'deroga': None,
    },
]

PRESENTACION_TEXTO = '\n\n'.join([
    (
        'La página 2 del folleto oficial del Partido SAIn (Solidaridad y Autogestión Internacionalista) '
        'para el 20N de 2011 reproduce ocho denuncias numeradas y el lema «Solidaridad, por principio»:'
    ),
    '1. El paro es un crimen político, y los responsables políticos (PP, PSOE, CiU, PNV, IU, UGT, CCOO...) aún no están en la cárcel.',
    '2. Se puede acabar con el paro, invirtiendo más de 15.000 euros por cada uno de los 5.000.000 de parados, sólo con el fraude fiscal.',
    '3. Mientras hay más de 1.336.000 familias con todos sus miembros en paro, Rajoy gana 16.666 euros/mes.',
    '4. 43% paro juvenil, el más alto de Europa, 900.000 jóvenes en el paro y mientras, Rubalcaba, tiene el enorme cinismo de decir que sabe cuál es la solución de España.',
    '5. Corrupción es que mueran 100.000 personas de hambre cada día, la mitad niños y no exista voluntad política para erradicar este crimen.',
    '6. Corrupción es que mueran inmigrantes en las pateras, las redadas masivas a inmigrantes y Rubalcaba, responsable político, sea candidato a la presidencia del gobierno.',
    '7. Corrupción es apropiarse de la vida de otro ser humano y convertir el vientre de la madre en el lugar más peligroso del mundo.',
    '8. Corrupción es que los políticos rescaten a los bancos con 230.000 millones de euros mientras más de 300.000 familias han sido desahuciadas.',
    (
        'Es necesario establecer unas RELACIONES DE JUSTICIA, de LIBERTAD, de RESPONSABILIDAD, desde la VERDAD, '
        'que cambien todas las estructuras políticas, económicas, sociales y culturales. Ello exige que todos '
        'pongamos la «Solidaridad, por principio».'
    ),
])


def pdf_iso_date(raw):
    match = re.match(r'^D:(\d{4})(\d{2})(\d{2})', raw or '')
    return f'{match.group(1)}-{match.group(2)}-{match.group(3)}' if match else '2011-10-26'


def build_medidas():
    medidas = []
    for index, raw in enumerate(RAW_MEDIDAS, start=1):
        combined = f"{raw['titulo']} {raw['texto']}"
        entry = {
            'n': index,
            'bloque': raw['bloque'],
            'seccion': raw['seccion'],
        }
        if 'pagina' in raw:
            entry['pagina'] = raw['pagina']
        entry.update({
            'subapartado': None,
            'titulo': raw['titulo'],
            'tituloFrase': raw['tituloFrase'],
            'texto': raw['texto'],
            'oculta': False,
            'categoria': raw['categoria'],
            'colectivos': coincidencias(combined, EXTRA_COLECTIVOS),
            'palancas': coincidencias(combined, EXTRA_PALANCAS),
            'territorios': coincidencias(combined, EXTRA_TERRITORIOS),
            'cifras': [],
            'plazo': None,
            'deroga': raw['deroga'],
        })
        if 'fuente' in raw:
            entry['fuente'] = raw['fuente']
        medidas.append(entry)
    return medidas


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pdf', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--depurar', type=Path)
    args = parser.parse_args()

    with fitz.open(args.pdf) as doc:
        page_count = len(doc)
        if page_count != EXPECTED_PAGES:
            raise ValueError(f'Se esperaban {EXPECTED_PAGES} páginas en {args.pdf}, se encontraron {page_count}.')
        fecha_pdf = pdf_iso_date(doc.metadata.get('modDate'))

    medidas = build_medidas()
    if len(medidas) != TOTAL_MEDIDAS:
        raise ValueError(f'Se esperaban {TOTAL_MEDIDAS} medidas, se generaron {len(medidas)}.')
    for bloque in BLOQUES:
        if not any(m['bloque'] == bloque['id'] for m in medidas):
            raise ValueError(f"Bloque vacío: {bloque['id']}")
    for seccion in SECCIONES:
        if not any(m['seccion'] == seccion['id'] for m in medidas):
            raise ValueError(f"Sección vacía: {seccion['id']}")

    program = {
        'id': 'sain',
        'partido': 'Solidaridad y Autogestión Internacionalista',
        'siglas': 'SAIn',
        'color': '#0d9488',
        'colorClaro': '#c2e4e1',
        'programa': 'Solidaridad, por principio',
        'subtitulo': 'Folleto de 10 puntos y apartados ampliados de SAIn para las elecciones generales del 20 de noviembre de 2011',
        'elecciones': 'Elecciones generales · 20 de noviembre de 2011',
        'pdf': f'/programas/{args.pdf.name}',
        'fuentePdf': URL_PDF,
        'fuenteNoOficial': False,
        'paginas': page_count,
        'fechaPdf': fecha_pdf,
        'fechaFuente': '2011-11-23',
        'unidadMedida': 'propuesta',
        'unidadMedidas': 'propuestas',
        'notaMetodo': (
            'El PDF oficial archivado es un folleto de dos páginas sin capa de texto: la página 1 resume los '
            '10 puntos del programa y la página 2 recoge 8 denuncias políticas (transcritas en la presentación). '
            'Para los puntos 1, 2 y 3 se incorporan y cotejan las 15 propuestas concretas publicadas en los tres '
            'apartados ampliados de la web de campaña de 2011 (enlazadas mediante `fuente`); los puntos 4 a 10 se '
            'recogen literalmente desde la página 1 del folleto. Las categorías se asignan por tema y los colectivos, '
            'palancas y territorios por palabras clave.'
        ),
        'observaciones': [
            'El PDF oficial de dos páginas es una imagen escaneada o rasterizada sin texto extraíble; su fecha de modificación en los metadatos es el 26 de octubre de 2011.',
            'Debe leerse con cautela como programa electoral: los puntos 4 a 10 solo aparecen en el folleto (y en la página principal de la web de campaña) como declaraciones breves de principios, sin articulado ni medidas detalladas.',
            (
                f'Los puntos 1, 2 y 3 sí estaban desarrollados en páginas separadas de la web de campaña archivada ({URL_WEB_PROGRAMA}): '
                '«Hambre» (?page_id=293), «Paro y explotación laboral» (?page_id=295) y «Esclavitud infantil» (?page_id=297). '
                'En la propia respuesta del partido a un comentario de lectores (6 de noviembre de 2011) se reconoce que esos '
                'tres apartados son los que incluyen mayor concreción.'
            ),
            (
                'La página 2 del folleto incluye 8 denuncias políticas contra PP, PSOE, CiU, PNV, IU, UGT, CCOO, Rajoy y Rubalcaba, '
                'junto con cifras de contexto y denuncia (15.000 euros por parado a partir del fraude fiscal, 5.000.000 de parados, '
                '1.336.000 familias con todos sus miembros en paro, 43 % de paro juvenil, 100.000 muertes diarias por hambre, '
                '230.000 millones de euros de rescate bancario y 300.000 familias desahuciadas). Se transcriben en la presentación '
                'como contexto y no se contabilizan como compromisos presupuestarios ni plazos en el análisis.'
            ),
            (
                'La propuesta 13 cita «2015» al criticar los objetivos de la OIT y UNICEF '
                '(«que para 2015 haya la mitad de niños trabajadores»); no es un plazo comprometido por SAIn. '
                'La propuesta 15 cita el 16 de abril y 1995 en referencia a la conmemoración de Iqbal Masih.'
            ),
            'En el punto 2 del folleto impreso aparece «La explotación laboral» con mayúscula tras «y»; aquí se normaliza a minúscula.',
        ],
        'presentacion': {
            'titulo': 'Contraportada del folleto: ocho denuncias y «Solidaridad, por principio»',
            'texto': PRESENTACION_TEXTO,
        },
        'cifras': [],
        'plazos': [],
        'ordenPlazos': [],
        'verbos': [],
        'bloques': BLOQUES,
        'secciones': SECCIONES,
        'medidas': medidas,
        'resultados': ['x-sain'],
    }

    encoded = json.dumps(program, ensure_ascii=False, indent=1) + '\n'
    if re.search(r'[→←↑↓]', encoded):
        raise ValueError('Se encontró un carácter de flecha en el JSON de salida.')

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(encoded, encoding='utf-8')

    if args.depurar:
        lines = []
        for m in medidas:
            where = m.get('fuente') or f"pág. {m.get('pagina')}"
            lines.append(f"[{m['n']:02d}] {m['seccion']} ({m['categoria']}) | {where}\n  {m['titulo']}\n  {m['texto']}\n")
        args.depurar.write_text('\n'.join(lines), encoding='utf-8')

    print(f'sain: {len(medidas)} propuestas, {len(BLOQUES)} bloques, {page_count} páginas, fechaPdf={fecha_pdf}')


if __name__ == '__main__':
    main()
