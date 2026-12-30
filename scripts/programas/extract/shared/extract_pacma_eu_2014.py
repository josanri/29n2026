"""Extrae el programa de PACMA para las elecciones al Parlamento Europeo de 2014 (63 páginas).

Maquetación del PDF (dos columnas en cuerpo):
- Páginas 2–3: «HACIA EUROPA / INTRODUCCIÓN» (firmada por Laura Duarte).
- Páginas 4–8: «ÍNDICE».
- Páginas 9–63: 12 bloques numerados («1 / POR LA DEFENSA DE LOS ANIMALES» a «12 / RELACIONES
  INTERNACIONALES, SOLIDARIDAD, COOPERACIÓN Y PAZ») con 100 propuestas numeradas («1.1» a «12.3») más
  el apartado «PESCA» en la página 24 (101 entradas en total).

Uso: python scripts/programas/extract_pacma_eu_2014.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
from prog_lib import columnas, ejecutar, limpiar, unir

TOTAL = 101
CODE_RE = re.compile(r'^(\d{1,2}\.\d{1,2})\b(.*)$')
BLOQUE_RE = re.compile(r'^(\d{1,2})\s*/\s*(.+)$')


def presentacion(doc):
    piezas = []
    for pno in (2, 3):
        for f in columnas(doc[pno - 1], [30, 290]):
            t = f['texto']
            if not t or f['y'] < 75:
                continue
            if t in ('HACIA EUROPA', 'INTRODUCCIÓN', 'Laura Duarte', 'CANDIDATA A EURODIPUTADA', 'POR EL PARTIDO ANIMALISTA PACMA'):
                continue
            piezas.append(t)
    return unir(piezas)


def parse(doc):
    apartados = []
    puntos = []
    actual_blk = 0
    actual_p = None
    en_blk_tit = False
    en_p_tit = False
    intro_blk = []

    def cerrar_p():
        nonlocal actual_p
        if actual_p is not None:
            puntos.append({
                'apartado': actual_p['apartado'],
                'pagina': actual_p['pagina'],
                'titulo': unir(actual_p['tit']),
                'texto': unir(actual_p['piezas']),
            })
        actual_p = None

    for numero in range(9, len(doc) + 1):
        for f in columnas(doc[numero - 1], [30, 295]):
            t = f['texto']
            bruto = f['bruto'].strip()
            fn = f['fuente']
            sz = round(f['tamano'], 1)
            if not t or f['y'] < 72:
                continue
            if t.startswith('PROGRAMA DEL PARTIDO ANIMALISTA') or t == 'HACIA EUROPA' or t == 'www.pacma.es':
                continue
            # Portadillas de bloque (36 pt / 48 pt)
            if sz >= 30.0:
                continue
            # Etiquetas de subsección sin contenido propio
            if fn == 'Gobold' and sz == 14.0 and t in ('AGRICULTURA', 'GANADERÍA'):
                continue

            # Encabezado de bloque en página de inicio (Gobold 24 pt: «1 / POR LA DEFENSA...»)
            if fn == 'Gobold' and sz >= 20.0:
                m_b = BLOQUE_RE.match(t)
                if m_b:
                    cerrar_p()
                    actual_blk = int(m_b.group(1))
                    apartados.append({'titulo': m_b.group(2), 'pagina': numero, 'intro': ''})
                    intro_blk = []
                    en_blk_tit = True
                    en_p_tit = False
                    continue
                if en_blk_tit and apartados:
                    apartados[-1]['titulo'] = unir([apartados[-1]['titulo'], t])
                    continue

            en_blk_tit = False
            if actual_blk == 0:
                continue

            # Título de propuesta numerada («1.1 ...») o «PESCA» en p. 24
            if 'Gobold' in fn and 11.0 <= sz <= 16.5:
                m_c = CODE_RE.match(t)
                if m_c:
                    cerrar_p()
                    if intro_blk and not apartados[-1]['intro']:
                        apartados[-1]['intro'] = unir(intro_blk)
                        intro_blk = []
                    rest = m_c.group(2).strip()
                    actual_p = {'apartado': actual_blk, 'pagina': numero, 'tit': [rest] if rest else [], 'piezas': []}
                    en_p_tit = True
                    continue
                if t == 'PESCA' and numero == 24:
                    cerrar_p()
                    actual_p = {'apartado': actual_blk, 'pagina': numero, 'tit': ['Pesca'], 'piezas': []}
                    en_p_tit = True
                    continue
                if en_p_tit and actual_p is not None:
                    actual_p['tit'].append(t)
                    continue

            en_p_tit = False
            if actual_p is not None:
                actual_p['piezas'].append(bruto)
            else:
                intro_blk.append(bruto)

    cerrar_p()
    return apartados, puntos


CFG = {
    'id': 'pacma',
    'partido': 'Partido Animalista Contra el Maltrato Animal',
    'siglas': 'PACMA',
    'color': '#a5be1e',
    'claro': '#e8f0bf',
    'programa': 'La voz de los animales en Europa',
    'subtitulo': 'Programa del Partido Animalista a las elecciones europeas del 25 de mayo de 2014',
    'elecciones': 'Elecciones al Parlamento Europeo · 25 de mayo de 2014',
    'pdf': '/programas/pacma-europeas-2014.pdf',
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/parlamento_europeo/2014/pacma_europeas2014.pdf',
    'fuenteNoOficial': True,
    'paginas': 63,
    'fecha': '2014-05-01',
    'total': TOTAL,
    'unidad': 'propuesta',
    'presentacion': presentacion,
    'presentacion_titulo': 'Hacia Europa',
    'observaciones': [
        'Copia conservada en el archivo electoral de la Generalitat Valenciana (Argos).',
        'Recoge las 100 propuestas numeradas (1.1 a 12.3) en los 12 bloques del índice más el apartado «Pesca» del bloque 2 (101 propuestas en total).',
        'La taxonomía común no tiene categoría específica de protección animal; cada propuesta se asigna a la categoría más cercana.',
    ],
    'notaMetodo': (
        'El texto se extrae de la copia conservada en el archivo electoral de la Generalitat Valenciana (Argos, {pdf}): '
        '{n} propuestas distribuidas en 12 bloques temáticos. La categoría principal es una asignación editorial. '
        'Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación.'
    ),
    'categorias': {
        1: 'justicia',
        2: 'rural',
        3: 'energia',
        4: 'empleo',
        5: 'democracia',
        6: 'social',
        7: 'identidad',
        8: 'sanidad',
        9: 'familia',
        10: 'innovacion',
        11: 'infraestructuras',
        12: 'exterior',
    },
    'excepciones': {
        'identidad': [6, 7, 8, 18, 76, 77, 78],
        'rural': [9, 10, 11, 12, 16, 17, 36, 39, 40],
        'innovacion': [13, 14, 91, 92, 93],
        'emergencias': [15],
        'exterior': [29, 43],
        'democracia': [44],
        'infraestructuras': [37],
        'fiscalidad': [42, 50, 53, 54, 55, 74],
        'administracion': [56],
        'inmigracion': [51, 52],
        'social': [46, 47, 70, 71, 72],
        'familia': [73],
        'educacion': [75, 86],
        'sanidad': [87],
        'empleo': [88],
        'seguridad': [96, 97],
    },
    'cifras': [
        {
            'valor': '100 M€',
            'unidad': 'al año (2,5 % de Horizonte 2020) para alternativas a la experimentación animal',
            'texto': 'Financiación anual mínima para investigación sin animales',
            'contexto': '100 millones de euros al año',
        },
        {
            'valor': '50 %',
            'unidad': 'de reducción en asignaciones y dietas de los eurodiputados',
            'texto': 'Recorte del gasto presupuestario de los eurodiputados (25 % en dieta fija)',
            'contexto': 'Reducción de las asignaciones en un 50%',
        },
    ],
    'plazos': [
        {
            'plazo': '2020',
            'texto': 'Instalación obligatoria de sistemas de frenado automático en vehículos nuevos a partir de 2020',
            'prueba': 'comercializados en la Unión Europea a partir de 2020',
        },
    ],
    'orden_plazos': ['2020'],
    'deroga': {
        'Derogación de la Directiva 2008/115/CE': 'Directiva 2008/115/CE (Directiva de retorno)',
    },
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
