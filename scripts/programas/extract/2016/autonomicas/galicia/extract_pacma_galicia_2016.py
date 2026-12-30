"""Extrae el programa de PACMA para las elecciones al Parlamento de Galicia del 25 de septiembre de 2016 (52 páginas).

Maquetación del PDF:
- Páginas 1 a 6: portada, introducción (página 2) e índice. Página 52: contraportada.
- Cuerpo desde la página 7: 8 bloques con portadilla (`GoboldBold 48 pt`, no se cuenta) y título `Gobold 24 pt` («1 / POR LA DEFENSA DE LOS ANIMALES»).
- Apartados `N.M TÍTULO` en `Gobold 12 pt` (x ~ 71 o x ~ 307). Cada apartado tiene un párrafo en `MyriadPro-Light` y una lista de propuestas.
- Diseño a dos columnas (izquierda x < 290, derecha x >= 290). Cada propuesta empieza en `MyriadPro-SemiboldIt` con sangría
  francesa (x ~ 76 o x ~ 313) y continúa en x ~ 82 o x ~ 319 (`SemiboldIt` o `It`).
- Antes del primer apartado de cada bloque hay unas pocas «propuestas principales» que resumen el bloque; repiten lo que dicen los
  apartados y no se cuentan, para no duplicar.
- Un apartado con propuestas en seminegrita aporta una medida por cada una. Un apartado sin ellas (solo prosa: «Defendemos el cierre de las
  granjas peleteras…») es una medida, con el título del apartado y su texto.
- Cabecera (y < 95) y pie (y > 790) con título y número de página.

Uso: python scripts/programas/extract_pacma_galicia_2016.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

LIGADURAS = {'\ufb01': 'fi', '\ufb02': 'fl', '\ufb00': 'ff', '\ufb03': 'ffi', '\ufb04': 'ffl'}
PRIMERA = 8
ULTIMA = 51


def parse(doc):
    apartados, puntos = [], []
    estado = {'bloque': 0, 'item': None, 'titulo': [], 'pg': None, 'sec': None, 'ultimo': None}

    def cerrar_item():
        it = estado['item']
        estado['item'] = None
        if it and estado['sec'] and len(unir(it['piezas'])) >= 15:
            estado['sec']['bullets'] += 1
            puntos.append({'apartado': estado['bloque'], 'pagina': it['pagina'], 'piezas': it['piezas']})

    def cerrar_seccion():
        cerrar_item()
        sec = estado['sec']
        estado['sec'] = None
        estado['ultimo'] = None
        if sec and sec['bullets'] == 0:
            parrafos = [unir(p) for p in sec['parrafos'] if p]
            parrafos = [p for p in parrafos if p]
            if parrafos:
                puntos.append({'apartado': sec['bloque'], 'pagina': sec['pagina'],
                               'titulo': re.sub(r'\s+', ' ', unir(sec['titulo'])).strip().lower().capitalize(),
                               'texto': '\n\n'.join(parrafos)})

    def cerrar_titulo():
        if estado['titulo']:
            t = unir(estado['titulo'])
            m = re.match(r'^\d+\s*/\s*(.+)$', t)
            apartados.append({'titulo': m.group(1) if m else t, 'pagina': estado['pg']})
            estado['bloque'] = len(apartados)
            estado['titulo'] = []

    for pno in range(PRIMERA, ULTIMA + 1):
        columnas = [[], []]
        portadilla = False
        for b in doc[pno - 1].get_text('dict')['blocks']:
            for l in b.get('lines', []):
                sp = [s for s in l['spans'] if s['text'].strip()]
                if not sp:
                    continue
                x0, y0 = l['bbox'][0], l['bbox'][1]
                if 'GoboldBold' in sp[0]['font'] and sp[0]['size'] >= 40:
                    portadilla = True
                if y0 < 95 or y0 > 790:
                    continue
                texto = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
                for lig, letras in LIGADURAS.items():
                    texto = texto.replace(lig, letras)
                if texto:
                    columnas[0 if x0 < 290 else 1].append((y0, x0, round(sp[0]['size']), sp[0]['font'], texto))
        if portadilla:
            cerrar_seccion()
            cerrar_titulo()
            continue
        for ci, col in enumerate(columnas):
            inicio, cont = (76.4, 82.1) if ci == 0 else (313.2, 318.8)
            estado['ultimo'] = None
            for y0, x0, tam, fuente, texto in sorted(col):
                if fuente == 'Gobold' and tam == 24:
                    cerrar_seccion()
                    if not estado['titulo']:
                        estado['pg'] = pno
                    estado['titulo'].append(texto)
                    continue
                cerrar_titulo()
                if fuente == 'Gobold' and tam == 12:
                    cerrar_item()
                    if re.match(r'^\d+\.\d+', texto):
                        cerrar_seccion()
                        estado['sec'] = {'bloque': estado['bloque'], 'pagina': pno, 'bullets': 0, 'parrafos': [],
                                         'titulo': [re.sub(r'^\d+\.\d+\s*', '', texto)], 'y': y0}
                    elif estado['sec'] and not estado['sec']['parrafos'] and y0 - estado['sec']['y'] < 25:
                        estado['sec']['titulo'].append(texto)
                        estado['sec']['y'] = y0
                    continue
                if fuente.startswith('GoboldLight'):
                    cerrar_item()
                    continue
                if 'Semibold' in fuente and abs(x0 - inicio) < 3.5:
                    cerrar_item()
                    estado['item'] = {'pagina': pno, 'piezas': [texto]}
                    continue
                if estado['item'] is not None and abs(x0 - cont) < 3.5 and ('Semibold' in fuente or fuente.endswith('-It')):
                    estado['item']['piezas'].append(texto)
                    continue
                if 'Light' in fuente:
                    cerrar_item()
                    sec = estado['sec']
                    if sec:
                        nuevo = estado['ultimo'] is None and (not sec['parrafos'] or re.search(r'[.:]$', sec['parrafos'][-1][-1]))
                        if estado['ultimo'] is not None and y0 - estado['ultimo'] > 24:
                            nuevo = True
                        if nuevo or not sec['parrafos']:
                            sec['parrafos'].append([texto])
                        else:
                            sec['parrafos'][-1].append(texto)
                    estado['ultimo'] = y0
    cerrar_seccion()
    assert len(apartados) == 8, f'Esperados 8 bloques, hay {len(apartados)}'
    return apartados, puntos


CFG = {
    'id': 'pacma', 'partido': 'PACMA', 'siglas': 'PACMA', 'comunidad': 'Galicia',
    'color': '#a3c614', 'claro': '#f4f9e1',
    'programa': 'Programa Elecciones Gallegas 2016',
    'subtitulo': 'Por los animales, el medio ambiente y la justicia social (25S)',
    'elecciones': 'Elecciones al Parlamento de Galicia · 25 de septiembre de 2016',
    'pdf': '/2016/autonomicas/galicia/programas/pacma-programa-galicia-2016.pdf', 'paginas': 52,
    'fuente': 'https://pacma.es/wp-content/uploads/2023/03/2016-09-Elecciones-Galicia.pdf',
    'fecha': '2016-09', 'unidad': 'propuesta', 'presentacion': '', 'presentacion_titulo': 'Introducción',
    'observaciones': [
        'Programa completo de PACMA para las elecciones al Parlamento de Galicia del 25 de septiembre de 2016 (52 páginas, no 74 como decía la lista de trabajo).',
        'Ocho bloques temáticos. Cada propuesta con sangría en seminegrita cuenta como una; los párrafos introductorios y las «propuestas principales» que abren cada bloque (repiten las de los apartados) no se cuentan.',
        'La protección animal es casi la mitad del programa y la taxonomía no la tiene como categoría: sus medidas se asignan a la categoría más cercana (rural, territorio).',
    ],
    'categorias': {1: 'rural', 2: 'empleo', 3: 'sanidad', 4: 'educacion', 5: 'social', 6: 'democracia', 7: 'infraestructuras', 8: 'energia'},
    'retoques_titulos': {},
    'excepciones': {
        'administracion': [24, 85], 'fiscalidad': [54, 73, 74, 83, 84, 220], 'social': [86, 91, 164, 165, 166, 167],
        'innovacion': [60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 123, 124, 125, 126, 127], 'vivienda': [87, 88, 89, 90, 180, 205, 206],
        'sanidad': [102], 'identidad': [115, 116, 117, 119, 120], 'familia': [113, 114, 104],
        'inmigracion': [156], 'justicia': [159], 'democracia': [157, 158, 160, 161, 162, 163],
        'rural': [181, 182, 183, 184, 210, 211, 212, 216, 168, 71, 72, 75, 76, 77, 78, 79, 80, 81],
        'emergencias': [186, 187, 188, 189, 190, 191, 192, 193, 194],
    },
    'cifras': [
        {'valor': '40 %', 'unidad': 'deducción IRPF (máx. 4.000 €)',
         'texto': 'Deducción del 40 % de la cuota autonómica del IRPF, con un límite de 4.000 euros y durante dos ejercicios, para agricultores socios de cooperativas',
         'contexto': 'para los agricultores socios de cooperativas de trabajo asociado'},
        {'valor': '40 %', 'unidad': 'deducción IRPF (máx. 4.000 €)',
         'texto': 'Deducción del 40 % de la cuota autonómica del IRPF para quien haga el primer contrato indefinido en agricultura',
         'contexto': 'para profesionales de la agricultura que realicen el primer contrato laboral indefinido'},
        {'valor': '70 %', 'unidad': 'ahorro de energía en rehabilitación',
         'texto': 'Rehabilitación integral que reduzca al menos el 70 % del consumo energético del edificio',
         'contexto': 'una reducción de al menos el 70% del consumo energético'},
        {'valor': 'el doble', 'unidad': 'recursos de prevención de incendios',
         'texto': 'Dedicar a la prevención de incendios el doble de recursos que a la extinción',
         'contexto': 'el doble de recursos económicos que actualmente se están destinando a la extinción'},
    ],
    'plazos': [
        {'plazo': 'Inmediato', 'texto': 'Retirar de inmediato las subvenciones públicas a los espectáculos con animales',
         'prueba': 'Retirada inmediata de las subvenciones públicas a los espectáculos'},
        {'plazo': '2020', 'texto': 'Detener la pérdida de biodiversidad para el año 2020', 'prueba': 'Detención de la pérdida de biodiversidad para el año 2020'},
    ],
    'orden_plazos': ['Inmediato', '2020'],
    'deroga': {},
}

NOTA = ('El texto se extrae del PDF oficial de PACMA para las elecciones gallegas del 25S de 2016 ({pdf}). Cada uno de los 8 capítulos '
        '(páginas 8 a 51) es un bloque y cada propuesta destacada en seminegrita con sangría cuenta como una propuesta ({n} en total); el título '
        'es su primera frase. La introducción, las portadillas, los párrafos introductorios y las propuestas principales que abren cada bloque '
        'no se cuentan. La categoría es la del bloque; las propuestas de protección animal, que la taxonomía no recoge, van a la categoría más '
        'cercana. Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. '
        'El número de página es el del PDF.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA.replace('{pdf}', CFG['pdf']).replace('{n}', str(len(datos['medidas'])))
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
