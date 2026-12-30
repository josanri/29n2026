"""Extrae las propuestas del programa de PACMA para las elecciones a las Corts Valencianes de 2015 (49 páginas).

Maquetación del PDF (InDesign, dos columnas x < 290 y x >= 290, tipografías Gobold y Myriad Pro):
- Página 2: «0 / INTRODUCCIÓN» (presentación). Páginas 3-6: índice. Página 49: contraportada.
- Páginas 7-48: 8 bloques temáticos precedidos por portadillas (`Gobold` 48 pt blanco).
- Cada propuesta comienza con sangría francesa en `x ≈ 76.4` (col. izq.) o `x ≈ 313.2` (col. der.) y continúa en `x ≈ 82.1` o `x ≈ 318.8`.
- Los párrafos introductorios en `MyriadPro-Light` a margen normal (`x ≈ 70.7` / `307.5`) y los rótulos `Gobold` no se cuentan como medidas.

Uso: python scripts/programas/extract_pacma_cv_2015.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from prog_lib import ejecutar, unir  # noqa: E402


def spans_text(spans):
    out = ''
    prev = None
    for s in spans:
        piece = s['text']
        gap = s['bbox'][0] - prev['bbox'][2] if prev else 0
        if (out and not out.endswith((' ', '\t')) and not piece.startswith((' ', '\t'))
                and gap > 0.15 * s['size'] and not re.match(r'^[,.;:)]', piece)):
            out += ' '
        out += piece
        prev = s
    return out.replace('\xa0', ' ').strip()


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

    for pno in range(7, len(doc)):  # skip p49 back cover
        page = doc[pno - 1]
        cols = [[], []]
        is_divider = False
        for b in page.get_text('dict')['blocks']:
            if b.get('type') != 0:
                continue
            for l in b['lines']:
                spans = [s for s in l['spans'] if s['text'].strip()]
                if not spans:
                    continue
                x0, y0 = l['bbox'][0], l['bbox'][1]
                sz = max(round(s['size'], 1) for s in spans)
                fn0 = spans[0]['font']
                if 'Gobold' in fn0 and sz >= 40.0:
                    is_divider = True
                    break
                if y0 < 95 or y0 > 760:
                    continue
                txt = spans_text(spans)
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

                if abs(x0 - start_x) < 2.5 and 'Myriad' in fn0:
                    flush_item()
                    cur_item = {'pagina': pno, 'piezas': [txt]}
                    continue

                if cur_item is not None and abs(x0 - cont_x) < 2.5 and 'Myriad' in fn0:
                    cur_item['piezas'].append(txt)
                    continue

                if abs(x0 - (start_x - 5.7)) < 2.5:
                    flush_item()

    flush_item()
    return apartados, puntos


def get_presentacion(doc):
    piezas = []
    for b in doc[1].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            sp = l['spans'][0]
            y0 = l['bbox'][1]
            if y0 < 95 or y0 > 760 or 'Gobold' in sp['font']:
                continue
            t = spans_text(l['spans'])
            if t and 'Myriad' in sp['font']:
                piezas.append((0 if l['bbox'][0] < 290 else 1, y0, t))
    piezas.sort()
    return unir([t for _, _, t in piezas])


CFG = {
    'id': 'pacma',
    'partido': 'Partido Animalista Contra el Maltrato Animal',
    'siglas': 'PACMA',
    'comunidad': 'Comunitat Valenciana',
    'color': '#a5be1e',
    'claro': '#e8f0bf',
    'programa': 'Programa electoral Elecciones Autonómicas 24 de mayo de 2015',
    'subtitulo': 'Por los animales, el medio ambiente y la justicia social',
    'elecciones': 'Elecciones a las Corts Valencianes · 24 de mayo de 2015',
    'pdf': '/2015/autonomicas/comunitat-valenciana/programas/pacma-corts-2015.pdf',
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/corts_valencianes/2015/pacma_autonomicas2015.pdf',
    'paginas': 49,
    'fecha': '2015-05-06',
    'unidad': 'propuesta',
    'total': 154,
    'observaciones': [
        'Programa marco autonómico de PACMA para las elecciones del 24 de mayo de 2015 (49 páginas), archivado por la Biblioteca de la Generalitat Valenciana.',
        'Recoge 8 bloques temáticos (páginas 7 a 48); cada ítem con sangría francesa cuenta como una propuesta y los párrafos introductorios de contexto no se cuentan.',
    ],
    'presentacion': get_presentacion,
    'presentacion_titulo': 'Introducción',
    'categorias': {
        1: 'rural',
        2: 'empleo',
        3: 'sanidad',
        4: 'educacion',
        5: 'social',
        6: 'democracia',
        7: 'infraestructuras',
        8: 'energia',
    },
    'excepciones': {
        'justicia': [4, 6, 7, 8, 11, 12, 13, 14, 19],
        'seguridad': [5, 80],
        'identidad': [2, 20, 21, 22, 23, 24, 25, 26, 48, 49, 50, 51, 81, 82, 83, 84, 85, 86],
        'fiscalidad': [34, 54, 55, 61],
        'sanidad': [40],
        'educacion': [41, 42],
        'innovacion': [43, 44, 45, 46, 47, 87, 88, 89, 90, 91],
        'rural': [52, 53, 56, 57, 58, 59, 60, 151, 152],
        'vivienda': [62, 63, 64, 65, 149],
        'emergencias': [135, 136, 137, 138, 139, 140, 141],
    },
    'cifras': [
        {'valor': '40', 'unidad': '% IRPF', 'texto': 'Deducción del 40 % del IRPF (hasta 4.000 €) para socios de cooperativas agrarias', 'contexto': 'para los agricultores socios de cooperativas de trabajo asociado'},
        {'valor': '40', 'unidad': '% IRPF', 'texto': 'Deducción del 40 % del IRPF por primer contrato indefinido en agricultura', 'contexto': 'para profesionales de la agricultura que realicen el primer contrato laboral indefinido'},
        {'valor': '18', 'unidad': 'meses', 'texto': 'Expropiación a los 18 meses de inmuebles vacíos de bancos', 'contexto': 'dieciocho meses de los inmuebles vacíos'},
        {'valor': '2', 'unidad': '%', 'texto': 'Inspecciones para cumplir la reserva del 2 % para diversidad funcional', 'contexto': 'reservar el 2% de los puestos'},
        {'valor': '2', 'unidad': 'x', 'texto': 'Dedicar a prevención de incendios el doble de recursos que a extinción', 'contexto': 'doble de recursos económicos que actualmente se están destinando a la extinción'},
        {'valor': '70', 'unidad': '%', 'texto': 'Rehabilitación integral con al menos 70 % de ahorro energético', 'contexto': 'reducción de al menos el 70% del consumo energético'},
    ],
    'plazos': [
        {'plazo': 'Inmediato', 'texto': 'Retirada inmediata de subvenciones públicas a espectáculos con animales', 'prueba': 'Retirada inmediata de las subvenciones públicas'},
        {'plazo': 'Inmediato', 'texto': 'Derogación inmediata de los cupos de caza del lobo', 'prueba': 'Derogación inmediata de los cupos de caza del lobo'},
        {'plazo': 'Inmediato', 'texto': 'Implantación inmediata de más controles en explotaciones ganaderas', 'prueba': 'Implantación de forma inmediata de un mayor número de controles'},
    ],
    'orden_plazos': ['Inmediato'],
    'deroga': {
        'cupos de caza del lobo': 'Cupos de caza del lobo',
    },
}

NOTA = (
    'El texto se extrae del PDF de PACMA para las elecciones autonómicas de 2015 ({pdf}). '
    'Cada uno de los 8 capítulos es un bloque y cada propuesta destacada con sangría francesa cuenta como una propuesta ({n} en total); '
    'el título es su primera frase. La categoría parte del capítulo (sin categoría específica de protección animal, se asigna la más próxima). '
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
