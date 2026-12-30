"""Extrae el programa de Convergència i Unió (CiU) para las generales del 14 de marzo de 2004 (390 páginas).

El PDF (Word convertido a PDF, archivado por la Biblioteca de la Generalitat Valenciana) tiene:
- Páginas 1 a 14: portada del archivo GVA, portadilla e índice.
- Páginas 15 a 18: capítulo I («Introducción: el papel de CiU en Madrid», pasa a `presentacion`).
- Páginas 19 a 389: 11 capítulos temáticos (II a XII). Las propuestas aparecen en listas con viñeta («-», «•» o
  símbolos de Wingdings como «Ø», «ü», «§», «þ»). Las subviñetas más sangradas se integran en su medida padre.
- Página 390: contraportada de la Biblioteca GVA. Fuera.

Uso: python scripts/programas/extract_ciu_2004.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
from prog_lib import ejecutar, unir

# (pagina_inicio, pagina_fin_incl, titulo, categoria_base)
BLOQUES = [
    (19, 50, 'Un modelo de Estado más democrático, más plural y más respetuoso con las realidades nacionales', 'territorio'),
    (51, 149, 'Nuestra prioridad: el bienestar de las personas', 'social'),
    (150, 171, 'Más empleo y de mayor calidad', 'empleo'),
    (172, 246, 'Progreso y crecimiento económico', 'innovacion'),
    (247, 283, 'La nueva sociedad del conocimiento', 'innovacion'),
    (284, 301, 'Infraestructuras', 'infraestructuras'),
    (302, 309, 'Inmigración', 'inmigracion'),
    (310, 321, 'Políticas de medio ambiente y desarrollo sostenible', 'energia'),
    (322, 336, 'La diversidad cultural y lingüística', 'identidad'),
    (337, 369, 'Una Administración más eficiente y al servicio de las personas', 'administracion'),
    (370, 389, 'Nuestra relación con Europa y el mundo', 'exterior'),
]

VINETA_RE = re.compile(r'^(?:[-–—•·]|Ø|ü|§|þ|\uf0d8|\uf0fc|\uf0a7|\uf0fe|\uf0b7)\s*')

# Reglas de categoría por subsección dentro de bloques mixtos (II, IV, V, X, XI).
SECCION_CAT = [
    ('sanidad', 'sanidad'), ('salud', 'sanidad'), ('dependencia', 'social'), ('pensiones', 'social'),
    ('familia', 'familia'), ('infancia', 'familia'), ('vivienda', 'vivienda'), ('educación', 'educacion'),
    ('universidad', 'educacion'), ('investigación', 'innovacion'), ('seguridad ciudadana', 'seguridad'),
    ('seguridad vial', 'infraestructuras'), ('policial', 'seguridad'), ('terrorismo', 'seguridad'),
    ('justicia', 'justicia'), ('penitenciario', 'justicia'), ('reforma fiscal', 'fiscalidad'),
    ('estabilidad presupuestaria', 'fiscalidad'), ('hacienda', 'fiscalidad'), ('agrario', 'rural'),
    ('agricultura', 'rural'), ('pesca', 'rural'), ('energía', 'energia'), ('agua', 'infraestructuras'),
    ('defensa', 'defensa'), ('seguridad y defensa', 'defensa'), ('deporte', 'identidad'),
    ('juventud', 'social'), ('mayores', 'social'), ('discapacidad', 'social'), ('mujer', 'social'),
    ('administración local', 'administracion'), ('financiación local', 'fiscalidad'),
]


def filas_visuales(pagina):
    """Agrupa los spans de una página en líneas visuales (el texto justificado a veces separa cada palabra)."""
    brutas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                if not s['text'].strip():
                    continue
                brutas.append((s['bbox'][1], s['bbox'][0], s['font'], round(s['size'], 1), s['text']))
    brutas.sort(key=lambda r: (round(r[0] / 3), r[1]))
    lineas = []
    for y, x, fn, sz, txt in brutas:
        if lineas and abs(y - lineas[-1]['y']) < 3.5:
            lineas[-1]['spans'].append((x, fn, sz, txt))
        else:
            lineas.append({'y': y, 'x': x, 'spans': [(x, fn, sz, txt)]})
    resultado = []
    for ln in lineas:
        ln['spans'].sort(key=lambda r: r[0])
        s0 = ln['spans'][0]
        # Unir spans en la misma línea sin meter espacio antes de signos de puntuación.
        partes = []
        for _, _, _, t in ln['spans']:
            t = t.strip()
            if not t:
                continue
            if partes and (t[0] in ',.;:?!)]' or partes[-1][-1] in '([¡¿«'):
                partes[-1] += t
            else:
                partes.append(t)
        texto = ' '.join(partes).strip()
        if not texto or (texto.isdigit() and ln['y'] > 740):
            continue
        es_vineta = s0[1] in ('Wingdings', 'Symbol') or bool(VINETA_RE.match(texto))
        if es_vineta:
            limpio = VINETA_RE.sub('', texto).strip()
        else:
            limpio = texto
        resultado.append({
            'x': s0[0], 'y': ln['y'], 'fuente': s0[1], 'tamano': s0[2],
            'es_vineta': es_vineta, 'texto': texto, 'limpio': limpio,
            'bold': all('Bold' in sp[1] for sp in ln['spans']),
        })
    return resultado


def presentacion(doc):
    piezas = []
    for numero in range(15, 19):
        for f in filas_visuales(doc[numero - 1]):
            if f['tamano'] <= 11.5 and not f['texto'].startswith('I)'):
                piezas.append(f['texto'])
    return unir(piezas)


def parse(doc):
    apartados, puntos = [], []
    cats = {}

    for idx, (p_ini, p_fin, titulo, cat_base) in enumerate(BLOQUES, 1):
        apartados.append({'titulo': titulo, 'pagina': p_ini})
        actual = None
        vineta_x = None
        cat_actual = cat_base
        ultimo_y = None

        for numero in range(p_ini, p_fin + 1):
            filas = filas_visuales(doc[numero - 1])
            for f in filas:
                if f['tamano'] >= 13.5:
                    actual, vineta_x = None, None
                    continue
                t = f['texto']
                # Detectar encabezado de sección en negrita (p. ej. «5. CONTINUAR CON LA REFORMA FISCAL»).
                if f['bold'] and not f['es_vineta'] and (re.match(r'^\d+(\.\d+)?\.?\s', t) or t.isupper()):
                    actual, vineta_x = None, None
                    tl = t.lower()
                    for clave, c in SECCION_CAT:
                        if clave in tl:
                            cat_actual = c
                            break
                    ultimo_y = f['y']
                    continue

                if f['es_vineta'] and f['limpio']:
                    # Si es una subviñeta claramente más sangrada que la viñeta actual, se añade a la medida padre.
                    if actual is not None and vineta_x is not None and f['x'] > vineta_x + 12:
                        actual['piezas'].append('— ' + f['limpio'])
                    else:
                        actual = {'apartado': idx, 'pagina': numero, 'piezas': [f['limpio']]}
                        puntos.append(actual)
                        vineta_x = f['x']
                        if cat_actual != cat_base:
                            cats[len(puntos)] = cat_actual
                    ultimo_y = f['y']
                elif actual is not None:
                    # Termina la medida si vuelve al margen izquierdo fuera de la sangría de viñeta o hay hueco grande.
                    salto_grande = ultimo_y is not None and f['y'] - ultimo_y > 22
                    sin_sangria = vineta_x is not None and f['x'] <= vineta_x + 2 and f['x'] < 120
                    if salto_grande or sin_sangria:
                        actual, vineta_x = None, None
                    else:
                        actual['piezas'].append(t)
                        ultimo_y = f['y']
            ultimo_y = None

    ex = {}
    for n, c in cats.items():
        ex.setdefault(c, []).append(n)
    CFG['excepciones'] = ex
    return apartados, puntos


CFG = {
    'id': 'ciu', 'partido': 'Convergència i Unió', 'siglas': 'CiU', 'comunidad': 'Cataluña',
    'resultados': ['ciu'],
    'color': '#1b4f9c', 'claro': '#c9d8ef',
    'programa': 'Programa electoral 2004',
    'subtitulo': 'Programa electoral de Convergència i Unió para las elecciones a Cortes Generales de 2004',
    'elecciones': 'Elecciones generales · 14 de marzo de 2004',
    'pdf': '/programas/ciu-programa-14m-2004.pdf', 'paginas': 390, 'fecha': '2004-02-20',
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/ciu2004.pdf',
    'total': 2121, 'unidad': 'medida', 'presentacion': presentacion, 'presentacion_titulo': 'Introducción: el papel de CiU en Madrid',
    'observaciones': [
        'El PDF procede del archivo de programas electorales de la Biblioteca de la Generalitat Valenciana (portada '
        'en la página 1 y contraportada en la página 390).',
        'El programa no numera sus medidas de forma correlativa. Se recogen las propuestas con viñeta de primer nivel '
        'de los capítulos II a XII (las subviñetas van integradas en su medida padre), excluyendo el índice y los '
        'párrafos puramente introductorios.',
    ],
    'categorias': {i: c for i, (_, _, _, c) in enumerate(BLOQUES, 1)},
    'excepciones': {},
    'cifras': [
        {'valor': '20 %', 'unidad': 'de primera vivienda', 'texto': 'aportación en copropiedad para menores de 35 años y colectivos prioritarios',
         'contexto': 'hasta el 20% del coste de la primera vivienda'},
        {'valor': '20 %', 'unidad': 'deducción TIC', 'texto': 'subida del 10 % al 20 % en la deducción por inversiones en Internet y nuevas tecnologías',
         'contexto': 'del 10% al 20% la deducción por inversiones en Internet'},
        {'valor': '12 %', 'unidad': 'en renovables', 'texto': 'objetivo de cobertura de la demanda energética con renovables para 2010',
         'contexto': '12% de la demanda'},
        {'valor': '0,7 %', 'unidad': 'del PIB en AOD', 'texto': 'objetivo progresivo para la Ayuda Oficial al Desarrollo',
         'contexto': 'destinar el 0,7% del PIB a Ayuda Oficial al Desarrollo'},
    ],
    'plazos': [
        {'plazo': 'Para 2010', 'texto': 'Alcanzar el 12 % de la demanda energética con energías renovables',
         'prueba': 'Plan de Fomento de las Energías Renovables 2000-2010'},
        {'plazo': 'Inmediato', 'texto': 'Integración en el Espacio Europeo de Educación Superior',
         'prueba': 'integración inmediata en el Espacio Europeo de Educación Superior'},
    ],
    'orden_plazos': ['Inmediato', 'Para 2010'],
    'deroga': {
        'derogaremos todos aquellos conceptos de la Ley de Estabilidad': 'Conceptos de la Ley de Estabilidad que limiten la inversión',
        'derogación de la Ley General de Subvenciones': 'Ley General de Subvenciones',
    },
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
