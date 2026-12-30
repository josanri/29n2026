"""Extrae el programa electoral de PACMA para las elecciones al Parlament de Catalunya del 27 de septiembre de 2015 (67 páginas).

Maquetación del PDF:
- Páginas 2-8: introducción e índice; página 67: contraportada.
- Páginas 9-66: 10 bloques temáticos con titular en `Gobold 24 pt` (`1 / POR LA DEFENSA DE LOS ANIMALES` a `10 / MEDIO AMBIENTE`), precedidos por portadillas (`Gobold 48 pt`).
- Diseño a dos columnas (izquierda x < 290, derecha x >= 290).
- Cada propuesta comienza en `MyriadPro-Semibold` con sangría francesa (x ≈ 76 o x ≈ 313) y continúa en x ≈ 82 o x ≈ 319 (`Semibold` o `It`).
- Los párrafos introductorios en `MyriadPro-Light` (x ≈ 70 o x ≈ 307) y los subtítulos `Gobold 12 pt` no se cuentan como medidas.

Uso: python scripts/programas/extract_pacma_cataluna_2015.py <pdf> <salida.json> [--depurar <volcado.txt>]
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


def parse(doc):
    apartados = []
    puntos = []
    cur_ap = 0
    cur_item = None
    pending_blk = []
    pending_blk_pg = None

    def flush_item():
        nonlocal cur_item
        if cur_item and cur_ap > 0:
            completo = unir(cur_item['piezas'])
            if len(completo) >= 15:
                puntos.append({
                    'apartado': cur_ap,
                    'pagina': cur_item['pagina'],
                    'piezas': cur_item['piezas'],
                })
        cur_item = None

    def flush_blk():
        nonlocal pending_blk, pending_blk_pg, cur_ap
        if not pending_blk:
            return
        titulo = unir(pending_blk)
        m = re.match(r'^\d+\s*/\s*(.+)$', titulo)
        if m:
            titulo = m.group(1).strip()
        apartados.append({'titulo': titulo, 'pagina': pending_blk_pg})
        cur_ap = len(apartados)
        pending_blk = []
        pending_blk_pg = None

    for pno in range(9, len(doc)):  # skip p67 back cover
        page = doc[pno - 1]
        cols = [[], []]
        is_divider = False
        for b in page.get_text('dict')['blocks']:
            if b['type'] != 0:
                continue
            for l in b['lines']:
                spans = [s for s in l['spans'] if s['text'].strip()]
                if not spans:
                    continue
                x0, y0, x1, y1 = l['bbox']
                sz = max(round(s['size'], 1) for s in spans)
                fn0 = spans[0]['font']
                if 'Gobold' in fn0 and sz >= 40.0:
                    is_divider = True
                    break
                if y0 < 95 or y0 > 760:
                    continue
                txt = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
                if not txt:
                    continue
                col = 0 if x0 < 290 else 1
                cols[col].append((y0, x0, sz, fn0, txt))
            if is_divider:
                break

        if is_divider:
            flush_item()
            continue

        for col_idx, col_lines in enumerate(cols):
            col_lines.sort(key=lambda t: (t[0], t[1]))
            start_x = 76.4 if col_idx == 0 else 313.2
            cont_x = 82.1 if col_idx == 0 else 318.8
            for y0, x0, sz, fn0, txt in col_lines:
                if 'Gobold' in fn0 and 20.0 <= sz < 35.0:
                    flush_item()
                    if not pending_blk:
                        pending_blk_pg = pno
                    pending_blk.append(txt)
                    continue

                if pending_blk:
                    flush_blk()

                if 'Gobold' in fn0:
                    flush_item()
                    continue

                if cur_ap == 0:
                    continue

                # Hanging-indent Semibold start of proposal
                if 'Semibold' in fn0 and abs(x0 - start_x) < 3.5:
                    flush_item()
                    cur_item = {'pagina': pno, 'piezas': [txt]}
                    continue

                # Continuation line (indented at cont_x, Semibold or It)
                if cur_item is not None and abs(x0 - cont_x) < 3.5 and ('Semibold' in fn0 or 'It' in fn0 or 'Regular' in fn0):
                    cur_item['piezas'].append(txt)
                    continue

                # Prose in MyriadPro-Light at base margin -> flush any open item
                if 'Light' in fn0 and abs(x0 - (start_x - 5.7)) < 3.5:
                    flush_item()

    flush_item()
    return apartados, puntos


CFG = {
    'id': 'pacma',
    'partido': 'PACMA',
    'siglas': 'PACMA',
    'color': '#a3c614',
    'claro': '#f4f9e1',
    'comunidad': 'Cataluña',
    'programa': 'Programa electoral Elecciones Autonómicas de Cataluña 2015',
    'subtitulo': 'Por los animales, el medio ambiente y la justicia social (27S)',
    'elecciones': 'Elecciones al Parlament de Catalunya (27 de septiembre de 2015)',
    'pdf': '/2015/autonomicas/cataluna/programas/pacma-programa-cataluna-2015.pdf',
    'fuente': 'https://pacma.es/wp-content/uploads/2023/03/2015-09-Elecciones-Catalunya.pdf',
    'paginas': 67,
    'fecha': '2015-09',
    'unidad': 'propuesta',
    'presentacion': '',
    'presentacion_titulo': 'Introducción',
    'observaciones': [
        'Programa electoral completo de PACMA para las elecciones al Parlament de Catalunya del 27 de septiembre de 2015 (67 páginas).',
        'Recoge 10 bloques temáticos (páginas 9 a 66); cada ítem con sangría en seminegrita cuenta como una propuesta y los párrafos introductorios en prosa no se cuentan.',
    ],
    'categorias': {
        1: 'rural',
        2: 'empleo',
        3: 'vivienda',
        4: 'sanidad',
        5: 'educacion',
        6: 'identidad',
        7: 'social',
        8: 'democracia',
        9: 'infraestructuras',
        10: 'energia',
    },
    'retoques_titulos': {},
    'excepciones': {},
    'cifras': [
        {
            'valor': '40%',
            'unidad': 'IRPF (máx. 4.000 €)',
            'texto': 'Deducción autonómica del 40 % del IRPF para agricultores socios de cooperativas de trabajo asociado',
            'contexto': 'para los agricultores socios de cooperativas de trabajo asociado',
        },
        {
            'valor': '40%',
            'unidad': 'IRPF (máx. 4.000 €)',
            'texto': 'Deducción autonómica del 40 % del IRPF para profesionales de la agricultura por primer contrato indefinido',
            'contexto': 'para profesionales de la agricultura que realicen el primer contrato laboral indefinido',
        },
        {
            'valor': '30',
            'unidad': 'días',
            'texto': 'Garantizar el plazo máximo de pago de las administraciones a 30 días para pymes',
            'contexto': 'plazo de pago de las administraciones a 30 días',
        },
        {
            'valor': '90%',
            'unidad': 'recorte',
            'texto': 'Reducir un 90 % el gasto público en dietas y vehículos oficiales',
            'contexto': 'dietas y vehículos oficiales en el 90%',
        },
        {
            'valor': '2',
            'unidad': 'años',
            'texto': 'Ampliar la baja por maternidad y paternidad hasta dos años',
            'contexto': 'baja por maternidad/paternidad hasta dos años',
        },
        {
            'valor': '70%',
            'unidad': 'ahorro energético',
            'texto': 'Rehabilitación integral de edificios que reduzca al menos el 70 % del consumo energético',
            'contexto': 'al menos el 70% del consumo energético',
        },
    ],
    'plazos': [
        {
            'plazo': 'Inmediato',
            'texto': 'Cesar los programas de reproducción de animales en cautividad',
            'prueba': 'Cesar inmediatamente los programas de reproducción en cautividad',
        },
        {
            'plazo': 'Inmediato',
            'texto': 'Implantar más controles e inspecciones en instalaciones con animales',
            'prueba': 'Implantación de forma inmediata de un mayor número de controles e inspecciones',
        },
    ],
    'orden_plazos': ['Inmediato'],
    'deroga': {},
}

NOTA = (
    'El texto se extrae del PDF oficial de PACMA para las elecciones autonómicas de Cataluña del 27S de 2015 ({pdf}). '
    'Cada uno de los 10 capítulos (páginas 9 a 66) es un bloque y cada propuesta destacada en seminegrita con sangría cuenta como una propuesta ({n} en total); '
    'el título es su primera frase. La introducción (página 2), las portadillas y los párrafos introductorios de cada bloque no se cuentan. '
    'La categoría es la del bloque. Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. '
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
