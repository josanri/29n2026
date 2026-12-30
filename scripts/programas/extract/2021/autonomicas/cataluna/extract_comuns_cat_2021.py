"""Extrae el programa de En Comú Podem para las elecciones al Parlament de Catalunya del 14 de febrero de 2021 (137 páginas, catalán).

Copia de la Biblioteca del Parlament de Catalunya en Memòria Digital de Catalunya (id 25505).
El PDF (InDesign CC 13.1, 2021-01-30) tiene índice interno (TOC) con 6 ejes y 38 apartados, maquetado a dos columnas
(x ≈ 34 izquierda, x ≈ 306 derecha). Cada propuesta empieza con «–– » (dos semirrayas) en el margen de columna y
continúa en líneas sangradas (+10 pt).

Uso: python scripts/programas/extract_comuns_cat_2021.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from prog_lib import ejecutar  # noqa: E402

CAT_BLOQUE = {
    1: 'sanidad',
    2: 'innovacion',
    3: 'territorio',
    4: 'social',
    5: 'social',
    6: 'territorio',
}

CAT_SECCION_TEXTO = {
    '1.1': 'sanidad',
    '1.2': 'educacion',
    '1.3': 'vivienda',
    '1.4': 'social',
    '1.5': 'social',
    '1.6': 'innovacion',
    '1.7': 'identidad',
    '1.8': 'identidad',
    '2.1': 'innovacion',
    '2.2': 'fiscalidad',
    '2.3': 'innovacion',
    '2.4': 'empleo',
    '2.5': 'energia',
    '3.1': 'territorio',
    '3.2': 'administracion',
    '3.3': 'exterior',
    '3.4': 'democracia',
    '4.': 'social',
    '5.1': 'familia',
    '5.2': 'social',
    '5.3': 'social',
    '5.4': 'inmigracion',
    '5.5': 'social',
    '5.6': 'democracia',
    '6.': 'territorio',
}


def parse(doc):
    # Usar las 6 áreas principales como apartados (bloques)
    toc = doc.get_toc()
    bloques_toc = []
    for lv, tit, pag in toc:
        if lv == 1:
            t = re.sub(r'^\d+\.\s*', '', tit.replace('\u2008', ' ').replace('\xa0', ' ')).strip().rstrip('.')
            bloques_toc.append((pag, t))
    apartados = [{'titulo': t, 'pagina': p} for p, t in bloques_toc]

    # Mapear cada página a su bloque (1..6)
    def bloque_de_pag(pno):
        b = 1
        for i, (p, _) in enumerate(bloques_toc, 1):
            if pno >= p:
                b = i
        return b

    puntos = []
    actual = None

    for pno in range(5, len(doc) + 1):
        page = doc[pno - 1]
        cols = {0: [], 1: []}
        for b in page.get_text('dict')['blocks']:
            if b.get('type') != 0:
                continue
            for l in b['lines']:
                spans = [s for s in l['spans'] if s['text'].strip()]
                if not spans:
                    continue
                y0 = min(s['bbox'][1] for s in spans)
                x0 = min(s['bbox'][0] for s in spans)
                sz = max(s['size'] for s in spans)
                fn = spans[0]['font']
                if y0 > 795 or sz < 8.5:
                    continue
                txt = ''.join(s['text'] for s in spans).replace('\xa0', ' ').replace('\u2008', ' ').strip()
                if not txt:
                    continue
                col = 0 if x0 < 290 else 1
                is_heading = 'Semibold' in fn and sz >= 11.0
                indented = (col == 0 and x0 >= 41) or (col == 1 and x0 >= 313)
                cols[col].append((y0, x0, is_heading, indented, txt))

        bid = bloque_de_pag(pno)
        for col in (0, 1):
            lines = sorted(cols[col], key=lambda r: (round(r[0], 1), r[1]))
            for y0, x0, is_heading, indented, txt in lines:
                if is_heading:
                    if actual:
                        puntos.append(actual)
                        actual = None
                    continue
                if txt.startswith('–– ') or txt.startswith('––') or txt.startswith('-- '):
                    if actual:
                        puntos.append(actual)
                    clean = re.sub(r'^[–-]{2}\s*', '', txt).strip()
                    if clean:
                        actual = {'apartado': bid, 'pagina': pno, 'piezas': [clean]}
                    else:
                        actual = None
                elif indented and actual is not None:
                    actual['piezas'].append(txt)
                else:
                    # Párrafo en prosa introductoria
                    if actual:
                        puntos.append(actual)
                        actual = None

    if actual:
        puntos.append(actual)
    return apartados, puntos


CFG = {
    'id': 'comuns',
    'partido': 'En Comú Podem',
    'siglas': 'ECP',
    'resultados': ['ECP-PEC', 'ECP'],
    'color': '#7b2d8e',
    'claro': '#d7b5de',
    'programa': 'El canvi que Catalunya mereix',
    'subtitulo': 'Programa electoral d’En Comú Podem per a les eleccions al Parlament de Catalunya del 14 de febrer de 2021',
    'elecciones': 'Elecciones al Parlament de Catalunya · 14 de febrero de 2021',
    'pdf': '/programas/comuns-programa-14f-2021.pdf',
    'fuente': 'https://mdc.csuc.cat/digital/api/collection/eleccionsprog/id/25505/download',
    'paginas': 137,
    'fecha': '2021-01-30',
    'unidad': 'propuesta',
    'observaciones': [
        'Copia de la Biblioteca del Parlament de Catalunya en Memòria Digital de Catalunya (id 25505). En catalán, sin traducción al castellano. Recoge las propuestas señaladas con doble guion («––») en los 6 bloques del programa.',
    ],
    'presentacion': (
        'Hi ha alternativa, no ens podem resignar entre continuar igual o tornar al passat. En Comú Podem plantegem '
        'un nou projecte de país, sense desigualtats socials, amb un horitzó verd i feminista. Un projecte basat en '
        'propostes i valors d’esquerres i republicans.'
    ),
    'categorias': CAT_BLOQUE,
    'excepciones': {},
    'cifras': [
        {
            'valor': '7 %',
            'unidad': 'del PIB mínimo en sanidad pública',
            'texto': 'Inversión mínima en sanidad',
            'contexto': 'no inferior al 7% del PIB',
        },
        {
            'valor': '25 %',
            'unidad': 'del presupuesto de salud a atención primaria y comunitaria',
            'texto': 'Atención primaria',
            'contexto': 'fins a un 25% del de salut',
        },
        {
            'valor': '7 %',
            'unidad': 'del PIB en educación pública',
            'texto': 'Inversión en educación',
            'contexto': 'despesa en educació fins al 7% del PIB',
        },
        {
            'valor': '15 %',
            'unidad': 'de parque público y social de vivienda por municipio en 2030',
            'texto': 'Parque público de vivienda',
            'contexto': 'un 15% de parc d’habitatge social i públic en el 2030',
        },
        {
            'valor': '3 %',
            'unidad': 'del PIB destinado a I+D+i',
            'texto': 'Inversión en I+D+i',
            'contexto': 'Augmentar els recursos destinats a R+D+I fins a assolir l’objectiu d’un 3% del PIB',
        },
        {
            'valor': '35 h',
            'unidad': 'jornada laboral semanal',
            'texto': 'Reducción de la jornada laboral',
            'contexto': 'Implantar la jornada de 35 hores setmanals',
        },
        {
            'valor': '-65 %',
            'unidad': 'emisiones de gases de efecto invernadero en 2030',
            'texto': 'Reducción de emisiones',
            'contexto': 'reducció de gasos d’efecte hivernacle a Catalunya fins al 65% l’any 2030',
        },
        {
            'valor': '2 %',
            'unidad': 'del PIB en políticas de infancia y familias',
            'texto': 'Inversión en infancia y familias',
            'contexto': 'Doblar la inversió en polítiques d’infància i famílies fins a un 2% del PIB',
        },
    ],
    'cifras_medida': [],
    'plazos': [
        {
            'plazo': '2030',
            'texto': 'Garantizar un 15 % de parque de vivienda social y pública en cada municipio',
            'prueba': 'un 15% de parc d’habitatge social i públic en el 2030',
        },
        {
            'plazo': '2030',
            'texto': 'Reducir un 65 % los gases de efecto invernadero en Cataluña',
            'prueba': 'reducció de gasos d’efecte hivernacle a Catalunya fins al 65% l’any 2030',
        },
        {
            'plazo': '2040',
            'texto': 'Objetivos de la Ley y Plan de transición energética de Cataluña',
            'prueba': 'Llei de transició energètica de Catalunya i un Pla de transició energètica, amb l’objectiu d’assolir en 2040',
        },
        {
            'plazo': '2050',
            'texto': 'Reducir un 90 % las importaciones de soja y maíz',
            'prueba': 'importacions de soia i moresc el 2030 i el 90% el 2050',
        },
    ],
    'orden_plazos': ['2030', '2040', '2050'],
    'deroga': {
        'Derogar la reforma de les prestacions i subsidis de desocupació': 'Reforma de prestaciones y subsidios de desempleo',
        'Derogar la llei de desindexació de l’economia espanyola': 'Ley de desindexación de la economía española',
        'Derogar l’última reforma legal del contracte de treball a temps parcial': 'Reforma legal del contrato a tiempo parcial',
        'Derogar els aspectes més regressius de les reformes de pensions': 'Aspectos regresivos de las reformas de pensiones',
        'derogació integra de la Llei d’Estrangeria': 'Ley de Extranjería',
    },
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
