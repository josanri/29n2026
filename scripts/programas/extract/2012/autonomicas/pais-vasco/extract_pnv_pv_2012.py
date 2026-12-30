"""Extrae el programa electoral de EAJ-PNV para las elecciones al Parlamento Vasco del 21 de octubre de 2012 (262 páginas, 31 áreas).

«Euskadi Berpiztu. Nuestro compromiso con Euskadi» (Adobe InDesign CS5, 27 de septiembre / 4 de octubre de 2012).
Estructura:
- Páginas 1-14: portada, presentación, diez ejes y sumario (pág. 13).
- Páginas 15-261: 10 apartados y 31 áreas de gobierno (cabecera de página en y < 35 con «N. TÍTULO DEL ÁREA»).
- En las áreas 1 a 30, cada propuesta es una «Iniciativa N: Título» (CenturyGothic 11 pt, #426836 / #49524c) seguida
  de sus viñetas («• ») en CenturyGothic 10 pt.
- El área 31 («Euskadi, nación europea», págs. 255-261) no usa «Iniciativa N:», sino 3 compromisos numerados en la
  página 261 (CenturyGothic 12 pt #114e1a).

Uso: python scripts/programas/extract_pnv_pv_2012.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
    (1, 17, 'Paz, derechos humanos y reconciliación', 'democracia'),
    (2, 23, 'Un nuevo modelo de seguridad ciudadana', 'seguridad'),
    (3, 35, 'Una justicia al servicio de la ciudadanía', 'justicia'),
    (4, 43, 'El empleo, nuestra prioridad', 'empleo'),
    (5, 49, 'Autónomos, pequeño comercio y economía social', 'empleo'),
    (6, 59, 'Infraestructuras para el desarrollo y el empleo', 'infraestructuras'),
    (7, 69, 'Recuperar la política industrial', 'innovacion'),
    (8, 79, 'Apoyo a emprendedores y nuevas empresas', 'empleo'),
    (9, 87, 'Innovación, llave de nuestro futuro', 'innovacion'),
    (10, 97, 'Internacionalización empresarial, una apuesta de país', 'exterior'),
    (11, 105, 'Euskadi, destino turístico', 'innovacion'),
    (12, 113, 'Proyección y cooperación de Euskadi en el mundo', 'exterior'),
    (13, 121, 'Sector primario, pilar del desarrollo sostenible', 'rural'),
    (14, 129, 'Apuesta por las energías renovables', 'energia'),
    (15, 135, 'Una política medioambiental responsable', 'energia'),
    (16, 145, 'Con las personas mayores', 'social'),
    (17, 151, 'Con las personas más desfavorecidas', 'social'),
    (18, 157, 'Con las personas sin vivienda', 'vivienda'),
    (19, 163, 'Con las personas inmigrantes', 'inmigracion'),
    (20, 169, 'Con las políticas de igualdad', 'social'),
    (21, 175, 'Con las familias', 'familia'),
    (22, 181, 'Recuperar un sistema sanitario de prestigio y calidad', 'sanidad'),
    (23, 191, 'La excelencia, motor del sistema educativo', 'educacion'),
    (24, 203, 'Una cultura vasca abierta y plural', 'identidad'),
    (25, 211, 'Nuestra apuesta por la juventud', 'social'),
    (26, 219, 'El deporte, actividad física y desarrollo personal', 'identidad'),
    (27, 227, 'Una política lingüística para la convivencia', 'identidad'),
    (28, 237, 'Una administración eficaz', 'administracion'),
    (29, 247, 'Una Euskadi participativa', 'democracia'),
    (30, 251, 'Articulación territorial al servicio de la ciudadanía', 'territorio'),
    (31, 255, 'Euskadi, nación europea', 'territorio'),
]


def formatear_parrafos(lineas):
    """Agrupa líneas de cuerpo en párrafos, separando cada viñeta «•» con «– »."""
    parrafos = []
    actual = []
    for txt in lineas:
        t = txt.strip()
        if not t:
            continue
        if t.startswith('•'):
            if actual:
                parrafos.append(unir(actual))
            actual = [t.lstrip('•').strip()]
        else:
            actual.append(t)
    if actual:
        parrafos.append(unir(actual))
    if len(parrafos) > 1:
        return '\n\n'.join(f'– {p.strip()}' for p in parrafos if p.strip())
    return parrafos[0].strip() if parrafos else ''


def parse(doc):
    apartados = [{'titulo': tit, 'pagina': pag} for _, pag, tit, _ in AREAS]
    puntos = []

    area_actual = 1
    actual = None
    en_titulo = False

    for pno in range(18, 255):
        page = doc[pno - 1]
        lines = []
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
                col = spans[0]['color']
                fn = spans[0]['font']
                txt = ''.join(s['text'] for s in spans).replace('\xa0', ' ').strip()
                if not txt:
                    continue
                if y0 < 35:
                    m = re.search(r'(\d{1,2})\.\s+([A-ZÁÉÍÓÚÑ][^0-9]{3,})$', txt)
                    if m:
                        area_actual = int(m.group(1))
                    continue
                if y0 < 55 or y0 > 800:
                    continue
                lines.append((y0, x0, sz, col, fn, txt))

        lines.sort(key=lambda r: (round(r[0], 1), r[1]))

        # Saltar páginas de «NUESTROS PRINCIPIOS:» (barra lateral en x=43 y cuerpo en x>=190)
        if any(r[5].upper().startswith('NUESTROS PRINCIPIOS') or r[5].upper() == 'PRINCIPIOS:' for r in lines):
            if actual:
                puntos.append(actual)
                actual = None
                en_titulo = False
            continue

        for y0, x0, sz, col, fn, txt in lines:
            # Compromiso header: corta la iniciativa anterior
            if re.match(r'^Compromiso\s+\d+', txt, re.I) and sz >= 11.5:
                if actual:
                    puntos.append(actual)
                    actual = None
                    en_titulo = False
                continue

            # Nueva iniciativa
            m = re.match(r'^Iniciativa\s+\d+\s*[:.]\s*(.*)$', txt, re.I)
            if m and sz >= 10.5 and col in (0x426836, 0x49524C, 0x114E1A, 0x000000) and x0 < 120:
                if actual:
                    puntos.append(actual)
                actual = {
                    'apartado': area_actual,
                    'pagina': pno,
                    'titulo_piezas': [m.group(1).strip()] if m.group(1).strip() else [],
                    'cuerpo_piezas': [],
                }
                en_titulo = True
                continue

            if actual is None:
                continue

            # Continuación del título de la iniciativa (mismo tamaño ~11 pt, x < 120, sin viñeta)
            if en_titulo and sz >= 10.6 and x0 < 120 and not txt.startswith('•'):
                actual['titulo_piezas'].append(txt)
            else:
                en_titulo = False
                # Ignorar títulos de Compromiso en mayúsculas que aparezcan antes de la primera iniciativa
                if sz >= 12.5 and txt.isupper():
                    continue
                actual['cuerpo_piezas'].append(txt)

    if actual:
        puntos.append(actual)

    # Área 31: los 3 compromisos numerados en la página 261
    p261_lines = []
    for b in doc[260].get_text('dict')['blocks']:
        if b.get('type') != 0:
            continue
        for l in b['lines']:
            spans = [s for s in l['spans'] if s['text'].strip()]
            if not spans:
                continue
            y0 = min(s['bbox'][1] for s in spans)
            x0 = min(s['bbox'][0] for s in spans)
            sz = max(s['size'] for s in spans)
            col = spans[0]['color']
            txt = ''.join(s['text'] for s in spans).replace('\xa0', ' ').strip()
            if 340 <= y0 <= 795:
                p261_lines.append((y0, x0, sz, col, txt))
    p261_lines.sort(key=lambda r: (round(r[0], 1), r[1]))

    comp_actual = None
    en_tit31 = False
    for y0, x0, sz, col, txt in p261_lines:
        m = re.match(r'^(\d+)\.\s+(.*)$', txt)
        if m and sz >= 11.5 and col == 0x114E1A:
            if comp_actual:
                puntos.append(comp_actual)
            t = m.group(2).strip().replace('Lasalida', 'La salida').replace('Laconsolidación', 'La consolidación')
            comp_actual = {'apartado': 31, 'pagina': 261, 'titulo_piezas': [t], 'cuerpo_piezas': []}
            en_tit31 = True
            continue
        if comp_actual is None:
            continue
        if en_tit31 and sz >= 11.5 and col == 0x114E1A:
            comp_actual['titulo_piezas'].append(txt)
        else:
            en_tit31 = False
            comp_actual['cuerpo_piezas'].append(txt)
    if comp_actual:
        puntos.append(comp_actual)

    # Convertir piezas a {apartado, pagina, titulo, texto}
    salida = []
    for p in puntos:
        titulo = unir(p['titulo_piezas']).strip().rstrip(' .:')
        texto = formatear_parrafos(p['cuerpo_piezas']).strip()
        salida.append({
            'apartado': p['apartado'],
            'pagina': p['pagina'],
            'titulo': titulo,
            'texto': texto,
        })

    return apartados, salida


CFG = {
    'id': 'pnv',
    'partido': 'EAJ-PNV',
    'siglas': 'EAJ-PNV',
    'color': '#00833e',
    'claro': '#a6dfc0',
    'programa': 'Euskadi Berpiztu',
    'subtitulo': 'Programa electoral de EAJ-PNV para las elecciones al Parlamento Vasco del 21 de octubre de 2012 (Nuestro compromiso con Euskadi)',
    'elecciones': 'Elecciones al Parlamento Vasco · 21 de octubre de 2012',
    'pdf': '/programas/pnv-euskadi-berpiztu-2012.pdf',
    'fuente': 'https://www.eaj-pnv.eus/es/adjuntos-documentos/14391/pdf/programa-electoral-parlamento-vasco-2012-compromis',
    'paginas': 262,
    'fecha': '2012-10-04',
    'unidad': 'propuesta',
    'observaciones': [
        'Recoge las iniciativas numeradas de las áreas 1 a 30 y los 3 compromisos finales del área 31 («Euskadi, nación europea») del programa «Euskadi Berpiztu» de EAJ-PNV para el 21O de 2012.',
    ],
    'presentacion': (
        'Presentamos el compromiso de EAJ-PNV para sacar Euskadi adelante. La sociedad vasca necesita recuperar el '
        'tiempo perdido. Porque creemos en Euskadi, presentamos un programa de gobierno participativo, comprometido, '
        'realista y con prioridades claras: 171 compromisos y 607 iniciativas agrupadas en 31 áreas de gobierno, '
        'articuladas en torno al empleo y la actividad económica, la defensa de los servicios públicos (sanidad, '
        'educación y servicios sociales) y la proyección económica y cultural de Euskadi en el mundo.'
    ),
    'categorias': {num: cat for num, _, _, cat in AREAS},
    'excepciones': {},
    'cifras': [
        {
            'valor': '30 %',
            'unidad': 'subvención de costes en contratos en prácticas para menores de 30 años',
            'texto': 'Plan de Empleo Juvenil',
            'contexto': 'subvención del 30% de los costes derivados de los mismos',
        },
        {
            'valor': '0,7 %',
            'unidad': 'del presupuesto del Gobierno Vasco a cooperación al desarrollo',
            'texto': 'Cooperación al desarrollo',
            'contexto': 'alcanzar el 0,7% del presupuesto disponible del Gobierno vasco',
        },
        {
            'valor': '30 %',
            'unidad': 'máximo de renta sobre ingresos en alquiler joven (20-30 años)',
            'texto': 'Emancipación juvenil en alquiler',
            'contexto': 'rentas mensuales no superiores 30 % de los ingresos',
        },
        {
            'valor': '50.000',
            'unidad': 'viviendas rehabilitadas en cuatro años',
            'texto': 'Rehabilitación de viviendas',
            'contexto': 'rehabilitación de 50.000 viviendas en los próximos cuatro años',
        },
    ],
    'cifras_medida': [],
    'plazos': [
        {
            'plazo': '2015',
            'texto': 'Someter a refrendo popular el nuevo estatus político de Euskadi',
            'prueba': 'el año 2015- será sometido a refrendo popular',
        },
        {
            'plazo': '2013–2016',
            'texto': 'Plan Interinstitucional de Inclusión Social',
            'prueba': 'Plan Interinstitucional de Inclusión Social 2013-2016',
        },
        {
            'plazo': '2013–2017',
            'texto': 'Plan Estratégico Sociosanitario orientado a personas mayores',
            'prueba': 'Plan Estratégico Sociosanitario 2013-2017',
        },
        {
            'plazo': '2013–2018',
            'texto': 'Plan de Suelos Contaminados del País Vasco',
            'prueba': 'Plan de Suelos Contaminados del País Vasco 2013-2018',
        },
        {
            'plazo': '2013–2020',
            'texto': 'Plan Director del Transporte Sostenible',
            'prueba': 'Plan Director del Transporte Sostenible para el periodo 2013-2020',
        },
        {
            'plazo': '2025',
            'texto': 'Proceso participativo Euskadi 2025 para definir los retos estratégicos',
            'prueba': 'retos para Euskadi en el horizonte del 2025',
        },
    ],
    'orden_plazos': ['2015', '2013–2016', '2013–2017', '2013–2018', '2013–2020', '2025'],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
