"""Extrae el programa de Ciudadanos para las elecciones al Parlamento Europeo (9J 2024, 7 páginas).

Maquetación del PDF (Adobe InDesign, tipografía CircularStd):
- Página 2: presentación («70 compromisos del "Equipo España"»).
- Páginas 3 a 7: 7 bloques romanos («I.» a «VII.» en `CircularStd-Black` 19 pt naranja `0xf05323`) con
  70 compromisos numerados («1» a «69» + «+1» en 24 pt naranja a la izquierda, x < 75, y su texto en 11 pt
  negro a la derecha, x >= 80). Cada bloque de texto se empareja con su número por coordenada vertical `y`.

Uso: python scripts/programas/extract_cs_eu_2024.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

TOTAL = 70


def presentacion(doc):
    piezas = []
    for b in doc[1].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = sorted(l['spans'], key=lambda x: x['bbox'][0])
            txt = ''.join(x['text'] for x in s).strip()
            if txt and round(s[0]['size'], 1) == 14.0:
                piezas.append((l['bbox'][1], txt))
    piezas.sort()
    return unir([t for _, t in piezas])


def parse(doc):
    apartados, puntos = [], []
    for numero in range(3, 8):
        headings, nums, textos = [], [], []
        for b in doc[numero - 1].get_text('dict')['blocks']:
            for l in b.get('lines', []):
                s = sorted(l['spans'], key=lambda x: x['bbox'][0])
                txt = ''.join(x['text'] for x in s).replace('\xad', '').strip()
                if not txt or l['bbox'][1] > 790:
                    continue
                sz, col, x, y = round(s[0]['size'], 1), s[0]['color'], l['bbox'][0], l['bbox'][1]
                if sz == 19.0 and col == 0xf05323:
                    headings.append((y, txt))
                elif sz == 24.0 and col == 0xf05323 and x < 75:
                    nums.append((y, txt))
                elif sz == 11.0 and col == 0x0 and x >= 78:
                    textos.append((y, txt))
        headings.sort()
        nums.sort()
        textos.sort()

        # Agrupar líneas de encabezados romanos (ej. p.5 tiene III arriba y IV en y=541)
        pag_aps = []
        for y, t in headings:
            if re.match(r'^[IVX]+\.\s*', t):
                apartados.append({'titulo': re.sub(r'^[IVX]+\.\s*', '', t), 'pagina': numero})
                pag_aps.append((y, len(apartados)))
            elif pag_aps:
                apartados[pag_aps[-1][1] - 1]['titulo'] += ' ' + t

        # Emparejar cada línea de texto con el número cuyo y esté inmediatamente arriba (y_num <= y_txt + 6)
        buckets = {i: [] for i in range(len(nums))}
        for yt, t in textos:
            idx = 0
            for i, (yn, _) in enumerate(nums):
                if yn <= yt + 6:
                    idx = i
            buckets[idx].append(t)

        for i, (yn, _nlabel) in enumerate(nums):
            ap_id = pag_aps[0][1]
            for ya, aid in pag_aps:
                if ya < yn:
                    ap_id = aid
            puntos.append({'apartado': ap_id, 'pagina': numero, 'piezas': buckets[i]})

    return apartados, puntos


CFG = {
    'id': 'cs', 'partido': 'Ciudadanos', 'siglas': 'Cs',
    'color': '#f48f1d', 'claro': '#fce3c6',
    'programa': '70 compromisos del Equipo España',
    'subtitulo': 'Programa electoral de Ciudadanos para las elecciones al Parlamento Europeo del 9 de junio de 2024',
    'elecciones': 'Elecciones al Parlamento Europeo · 9 de junio de 2024',
    'pdf': '/programas/cs-europeas-2024.pdf', 'paginas': 7, 'fecha': '2024-05-24',
    'fuente': 'https://www.ciudadanos-cs.org/var/public/documentos/2024-05/programa-electoral-9j-europeas.pdf',
    'total': TOTAL, 'unidad': 'compromiso', 'presentacion': presentacion,
    'presentacion_titulo': '70 compromisos del Equipo España',
    'retoques_titulos': {'europa': 'Europa'},
    'observaciones': [
        'Recoge los 69 compromisos numerados más el compromiso final «+1» repartidos en los siete bloques del documento.',
    ],
    'categorias': {
        1: 'empleo', 2: 'familia', 3: 'rural', 4: 'energia',
        5: 'seguridad', 6: 'democracia', 7: 'exterior',
    },
    'excepciones': {
        'innovacion': [10, 11, 40, 44, 45],
        'fiscalidad': [13],
        'inmigracion': [14, 48, 62],
        'educacion': [17, 18, 20, 26, 27, 65],
        'sanidad': [28],
        'social': [25, 30, 31, 32, 33],
        'emergencias': [41, 63],
        'exterior': [47, 51, 58, 61, 66, 67, 68, 69, 70],
        'infraestructuras': [60],
        'territorio': [59],
    },
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
