"""Extrae el programa electoral de EH Bildu para las elecciones al Parlamento de Navarra de 2015 («NAFARROK», 210 páginas).

Maquetación del PDF:
- Páginas 1-6: portada, introducción (pág. 3) e índice de 26 áreas (pág. 5).
- Páginas 7-210: 26 capítulos, cada uno con portadilla, «Ideas principales», «Bases ideológicas» y «Medidas concretas para la legislatura 2015-2019».
- Se extraen las propuestas del apartado «Medidas concretas» de cada capítulo (ítems numerados `N.`, `N.M.-`, viñetas `•`, `▪`, `- `, `– `; en capítulos de prosa sin viñetas tras el epígrafe, los párrafos del apartado).
- Las cabeceras («NAFARROK», y < 30) y pies de página (y > 790) se omiten.

Uso: python scripts/programas/extract_eh_bildu_navarra_2015.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

CAPITULOS = [
    (7, 18, 'Política social', 'social'),
    (19, 32, 'Sanidad', 'sanidad'),
    (33, 40, 'Hacienda', 'fiscalidad'),
    (41, 48, 'Política de empleo, relaciones laborales y protección social', 'empleo'),
    (49, 60, 'Desarrollo socioeconómico local', 'innovacion'),
    (61, 74, 'Industria', 'innovacion'),
    (75, 78, 'Comercio', 'innovacion'),
    (79, 84, 'Turismo', 'innovacion'),
    (85, 94, 'Soberanía alimentaria', 'rural'),
    (95, 100, 'Política forestal', 'rural'),
    (101, 106, 'Ordenación del territorio', 'territorio'),
    (107, 110, 'Medio ambiente', 'energia'),
    (111, 118, 'Política feminista', 'social'),
    (119, 124, 'Política lingüística', 'identidad'),
    (125, 136, 'Educación', 'educacion'),
    (137, 144, 'Cultura', 'identidad'),
    (145, 154, 'Deporte y actividades físicas', 'identidad'),
    (155, 162, 'Juventud', 'social'),
    (163, 166, 'Mayores', 'social'),
    (167, 174, 'Diversidad y migraciones', 'inmigracion'),
    (175, 178, 'Diversidad sexual', 'social'),
    (179, 182, 'Cooperación', 'exterior'),
    (183, 188, 'Participación y transparencia', 'democracia'),
    (189, 198, 'Libertades ciudadanas', 'democracia'),
    (199, 204, 'Solución del conflicto', 'democracia'),
    (205, 210, 'Administración local', 'administracion'),
]

MEDIDAS_RE = re.compile(r'MEDIDAS\s+CONCRETAS|PROPUESTAS\s+CONCRETAS|MEDIDAS\s+PARA\s+LA\s+LEGISLATURA|^[-–]?\s*Medidas\s+a\s+tomar\b', re.I)
SUBNUM_RE = re.compile(r'^(\d+\.\d+)\.?-?\s+(.+)$')
NUM_RE = re.compile(r'^(\d{1,3})\.?-?\s+(.+)$')
BULLET_RE = re.compile(r'^(?:[•▪●◦]|[-–—]|\.-|[A-Z]\s+-)\s+(.+)$')


def parse(doc):
    apartados = [{'titulo': tit, 'pagina': sp} for sp, _, tit, _ in CAPITULOS]
    puntos = []

    for ap_idx, (sp, ep, tit, _) in enumerate(CAPITULOS, 1):
        in_med = False
        ch_items = []
        ch_paras = []
        cur_item = None
        cur_para = None

        def flush_item():
            nonlocal cur_item
            if cur_item:
                completo = unir(cur_item['piezas'])
                if len(completo) >= 20:
                    ch_items.append({
                        'apartado': ap_idx,
                        'pagina': cur_item['pagina'],
                        'piezas': cur_item['piezas'],
                    })
            cur_item = None

        def flush_para():
            nonlocal cur_para
            if cur_para:
                completo = unir(cur_para['piezas'])
                if len(completo) >= 25:
                    ch_paras.append({
                        'apartado': ap_idx,
                        'pagina': cur_para['pagina'],
                        'piezas': cur_para['piezas'],
                    })
            cur_para = None

        for pno in range(sp, min(ep, len(doc)) + 1):
            page = doc[pno - 1]
            raw = []
            for b in page.get_text('dict')['blocks']:
                if b['type'] != 0:
                    continue
                for l in b['lines']:
                    spans = [s for s in l['spans'] if s['text'].strip()]
                    if not spans:
                        continue
                    x0, y0, x1, y1 = l['bbox']
                    if y0 < 40 or y0 > 785:
                        continue
                    sz = max(round(s['size'], 1) for s in spans)
                    txt = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
                    if not txt or txt == 'NAFARROK' or txt == '2015-2019':
                        continue
                    raw.append((y0, x0, sz, txt))

            raw.sort(key=lambda t: (round(t[0] / 3.0), t[1]))
            # Pair standalone bullet with text on same y
            lines = []
            i = 0
            while i < len(raw):
                y0, x0, sz, txt = raw[i]
                if txt in ('•', '▪', '●', '', '◦', '-', '–') and i + 1 < len(raw) and abs(raw[i + 1][0] - y0) < 4.5:
                    ny0, nx0, nsz, ntxt = raw[i + 1]
                    lines.append((y0, nx0, nsz, True, ntxt))
                    i += 2
                else:
                    lines.append((y0, x0, sz, False, txt))
                    i += 1

            prev_y = None
            for y0, x0, sz, is_bullet, txt in lines:
                if sz >= 16.0 or MEDIDAS_RE.search(txt):
                    if MEDIDAS_RE.search(txt):
                        in_med = True
                    flush_item()
                    flush_para()
                    prev_y = y0
                    continue

                if not in_med:
                    prev_y = y0
                    continue

                if sz >= 12.5:
                    flush_item()
                    flush_para()
                    prev_y = y0
                    continue

                # Check bullet / numbered item
                if is_bullet:
                    flush_item()
                    cur_item = {'pagina': pno, 'piezas': [txt]}
                    prev_y = y0
                    continue

                bm = BULLET_RE.match(txt)
                if bm:
                    flush_item()
                    cur_item = {'pagina': pno, 'piezas': [bm.group(1).strip()]}
                    prev_y = y0
                    continue

                sm = SUBNUM_RE.match(txt)
                if sm:
                    flush_item()
                    cur_item = {'pagina': pno, 'piezas': [sm.group(2).strip()]}
                    prev_y = y0
                    continue

                nm = NUM_RE.match(txt)
                if nm and len(nm.group(2).strip()) >= 15 and not txt.endswith(':'):
                    # Skip short section subheaders like "1.- Planificación territorial" when chapter uses N.M.-
                    if re.match(r'^\d+\.-', txt) and len(nm.group(2).strip()) < 45:
                        flush_item()
                    else:
                        flush_item()
                        cur_item = {'pagina': pno, 'piezas': [nm.group(2).strip()]}
                    prev_y = y0
                    continue

                # Continuation or prose paragraph
                gap = (y0 - prev_y) if prev_y is not None else 0.0
                if cur_item is not None and gap < 20.0:
                    cur_item['piezas'].append(txt)
                else:
                    flush_item()
                    if cur_para is None or gap >= 18.0:
                        flush_para()
                        cur_para = {'pagina': pno, 'piezas': [txt]}
                    else:
                        cur_para['piezas'].append(txt)
                prev_y = y0

        flush_item()
        flush_para()

        if ch_items:
            puntos.extend(ch_items)
        else:
            puntos.extend(ch_paras)

    return apartados, puntos


CFG = {
    'id': 'eh-bildu',
    'partido': 'Euskal Herria Bildu',
    'siglas': 'EH Bildu',
    'color': '#00c1a2',
    'claro': '#bff0e8',
    'comunidad': 'Navarra',
    'programa': 'Nafarrok · Programa electoral 2015',
    'subtitulo': 'Parlamento de Navarra 2015 (24M)',
    'elecciones': 'Elecciones al Parlamento de Navarra (24 de mayo de 2015)',
    'pdf': '/2015/autonomicas/navarra/programas/eh-bildu-programa-navarra-2015.pdf',
    'fuente': 'https://parlamentodenavarra.es/sites/default/files/misc/EH-Bildu_programa_electoral_2015.pdf',
    'paginas': 210,
    'fecha': '2015-04-27',
    'unidad': 'propuesta',
    'presentacion': '',
    'presentacion_titulo': 'Introducción',
    'observaciones': [
        'Programa electoral completo de EH Bildu para las elecciones al Parlamento de Navarra del 24 de mayo de 2015 (210 páginas).',
        'Se extraen las propuestas de los apartados «Medidas concretas para la legislatura 2015-2019» de los 26 capítulos; las «Ideas principales» y las «Bases ideológicas» introductorias no se cuentan.',
    ],
    'categorias': {i: cat for i, (_, _, _, cat) in enumerate(CAPITULOS, 1)},
    'excepciones': {},
    'retoques_titulos': {},
    'cifras': [
        {
            'valor': '20%',
            'unidad': 'brecha máxima',
            'texto': 'Limitar al 20 % la diferencia salarial entre el sector público y el concertado en servicios sociales',
            'contexto': 'no sea superior al 20%',
        },
        {
            'valor': '0,7%',
            'unidad': 'presupuestos',
            'texto': 'Asignar el 0,7 % de los Presupuestos a cooperación (empezando en el 0,2 % y llegando al 0,5 % al final de legislatura)',
            'contexto': 'asignar el 0,7% de los Presupuestos',
        },
        {
            'valor': '52%',
            'unidad': 'IRPF marginal',
            'texto': 'Recuperar el tipo marginal del 52 % en la escala del IRPF',
            'contexto': 'recuperando el marginal del 52%',
        },
        {
            'valor': '24%-28%',
            'unidad': 'Sociedades',
            'texto': 'Escala en Sociedades del 24 % hasta 200.000 euros de ganancias y del 28 % a partir de esa cuantía',
            'contexto': 'hasta 200.000€ el 24%, a partir de esa cuantía, el 28%',
        },
        {
            'valor': '1.075',
            'unidad': 'euros/mes',
            'texto': 'Reivindicar un salario mínimo interprofesional de 1.075 euros por encima del umbral de pobreza',
            'contexto': 'en 1.075 euros y trabajar para que se respete',
        },
    ],
    'plazos': [
        {
            'plazo': 'Inmediato',
            'texto': 'Convocar una Oferta Pública de Empleo inmediata en sanidad',
            'prueba': 'Oferta Pública de Empleo inmediata adecuada',
        },
        {
            'plazo': '2016',
            'texto': 'Incorporar en los Presupuestos de 2016 una partida que amplíe el Fondo de transferencias corrientes a entidades locales',
            'prueba': 'Presupuestos Generales de Navarra del ejercicio 2016 una consignación',
        },
    ],
    'orden_plazos': ['Inmediato', '2016'],
    'deroga': {
        'Derogación de la actual Ley Foral de Símbolos': 'Ley Foral de Símbolos',
    },
}

NOTA = (
    'El texto se extrae del PDF oficial de EH Bildu para las elecciones al Parlamento de Navarra de 2015 ({pdf}). '
    'Cada uno de los 26 capítulos forma un bloque y cada ítem del apartado «Medidas concretas para la legislatura 2015-2019» '
    'cuenta como una propuesta ({n} en total); las secciones de «Ideas principales» y «Bases ideológicas» no se cuentan. '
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
