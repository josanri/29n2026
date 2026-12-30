"""Extrae el programa del Frente por la Unidad de los Trabajadores (FUT) para las generales del 15 de junio de 1977.

El PDF es el folleto de campaña de la candidatura para Andalucía (Tipografía Artística, Córdoba, depósito
legal CO 468-1977) que digitalizó el Consello da Cultura Galega. Son tres páginas sin capa de texto:

- Página 1: portada («Frente por la Unidad de los Trabajadores. Programa»).
- Página 2: dos paneles interiores. A la izquierda, «Introducción» y el comienzo de «Queremos toda la
  Libertad, ahora mismo»; a la derecha, dos listas de reivindicaciones («Por una Reforma Agraria
  Radical» y «Por la mejora de las Condiciones de Vida de los jornaleros») y el comienzo de «Por la
  Unidad de los Trabajadores. Por la Autoorganización».
- Página 3: el resto de ese apartado, «Por la Solidaridad Internacional de los Trabajadores», «Por la
  Democracia Obrera hacia el Socialismo» y «Apoyemos el Frente por la Unidad de los Trabajadores».

Al escaneo le faltan los paneles centrales del folleto: el texto de «Queremos toda la Libertad» se corta
a mitad de frase («las libertades de expre-») y la lista que abre la página derecha (Nacionalización de
las empresas en crisis…) ha perdido su encabezado. Solo se ve su huella al trasluz en el papel. No se
reconstruye nada de lo que falta.

El texto sale de la transcripción `scripts/data/1977/generales/fut-transcripcion.txt`, hecha a mano
contra el escaneo (el folleto es una impresión en cursiva sobre papel fino y el OCR no es fiable). Cada
entrada es `## <n> · <página>`: la 0 es la introducción, de la 1 a la 27 las propuestas y la 28 el
llamamiento final, que no cuenta como propuesta.

Uso: python scripts/programas/extract_fut_1977.py [pdf] [salida.json] [--depurar volcado.txt]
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
from collections import defaultdict
from pathlib import Path

import fitz

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clasificacion import COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias  # noqa: E402

ROOT = Path(__file__).resolve().parents[5]
PDF = ROOT / 'public/1977/generales/programas/fut-programa-15j-1977.pdf'
TRANSCRIPCION = ROOT / 'scripts/data/1977/generales/fut-transcripcion.txt'
SALIDA = ROOT / 'src/data/1977/generales/programas/fut.json'
FUENTE = 'https://consellodacultura.gal/mediateca/extras/CCG_HISP_FMG_SOLT-CAR19-5.pdf'
PAGINAS = 3
TOTAL_MEDIDAS = 27

# (bloque, lema impreso o '', [(sección, título, intro, [(n, título de la propuesta, categoría)])])
BLOQUES = [
    ('Libertades políticas', 'Queremos toda la Libertad, ahora mismo.', [
        ('Queremos toda la Libertad, ahora mismo', '', [
            (1, 'Amnistía total y legalización inmediata de las organizaciones obreras y populares', 'democracia'),
        ]),
    ]),
    ('Empleo, campo y jornaleros', '', [
        ('Empleo y empresas en crisis',
         'El escaneo no conserva el encabezado de esta lista: empieza en medio, con la nacionalización de las empresas en crisis.', [
            (2, 'Nacionalización de las empresas en crisis', 'empleo'),
            (3, 'Jubilación a los 55 años', 'social'),
            (4, 'Creación de nuevos puestos de trabajo', 'empleo'),
            (5, 'Reducción de la jornada sin variación en el salario', 'empleo'),
        ]),
        ('Por una Reforma Agraria Radical', '', [
            (6, 'Expropiación sin indemnización de los latifundios y tierras improductivas', 'rural'),
            (7, 'Nacionalización de la comercialización y el abastecimiento de los productos del campo', 'rural'),
            (8, 'Política de precios y productos agrarios elaborada por los campesinos', 'rural'),
            (9, 'Mejora de las condiciones de vida de los pueblos', 'rural'),
            (10, 'Seguro para el campo frente a sequías y heladas', 'rural'),
            (11, 'Crédito sin interés para la agricultura, la ganadería y las cooperativas', 'rural'),
        ]),
        ('Por la mejora de las Condiciones de Vida de los jornaleros', '', [
            (12, 'Salario suficiente equiparado al obrero industrial', 'empleo'),
            (13, 'Vacaciones de 40 días', 'empleo'),
            (14, 'Convenios colectivos de campaña con un salario mínimo de 1.000 pesetas', 'empleo'),
            (15, 'Cien por cien seguro en paro', 'social'),
            (16, 'Contrato para los jornaleros', 'empleo'),
            (17, 'Jubilación a los 55 años de los jornaleros', 'social'),
        ]),
    ]),
    ('Unidad y autoorganización de los trabajadores', 'Por la Unidad de los Trabajadores. Por la Autoorganización.', [
        ('Por la Unidad de los Trabajadores. Por la Autoorganización',
         'Las reivindicaciones políticas y sociales sólo pueden conseguirse con la lucha de los trabajadores y el pueblo.', [
            (18, 'Desmantelamiento de la CNS y libertad de organización obrera', 'empleo'),
            (19, 'Consejos de fábrica elegidos en asamblea y con representantes revocables', 'empleo'),
            (20, 'Unidad obrera en una central de trabajadores democrática', 'empleo'),
            (21, 'Coordinación del movimiento obrero con los sectores populares', 'democracia'),
        ]),
    ]),
    ('Solidaridad internacional', 'Por la Solidaridad Internacional de los Trabajadores.', [
        ('Por la Solidaridad Internacional de los Trabajadores', '', [
            (22, 'Apoyo al pueblo saharaui y reconocimiento de la República Saharaui', 'exterior'),
            (23, 'Desmantelamiento de las bases USA y no a la OTAN', 'defensa'),
            (24, 'Ruptura del Pacto Ibérico y de los Tratados de Defensa Mutua con Estados Unidos', 'exterior'),
            (25, 'No a la entrada en el Mercado Común', 'exterior'),
        ]),
    ]),
    ('Democracia obrera y socialismo', 'Por la Democracia Obrera hacia el Socialismo.', [
        ('Por la Democracia Obrera hacia el Socialismo', '', [
            (26, 'Acción independiente del movimiento obrero y Gobierno de los trabajadores', 'democracia'),
            (27, 'Conquista del socialismo y Estado basado en los Consejos de Trabajadores', 'democracia'),
        ]),
    ]),
]

# (propuesta, valor, unidad, texto, contexto literal). Solo compromisos cuantificados.
CIFRAS = [
    (3, '55 años', 'edad de jubilación', 'Jubilación a los 55 años', 'Jubilación a los 55 años'),
    (13, '40 días', 'de vacaciones', 'Vacaciones de 40 días para los jornaleros', 'Vacaciones de 40 días'),
    (14, '1.000 pesetas', 'salario mínimo de campaña', 'Salario mínimo de 1.000 pesetas en los convenios de campaña', 'salario mínimo de 1.000 Ptas'),
    (15, '100 %', 'seguro en paro', 'Seguro en paro del cien por cien', 'Cien por cien seguro en paro'),
    (17, '55 años', 'edad de jubilación', 'Jubilación a los 55 años de los jornaleros', 'Jubilación a los 55 años'),
]

# (propuesta, plazo, frase literal)
PLAZOS = [
    (1, 'Inmediato', 'legalización inmediata de todas las organizaciones del movimiento obrero y popular'),
    (18, 'Inmediato', 'legalización inmediata y sin condiciones de las organizaciones obreras'),
]
ORDEN_PLAZOS = ['Inmediato']

EXTRA_COLECTIVOS = {
    'rural': r'\b(?:campesin\w*|jornaler\w*|latifundi\w*|agricultura|ganader\w*|campo)\b',
}
# La detección por palabras clave se equivoca en estas propuestas: «industrial» no es una empresa, y «acuerdo tripartito»,
# «Pacto Ibérico» o «este programa» no son un plan. La palanca de cada propuesta se decide leyéndola.
COLECTIVOS_MEDIDA = {12: []}
PALANCAS_MEDIDA = {
    1: ['ley'], 2: ['ley'], 4: ['gasto'], 6: ['ley'], 7: ['ley'], 10: ['gasto'], 11: ['gasto'], 14: ['plan'],
    18: ['ley'], 19: ['organizacion'], 20: ['organizacion'], 22: [], 24: [], 26: [],
}
EXTRA_TERRITORIOS = {
    'Sahara': r'\b(?:saharaui|Sahara)\b',
    'Estados Unidos': r'\b(?:USA|Estados Unidos)\b',
    'Unión Europea': r'\bMercado Común\b',
}

NOTA_METODO = (
    'El folleto es un escaneo de tres páginas sin capa de texto, así que el texto de este análisis es una '
    'transcripción manual contrastada con la imagen. Una propuesta es cada reivindicación del programa: cada '
    'punto de sus listas y cada exigencia de los apartados en prosa, que se dividen cuando el texto pide cosas '
    'distintas. La introducción y el llamamiento final no cuentan como propuestas. Las {n} propuestas siguen el '
    'orden del folleto. Los títulos de cada propuesta, los bloques y las secciones son editoriales; los '
    'encabezados impresos se conservan como lema de bloque. La categoría de cada propuesta se asigna por su tema '
    'principal y los colectivos, palancas y territorios se detectan por palabras clave. Faltan los paneles '
    'centrales del folleto, de modo que el análisis cubre solo lo que contiene el escaneo.'
)

OBSERVACIONES = [
    'El folleto que se conserva es el de la candidatura de Andalucía: lo imprimió la Tipografía Artística de Córdoba '
    '(depósito legal CO 468-1977) y se dirige a «los trabajadores y trabajadoras de Andalucía». Según los '
    'resultados oficiales, el FUT presentó candidatura en 15 provincias, solo dos de ellas andaluzas (Cádiz y '
    'Córdoba); el sitio no tiene los folletos de las demás.',
    'Al escaneo le faltan los paneles centrales del folleto. «Queremos toda la Libertad, ahora mismo» se corta a '
    'mitad de frase («las libertades de expre…») y la lista que abre la página derecha, que empieza en «Nacionalización '
    'de las empresas en crisis», ha perdido su encabezado. Por el trasluz del papel se intuyen, sin poder leerlos, '
    'otros apartados sobre autonomía y régimen político. No se ha reconstruido nada del texto que falta.',
    'La fuente es el Consello da Cultura Galega, no el partido. El documento no lleva fecha impresa: se publicó '
    'durante la campaña, entre el 24 de mayo y el 13 de junio de 1977.',
]


def leer_transcripcion(ruta):
    partes = re.split(r'^## (\d+) · (\d+)\s*\n', ruta.read_text(encoding='utf-8'), flags=re.M)
    if partes[0].strip():
        raise ValueError('Hay texto antes de la primera entrada de la transcripción')
    entradas = {}
    for numero, pagina, cuerpo in zip(partes[1::3], partes[2::3], partes[3::3]):
        n = int(numero)
        if n in entradas or not cuerpo.strip():
            raise ValueError(f'Entrada duplicada o vacía: {n}')
        entradas[n] = (int(pagina), cuerpo.strip())
    if list(entradas) != list(range(TOTAL_MEDIDAS + 2)):
        raise ValueError('Se esperaban la introducción, 27 propuestas y el llamamiento final')
    if any(not 1 <= pagina <= PAGINAS for pagina, _ in entradas.values()):
        raise ValueError('Página fuera del PDF')
    return entradas


def extraer(pdf, transcripcion):
    with fitz.open(str(pdf)) as documento:
        if len(documento) != PAGINAS:
            raise ValueError(f'El PDF tiene {len(documento)} páginas; se esperaban {PAGINAS}')
    entradas = leer_transcripcion(transcripcion)

    cifras_de = defaultdict(list)
    for n, _, _, _, contexto in CIFRAS:
        if contexto not in entradas[n][1]:
            raise ValueError(f'Propuesta {n}: la cifra {contexto!r} no es literal')
        cifras_de[n].append(contexto)
    plazo_de = {}
    for n, plazo, frase in PLAZOS:
        if frase not in entradas[n][1]:
            raise ValueError(f'Propuesta {n}: el plazo {frase!r} no es literal')
        plazo_de.setdefault(n, plazo)

    colectivos = {**COLECTIVOS, **{k: f'{COLECTIVOS[k]}|{v}' if k in COLECTIVOS else v for k, v in EXTRA_COLECTIVOS.items()}}
    territorios = {**TERRITORIOS, **EXTRA_TERRITORIOS}
    bloques, secciones, medidas = [], [], []
    for b, (titulo_bloque, lema, grupos) in enumerate(BLOQUES, 1):
        primera = grupos[0][2][0][0]
        bloques.append(dict(id=b, titulo=titulo_bloque, lema=lema, cita='', intro='', pagina=entradas[primera][0]))
        for s, (titulo_seccion, intro, propuestas) in enumerate(grupos, 1):
            if not propuestas:
                raise ValueError(f'Sección sin propuestas: {titulo_seccion}')
            seccion = f'{b}.{s}'
            secciones.append(dict(id=seccion, bloque=b, titulo=titulo_seccion, tituloFrase=titulo_seccion, intro=intro,
                                  pagina=entradas[propuestas[0][0]][0], subapartados=[]))
            for n, titulo, categoria in propuestas:
                pagina, texto = entradas[n]
                completo = f'{titulo} {texto}'
                palancas = PALANCAS_MEDIDA.get(n, coincidencias(completo, PALANCAS))
                medidas.append(dict(
                    n=n, bloque=b, seccion=seccion, pagina=pagina, subapartado=None, titulo=titulo, tituloFrase=titulo,
                    texto=texto, oculta=False, categoria=categoria, colectivos=COLECTIVOS_MEDIDA.get(n, coincidencias(completo, colectivos)),
                    palancas=palancas, territorios=coincidencias(completo, territorios),
                    cifras=cifras_de[n], plazo=plazo_de.get(n), deroga=None))
    if [m['n'] for m in medidas] != list(range(1, TOTAL_MEDIDAS + 1)):
        raise ValueError('Los bloques deben incluir las 27 propuestas, una vez y en el orden del folleto')
    if set(ORDEN_PLAZOS) != {p for _, p, _ in PLAZOS}:
        raise ValueError('El orden debe incluir todos los plazos')

    return {
        'id': 'fut', 'partido': 'Frente por la Unidad de los Trabajadores', 'siglas': 'FUT',
        'color': '#FF0000', 'colorClaro': '#ffbfbf', 'resultados': ['x-fut'], 'vacio': False,
        'programa': 'Programa electoral del FUT',
        'subtitulo': 'Folleto de la candidatura de Andalucía en las primeras elecciones democráticas, 1977.',
        'elecciones': 'Elecciones generales · 15 de junio de 1977',
        'pdf': f'/programas/{PDF.name}', 'fuentePdf': FUENTE, 'fuenteNoOficial': True,
        'paginas': PAGINAS, 'unidadMedida': 'propuesta', 'unidadMedidas': 'propuestas',
        'notaMetodo': NOTA_METODO, 'observaciones': OBSERVACIONES,
        'presentacion': {'titulo': 'Introducción', 'texto': entradas[0][1]},
        'cifras': [dict(valor=valor, unidad=unidad, texto=texto, contexto=contexto, medida=n)
                   for n, valor, unidad, texto, contexto in CIFRAS],
        'plazos': [dict(plazo=plazo, texto=frase, medida=n) for n, plazo, frase in PLAZOS],
        'ordenPlazos': ORDEN_PLAZOS, 'verbos': [], 'bloques': bloques, 'secciones': secciones, 'medidas': medidas,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pdf', type=Path, nargs='?', default=PDF)
    parser.add_argument('salida', type=Path, nargs='?', default=SALIDA)
    parser.add_argument('--transcripcion', type=Path, default=TRANSCRIPCION)
    parser.add_argument('--depurar', type=Path)
    args = parser.parse_args()
    programa = extraer(args.pdf, args.transcripcion)
    args.salida.write_text(json.dumps(programa, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    if args.depurar:
        args.depurar.write_text('\n\n'.join(
            f"#{m['n']} [{m['seccion']}] p. {m['pagina']} | {m['categoria']} | {m['titulo']}\n{m['texto']}"
            for m in programa['medidas']) + '\n', encoding='utf-8')
    print(f"FUT 1977: {len(programa['medidas'])} propuestas en {len(programa['bloques'])} bloques")


if __name__ == '__main__':
    main()
