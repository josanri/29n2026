"""Extrae el programa de Ciutadans (C's) Barcelona para las elecciones municipales del 24 de mayo de 2015 (24 páginas).

Maquetación del PDF (Adobe InDesign CS6, fuente Ciutadella, pliegos de 4 columnas, w = 1190,6 pt):
- Página 1 portada («Barcelona · Programa electoral Municipals 2015»); página 2 lema («Produir canvis per guanyar el futur»);
  página 3 presentación en 3 columnas («Barcelona»).
- Páginas 4 a 23 cuerpo del programa en catalán (12 bloques numerados `1.` a `12.` en `Ciutadella-Bold`/`SemiBold` 18 pt,
  y 67 subapartados numerados `1.1`..`12.4` en `Ciutadella-SemiBold` 16 pt).
- Cuerpo en `Ciutadella-Regular` 11 pt, interlineado 13 pt, separación entre párrafos ≥ 18 pt.
- Los textos decorativos grandes (≥ 30 pt) en las páginas de apertura de bloque son lemas de portada de bloque.
- Página 24 contraportada.

Criterio de unidad (programa en prosa por apartados, como PACMA):
- Cada bloque de primer nivel (1..12) es un bloque.
- Cada subapartado numerado (1.1..12.4), cada bloque sin subapartados (3 y 10) y el texto propio de cabecera de los
  bloques que presentan propuestas antes de su primer subapartado es una propuesta.

Uso: python scripts/programas/extract_cs_barcelona_2015.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

APARTADOS_TOTAL = 12


def columna(x):
    if x < 260:
        return 0
    if x < 595:
        return 1
    if x < 855:
        return 2
    return 3


def lineas_pliego(pagina):
    """Devuelve las líneas de un pliego ordenadas por columna (0..3) y luego por y."""
    items = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = sorted(l['spans'], key=lambda s: s['bbox'][0])
            texto = ''.join(s['text'] for s in spans).replace('\xa0', ' ').strip()
            if not texto:
                continue
            sp = spans[0]
            x, y = l['bbox'][0], l['bbox'][1]
            items.append({
                'col': columna(x), 'x': x, 'y': y, 'texto': texto,
                'fuente': sp['font'], 'tam': round(sp['size'], 1),
            })
    items.sort(key=lambda r: (r['col'], round(r['y'], 1), r['x']))
    return items


def extraer_presentacion(doc):
    parrafos = []
    actual = []
    last_col, last_y = None, None
    for l in lineas_pliego(doc[2]):  # página 3
        if l['tam'] >= 20:
            continue
        if last_col is not None and l['col'] == last_col and l['y'] - last_y > 16:
            if actual:
                parrafos.append(unir(actual))
                actual = []
        actual.append(l['texto'])
        last_col, last_y = l['col'], l['y']
    if actual:
        parrafos.append(unir(actual))
    return '\n\n'.join(parrafos)


def unir_parrafos(parrafos):
    return '\n\n'.join(unir(p) for p in parrafos if p)


def parse(doc):
    apartados = []
    puntos = []
    actual = None  # {'apartado', 'pagina', 'titulo', 'parrafos': [[lineas]]}
    last_col, last_y = None, None
    pendiente_h1 = None
    pendiente_h2 = None

    def cerrar_punto():
        nonlocal actual
        if actual and any(actual['parrafos']):
            texto = unir_parrafos(actual['parrafos'])
            if texto:
                puntos.append({
                    'apartado': actual['apartado'],
                    'pagina': actual['pagina'],
                    'titulo': actual['titulo'],
                    'texto': texto,
                })
        actual = None

    def flush_h1(pagina):
        nonlocal pendiente_h1, actual
        if not pendiente_h1:
            return
        raw = unir(pendiente_h1)
        pendiente_h1 = None
        m = re.match(r'^(\d{1,2})\.?\s+(.+)$', raw)
        titulo = frase_titulo(m.group(2)) if m else frase_titulo(raw)
        cerrar_punto()
        apartados.append({'titulo': titulo, 'pagina': pagina})
        actual = {'apartado': len(apartados), 'pagina': pagina, 'titulo': titulo, 'parrafos': []}

    def flush_h2(pagina):
        nonlocal pendiente_h2, actual
        if not pendiente_h2:
            return
        raw = unir(pendiente_h2)
        pendiente_h2 = None
        m = re.match(r'^(\d{1,2}\.\d{1,2})\.?\s+(.+)$', raw)
        titulo = frase_titulo(m.group(2)) if m else frase_titulo(raw)
        cerrar_punto()
        actual = {'apartado': len(apartados), 'pagina': pagina, 'titulo': titulo, 'parrafos': []}

    for numero in range(4, 24):
        last_col, last_y = None, None
        for l in lineas_pliego(doc[numero - 1]):
            tam, col, y, t = l['tam'], l['col'], l['y'], l['texto']
            if tam >= 25:
                continue
            if tam == 18.0:
                if pendiente_h2:
                    flush_h2(numero)
                if pendiente_h1 is None:
                    pendiente_h1 = [t]
                else:
                    pendiente_h1.append(t)
                last_col, last_y = col, y
                continue
            if pendiente_h1:
                flush_h1(numero)
            if tam == 16.0:
                if pendiente_h2 is None:
                    pendiente_h2 = [t]
                else:
                    pendiente_h2.append(t)
                last_col, last_y = col, y
                continue
            if pendiente_h2:
                flush_h2(numero)
            if actual is None:
                continue
            # Cuerpo normal (11 pt)
            nuevo_p = (
                not actual['parrafos']
                or (last_col == col and last_y is not None and y - last_y > 16)
            )
            if nuevo_p:
                actual['parrafos'].append([t])
            else:
                actual['parrafos'][-1].append(t)
            last_col, last_y = col, y
        if pendiente_h1:
            flush_h1(numero)
        if pendiente_h2:
            flush_h2(numero)
    cerrar_punto()
    assert len(apartados) == APARTADOS_TOTAL, f'Esperados {APARTADOS_TOTAL} apartados, hay {len(apartados)}'
    return apartados, puntos


CFG = {
    'id': 'cs-barcelona', 'partido': 'Ciutadans Barcelona', 'siglas': 'Cs Barcelona',
    'comunidad': 'Cataluña', 'color': '#f48f1d', 'claro': '#fce3c6',
    'programa': 'Produir canvis per guanyar el futur',
    'subtitulo': 'Programa electoral de Ciutadans (C’s) Barcelona per a les eleccions municipals del 24 de maig de 2015',
    'elecciones': 'Elecciones municipales · 24 de mayo de 2015',
    'pdf': '/programas/cs-barcelona-municipals-2015.pdf', 'paginas': 24, 'fecha': '2015-05-18',
    'fuente': 'https://barcelona.ciudadanos-cs.org/wp-content/uploads/sites/4/2015/05/CS-Programa-Barcelona_CAT.pdf',
    'unidad': 'propuesta', 'total': 77,
    'presentacion': '', 'presentacion_titulo': 'Barcelona',
    'observaciones': [
        'Programa de la candidatura de Ciutadans (C’s) al Ayuntamiento de Barcelona para las elecciones municipales de 2015, en catalán.',
        'El documento está redactado en prosa por apartados numerados (12 bloques y 67 subapartados) sin numerar las medidas; aquí cada subapartado numerado y cada bloque con texto propio cuenta como una propuesta.',
    ],
    'categorias': {
        1: 'democracia',        # 1. Nueva gobernanza democrática
        2: 'social',            # 2. La nostra prioritat, les persones
        3: 'inmigracion',       # 3. Immigració
        4: 'empleo',            # 4. Barcelona, la capital de les oportunitats i l’ocupació
        5: 'infraestructuras',  # 5. Urbanisme
        6: 'seguridad',         # 6. Seguretat, civisme i convivència
        7: 'energia',           # 7. Medi ambient
        8: 'infraestructuras',  # 8. Per una mobilitat eficient
        9: 'identidad',         # 9. Cultura
        10: 'identidad',        # 10. Barcelona ciutat esportiva
        11: 'administracion',   # 11. La gestió econòmica municipal
        12: 'territorio',       # 12. Ajuntaments lleials a la Constitució
    },
    'excepciones': {
        'vivienda': [5, 38],
        'sanidad': [8, 17, 18],
        'familia': [9],
        'empleo': [11],
        'innovacion': [24, 25, 30],
        'seguridad': [26, 31],
        'democracia': [27],
        'energia': [32, 43],
        'emergencias': [41, 42],
        'fiscalidad': [71],
        'justicia': [75],
        'identidad': [76, 77],
    },
    'cifras': [
        {
            'valor': '2', 'unidad': 'legislaturas',
            'texto': 'limitar el mandato de los alcaldes a dos legislaturas',
            'contexto': 'Limitar el mandat dels alcaldes a dues legislatures',
        },
        {
            'valor': '5', 'unidad': 'años de incompatibilidad',
            'texto': 'cinco años de incompatibilidad para altos cargos con empresas muy contratadas por el Ayuntamiento',
            'contexto': 'durant els cinc anys posteriors al seu cessament',
        },
        {
            'valor': '30 %', 'unidad': 'máximo de ingresos en alquiler social',
            'texto': 'alquiler social que no supere el 30 % de los ingresos de las familias afectadas',
            'contexto': 'no superi el 30 per cent dels seus ingressos',
        },
        {
            'valor': '2 %', 'unidad': 'cuota de reserva para discapacidad',
            'texto': 'exigir en concursos públicos la cuota legal de reserva del 2 % de personas con discapacidad',
            'contexto': 'quota legal de reserva del 2per cent',
        },
        {
            'valor': '2', 'unidad': 'años de bonificación fiscal',
            'texto': 'bonificaciones fiscales municipales durante los dos primeros años de actividad para emprendedores y pymes',
            'contexto': 'bonificacions fiscals municipals durant els dos primers anys',
        },
        {
            'valor': '18', 'unidad': 'meses de ayuda a cuotas de autónomos',
            'texto': 'facilitar a los emprendedores el pago de las cuotas de autónomos durante los primeros 18 meses',
            'contexto': 'durant els primers divuit mesos',
        },
        {
            'valor': '80 %', 'unidad': 'gestión de la tasa turística',
            'texto': 'reclamar para Barcelona la gestión del 80 % de la tasa turística para los barrios afectados',
            'contexto': 'gestió del 80 per cent de la taxa turística',
        },
        {
            'valor': '4,5', 'unidad': 'agentes por 1.000 habitantes',
            'texto': 'alcanzar una ratio conjunta de 4,5 agentes de policía por cada 1.000 habitantes',
            'contexto': '4,5 agents per cada 1.000 habitants',
        },
        {
            'valor': '10 %', 'unidad': 'rebaja del recargo del IBI',
            'texto': 'reducir en un 10 % el recargo municipal «TM» aplicado sobre la base liquidable del IBI',
            'contexto': 'Reduir en un 10 per cent el percentatge del recàrrec',
        },
    ],
    'plazos': [
        {
            'prueba': 'posada en servei del tram central de la Línia 9 de metro durant la legislatura',
            'plazo': 'Esta legislatura',
            'texto': 'Puesta en servicio del tramo central de la Línea 9 de metro',
        },
    ],
    'orden_plazos': ['Esta legislatura'],
    'deroga': {},
}

NOTA = (
    'El texto se extrae del PDF del programa electoral de Ciutadans (C’s) Barcelona ({pdf}; la fecha es la de creación '
    'del archivo), redactado en catalán. El programa está estructurado en prosa en 12 bloques y 67 subapartados '
    'numerados sin medidas numeradas: aquí cada subapartado y cada bloque con texto propio constituye una propuesta '
    '({n} en total). La categoría es la de cada propuesta, leída una a una. Los colectivos, las palancas y los '
    'territorios se detectan con palabras clave, por eso son una aproximación. El número de página es el del pliego del PDF.'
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
