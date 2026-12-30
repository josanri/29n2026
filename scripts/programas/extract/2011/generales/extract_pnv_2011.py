"""Extrae las propuestas de Euskadi puede (generales del 20N de 2011).

La copia pública conserva el escaneo del partido y añade una capa de texto
de OCR. Las diez prioridades tienen un encabezado numerado y el capítulo
final sobre el estatus político incluye viñetas y compromisos en prosa.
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

import fitz

from regional_build import build, expand, run
from regional_programs_lib import Text, short

BLOQUES = [
    (12, 'Política industrial para una economía competitiva', 'empleo'),
    (14, 'Un sistema de relaciones laborales que favorezca la creación de empleo', 'empleo'),
    (15, 'Políticas sociales avanzadas y sostenibles', 'social'),
    (18, 'Infraestructuras gestionadas desde el criterio de proximidad y sostenibilidad', 'infraestructuras'),
    (20, 'Un sistema financiero saneado al servicio de la sociedad', 'fiscalidad'),
    (21, 'Estabilidad económica y presupuestaria', 'fiscalidad'),
    (24, 'Un desarrollo compatible con el medio ambiente', 'energia'),
    (26, 'Máximo respeto y avance en derechos y libertades', 'justicia'),
    (28, 'Reforzar la gobernanza europea', 'exterior'),
    (29, 'Política exterior europea y solidaridad internacional', 'exterior'),
    (31, 'Nuevo estatus político para Euskadi', 'territorio'),
]
TERRITORIOS = {
    'País Vasco': r'\b(?:Euskadi|CAPV|País Vasco|vascas?|vascos?)\b',
    'España': r'\bEspaña\b|\bEstado español\b',
    'Unión Europea': r'\bUnión Europea\b|\bEuropa\b',
}
PROSA = (
    'Nuestra pretensión es actualizar',
    'Este planteamiento requiere la aceptación',
    'Este nuevo estatus deberá ir acompañado',
)
EPIGRAFE = re.compile(r'^([1-9]|10|Z)\)\s*')


def lineas(pagina):
    filas = []
    for bloque in pagina.get_text('dict')['blocks']:
        if bloque['type'] != 0:
            continue
        for linea in bloque['lines']:
            x, y, *_ = linea['bbox']
            texto = ''.join(s['text'] for s in linea['spans']).strip()
            if 85 <= y < 753 and texto and not texto.isdigit():
                filas.append((y, x, texto))
    return sorted(filas)


def extraer(doc):
    bloques = [{'page': p, 'title': t, 'category': c} for p, t, c in BLOQUES]
    secciones = [{'block': i, **b} for i, b in enumerate(bloques)]
    medidas = []
    cuerpo = Text()
    bloque = -1
    pagina_medida = None
    prosa = False

    def cerrar_medida():
        nonlocal cuerpo, pagina_medida
        texto = re.sub(r'\beI\b', 'el', cuerpo.value())
        texto = re.sub(r'\b10 (que|han conseguido)\b', r'lo \1', texto)
        texto = texto.replace('Educación de O a 2 años', 'Educación de 0 a 2 años')
        if texto:
            medidas.append({'section': bloque, 'page': pagina_medida,
                            'title': short(texto.split('\n')[0]), 'text': texto})
        cuerpo = Text()
        pagina_medida = None

    for pagina in (*range(12, 31), 32, 33):
        if pagina == 32:
            cerrar_medida()
            bloque = 10
        filas = lineas(doc[pagina - 1])
        # El margen alterna entre páginas pares e impares, incluso si toda la página está sangrada.
        margen = 85 if pagina % 2 else 141
        anterior_y = None
        for y, x, texto in filas:
            epigrafe = EPIGRAFE.match(texto)
            if epigrafe:
                indice = 6 if epigrafe[1] == 'Z' else int(epigrafe[1]) - 1
                assert indice == bloque + 1 and BLOQUES[indice][0] == pagina
                cerrar_medida()
                bloque = indice
            elif texto.startswith('·'):
                cerrar_medida()
                pagina_medida, prosa = pagina, False
                cuerpo.add(texto[1:].strip())
            elif bloque == 10 and texto.startswith(PROSA):
                cerrar_medida()
                pagina_medida, prosa = pagina, True
                cuerpo.add(texto)
            elif pagina_medida is not None:
                if (not prosa and x < margen + 7) or (prosa and anterior_y is not None and y - anterior_y > 23):
                    cerrar_medida()
                else:
                    if texto.startswith('-'):
                        cuerpo.cut()
                        texto = '– ' + texto[1:].lstrip()
                    cuerpo.add(texto)
            anterior_y = y
    cerrar_medida()
    return bloques, secciones, medidas


HEAD = {
    'id': 'pnv', 'partido': 'Partido Nacionalista Vasco', 'siglas': 'EAJ-PNV', 'comunidad': 'País Vasco',
    'color': '#2e8b57', 'colorClaro': '#b3ddc4',
    'programa': 'Euskadi puede',
    'subtitulo': 'Programa electoral de EAJ-PNV para las elecciones generales del 20 de noviembre de 2011',
    'elecciones': 'Elecciones generales · 20 de noviembre de 2011',
    'pdf': '/2011/generales/programas/pnv-euskadi-puede-2011.pdf',
    'fuentePdf': 'https://www.eaj-pnv.eus/adjuntos/pnvDocumentos/9936_archivo.pdf',
    'paginas': 33, 'fechaFuente': '2011-10-26', 'fechaPdf': '2011-10-27',
    'presentacion': {'titulo': 'Trabajando por Euskadi en Madrid', 'texto': ''},
    'unidadMedida': 'propuesta', 'unidadMedidas': 'propuestas',
    'notaMetodo': 'Se cuentan las viñetas de las diez prioridades y del capítulo sobre el estatus político, con algunos compromisos de ese capítulo redactados en prosa. La transcripción procede del OCR del escaneo oficial y puede conservar erratas. La página es la del PDF.',
}
FIGURAS = [
    ('0–2', 'años', 'Universalizar e integrar esta etapa en el sistema educativo', 'sistema de la educación de 0 a 2 años'),
]
DEROGACIONES = [
    ('Derogación de la imprescriptibilidad de los delitos', 'Imprescriptibilidad de los delitos de terrorismo'),
    ('Derogación de la legislación antiterrorista', 'Legislación antiterrorista'),
]
CATEGORIAS = expand({
    'educacion': '20-24',
    'sanidad': '25-26 28',
    'social': '61',
    'inmigracion': '66-67',
    'democracia': '70',
})


if __name__ == '__main__':
    with fitz.open(sys.argv[1]) as doc:
        assert len(doc) == HEAD['paginas']
        bloques, secciones, medidas = extraer(doc)
    assert len(medidas) == 88
    run(build(HEAD, bloques, secciones, medidas, TERRITORIOS, FIGURAS, repeals=DEROGACIONES, overrides=CATEGORIAS), sys.argv)
