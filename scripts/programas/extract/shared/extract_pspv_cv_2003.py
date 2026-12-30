"""Extrae las 106 propuestas del programa del PSPV-PSOE para las elecciones a las Corts Valencianes de 2003 (20 páginas).

Maquetación del PDF (FreeHand 10, 425 × 595 pt):
- Páginas 1-2 y 19-20: portada, contraportada y páginas en blanco.
- Páginas 3-18: 16 bloques temáticos (uno por página), con titular en rojo `0xed1b2d` (Interstate-Black 18,2 pt; duplicado en sombra negra desplazada +1 pt).
- Cuerpo en dos columnas (izquierda x < 180, derecha x >= 180) en Interstate-Light 11 pt, con viñetas `•`. En la pág. 5 la columna derecha precede a la izquierda y una viñeta continúa entre columnas.
- El carácter `¤` representa el símbolo del euro `€` en la fuente incrustada.

Uso: python scripts/programas/extract_pspv_cv_2003.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from prog_lib import ejecutar  # noqa: E402


def parse(doc):
    apartados = []
    puntos = []

    for pno in range(3, 19):
        page = doc[pno - 1]
        tit_lines = []
        cols = [[], []]
        for b in page.get_text('dict')['blocks']:
            if b.get('type') != 0:
                continue
            for l in b['lines']:
                spans = [s for s in l['spans'] if s['text'].strip()]
                if not spans:
                    continue
                x0, y0 = l['bbox'][0], l['bbox'][1]
                sp = spans[0]
                t = ''.join(s['text'] for s in spans).replace('¤', '€').strip()
                if not t:
                    continue
                if sp['color'] == 0xed1b2d and sp['size'] > 15:
                    tit_lines.append((y0, t))
                    continue
                if y0 < 90 or y0 > 525 or sp['size'] > 15 or sp['size'] < 9:
                    continue
                col = 0 if x0 < 180 else 1
                cols[col].append((y0, x0, t))

        tit_lines.sort(key=lambda r: r[0])
        titulo = ' '.join(t for _, t in tit_lines)
        apartados.append({'titulo': titulo, 'pagina': pno})
        ap_id = len(apartados)

        for col in cols:
            col.sort(key=lambda r: (r[0], r[1]))
        # Si la columna derecha empieza claramente más arriba y termina antes que la izquierda (pág. 5), va primero
        if cols[0] and cols[1] and cols[1][-1][0] < cols[0][0][0]:
            ordered = cols[1] + cols[0]
        else:
            ordered = cols[0] + cols[1]

        actual = None
        for y0, x0, t in ordered:
            if t.startswith('•'):
                if actual is not None:
                    puntos.append(actual)
                actual = {'apartado': ap_id, 'pagina': pno, 'piezas': [t[1:].strip()]}
            elif actual is not None:
                actual['piezas'].append(t)
        if actual is not None:
            puntos.append(actual)

    return apartados, puntos


CFG = {
    'id': 'pspv',
    'partido': 'PSPV-PSOE',
    'siglas': 'PSPV-PSOE',
    'comunidad': 'Comunitat Valenciana',
    'color': '#e30613',
    'claro': '#f7b4b8',
    'programa': 'Los ciudadanos primero. 100 propuestas del Programa Electoral Socialista',
    'subtitulo': 'Programa electoral del PSPV-PSOE para las elecciones a las Corts Valencianes del 25 de mayo de 2003',
    'elecciones': 'Elecciones a las Corts Valencianes · 25 de mayo de 2003',
    'pdf': '/2003/autonomicas/comunitat-valenciana/programas/pspv-corts-2003.pdf',
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/pspv2003.pdf',
    'paginas': 20,
    'fecha': '2003-03-27',
    'unidad': 'propuesta',
    'total': 106,
    'observaciones': [
        'Folleto oficial archivado por la Biblioteca de la Generalitat Valenciana («Los ciudadanos primero. 100 propuestas del Programa Electoral Socialista para la Comunidad Valenciana», 20 páginas; recoge 106 propuestas distribuidas en 16 bloques temáticos).',
        'El símbolo monetario codificado como «¤» en el PDF se normaliza a «€».',
    ],
    'presentacion': 'Otra forma de ser, otra forma de gobernar. Los ciudadanos primero: propuestas del Programa Electoral Socialista para la Comunidad Valenciana (elecciones autonómicas y municipales de 2003).',
    'presentacion_titulo': 'Presentación',
    'retoques_titulos': {'Y de calidad': 'y de calidad'},
    'categorias': {
        1: 'empleo',
        2: 'social',
        3: 'familia',
        4: 'seguridad',
        5: 'sanidad',
        6: 'educacion',
        7: 'vivienda',
        8: 'social',
        9: 'social',
        10: 'energia',
        11: 'innovacion',
        12: 'territorio',
        13: 'innovacion',
        14: 'identidad',
        15: 'democracia',
        16: 'administracion',
    },
    'excepciones': {
        'democracia': [19, 102],
        'seguridad': [17],
        'justicia': [23, 24],
        'emergencias': [26],
        'educacion': [55, 57],
        'vivienda': [53],
        'empleo': [54, 58, 74],
        'infraestructuras': [56, 63, 78, 79, 80, 81, 82, 83],
        'rural': [67],
    },
    'cifras': [
        {'valor': '100', 'unidad': '€/mes', 'texto': 'Extender los 100 €/mes por hijo menor de 3 años a todas las madres excluidas', 'contexto': '100 €/mes por hijo menor de 3 años'},
        {'valor': '100', 'unidad': '%', 'texto': 'Ayuda a domicilio para el 100 % de la población con discapacidad severa', 'contexto': '100 % de la población con discapacidad severa'},
        {'valor': '10', 'unidad': 'minutos', 'texto': 'Aumentar a 10 minutos el tiempo de atención por paciente', 'contexto': 'atención de los pacientes “10 minutos”'},
        {'valor': '24', 'unidad': 'horas', 'texto': 'Acceso al médico de cabecera en 24 horas', 'contexto': 'médico de cabecera en 24 hr'},
        {'valor': '15', 'unidad': 'días', 'texto': 'Tiempo máximo de espera de 15 días para especialista', 'contexto': '15 días de tiempo máximo de espera'},
        {'valor': '50', 'unidad': 'días', 'texto': 'Tiempo máximo de espera de 50 días para cirugía', 'contexto': '50 días máximo para cirugía'},
        {'valor': '30.000', 'unidad': 'plazas', 'texto': 'Crear 30.000 nuevas plazas públicas y gratuitas de 0 a 3 años', 'contexto': '30.000 nuevas plazas públicas y gratuitas'},
        {'valor': '20', 'unidad': 'alumnos/aula', 'texto': 'Reducir la ratio a 20 alumnos por aula (15 en zonas desfavorecidas)', 'contexto': 'ratio de 20 y de 15 en zonas desfavorecidas'},
        {'valor': '65.000', 'unidad': 'familias', 'texto': 'Plan de vivienda subvencionado para 65.000 nuevas familias', 'contexto': '65.000 nuevas familias'},
        {'valor': '20', 'unidad': '%', 'texto': 'Ayudas a fondo perdido de hasta el 20 % para compra de vivienda joven', 'contexto': 'hasta el 20 % del precio total'},
        {'valor': '25.000', 'unidad': 'empresas', 'texto': 'Crear 25.000 nuevas empresas durante la legislatura', 'contexto': '25.000 nuevas empresas durante la próxima legislatura'},
    ],
    'plazos': [
        {'plazo': 'Legislatura', 'texto': 'Crear 25.000 nuevas empresas durante la próxima legislatura', 'prueba': '25.000 nuevas empresas durante la próxima legislatura'},
        {'plazo': 'Inmediato', 'texto': 'Ejecución inmediata del AVE y finalización inminente de la Autovía Central', 'prueba': 'Ejecución inmediata del Tren de Alta Velocidad'},
    ],
    'orden_plazos': ['Inmediato', 'Legislatura'],
    'deroga': {},
}

NOTA = (
    'El texto se extrae del folleto electoral del PSPV-PSOE de 2003 ({pdf}). '
    'Cada una de las 16 páginas temáticas es un bloque y cada viñeta cuenta como una propuesta ({n} en total); '
    'el título es la primera frase. La categoría parte del bloque. '
    'Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. '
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
