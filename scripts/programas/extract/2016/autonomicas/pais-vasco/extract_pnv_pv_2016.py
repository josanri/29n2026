"""Extrae el programa electoral de EAJ-PNV para las elecciones al Parlamento Vasco del 25 de septiembre de 2016 (232 páginas, 31 áreas).

El PDF (InDesign CS6, 7 de septiembre de 2016) resume en las páginas 5-7 sus 178 compromisos, 538 iniciativas y 1.830 actuaciones
repartidas en 31 áreas estratégicas (págs. 8-231).
Tipografía:
- Portada de área: Lato-Bold 28,8 pt blanco («1. MÁS EMPLEO…» a «31. ARTICULACIÓN…»).
- Compromiso: Lato-Bold 12 pt (#87cfc3, «COMPROMISO N.M») + Lato-Regular 10 pt.
- Iniciativa (538 en total: 527 «Iniciativa X.Y.Z» —dos con errata «IIniciativa»— y 11 «Base 1..11» en el área 31):
  encabezado en BrooklynSamuelsFour-Medi 12 pt (x < 100), título en BrooklynSamuelsFour-Ligh 11 pt (x < 165) y
  actuaciones en la columna derecha en BrooklynSamuelsThree-Lig 10 pt (x >= 165; nueva viñeta si x < 178).
- Pie de página: BrooklynSamuelsFive-Medi 8 pt en y > 800 (se descarta).

Uso: python scripts/programas/extract_pnv_pv_2016.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
from prog_lib import ejecutar, unir  # noqa: E402

AREAS = [
    (8, 13, 'Más empleo y de mayor calidad', 'empleo'),
    (14, 25, 'Industria más competitiva', 'innovacion'),
    (26, 31, 'Apoyo al emprendimiento', 'empleo'),
    (32, 39, 'Apuesta por la I+D+i (Estrategia RIS 3 Euskadi)', 'innovacion'),
    (40, 45, 'Internacionalización Euskadi - Basque Country', 'exterior'),
    (46, 51, 'Promoción del comercio local', 'innovacion'),
    (52, 59, 'Turismo y hostelería', 'innovacion'),
    (60, 71, 'Desarrollo del sector primario', 'rural'),
    (72, 77, 'Impulso de la economía social', 'empleo'),
    (78, 83, 'Gestión responsable de las finanzas públicas', 'fiscalidad'),
    (84, 89, 'Una administración abierta, transparente y eficaz', 'administracion'),
    (90, 97, 'Transporte y movilidad sostenible', 'infraestructuras'),
    (98, 101, 'Un territorio equilibrado y sostenible', 'territorio'),
    (102, 107, 'Política ambiental responsable', 'energia'),
    (108, 111, 'Infraestructuras de transporte para el desarrollo sostenible', 'infraestructuras'),
    (112, 121, 'Salud al servicio de las personas', 'sanidad'),
    (122, 131, 'Educación inclusiva, equitativa y de excelencia', 'educacion'),
    (132, 139, 'Euskera y convivencia lingüística', 'identidad'),
    (140, 147, 'Cultura', 'identidad'),
    (148, 155, 'Juventud y deporte', 'social'),
    (156, 161, 'Vivienda', 'vivienda'),
    (162, 167, 'Política familiar', 'familia'),
    (168, 175, 'Personas mayores', 'social'),
    (176, 181, 'La inmigración y el respeto a la diversidad', 'inmigracion'),
    (182, 189, 'Apoyo a las personas desfavorecidas', 'social'),
    (190, 195, 'Cooperación al desarrollo', 'exterior'),
    (196, 201, 'Igualdad de género', 'social'),
    (202, 209, 'Seguridad', 'seguridad'),
    (210, 215, 'Justicia eficaz', 'justicia'),
    (216, 223, 'Paz, convivencia y derechos humanos', 'democracia'),
    (224, 232, 'Articulación territorial y autogobierno', 'territorio'),
]


def limpiar_actuaciones(lineas_xy):
    """Agrupa líneas de la columna derecha en párrafos de viñeta («– ») usando el sangrado x0."""
    if not lineas_xy:
        return ''
    # Determinar el x mínimo de las viñetas en este bloque
    xs = [x for _, x, _ in lineas_xy]
    x_min = min(xs)
    parrafos = []
    actual = []
    for _, x, txt in lineas_xy:
        es_nueva = (x - x_min) <= 5.0 and len(xs) > 1 and (max(xs) - x_min) >= 6.0
        if es_nueva and actual:
            parrafos.append(unir(actual))
            actual = [txt]
        else:
            actual.append(txt)
    if actual:
        parrafos.append(unir(actual))
    if len(parrafos) > 1:
        return '\n\n'.join(f'– {p}' for p in parrafos if p)
    return parrafos[0] if parrafos else ''


def parse(doc):
    apartados = [{'titulo': tit, 'pagina': sp} for sp, _, tit, _ in AREAS]
    puntos = []

    for ap_idx, (sp, ep, _, _) in enumerate(AREAS, 1):
        for pno in range(sp, min(ep, len(doc)) + 1):
            page = doc[pno - 1]
            inics = []   # (y0, label)
            comps = []   # y0 of COMPROMISO headers
            tit_lines = []   # (y0, x0, txt)
            body_lines = []  # (y0, x0, txt)

            for b in page.get_text('dict')['blocks']:
                if b.get('type') != 0:
                    continue
                for l in b['lines']:
                    spans = [s for s in l['spans'] if s['text'].strip()]
                    if not spans:
                        continue
                    x0 = min(s['bbox'][0] for s in spans)
                    y0 = min(s['bbox'][1] for s in spans)
                    if y0 < 120 or y0 > 800:
                        continue
                    fn = spans[0]['font']
                    txt = ''.join(s['text'] for s in spans).replace('\xa0', ' ').strip()
                    if not txt:
                        continue
                    if 'BrooklynSamuelsFour-Medi' in fn and x0 < 120:
                        inics.append((y0, txt))
                    elif 'Lato-Bold' in fn and txt.upper().startswith('COMPROMISO'):
                        comps.append(y0)
                    elif 'BrooklynSamuelsFour-Ligh' in fn and x0 < 165:
                        tit_lines.append((y0, x0, txt))
                    elif 'BrooklynSamuelsThree-Lig' in fn and x0 >= 150:
                        body_lines.append((y0, x0, txt))

            inics.sort(key=lambda t: t[0])
            comps.sort()
            tit_lines.sort(key=lambda t: (round(t[0], 1), t[1]))
            body_lines.sort(key=lambda t: (round(t[0], 1), t[1]))

            # Si hay líneas de cuerpo antes de la primera iniciativa (y antes del primer compromiso),
            # son continuación de la última iniciativa de la página anterior.
            first_cut = min([inics[0][0] - 12] if inics else [9999])
            if comps:
                first_cut = min(first_cut, comps[0] - 5)
            carry = [bl for bl in body_lines if bl[0] < first_cut]
            if carry and puntos and puntos[-1]['apartado'] == ap_idx:
                extra = limpiar_actuaciones(carry)
                if extra:
                    puntos[-1]['texto'] = (puntos[-1]['texto'] + '\n\n' + extra).strip()

            if not inics:
                continue

            # Construir bandas verticales para cada iniciativa
            for idx, (iy, label) in enumerate(inics):
                y_start = iy - 10
                y_end = inics[idx + 1][0] - 10 if idx + 1 < len(inics) else 805
                # Cortar antes de un COMPROMISO intermedio si cae entre esta iniciativa y la siguiente
                for cy in comps:
                    if iy < cy < y_end:
                        y_end = cy - 4
                        break

                tits = [t[2] for t in tit_lines if iy <= t[0] < y_end]
                bods = [bl for bl in body_lines if y_start <= bl[0] < y_end]

                titulo = unir(tits).rstrip(' .:')
                texto = limpiar_actuaciones(bods)
                if not titulo:
                    titulo = re.sub(r'^I+niciativa', 'Iniciativa', label)
                puntos.append({
                    'apartado': ap_idx,
                    'pagina': pno,
                    'titulo': titulo,
                    'texto': texto,
                })

    assert len(puntos) == 538, f'Esperadas 538 iniciativas, obtenidas {len(puntos)}'
    return apartados, puntos


CFG = {
    'id': 'pnv',
    'partido': 'EAJ-PNV',
    'siglas': 'EAJ-PNV',
    'color': '#00833e',
    'claro': '#a6dfc0',
    'programa': 'Programa 2016–2020',
    'subtitulo': 'Programa electoral de EAJ-PNV para las elecciones al Parlamento Vasco del 25 de septiembre de 2016',
    'elecciones': 'Elecciones al Parlamento Vasco · 25 de septiembre de 2016',
    'pdf': '/programas/pnv-programa-2016-2020.pdf',
    'fuente': 'https://www.eaj-pnv.eus/es/adjuntos-documentos/18289/pdf/el-programa-de-eaj-pnv-para-las-elecciones-al-parl',
    'paginas': 232,
    'fecha': '2016-09-07',
    'unidad': 'propuesta',
    'observaciones': [
        'Recoge las 538 iniciativas (527 iniciativas numeradas y 11 bases para el nuevo estatus) repartidas en las 31 áreas estratégicas del programa de EAJ-PNV para el 25S de 2016, con sus actuaciones agrupadas dentro de cada iniciativa.',
    ],
    'presentacion': (
        'Programa electoral de EAJ-PNV para las elecciones al Parlamento Vasco del 25 de septiembre de 2016, '
        'estructurado en tres ejes (crecimiento sostenible con más y mejor empleo, desarrollo humano con más '
        'equilibrio social y una Euskadi con más autogobierno), 31 áreas estratégicas, 178 compromisos, '
        '538 iniciativas y 1.830 actuaciones.'
    ),
    'categorias': {i: cat for i, (_, _, _, cat) in enumerate(AREAS, 1)},
    'excepciones': {},
    'cifras': [
        {
            'valor': '1.000 M€',
            'unidad': 'Plan Extraordinario de Empleo 2017-2020',
            'texto': 'Plan Extraordinario de Empleo',
            'contexto': '1.000 millones de euros para el período 2017-2020',
        },
        {
            'valor': '2.400 M€',
            'unidad': 'en avales públicos para pymes vascas',
            'texto': 'Avales públicos para pymes',
            'contexto': '2.400 millones de avales públicos',
        },
        {
            'valor': '500 M€',
            'unidad': 'en investigación tecnológica industrial (2017-2020)',
            'texto': 'Inversión en Industria 4.0',
            'contexto': 'Invertir 500 millones de euros en el período 2017-2020',
        },
        {
            'valor': '40 M€',
            'unidad': 'a programas de innovación no tecnológica',
            'texto': 'Innovación no tecnológica',
            'contexto': 'Se destinarán 40 millones de euros',
        },
        {
            'valor': '80.000',
            'unidad': 'proyectos de ahorro y eficiencia energética en 4 años',
            'texto': 'Subvenciones de eficiencia energética',
            'contexto': 'financiar en cuatro años 80. 000 proyectos',
        },
        {
            'valor': '100',
            'unidad': 'proyectos tractores de investigación RIS 3',
            'texto': 'Proyectos tractores de I+D+i',
            'contexto': 'Impulsar 100 proyectos de investigación estratégicos',
        },
        {
            'valor': '55 M€/año',
            'unidad': 'para becas escolares (130.000 alumnos anuales)',
            'texto': 'Programa de becas no universitarias',
            'contexto': '55 millones de euros anuales para reforzar el programa de becas',
        },
        {
            'valor': '50.000',
            'unidad': 'personas usuarias en el sistema sociosanitario (2020)',
            'texto': 'Cobertura sociosanitaria',
            'contexto': 'dar cobertura a 50.000 personas usuarias en el horizonte 2020',
        },
        {
            'valor': '-50 %',
            'unidad': 'víctimas mortales de tráfico en 2020 respecto a 2010',
            'texto': 'Seguridad vial',
            'contexto': 'reducir un 50% el número de víctimas mortales en el año 2020',
        },
        {
            'valor': '100',
            'unidad': 'proyectos de cooperación en la Eurorregión Aquitania-Euskadi',
            'texto': 'Cooperación transfronteriza',
            'contexto': '100 Proyectos de Cooperación Transfronteriza',
        },
    ],
    'cifras_medida': [],
    'plazos': [
        {
            'plazo': '2017–2020',
            'texto': 'Plan Extraordinario de Empleo dotado con 1.000 millones de euros',
            'prueba': '1.000 millones de euros para el período 2017-2020',
        },
        {
            'plazo': '2017–2020',
            'texto': 'Invertir 500 millones de euros en investigación tecnológica industrial',
            'prueba': 'Invertir 500 millones de euros en el período 2017-2020',
        },
        {
            'plazo': '2020',
            'texto': 'Cobertura sociosanitaria para 50.000 personas usuarias en el horizonte 2020',
            'prueba': 'dar cobertura a 50.000 personas usuarias en el horizonte 2020',
        },
        {
            'plazo': '2020',
            'texto': 'Reducir un 50 % las víctimas mortales de tráfico respecto a 2010',
            'prueba': 'reducir un 50% el número de víctimas mortales en el año 2020',
        },
        {
            'plazo': '2030',
            'texto': 'Redactar la hoja de ruta «Euskadi 2030: Turismo Vasco»',
            'prueba': 'Euskadi 2030: Turismo Vasco',
        },
    ],
    'orden_plazos': ['2017–2020', '2020', '2030'],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
