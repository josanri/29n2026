"""Extrae el programa electoral de Junts pel Sí para las elecciones al Parlament de Catalunya del 27 de septiembre de 2015 (125 páginas, catalán).

Maquetación del PDF:
- Páginas 2-30: índice, preámbulo e introducción.
- Páginas 32-125: 3 grandes bloques divididos en 8 apartados temáticos (`BLOC 1`, `2.1` a `2.4`, `3.1` a `3.3`).
- Cada propuesta está marcada con viñeta `•` (`Symbol`, x ≈ 112) seguida del texto en `ArialMT` (x ≈ 130).
- Los párrafos introductorios en prosa (x ≈ 94) y pies de página (y > 780) se omiten.

Uso: python scripts/programas/extract_jxsi_cataluna_2015.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

BLK_RE = re.compile(
    r'^(?:BLOC\s+1\.?-?\s*(.+)|2\.\s*([1-4])\.\s*(.+)|3\.\s*([1-3])\.?\s+(.+))$'
)


def parse(doc):
    apartados = []
    puntos = []
    cur_ap = 0
    cur_item = None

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

    for pno in range(32, len(doc) + 1):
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
                if y0 > 780 or y0 < 55:
                    continue
                txt = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
                if not txt or txt == 'Compromís per la llibertat':
                    continue
                sz = max(round(s['size'], 1) for s in spans)
                fn0 = spans[0]['font']
                bold = any('Bold' in s['font'] for s in spans)
                raw.append((y0, x0, sz, fn0, bold, txt))

        raw.sort(key=lambda t: (round(t[0] / 3.0), t[1]))
        # Pair standalone Symbol bullet with text on same y
        lines = []
        i = 0
        while i < len(raw):
            y0, x0, sz, fn0, bold, txt = raw[i]
            if txt in ('•', '!', '▪', '●') and i + 1 < len(raw) and abs(raw[i + 1][0] - y0) < 4.5:
                ny0, nx0, nsz, nfn0, nbold, ntxt = raw[i + 1]
                lines.append((y0, nx0, nsz, nfn0, nbold, True, ntxt))
                i += 2
            elif txt.startswith(('• ', '! ', '▪ ', '● ')):
                lines.append((y0, x0, sz, fn0, bold, True, txt[2:].strip()))
                i += 1
            elif txt in ('•', '!', '▪', '●'):
                i += 1
            else:
                lines.append((y0, x0, sz, fn0, bold, False, txt))
                i += 1

        for y0, x0, sz, fn0, bold, is_bullet, txt in lines:
            if sz >= 24.0:
                flush_item()
                continue

            if sz >= 11.5 and bold and not is_bullet:
                m = BLK_RE.match(txt)
                if m:
                    flush_item()
                    title = (m.group(1) or m.group(3) or m.group(5) or txt).strip()
                    apartados.append({'titulo': title, 'pagina': pno})
                    cur_ap = len(apartados)
                    continue
                else:
                    flush_item()
                    continue

            if cur_ap == 0:
                continue

            if is_bullet:
                flush_item()
                cur_item = {'pagina': pno, 'piezas': [txt]}
                continue

            # Continuation of bullet item sits indented (x0 >= 115)
            if cur_item is not None and x0 >= 115.0:
                cur_item['piezas'].append(txt)
            elif x0 < 105.0:
                flush_item()

    flush_item()
    return apartados, puntos


CFG = {
    'id': 'jxsi',
    'partido': 'Junts pel Sí',
    'siglas': 'JxSí',
    'color': '#019e97',
    'claro': '#e6f7f6',
    'comunidad': 'Cataluña',
    'programa': 'Programa electoral Junts pel Sí (Compromís per la llibertat)',
    'subtitulo': 'Eleccions al Parlament de Catalunya 2015 (27S)',
    'elecciones': 'Elecciones al Parlament de Catalunya (27 de septiembre de 2015)',
    'pdf': '/2015/autonomicas/cataluna/programas/jxsi-programa-cataluna-2015.pdf',
    'fuente': 'https://juntspelsi.s3.amazonaws.com/assets/150905_Programa_electoral_v1.pdf',
    'paginas': 125,
    'fecha': '2015-09',
    'unidad': 'propuesta',
    'presentacion': '',
    'presentacion_titulo': 'Preàmbul',
    'observaciones': [
        'Programa electoral completo de Junts pel Sí para las elecciones al Parlament de Catalunya del 27 de septiembre de 2015 (125 páginas), en catalán original sin traducción al castellano.',
        'El preámbulo y la introducción (páginas 2 a 30) y los párrafos de diagnóstico en prosa no se cuentan como medidas; cada ítem con viñeta cuenta como una propuesta.',
    ],
    'categorias': {
        1: 'territorio',
        2: 'social',
        3: 'fiscalidad',
        4: 'democracia',
        5: 'exterior',
        6: 'social',
        7: 'empleo',
        8: 'democracia',
    },
    'retoques_titulos': {},
    'excepciones': {},
    'cifras': [
        {
            'valor': '30%',
            'unidad': '% del PIB',
            'texto': 'Inversión progresiva en polítiques socials hasta el 30 % del PIB',
            'contexto': 'fins al 30% del PIB',
        },
        {
            'valor': '100%',
            'unidad': '% renovable',
            'texto': 'Pacto nacional para alcanzar una producción energética 100 % renovable en 2050',
            'contexto': 'producció energètica 100% renovable',
        },
    ],
    'plazos': [
        {
            'plazo': '2016',
            'texto': 'Activar la reforma horaria mediante comisión parlamentaria y programa del Govern',
            'prueba': 'Activar la reforma horària el 2016',
        },
        {
            'plazo': '2050',
            'texto': 'Alcanzar una producción energética 100 % renovable',
            'prueba': 'assolir l’any 2050 una producció energètica 100% renovable',
        },
    ],
    'orden_plazos': ['2016', '2050'],
    'deroga': {},
}

NOTA = (
    'El texto se extrae del PDF oficial de Junts pel Sí para el 27S de 2015 ({pdf}), en catalán original. '
    'Los 8 grandes apartados temáticos (páginas 32 a 125) forman los bloques y cada ítem con viñeta cuenta como una propuesta ({n} en total); '
    'el título es su primera frase. El preámbulo, la introducción (páginas 2 a 30) y los párrafos introductorios en prosa no se cuentan. '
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
