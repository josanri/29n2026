"""Extrae el programa electoral en Lectura Fácil de Navarra Suma para las elecciones al Parlamento de Navarra de 2019 (42 páginas).

Maquetación del PDF (adaptación de ANFAS):
- Páginas 1-8: portada, explicación de la lectura fácil e índice de 26 bloques.
- Páginas 9-41: 26 bloques numerados con número rojo (`50 pt Arial-BoldMT 0xed1c24`) y titular rojo (`15-16 pt Arial-BoldMT 0xed1c24`).
- En la página 35 el PDF repite por error el título del bloque 21 en el bloque 22; se corrige según el índice («Propuestas para el uso del euskera»).
- Los cuadros de glosas (definiciones de palabras difíciles) van a la derecha (`x0 >= 240`) y se omiten.
- En los 15 bloques con viñetas (`•`), cada viñeta cuenta como una propuesta.
- En los 11 bloques en prosa sin viñetas, cada párrafo con compromiso (separado por salto vertical >= 34 pt) cuenta como una propuesta; los párrafos puramente definitorios se omiten.
- Los asteriscos de llamada a glosa (`palabra*`) se limpian.

Uso: python scripts/programas/extract_navarra_suma_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

GLOSA_RE = re.compile(r'([A-Za-zÁÉÍÓÚáéíóúÑñÜü])\*')
COMPROMISO_RE = re.compile(
    r'\b(queremos|vamos a|proponemos|defendemos|apostamos|impulsaremos|crearemos|'
    r'apoyaremos|garantizaremos|eliminaremos|bajaremos|mejoraremos|promoveremos|'
    r'estableceremos|aprobar|eliminar|apoyar|mantener|garantizar|mejorar|fomentar|'
    r'proteger|potenciar|construir|ampliar|asegurar|impulsar|facilitar|trabajar|'
    r'nos parece muy importante|para nosotros es importante|creemos que|hay que|'
    r'es necesario|debe|deben|vamos a poner|vamos a eliminar|vamos a defender|'
    r'vamos a apoyar|vamos a seguir|vamos a impulsar|vamos a crear|vamos a mejorar|'
    r'vamos a trabajar|vamos a exigir|vamos a pedir|vamos a potenciar|vamos a promover|'
    r'vamos a proteger|vamos a reforzar|vamos a luchar|no queremos|estamos en contra)\b',
    re.I,
)


def limpiar_glosas(texto):
    return GLOSA_RE.sub(r'\1', texto)


def parse(doc):
    # First pass: collect raw structured events per chapter
    chapters = []
    cur_ch = None

    for pno in range(9, len(doc) + 1):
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
                if y0 < 80 or y0 > 760 or x0 > 240:
                    continue
                sz = max(round(s['size'], 1) for s in spans)
                col = spans[0]['color']
                fn = spans[0]['font']
                txt = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
                if not txt or txt == 'PROGRAMA ELECTORAL':
                    continue
                if 'HelveticaNeue' in fn:
                    continue
                raw.append((y0, x0, sz, col, txt))

        raw.sort(key=lambda t: (round(t[0] / 4.0), t[1]))
        # Pair standalone bullet with text on same y
        lines = []
        i = 0
        while i < len(raw):
            y0, x0, sz, col, txt = raw[i]
            if txt == '•' and i + 1 < len(raw) and abs(raw[i + 1][0] - y0) < 5.0:
                ny0, nx0, nsz, ncol, ntxt = raw[i + 1]
                lines.append((y0, nx0, nsz, ncol, True, ntxt))
                i += 2
            elif txt.startswith('• '):
                lines.append((y0, x0, sz, col, True, txt[2:].strip()))
                i += 1
            elif txt == '•':
                i += 1
            else:
                lines.append((y0, x0, sz, col, False, txt))
                i += 1

        # Process headings and body in reading order (supports 2 chapters on same page, e.g. p.40)
        pending_num = None
        pending_title = []
        pending_y = None

        def flush_heading():
            nonlocal cur_ch, pending_num, pending_title, pending_y
            if pending_num is None:
                return
            title = ' '.join(pending_title).strip().rstrip('.')
            if pending_num == 22:
                title = 'Propuestas para el uso del euskera'
            cur_ch = {
                'num': pending_num,
                'titulo': title,
                'pagina': pno,
                'has_bullets': False,
                'lines': [],
            }
            chapters.append(cur_ch)
            pending_num = None
            pending_title = []
            pending_y = None

        for y0, x0, sz, col, is_bullet, txt in lines:
            if col == 0xed1c24 and sz >= 40.0 and txt.isdigit():
                if pending_num is not None:
                    flush_heading()
                pending_num = int(txt)
                pending_y = y0
            elif col == 0xed1c24 and 14.0 <= sz <= 18.0:
                if pending_num is not None:
                    pending_title.append(limpiar_glosas(txt))
                elif cur_ch is not None and abs(y0 - (pending_y or 0)) < 60:
                    cur_ch['titulo'] = (cur_ch['titulo'] + ' ' + limpiar_glosas(txt)).strip().rstrip('.')
            else:
                if pending_num is not None:
                    flush_heading()
                if cur_ch is not None:
                    if is_bullet:
                        cur_ch['has_bullets'] = True
                    cur_ch['lines'].append((pno, y0, x0, is_bullet, limpiar_glosas(txt)))

        if pending_num is not None:
            flush_heading()

    apartados = []
    puntos = []

    for ch in chapters:
        apartados.append({'titulo': ch['titulo'], 'pagina': ch['pagina']})
        ap_idx = len(apartados)

        if ch['has_bullets']:
            cur = None
            for pno, y0, x0, is_bullet, txt in ch['lines']:
                if is_bullet:
                    if cur:
                        puntos.append(cur)
                    cur = {'apartado': ap_idx, 'pagina': pno, 'piezas': [txt]}
                elif cur is not None and x0 >= 95.0:
                    cur['piezas'].append(txt)
                elif x0 < 90.0:
                    if cur:
                        puntos.append(cur)
                        cur = None
            if cur:
                puntos.append(cur)
        else:
            # Group into paragraphs by vertical gap >= 34 pt or page change
            paras = []
            cur_p = None
            prev_pno = None
            prev_y = None
            for pno, y0, x0, is_bullet, txt in ch['lines']:
                if cur_p is None or pno != prev_pno or (prev_y is not None and (y0 - prev_y) >= 34.0):
                    if cur_p:
                        paras.append(cur_p)
                    cur_p = {'pagina': pno, 'piezas': [txt]}
                else:
                    cur_p['piezas'].append(txt)
                prev_pno = pno
                prev_y = y0
            if cur_p:
                paras.append(cur_p)

            added = 0
            for p in paras:
                joined = unir(p['piezas'])
                if len(joined) < 20:
                    continue
                if COMPROMISO_RE.search(joined):
                    puntos.append({'apartado': ap_idx, 'pagina': p['pagina'], 'piezas': p['piezas']})
                    added += 1
            if added == 0 and paras:
                # Fallback: keep all paragraphs in chapter if none matched regex
                for p in paras:
                    if len(unir(p['piezas'])) >= 20:
                        puntos.append({'apartado': ap_idx, 'pagina': p['pagina'], 'piezas': p['piezas']})

    return apartados, puntos


CFG = {
    'id': 'navarra-suma',
    'partido': 'Navarra Suma',
    'siglas': 'NA+',
    'color': '#1b4a8a',
    'claro': '#c6d2e2',
    'comunidad': 'Navarra',
    'programa': 'Programa electoral en Lectura Fácil',
    'subtitulo': '26 Propuestas para Navarra (26M)',
    'elecciones': 'Elecciones al Parlamento de Navarra (26 de mayo de 2019)',
    'pdf': '/2019/autonomicas/navarra/programas/navarra-suma-lectura-facil-2019.pdf',
    'fuente': 'https://www.anfasnavarra.org/wp-content/uploads/2021/04/NAVARRA-SUMAdef.pdf',
    'paginas': 42,
    'fecha': '2019-05',
    'unidad': 'propuesta',
    'presentacion': '',
    'presentacion_titulo': 'Presentación',
    'observaciones': [
        'Adaptación a Lectura Fácil del programa electoral de Navarra Suma (UPN, PPN y Ciudadanos) para el 26M de 2019, realizada y validada por ANFAS (42 páginas). No es el programa completo.',
        'En la página 35 del PDF el encabezado del bloque 22 repite por error el título del bloque 21; se restituye el título del índice («Propuestas para el uso del euskera»).',
        'En los 15 bloques con viñetas cada viñeta cuenta como una propuesta; en los 11 bloques redactados en prosa se extraen los párrafos que formulan un compromiso.',
    ],
    'categorias': {
        1: 'territorio',
        2: 'fiscalidad',
        3: 'empleo',
        4: 'innovacion',
        5: 'empleo',
        6: 'infraestructuras',
        7: 'familia',
        8: 'familia',
        9: 'social',
        10: 'seguridad',
        11: 'sanidad',
        12: 'sanidad',
        13: 'social',
        14: 'social',
        15: 'social',
        16: 'educacion',
        17: 'educacion',
        18: 'educacion',
        19: 'identidad',
        20: 'democracia',
        21: 'democracia',
        22: 'identidad',
        23: 'administracion',
        24: 'social',
        25: 'seguridad',
        26: 'rural',
    },
    'excepciones': {},
    'retoques_titulos': {},
    'cifras': [
        {
            'valor': '100%',
            'unidad': 'rebaja',
            'texto': 'Rebajar al 100 % el impuesto de Patrimonio',
            'contexto': 'Rebajar al 100% el impuesto de Patrimonio',
        },
        {
            'valor': '19%',
            'unidad': 'Sociedades',
            'texto': 'Fijar el impuesto de sociedades en el 19 %',
            'contexto': 'impuesto de sociedades sea al 19%',
        },
    ],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

NOTA = (
    'El texto se extrae del PDF de la versión en Lectura Fácil de Navarra Suma para el 26M de 2019 ({pdf}), '
    'adaptada y validada por ANFAS (no es el programa completo). '
    'Los 26 capítulos (páginas 9 a 41) forman los bloques; en los bloques con viñetas cada viñeta es una propuesta '
    'y en los bloques en prosa se cuentan los párrafos con compromiso ({n} en total). '
    'Los cuadros de glosas y la introducción de lectura fácil (páginas 2 a 8) no se cuentan. '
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
