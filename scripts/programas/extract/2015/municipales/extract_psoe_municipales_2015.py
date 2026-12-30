"""Extrae las 358 propuestas numeradas del Programa Marco Municipal de 2015.

DIN Bold a la izquierda identifica los apartados. La numeración está
sangrada y puede venir en un fragmento separado del resto de la línea.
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
from regional_catalan import KEYWORDS
from regional_programs_lib import Text, short

BLOQUES = [
    (8, 'Democracia y buen gobierno local', 'democracia'),
    (22, 'Ciudades habitables, dinámicas y sostenibles', 'infraestructuras'),
    (37, 'Políticas integrales de bienestar para la ciudadanía', 'social'),
    (64, 'Apuesta por el mundo rural', 'rural'),
]
TEMAS = [
    (r'vivienda|desahucio|hipotec', 'vivienda'),
    (r'participación política de las mujeres|corresponsables|servicios sociales', 'social'),
    (r'en defensa de los servicios públicos', 'administracion'),
    (r'educación|centros de secundaria', 'educacion'),
    (r'la salud de nuestros vecinos', 'sanidad'),
    (r'^proximidad', 'seguridad'),
    (r'turístic|emprendedor|^consumo', 'empleo'),
    (r'movilidad|urbanismo', 'infraestructuras'),
    (r'transparen|regeneraci', 'democracia'),
    (r'violencia de género|igualdad', 'social'),
    (r'juventud|niños y niñas', 'familia'),
    (r'deporte|patrimonio', 'identidad'),
    (r'sociedad de la información', 'innovacion'),
    (r'agua|aire|ruido|biodiversidad|residuos', 'energia'),
    (r'protección civil', 'emergencias'),
]
TERRITORIOS = {'España': r'\bEspaña\b', 'Unión Europea': r'\bUnión Europea\b|\bUE\b'}
NUMERO = re.compile(r'^(\d{1,3})\.\s*')


def lineas(pagina):
    piezas = []
    for bloque in pagina.get_text('dict')['blocks']:
        if bloque['type'] != 0:
            continue
        for linea in bloque['lines']:
            spans = linea['spans']
            x, y, *_ = linea['bbox']
            texto = ''.join(s['text'] for s in spans).strip()
            if 90 < y < 775 and texto and spans[0]['font'].startswith(('DIN-Regular', 'DIN-Bold')):
                piezas.append((round(spans[0]['origin'][1]), x, spans[0]['font'], texto))
    for y, grupo in groupby(sorted(piezas), key=lambda pieza: pieza[0]):
        fila = list(grupo)
        _, x, fuente, _ = fila[0]
        yield y, x, fuente, ' '.join(t for _, _, _, t in fila)


def extraer(doc):
    bloques = [{'page': p, 'title': t, 'category': c} for p, t, c in BLOQUES]
    secciones, medidas = [], []
    cuerpo = Text()
    pagina_medida = numero = None

    def cerrar_medida():
        nonlocal cuerpo, numero
        if numero is not None:
            assert numero == len(medidas) + 1, f'Salto en la propuesta {numero}'
            texto = cuerpo.value()
            assert texto, f'Propuesta {numero} sin texto'
            medidas.append({'section': len(secciones) - 1, 'page': pagina_medida,
                            'title': short(texto.split('\n')[0]), 'text': texto})
        cuerpo = Text()
        numero = None

    for bloque, (inicio, titulo, categoria) in enumerate(BLOQUES):
        fin = BLOQUES[bloque + 1][0] if bloque + 1 < len(BLOQUES) else 74
        secciones.append({'block': bloque, 'page': inicio, 'title': titulo, 'category': categoria})
        for pagina in range(inicio + 1, fin):
            encabezado = []
            for _, x, fuente, texto in lineas(doc[pagina - 1]):
                if x < 95 and fuente.startswith('DIN-Bold'):
                    cerrar_medida()
                    encabezado.append(texto)
                    continue
                if encabezado:
                    tema = ' '.join(encabezado)
                    if tema.startswith('cultural y educativo'):
                        tema = 'Educación y servicios escolares'
                    elif tema.startswith('Por todo ello'):
                        tema = 'Infancia'
                    cat = next((c for patron, c in TEMAS + KEYWORDS if re.search(patron, tema, re.I)), None)
                    secciones.append({'block': bloque, 'page': pagina, 'title': tema, 'category': cat})
                    encabezado.clear()
                marca = NUMERO.match(texto) if 97 <= x < 125 else None
                if marca:
                    cerrar_medida()
                    numero, pagina_medida = int(marca[1]), pagina
                    cuerpo.add(texto[marca.end():])
                elif numero is not None:
                    if x < 95:
                        cerrar_medida()
                    else:
                        if texto.startswith(('•', '–', '—', '- ')):
                            cuerpo.cut()
                        cuerpo.add(texto)
        cerrar_medida()
    assert len(medidas) == 358
    return bloques, secciones, medidas


HEAD = {
    'id': 'psoe', 'partido': 'Partido Socialista Obrero Español', 'siglas': 'PSOE',
    'color': '#e30613', 'colorClaro': '#f5b5ba',
    'programa': 'Programa Marco Municipal',
    'subtitulo': 'Programa marco del PSOE para las elecciones municipales del 24 de mayo de 2015',
    'elecciones': 'Elecciones municipales · 24 de mayo de 2015',
    'pdf': '/2015/municipales/programas/psoe-programa-marco-municipal-2015.pdf',
    'fuentePdf': 'https://www.rtve.es/contenidos/documentos/psoe_programa_marco_municipales_2015.pdf',
    'paginas': 74, 'fechaPdf': '2015-04-14',
    'presentacion': {'titulo': 'Presentación', 'texto': ''},
    'unidadMedida': 'propuesta', 'unidadMedidas': 'propuestas',
    'notaMetodo': 'Se usa la copia de RTVE del programa marco nacional del PSOE. El recuento conserva las 358 propuestas numeradas del PDF y su página original.',
}
FIGURAS = [
    ('100%', 'de gestión pública', 'Modelo de gestión pública, transparente y participativa', 'gestión 100% públicos'),
]


if __name__ == '__main__':
    with fitz.open(sys.argv[1]) as doc:
        assert len(doc) == HEAD['paginas']
        bloques, secciones, medidas = extraer(doc)
    run(build(HEAD, bloques, secciones, medidas, TERRITORIOS, FIGURAS), sys.argv)
