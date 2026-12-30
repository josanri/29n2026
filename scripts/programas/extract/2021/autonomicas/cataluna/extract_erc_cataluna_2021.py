"""Extrae el programa electoral de ERC para las elecciones al Parlament de Catalunya del 14 de febrero de 2021 (187 páginas, catalán).

Maquetación del PDF (Word):
- Páginas 1-9: portada, índice (págs. 2-3), introducción y texto «Al costat de la gent».
- Páginas 10-187: 9 grandes bloques numerados (`1. REACTIVEM L'ECONOMIA PRODUCTIVA` a `9. REPÚBLICA DE DRETS I LLIBERTATS`).
- Las propuestas están numeradas correlativamente (`1.`, `2.`, `3.`...) dentro de cada apartado.
- La cabecera repetida («Eleccions al Parlament de Catalunya 2021 / Programa electoral») y los números de página se omiten.

Uso: python scripts/programas/extract_erc_cataluna_2021.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

# (pdf_start, pdf_end, titulo, categoria)  [pdf_page = printed_page + 1]
BLOQUES = [
    (10, 59, "Reactivem l'economia productiva", 'innovacion'),
    (60, 101, "Reforcem l'estat del benestar", 'social'),
    (102, 114, 'Reconciliem la feina amb la vida', 'empleo'),
    (115, 130, 'Reconnectem el territori', 'infraestructuras'),
    (131, 140, "Reaccionem davant l'emergència climàtica", 'energia'),
    (141, 155, 'Rellancem la cultura', 'identidad'),
    (156, 174, 'Responsabilitat i bon govern', 'democracia'),
    (175, 183, 'Reobrim-nos al món', 'exterior'),
    (184, 187, 'República de drets i llibertats', 'territorio'),
]

NUM_RE = re.compile(r'^(\d{1,3})\.\s+(.+)$')
BUL_RE = re.compile(r'^[•▪●\uf0b7-]\s+(.+)$')
HDR_RE = re.compile(r'^Eleccions al Parlament de Catalunya 2021\s*/\s*Programa electoral$', re.I)
BIG_BLK_RE = re.compile(r'^[1-9]\.\s+[A-ZÀÈÉÍÒÓÚÇ]{4,}')


def parse(doc):
    apartados = [{'titulo': tit, 'pagina': sp} for sp, _, tit, _ in BLOQUES]
    puntos = []

    for ap_idx, (sp, ep, tit, _) in enumerate(BLOQUES, 1):
        ch_items = []
        ch_paras = []
        cur = None
        cur_para = None

        def flush():
            nonlocal cur
            if cur:
                completo = unir(cur['piezas'])
                if len(completo) >= 20:
                    ch_items.append({
                        'apartado': ap_idx,
                        'pagina': cur['pagina'],
                        'piezas': cur['piezas'],
                    })
            cur = None

        def flush_para():
            nonlocal cur_para
            if cur_para:
                completo = unir(cur_para['piezas'])
                if len(completo) >= 35:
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
                    if y0 < 55 or y0 > 795:
                        continue
                    sz = max(round(s['size'], 1) for s in spans)
                    bold = any('Bold' in s['font'] for s in spans)
                    txt = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
                    if not txt or txt.isdigit() or HDR_RE.match(txt):
                        continue
                    raw.append((y0, x0, sz, bold, txt))

            raw.sort(key=lambda t: (round(t[0] / 3.0), t[1]))
            # Pair standalone number/bullet with text on same y
            lines = []
            i = 0
            while i < len(raw):
                y0, x0, sz, bold, txt = raw[i]
                if (re.match(r'^\d{1,3}\.$', txt) or txt in ('•', '▪', '●', '\uf0b7')) and i + 1 < len(raw) and abs(raw[i + 1][0] - y0) < 4.5:
                    ny0, nx0, nsz, nbold, ntxt = raw[i + 1]
                    lines.append((y0, nx0, nsz, nbold, True, ntxt))
                    i += 2
                else:
                    nm = NUM_RE.match(txt)
                    bm = BUL_RE.match(txt)
                    if nm and not BIG_BLK_RE.match(txt) and sz < 13.0:
                        lines.append((y0, x0, sz, bold, True, nm.group(2).strip()))
                    elif bm and sz < 13.0:
                        lines.append((y0, x0, sz, bold, True, bm.group(1).strip()))
                    else:
                        lines.append((y0, x0, sz, bold, False, txt))
                    i += 1

            prev_y = None
            for y0, x0, sz, bold, is_item, txt in lines:
                if not is_item and (sz >= 13.0 or BIG_BLK_RE.match(txt)):
                    flush()
                    flush_para()
                    prev_y = y0
                    continue

                if is_item:
                    flush()
                    flush_para()
                    cur = {'pagina': pno, 'piezas': [txt]}
                    prev_y = y0
                    continue

                gap = (y0 - prev_y) if prev_y is not None else 0.0
                if cur is not None and gap < 22.0:
                    cur['piezas'].append(txt)
                else:
                    flush()
                    if cur_para is None or gap >= 18.0:
                        flush_para()
                        cur_para = {'pagina': pno, 'piezas': [txt]}
                    else:
                        cur_para['piezas'].append(txt)
                prev_y = y0

        flush()
        flush_para()
        if ch_items:
            puntos.extend(ch_items)
        else:
            puntos.extend(ch_paras)

    return apartados, puntos


CFG = {
    'id': 'erc',
    'partido': 'Esquerra Republicana de Catalunya',
    'siglas': 'ERC',
    'color': '#f5a300',
    'claro': '#fbdc99',
    'comunidad': 'Cataluña',
    'programa': 'Al costat de la gent',
    'subtitulo': 'Eleccions al Parlament de Catalunya 2021 (14F)',
    'elecciones': 'Elecciones al Parlament de Catalunya (14 de febrero de 2021)',
    'pdf': '/2021/autonomicas/cataluna/programas/erc-programa-cataluna-2021.pdf',
    'fuente': 'https://img.beteve.cat/wp-content/uploads/2021/01/programa-electoral-erc-eleccions-2021.pdf',
    'paginas': 187,
    'fecha': '2021-01-28',
    'unidad': 'propuesta',
    'presentacion': '',
    'presentacion_titulo': 'Introducció',
    'observaciones': [
        'Programa electoral completo de Esquerra Republicana de Catalunya para las elecciones al Parlament del 14 de febrero de 2021 (187 páginas, copia de Betevé), en catalán original sin traducción al castellano.',
        'Cada punto numerado en los 9 bloques (páginas 10 a 187) cuenta como una propuesta; la introducción (páginas 4 a 9) y los párrafos de diagnóstico no se cuentan.',
    ],
    'categorias': {i: cat for i, (_, _, _, cat) in enumerate(BLOQUES, 1)},
    'excepciones': {},
    'retoques_titulos': {},
    'cifras': [
        {
            'valor': '65 M€',
            'unidad': '2021-2025',
            'texto': 'Desplegar el Programa de Producción Agrícola Sostenible con 65 millones entre 2021 y 2025',
            'contexto': '65 M€ entre 2021-2025',
        },
        {
            'valor': '400 M€',
            'unidad': '2021-2025',
            'texto': 'Ejecutar el programa de Transición energética con 400 millones entre 2021 y 2025',
            'contexto': '400 M€ entre 2021-2025',
        },
        {
            'valor': '692,5 M€',
            'unidad': '2021-2025',
            'texto': 'Programa de modernización de regadíos (692,5 M€ en 2021-2025 y otros 692,5 M€ en 2026-2032)',
            'contexto': '692,5M€ entre 2021-2025',
        },
        {
            'valor': '200 M€',
            'unidad': '2021-2025',
            'texto': 'Programa de nuevas cadenas de valor basadas en la bioeconomía con 200 millones entre 2021 y 2025',
            'contexto': '200 M€ entre 2021-2025',
        },
        {
            'valor': '0,7%',
            'unidad': 'cooperación 2030',
            'texto': 'Incrementar el presupuesto de cooperación con el horizonte del 0,7 % para 2030',
            'contexto': 'horitzó del 0,7% per al 2030',
        },
    ],
    'plazos': [
        {
            'plazo': '2021-2025',
            'texto': 'Desplegar el Programa de Producción Sostenible (65 M€)',
            'prueba': '65 M€ entre 2021-2025',
        },
        {
            'plazo': '2021-2025',
            'texto': 'Ejecutar el programa de Transición energética (400 M€)',
            'prueba': '400 M€ entre 2021-2025',
        },
        {
            'plazo': '2030',
            'texto': 'Alcanzar el horizonte del 0,7 % en cooperación al desarrollo',
            'prueba': 'horitzó del 0,7% per al 2030',
        },
    ],
    'orden_plazos': ['2021-2025', '2030'],
    'deroga': {
        'Instar l’estat espanyol a derogar a la llei d’estrangeria': 'Ley de Extranjería',
        'exigint la derogació de les reformes laborals': 'Reformas laborales del PP y del PSOE',
        'derogació de l’article 315.3 de la llei orgànica del Codi Penal': 'Artículo 315.3 del Código Penal',
    },
}

NOTA = (
    'El texto se extrae del PDF del programa electoral de ERC para el 14F de 2021 ({pdf}, copia de Betevé), en catalán original. '
    'Los 9 grandes bloques del índice (páginas 10 a 187) forman los bloques y cada punto numerado cuenta como una propuesta ({n} en total); '
    'la introducción (páginas 4 a 9) y los textos introductorios no se cuentan. '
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
