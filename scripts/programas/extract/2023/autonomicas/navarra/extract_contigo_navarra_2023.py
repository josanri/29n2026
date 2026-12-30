"""Extrae el programa electoral de Contigo Navarra–Zurekin Nafarroa para las elecciones forales del 28M de 2023 (116 págs.).

Maquetación del PDF (Word / Acrobat PDFMaker, fuente RedHatDisplay):
- Página 1 portada, página 3 índice (17 áreas temáticas: 1.1 a 1.17), páginas 4–6 «INTRODUCCIÓN».
- Páginas 7 a 116: 17 bloques (`1.1` a `1.17` en `RedHatDisplay-ExtraBold` 14 pt) y subapartados (`1.1.1`… en
  `RedHatDisplay-SemiBold` 12 pt).
- Cada propuesta va numerada (`1.`, `2.`…) dentro de su subapartado en `RedHatDisplay-Light` 12 pt (x ≈ 85) con líneas
  de continuación sangradas (x ≈ 103).
- Pie de página con número en `y > 780`: fuera.

Uso: python scripts/programas/extract_contigo_navarra_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
from prog_lib import ejecutar, unir, frase_titulo

APARTADOS_TOTAL = 17


def lineas_pag(pagina):
    by_y = {}
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            if l['bbox'][1] > 780:
                continue
            y = round(l['bbox'][1] / 2) * 2
            for s in l['spans']:
                by_y.setdefault(y, []).append((s['bbox'][0], s['font'], round(s['size'], 1), s['text']))
    filas = []
    for y in sorted(by_y):
        spans = sorted(by_y[y])
        texto = ''.join(s[3] for s in spans).replace('\xa0', ' ').replace('\t', ' ').strip()
        if not texto:
            continue
        filas.append({
            'x': spans[0][0], 'y': y, 'texto': texto,
            'fuente': spans[0][1], 'tam': spans[0][2],
        })
    return filas


def extraer_presentacion(doc):
    parrafos, actual = [], []
    last_y = None
    for pno in range(4, 7):
        last_y = None
        for l in lineas_pag(doc[pno - 1]):
            if l['tam'] >= 15:
                continue
            if last_y is not None and l['y'] - last_y > 22:
                if actual:
                    parrafos.append(unir(actual))
                    actual = []
            actual.append(l['texto'])
            last_y = l['y']
        if actual:
            parrafos.append(unir(actual))
            actual = []
    return '\n\n'.join(parrafos)


def parse(doc):
    apartados = []
    puntos = []
    actual = None
    pendiente_h1 = None

    def cerrar():
        nonlocal actual
        if actual and actual['piezas']:
            txt = unir(actual['piezas'])
            if txt:
                puntos.append({
                    'apartado': actual['apartado'],
                    'pagina': actual['pagina'],
                    'piezas': [txt],
                })
        actual = None

    def flush_h1(pagina):
        nonlocal pendiente_h1
        if not pendiente_h1:
            return
        raw = unir(pendiente_h1)
        pendiente_h1 = None
        m = re.match(r'^1\.(\d{1,2})\s+(.+)$', raw)
        titulo = frase_titulo(m.group(2)) if m else frase_titulo(raw)
        cerrar()
        apartados.append({'titulo': titulo, 'pagina': pagina})

    for numero in range(7, len(doc) + 1):
        for l in lineas_pag(doc[numero - 1]):
            t, x, tam, fuente = l['texto'], l['x'], l['tam'], l['fuente']
            if tam >= 16.0:
                continue
            if tam == 14.0 and 'ExtraBold' in fuente:
                if pendiente_h1 is None:
                    pendiente_h1 = [t]
                else:
                    pendiente_h1.append(t)
                continue
            if pendiente_h1:
                flush_h1(numero)
            if not apartados:
                continue
            if 'SemiBold' in fuente or 'ExtraBold' in fuente or 'Bold' in fuente:
                if re.match(r'^1\.\d+\.\d+', t) or tam > 12.0:
                    cerrar()
                    continue
            m_num = re.match(r'^(\d{1,3})\.\s+(.+)$', t)
            if m_num and x < 98:
                cerrar()
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [m_num.group(2).strip()]}
                continue
            m_bul = re.match(r'^[•\-–]\s+(.+)$', t)
            if m_bul and actual is None:
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [m_bul.group(1).strip()]}
                continue
            if actual is not None:
                if x < 95 and re.match(r'^1\.\d+', t):
                    cerrar()
                    continue
                actual['piezas'].append(t)
        if pendiente_h1:
            flush_h1(numero)
    cerrar()
    assert len(apartados) == APARTADOS_TOTAL, f'Esperados {APARTADOS_TOTAL} apartados, hay {len(apartados)}'
    return apartados, puntos


CFG = {
    'id': 'contigo-navarra', 'partido': 'Contigo Navarra–Zurekin Nafarroa', 'siglas': 'Contigo Navarra',
    'comunidad': 'Navarra', 'color': '#e11d74', 'claro': '#f9cde0',
    'programa': 'Programa electoral Forales 2023',
    'subtitulo': 'Programa electoral de Contigo Navarra–Zurekin Nafarroa para las elecciones forales del 28 de mayo de 2023',
    'elecciones': 'Elecciones al Parlamento de Navarra · 28 de mayo de 2023',
    'pdf': '/programas/contigo-navarra-programa-2023.pdf', 'paginas': 116, 'fecha': '2023-05-09',
    'fuente': 'https://parlamentodenavarra.es/sites/default/files/contenido-estatico-archivos/Contigo%20Navarra.pdf',
    'total': 574, 'unidad': 'propuesta',
    'retoques_titulos': {'Politica': 'Política', 'navarra': 'Navarra'},
    'presentacion': '', 'presentacion_titulo': 'Introducción',
    'observaciones': [
        'Programa electoral de la coalición Contigo Navarra–Zurekin Nafarroa (Podemos, IUN-NEB, Batzarre, Independientes de Navarra, Alianza Verde y Berdeak Equo) para las elecciones forales de 2023.',
        'El PDF reinicia la numeración dentro de cada subapartado de sus 17 áreas temáticas; aquí todas las propuestas se numeran correlativamente.',
    ],
    'categorias': {
        1: 'democracia',        # 1.1 Autogobierno y Administración Pública
        2: 'identidad',         # 1.2 Convivencia y memoria democrática en Navarra
        3: 'innovacion',        # 1.3 Política económica
        4: 'empleo',            # 1.4 Empleo
        5: 'sanidad',           # 1.5 Salud
        6: 'educacion',         # 1.6 Educación, ciencia, cultura y deporte
        7: 'social',            # 1.7 Derechos sociales
        8: 'social',            # 1.8 Igualdad
        9: 'social',            # 1.9 Juventud
        10: 'inmigracion',      # 1.10 Migraciones
        11: 'identidad',        # 1.11 Política lingüística
        12: 'energia',          # 1.12 Medioambiente y políticas energéticas
        13: 'vivienda',         # 1.13 Vivienda
        14: 'infraestructuras', # 1.14 Infraestructuras y ordenación del territorio
        15: 'justicia',         # 1.15 Justicia y protección ciudadana
        16: 'rural',            # 1.16 Administración local y entorno rural
        17: 'exterior',         # 1.17 Una Navarra abierta al mundo, pacifista y solidaria
    },
    'excepciones': {},
    'cifras': [
        {'valor': '25 %', 'unidad': 'gasto en Atención Primaria',
         'texto': 'aumentar hasta un 25 % el gasto en Salud destinado a Atención Primaria',
         'contexto': 'Aumentar hasta un 25% el gasto en Salud de la Atención Primaria'},
        {'valor': '1,5 %', 'unidad': 'presupuesto para Cultura',
         'texto': 'objetivo de dotación presupuestaria del 1,5 % real para la política de Cultura',
         'contexto': 'dotación presupuestaria de la política de Cultura, en un 1,5 % real'},
        {'valor': '200 €/mes', 'unidad': 'por hijo menor de 18 años',
         'texto': 'garantizar 200 euros al mes por hijo o hija menor de 18 años',
         'contexto': 'Garantizar 200/mes por hijo/a menor de 18 años'},
        {'valor': '25 %', 'unidad': 'solares dotacionales para vivienda',
         'texto': 'permitir destinar hasta un 25 % de los solares dotacionales locales a vivienda pública',
         'contexto': 'hasta un 25% de los solares dotacionales locales'},
        {'valor': '100 M€', 'unidad': 'mínimo en vivienda',
         'texto': 'partida mínima de 100 millones de euros en la legislatura para vivienda',
         'contexto': 'un mínimo de 100 millones en la legislatura'},
        {'valor': '0 %', 'unidad': 'interés en créditos de rehabilitación',
         'texto': 'ayudas y créditos al 0 % de interés para rehabilitación, aislamiento y accesibilidad',
         'contexto': 'créditos con interés al 0% para rehabilitación'},
        {'valor': '0,7 %', 'unidad': 'presupuesto para cooperación',
         'texto': 'destinar un 0,7 % del presupuesto a proyectos de cooperación al desarrollo',
         'contexto': 'destinar un 0,7% del presupuesto para desarrollo'},
    ],
    'plazos': [
        {'prueba': 'Plan Estratégico de Cultura de Navarra 2023-2027', 'plazo': '2023–2027',
         'texto': 'Desarrollo y evaluación del Plan Estratégico de Cultura de Navarra'},
    ],
    'orden_plazos': ['2023–2027'],
    'deroga': {},
}

NOTA = (
    'El texto se extrae del PDF del programa electoral de Contigo Navarra–Zurekin Nafarroa ({pdf}; la fecha es la de '
    'creación del archivo). El documento agrupa sus propuestas numeradas en 17 áreas temáticas (1.1 a 1.17); aquí se '
    'numeran correlativamente ({n} en total). La categoría corresponde a cada área con las excepciones revisadas. '
    'Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. '
    'El número de página es el del PDF.'
)

if __name__ == '__main__':
    import fitz
    doc = fitz.open(sys.argv[1])
    CFG['presentacion'] = extraer_presentacion(doc)
    doc.close()
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
