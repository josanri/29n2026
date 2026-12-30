"""Extrae el programa electoral de Coalición Canaria y Unidos por Gran Canaria (CCa-UxGC) para el Cabildo de Gran Canaria de 2019 (16 páginas).

Maquetación del PDF (Word):
- Página 1: portada.
- Páginas 2-16: 17 bloques romanos (`I. EL CABILDO` a `XVII. ANIMALES`) con propuestas numeradas correlativamente (`1.`, `2.`...).

Uso: python scripts/programas/extract_uxgc_cc_gc_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

ROM_RE = re.compile(r'^[IVXL]+\.$')
NUM_RE = re.compile(r'^(\d{1,3})\.\s+(.+)$')

CATEGORIAS = {
    1: 'administracion',
    2: 'fiscalidad',
    3: 'social',
    4: 'empleo',
    5: 'innovacion',
    6: 'infraestructuras',
    7: 'territorio',
    8: 'identidad',
    9: 'infraestructuras',
    10: 'vivienda',
    11: 'rural',
    12: 'exterior',
    13: 'identidad',
    14: 'educacion',
    15: 'social',
    16: 'energia',
    17: 'rural',
}


def parse(doc):
    apartados = []
    puntos = []
    cur_ap = 0
    cur = None

    def flush():
        nonlocal cur
        if cur and cur_ap > 0:
            completo = unir(cur['piezas'])
            if len(completo) >= 15:
                puntos.append({
                    'apartado': cur_ap,
                    'pagina': cur['pagina'],
                    'piezas': cur['piezas'],
                })
        cur = None

    for pno in range(2, len(doc) + 1):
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
                if y0 < 40 or y0 > 790:
                    continue
                txt = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
                if not txt or txt.isdigit():
                    continue
                raw.append((y0, x0, txt))

        raw.sort(key=lambda t: (round(t[0] / 3.0), t[1]))
        # Pair Roman numeral or standalone "N." with text on same y
        lines = []
        i = 0
        while i < len(raw):
            y0, x0, txt = raw[i]
            if ROM_RE.match(txt) and i + 1 < len(raw) and abs(raw[i + 1][0] - y0) < 5.0:
                lines.append((y0, x0, 'HDR', raw[i + 1][2]))
                i += 2
            elif re.match(r'^\d{1,3}\.$', txt) and i + 1 < len(raw) and abs(raw[i + 1][0] - y0) < 5.0:
                lines.append((y0, x0, 'NUM', raw[i + 1][2]))
                i += 2
            else:
                lines.append((y0, x0, 'BODY', txt))
                i += 1

        for y0, x0, kind, txt in lines:
            if kind == 'HDR':
                flush()
                apartados.append({'titulo': txt, 'pagina': pno})
                cur_ap = len(apartados)
                continue
            if cur_ap == 0:
                continue
            if kind == 'NUM':
                flush()
                cur = {'pagina': pno, 'piezas': [txt]}
                continue
            m = NUM_RE.match(txt)
            if m:
                flush()
                cur = {'pagina': pno, 'piezas': [m.group(2).strip()]}
            elif cur is not None:
                cur['piezas'].append(txt)

    flush()
    return apartados, puntos


CFG = {
    'id': 'uxgc-cc-gran-canaria',
    'partido': 'Coalición Canaria – Unidos por Gran Canaria (Cabildo de Gran Canaria)',
    'siglas': 'CCa-UxGC',
    'color': '#ffd200',
    'claro': '#fff4b8',
    'comunidad': 'Canarias',
    'programa': 'Programa electoral · Cabildo de Gran Canaria',
    'subtitulo': 'Elecciones Insulares Mayo 2019 (26M)',
    'elecciones': 'Elecciones municipales e insulares (26 de mayo de 2019)',
    'pdf': '/2019/municipales/programas/uxgc-cc-gran-canaria-2019.pdf',
    'fuente': 'https://coalicioncanaria.org/wp-content/uploads/2019/05/Programa_Electoral_UxGC_CC_Cabildo.pdf',
    'paginas': 16,
    'fecha': '2019-05-15',
    'unidad': 'propuesta',
    'presentacion': '',
    'presentacion_titulo': 'Presentación',
    'observaciones': [
        'Programa electoral de la coalición Coalición Canaria – Unidos por Gran Canaria para el Cabildo Insular de Gran Canaria en las elecciones del 26 de mayo de 2019 (16 páginas).',
    ],
    'categorias': CATEGORIAS,
    'excepciones': {},
    'retoques_titulos': {},
    'cifras': [
        {
            'valor': '15 millones de euros',
            'unidad': 'al año como mínimo para el Plan de Cooperación Municipal',
            'texto': 'Plan de Cooperación Municipal con al menos 15 millones al año',
            'contexto': 'cantidad mínima de 15 millones de Euros al año',
        },
        {
            'valor': '3 millones de euros',
            'unidad': 'al año como mínimo para las mancomunidades',
            'texto': 'Plan de Cooperación con Mancomunidades con al menos 3 millones al año',
            'contexto': 'Mancomunidades con 3 millones de euros al año',
        },
        {
            'valor': '50 %',
            'unidad': 'del patrocinio adelantado',
            'texto': 'Adelantar la mitad del patrocinio acordado a los clubes de élite',
            'contexto': 'adelantaremos el 50% del importe acordado',
        },
    ],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

NOTA = (
    'El texto se extrae del PDF oficial de CCa-UxGC para el Cabildo de Gran Canaria de 2019 ({pdf}). '
    'Los 17 bloques romanos forman los bloques y cada punto numerado cuenta como una propuesta ({n} en total). '
    'La categoría es la del bloque. El número de página es el del PDF.'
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
