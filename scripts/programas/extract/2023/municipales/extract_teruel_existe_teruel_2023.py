"""Extrae el programa electoral de Teruel Existe en Teruel para las elecciones municipales de 2023, en pictogramas
(28M 2023, 10 páginas, en castellano).

El PDF no tiene capa de texto: son imágenes (pictogramas con su palabra escrita debajo) y no hay OCR instalado. El texto
está TRANSCRITO A MANO de las palabras que acompañan a los pictogramas, leyendo cada página renderizada. Las frases siguen
el orden de las palabras de cada página; solo se han añadido las mayúsculas y los signos de puntuación. El script comprueba
que el PDF tiene las 10 páginas y que no trae texto extraíble, para avisar si el original cambia.

Maquetación: página 1 portada, páginas 2 a 9 los ocho capítulos (cada uno con su número, su título y frases que empiezan por
«Queremos...» o un infinitivo), página 10 contraportada. Cada frase es una medida; cada capítulo es un bloque.

Uso: python scripts/programas/extract_teruel_existe_teruel_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import json
import sys
from prog_lib import ejecutar

CAPITULOS = [
    ('Ciudadanía y servicios sociales', 2, [
        'Queremos que Teruel sea una ciudad inclusiva, variada, con servicios sociales actuales, no centralizados y hechos para una persona única.',
        'Crear el Servicio de atención continua de urgencias sociales, 24 horas, 7 días, con ayudas de alojamiento adecuadas y adaptados a las demandas.',
    ]),
    ('Urbanismo y movilidad', 3, [
        'Queremos que Teruel tenga buena conexión entre barrios y el exterior de Teruel con mejor transporte urbano, igual a una ciudad del S.XXI.',
        'Queremos conectar Teruel con el polígono Platea, con un tranvía desde la estación que hay en la ciudad.',
    ]),
    ('Economía y digitalización', 4, [
        'Queremos crear un centro para ayudar a nuevos empresarios y comerciantes.',
        'Un plan para las personas que se han ido a estudiar al extranjero y han regresado.',
        'Queremos promover un Centro de Innovación Tecnológica que proporcione servicios a empresas e instituciones de la ciudad, del país e internacional para que se pueda trabajar en diferentes sitios de la digitalización.',
    ]),
    ('Educación y cultura', 5, [
        'Queremos crear en la ciudad de Teruel y en sus barrios una red de escuelas infantiles para que la población se quede y aumentar la cantidad de alumnos.',
        'Dar importancia al Patronato de Estudios Universitarios para poner otros títulos y másteres a la Universidad de Teruel.',
    ]),
    ('Promoción de la ciudad', 6, [
        'Dar a conocer los nuevos museos y los actuales, poder entrar en todos los monumentos con la misma entrada y colocar carteles explicativos para todas las personas, accesibles para personas con problemas de comunicación.',
        'Construir un auditorio en un lugar apropiado tanto en aforo como en accesibilidad y de múltiples usos.',
    ]),
    ('Gobierno abierto y transparencia', 7, [
        'Coordinar el trabajo entre el ayuntamiento y los barrios de la ciudad creando una concejalía fuerte de barrios para atender sus demandas.',
        'Crear una sociedad municipal que dé servicio con trabajadores del ayuntamiento para mejorar limpieza, jardines y pequeñas obras.',
    ]),
    ('Deportes y salud', 8, [
        'Dotar a las instalaciones deportivas de la ciudad y sus barrios con las obras.',
        'Coordinar el trabajo entre la concejalía de deporte y los centros de Atención Primaria para organizar programas de salud y crear grupos de trabajo para hacer los proyectos.',
    ]),
    ('Transición energética', 9, [
        'Diseñar un proyecto municipal de transición energética justa para crear comunidades de energía locales.',
        'Promover la movilidad eléctrica tanto en parque automovilístico municipal como para la conexión con barrios rurales, aumentando el servicio de recarga municipal.',
    ]),
]


def parse(doc):
    assert not any(p.get_text().strip().strip('\x00') for p in doc[:9]), 'el PDF ya tiene texto: usar un extractor normal'
    apartados, puntos = [], []
    for i, (titulo, pagina, frases) in enumerate(CAPITULOS, 1):
        apartados.append({'titulo': titulo, 'pagina': pagina})
        for f in frases:
            puntos.append({'apartado': i, 'pagina': pagina, 'piezas': [f]})
    return apartados, puntos


CFG = {
    'id': 'teruel-existe-teruel', 'partido': 'Teruel Existe (Teruel)', 'siglas': 'Teruel Existe', 'comunidad': 'Aragón',
    'color': '#00b377', 'claro': '#c7ecdc',
    'programa': 'Programa electoral municipal de Teruel en pictogramas',
    'subtitulo': 'Programa electoral de Teruel Existe en Teruel, en pictogramas, mayo de 2023',
    'elecciones': 'Elecciones municipales · 28 de mayo de 2023',
    'pdf': '/programas/teruel-existe-teruel-programa-pictogramas-2023.pdf', 'paginas': 10, 'fecha': '2023-05-17',
    'fuente': 'https://teruelexiste.info/wp-content/uploads/2023/05/programa-en-pictogramas-de-teruel-existe.pdf',
    'total': 17, 'unidad': 'propuesta', 'presentacion': '', 'presentacion_titulo': 'Programa electoral municipal de Teruel en pictogramas',
    'observaciones': [
        'Versión en pictogramas (lectura fácil) del programa de Teruel Existe para el municipio de Teruel: ocho capítulos de dos o tres frases.',
        'El PDF no tiene texto: son imágenes con una palabra bajo cada pictograma. El texto es una transcripción a mano de esas palabras, sin cambiar su orden; solo se han añadido mayúsculas y puntuación.',
        'La fecha es la de creación del archivo.',
    ],
    'categorias': {1: 'social', 2: 'infraestructuras', 3: 'innovacion', 4: 'educacion', 5: 'identidad', 6: 'administracion',
                   7: 'sanidad', 8: 'energia'},
    'excepciones': {'administracion': [13], 'identidad': [14]},
    'cifras': [
        {'valor': '24 horas, 7 días', 'unidad': 'urgencias sociales',
         'texto': 'servicio de atención continua de urgencias sociales las 24 horas, 7 días',
         'contexto': 'urgencias sociales, 24 horas, 7 días'},
    ],
    'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El PDF del programa de Teruel Existe en pictogramas ({pdf}; la fecha es la de creación del archivo) no tiene capa de '
        'texto, así que no se ha podido extraer: las {n} propuestas son una transcripción a mano de las palabras que acompañan '
        'a los pictogramas, con las mismas palabras y en el mismo orden, añadiendo solo mayúsculas y signos de puntuación. Al '
        'ser un texto de lectura fácil, las frases son cortas y algunas son telegráficas. Los ocho bloques son los capítulos del '
        'documento y la categoría es la de cada propuesta, leída una a una. Los colectivos, las palancas y los territorios se '
        'detectan con palabras clave, por eso son una aproximación. El número de página es el del PDF.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    with open(sys.argv[2], encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA
    with open(sys.argv[2], 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
