"""Extrae el programa electoral de EAJ-PNV para las elecciones al Parlamento Vasco de 2020 (428 páginas, 30 áreas).

Maquetación del PDF (InDesign):
- Páginas 1-33: portada, índice (pág. 3) e introducción («Sarrera», ejes y retos).
- Páginas 34-428: 30 áreas de actuación (`1. EMPLEO` a `30. AUTOGOBIERNO`).
- Dentro de cada área, las páginas de «COMPROMISOS E INICIATIVAS» numeran cada iniciativa con un número grande (`01`, `02`, `03`...) en `Knockout` (`sz >= 22`, `x0 < 85`), acompañado a su derecha (`x0 >= 85`) por el texto de la iniciativa en `HelveticaNeueLTStd` (`10-11 pt`).
- Las iniciativas se ordenan visualmente por su coordenada `y0` y se emparejan por proximidad vertical con su bloque de texto.

Uso: python scripts/programas/extract_pnv_pais_vasco_2020.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import json
import re
import sys
from prog_lib import ejecutar, unir

AREAS = [
    (34, 49, 'Empleo', 'empleo'),
    (50, 71, 'Industria e internacionalización', 'innovacion'),
    (72, 87, 'Innovación y emprendimiento', 'innovacion'),
    (88, 95, 'Transporte y movilidad sostenible', 'infraestructuras'),
    (96, 105, 'Alimentación, sector forestal y desarrollo rural', 'rural'),
    (106, 113, 'Turismo', 'innovacion'),
    (114, 129, 'Comercio y hostelería / Consumo', 'innovacion'),
    (130, 141, 'Educación', 'educacion'),
    (142, 161, 'Formación profesional', 'educacion'),
    (162, 173, 'Universidades e investigación', 'educacion'),
    (174, 191, 'Salud', 'sanidad'),
    (192, 211, 'Inclusión social / Servicios sociales', 'social'),
    (212, 225, 'Vivienda', 'vivienda'),
    (226, 249, 'Juventud / Deporte', 'social'),
    (250, 257, 'Igualdad de género', 'social'),
    (258, 271, 'Mayores', 'social'),
    (272, 283, 'Familias e infancia', 'familia'),
    (284, 307, 'Cultura / Euskera', 'identidad'),
    (308, 327, 'Seguridad / Justicia', 'seguridad'),
    (328, 339, 'Convivencia y derechos humanos', 'democracia'),
    (340, 347, 'Inmigración / Diversidad', 'inmigracion'),
    (348, 355, 'Cooperación al desarrollo', 'exterior'),
    (356, 363, 'Estrategia energética', 'energia'),
    (364, 371, 'Acción por el clima', 'energia'),
    (372, 379, 'Estrategia ambiental / Biodiversidad', 'energia'),
    (380, 387, 'Economía circular', 'energia'),
    (388, 395, 'Eurorregión vasca', 'exterior'),
    (396, 405, 'Euskadi-Basque Country', 'exterior'),
    (406, 419, 'Gestión transparente y responsable', 'administracion'),
    (420, 428, 'Autogobierno', 'territorio'),
]


def parse(doc):
    apartados = [{'titulo': tit, 'pagina': sp} for sp, _, tit, _ in AREAS]
    puntos = []

    for ap_idx, (sp, ep, tit, _) in enumerate(AREAS, 1):
        for pno in range(sp, min(ep, len(doc)) + 1):
            page = doc[pno - 1]
            # Collect Knockout initiative numbers and right-column text blocks
            nums = []
            text_blocks = []
            for b in page.get_text('dict')['blocks']:
                if b['type'] != 0:
                    continue
                bx0, by0, bx1, by1 = b['bbox']
                if by0 > 795:
                    continue
                b_lines = []
                is_num = False
                num_val = None
                for l in b['lines']:
                    spans = [s for s in l['spans'] if s['text'].strip()]
                    if not spans:
                        continue
                    sz = max(round(s['size'], 1) for s in spans)
                    fn = spans[0]['font']
                    txt = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
                    if not txt:
                        continue
                    if 'Knockout' in fn and sz >= 20.0 and bx0 < 85.0 and re.match(r'^\d{1,2}$', txt):
                        is_num = True
                        num_val = int(txt)
                    elif bx0 >= 82.0 and 8.5 <= sz <= 12.0:
                        b_lines.append((l['bbox'][1], txt))
                if is_num:
                    nums.append(((by0 + by1) / 2.0, by0, num_val))
                elif b_lines:
                    b_lines.sort(key=lambda t: t[0])
                    text_blocks.append(((by0 + by1) / 2.0, by0, by1, [t[1] for t in b_lines]))

            if not nums:
                continue

            nums.sort(key=lambda t: t[0])
            buckets = [[] for _ in nums]
            for mid_y, by0, by1, blines in text_blocks:
                # Skip top commitment headers above the first initiative band
                if by1 < nums[0][1] - 45.0:
                    continue
                # Assign block to the initiative number whose center is closest vertically
                best_i = min(range(len(nums)), key=lambda idx: abs(nums[idx][0] - mid_y))
                buckets[best_i].append((by0, blines))

            for bucket in buckets:
                if not bucket:
                    continue
                bucket.sort(key=lambda t: t[0])
                piezas = [line for _, blines in bucket for line in blines]
                completo = unir(piezas)
                if len(completo) >= 20:
                    puntos.append({
                        'apartado': ap_idx,
                        'pagina': pno,
                        'piezas': piezas,
                    })

    return apartados, puntos


CFG = {
    'id': 'pnv',
    'partido': 'Euzko Alderdi Jeltzalea - Partido Nacionalista Vasco',
    'siglas': 'EAJ-PNV',
    'color': '#008d3c',
    'claro': '#a9dbbc',
    'comunidad': 'País Vasco',
    'programa': 'Programa 2020-2024',
    'subtitulo': 'Euskadi, un país abierto al mundo (12J)',
    'elecciones': 'Elecciones al Parlamento Vasco (12 de julio de 2020)',
    'pdf': '/2020/autonomicas/pais-vasco/programas/pnv-programa-pais-vasco-2020.pdf',
    'fuente': 'https://www.eaj-pnv.eus/adjuntos/pnvDocumentos/19724_archivo.pdf',
    'paginas': 428,
    'fecha': '2020-07-02',
    'unidad': 'iniciativa',
    'presentacion': '',
    'presentacion_titulo': 'Sarrera · Euskadi, un país abierto al mundo',
    'observaciones': [
        'Programa electoral completo de EAJ-PNV para las elecciones al Parlamento Vasco del 12 de julio de 2020 (428 páginas, 30 áreas de actuación).',
        'Cada iniciativa numerada («01», «02»...) dentro de los apartados «Compromisos e iniciativas» cuenta como una propuesta; la introducción («Sarrera», páginas 4 a 33) y las páginas de balance no se cuentan.',
    ],
    'categorias': {i: cat for i, (_, _, _, cat) in enumerate(AREAS, 1)},
    'excepciones': {},
    'retoques_titulos': {},
    'cifras': [
        {
            'valor': '150.000',
            'unidad': 'empleos',
            'texto': 'Facilitar la creación de 150.000 nuevos empleos en la legislatura',
            'contexto': 'creación de 150.000 nuevos empleos en la legislatura',
        },
        {
            'valor': '30.000',
            'unidad': 'jóvenes (150 M€)',
            'texto': 'Plan de choque con 150 millones de euros para dar una primera experiencia laboral a 30.000 jóvenes',
            'contexto': 'primera experiencia laboral a 30.000 jóvenes',
        },
        {
            'valor': '140 M€',
            'unidad': 'empleo local',
            'texto': 'Destinar 140 millones de euros a planes locales y comarcales de empleo',
            'contexto': 'Destinar 140 millones de euros a Planes locales y comarcales de empleo',
        },
        {
            'valor': '4.000',
            'unidad': 'empresas',
            'texto': 'Crear 4.000 nuevas empresas y 5.500 nuevos empleos a través de Lanbide',
            'contexto': 'crear, a través de Lanbide, 4.000 nuevas empresas y 5.500 nuevos empleos',
        },
        {
            'valor': '20 M€',
            'unidad': 'economía social',
            'texto': 'Destinar más de 20 millones de euros a promover empresas de economía social',
            'contexto': 'destinarán más de 20 millones de euros para la promoción',
        },
        {
            'valor': '3.500',
            'unidad': 'viviendas',
            'texto': 'Fomentar la construcción pública de 3.500 nuevas viviendas en alquiler en 2020-2024',
            'contexto': 'construcción pública de 3.500 nuevas viviendas en régimen de alquiler',
        },
        {
            'valor': '100%',
            'unidad': 'energía renovable',
            'texto': 'Garantizar que el 100 % de la electricidad contratada por el Gobierno Vasco sea renovable',
            'contexto': 'generada al 100% por fuentes renovables',
        },
    ],
    'plazos': [
        {
            'plazo': '2020-2024',
            'texto': 'Construcción pública de 3.500 nuevas viviendas en alquiler',
            'prueba': '3.500 nuevas viviendas en régimen de alquiler en el período 2020- 2024',
        },
        {
            'plazo': '2030',
            'texto': 'Aprobar y desplegar el Plan de Ciencia, Tecnología e Innovación (PCTI 2030)',
            'prueba': 'Plan de Ciencia, Tecnología e Innovación-PCTI 2030',
        },
    ],
    'orden_plazos': ['2020-2024', '2030'],
    'deroga': {},
}

NOTA = (
    'El texto se extrae del PDF oficial de EAJ-PNV para las elecciones al Parlamento Vasco de 2020 ({pdf}). '
    'Las 30 áreas de actuación del índice (páginas 34 a 428) forman los bloques y cada iniciativa numerada («01», «02»...) '
    'dentro de «Compromisos e iniciativas» cuenta como una propuesta ({n} en total); la introducción (páginas 4 a 33) y los balances no se cuentan. '
    'La categoría es la del bloque. Los colectivos, las palancas y los territorios se detectan con palabras clave. '
    'El número de página es el del PDF.'
)

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA.replace('{pdf}', CFG['pdf']).replace('{n}', str(len(datos['medidas'])))
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
