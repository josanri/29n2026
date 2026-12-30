"""Extrae el programa electoral desarrollado de VOX para las elecciones al Parlamento de Navarra de 2023 (30 páginas).

Maquetación del PDF (Word):
- Páginas 1-8: portada, índice y «12 medidas para Navarra (resumidas)».
- Páginas 9-30: «12 medidas para Navarra (desarrolladas)», 12 bloques numerados (`1.` a `12.`) con viñetas `•` y subviñetas `o`.
- Se extraen las propuestas desarrolladas (páginas 9 a 30); el resumen inicial (páginas 3 a 8) no se duplica.

Uso: python scripts/programas/extract_vox_navarra_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

BLOQUES = [
    (9, 10, 'Defensa del derecho a hablar en español frente al expansionismo separatista', 'identidad'),
    (10, 12, 'Reducción drástica del gasto político superfluo', 'administracion'),
    (12, 13, 'Rebaja radical de los impuestos para compensar el aumento del coste de la vida', 'fiscalidad'),
    (13, 16, 'Protección de nuestros trabajadores y de la industria navarra', 'empleo'),
    (16, 18, 'Defensa de nuestro sector primario frente a la burocracia y el ecologismo radical', 'rural'),
    (18, 19, 'Concordia en nuestra tierra y defensa de la permanencia de la Guardia Civil en Navarra', 'seguridad'),
    (19, 22, 'Cuidar a la familia y apoyo a la natalidad', 'familia'),
    (22, 24, 'Defensa de una educación de calidad libre de adoctrinamiento', 'educacion'),
    (24, 26, 'Mejora de la sanidad, los servicios públicos y las infraestructuras', 'sanidad'),
    (26, 27, 'En defensa de nuestra identidad y tradiciones', 'identidad'),
    (27, 29, 'Garantizar la seguridad de nuestros barrios y luchar contra la inmigración ilegal', 'inmigracion'),
    (29, 30, 'Derogación de todas las leyes totalitarias de la izquierda radical', 'democracia'),
]

HDR_RE = re.compile(r'^(\d{1,2})\.\s+([A-ZÁÉÍÓÚÑ].+)$')


def parse(doc):
    apartados = [{'titulo': tit, 'pagina': sp} for sp, _, tit, _ in BLOQUES]
    puntos = []
    cur_ap = 0
    cur = None

    def flush():
        nonlocal cur
        if cur and cur_ap > 0:
            completo = unir(cur['piezas'])
            if len(completo) >= 20:
                puntos.append({
                    'apartado': cur_ap,
                    'pagina': cur['pagina'],
                    'piezas': cur['piezas'],
                })
        cur = None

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
                if y0 < 45 or y0 > 790:
                    continue
                sz = max(round(s['size'], 1) for s in spans)
                bold = any('Bold' in s['font'] for s in spans)
                txt = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
                if not txt or txt.isdigit() or txt == '12 medidas para Navarra (desarrolladas)':
                    continue
                raw.append((y0, x0, sz, bold, txt))

        raw.sort(key=lambda t: (round(t[0] / 3.0), t[1]))
        lines = []
        i = 0
        while i < len(raw):
            y0, x0, sz, bold, txt = raw[i]
            if txt in ('•', 'o', '▪', '●', '\uf0b7') and i + 1 < len(raw) and abs(raw[i + 1][0] - y0) < 5.0:
                ny0, nx0, nsz, nbold, ntxt = raw[i + 1]
                lines.append((y0, nx0, nsz, nbold, txt, ntxt))
                i += 2
            elif txt.startswith(('• ', 'o ', '▪ ')):
                lines.append((y0, x0, sz, bold, txt[0], txt[2:].strip()))
                i += 1
            else:
                lines.append((y0, x0, sz, bold, '', txt))
                i += 1

        for y0, x0, sz, bold, bul, txt in lines:
            hm = HDR_RE.match(txt)
            if hm and not bul and bold:
                n = int(hm.group(1))
                if 1 <= n <= 12:
                    flush()
                    cur_ap = n
                    continue
            if cur_ap == 0:
                continue
            if bul == '•':
                flush()
                cur = {'pagina': pno, 'piezas': [txt]}
            elif bul == 'o':
                flush()
                cur = {'pagina': pno, 'piezas': [txt]}
            elif cur is not None:
                if bold and not hm:
                    continue
                cur['piezas'].append(txt)

    flush()
    return apartados, puntos


CFG = {
    'id': 'vox',
    'partido': 'VOX Navarra',
    'siglas': 'VOX',
    'color': '#63be21',
    'claro': '#d5efc0',
    'comunidad': 'Navarra',
    'programa': '12 medidas para Navarra',
    'subtitulo': 'Programa electoral desarrollado (28M)',
    'elecciones': 'Elecciones al Parlamento de Navarra (28 de mayo de 2023)',
    'pdf': '/2023/autonomicas/navarra/programas/vox-programa-navarra-2023.pdf',
    'fuente': 'https://parlamentodenavarra.es/sites/default/files/contenido-estatico-archivos/Navarra%20-%20Programa%20VOX%20desarrollado%20(1).pdf',
    'paginas': 30,
    'fecha': '2023-05-06',
    'unidad': 'propuesta',
    'presentacion': '',
    'presentacion_titulo': 'Presentación',
    'observaciones': [
        'Programa electoral desarrollado de VOX para las elecciones al Parlamento de Navarra del 28 de mayo de 2023 (30 páginas), archivado por el Parlamento de Navarra.',
        'Se extraen las viñetas de la sección desarrollada (páginas 9 a 30, 12 bloques); el resumen inicial de las páginas 3 a 8 no se duplica.',
    ],
    'categorias': {i: cat for i, (_, _, _, cat) in enumerate(BLOQUES, 1)},
    'excepciones': {},
    'retoques_titulos': {},
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {
        'Derogaremos la Ley Foral de cambio climático y transición energética': 'Ley Foral de cambio climático y transición energética',
        'Derogaremos la totalitaria Ley Foral de Lugares de la Memoria Histórica': 'Ley Foral de Lugares de la Memoria Histórica',
        'Derogaremos las leyes de género': 'Leyes de género',
        'Derogaremos la Ley Foral para la igualdad social de las personas LGTBI+': 'Ley Foral para la igualdad social de las personas LGTBI+',
    },
}

NOTA = (
    'El texto se extrae del PDF oficial de VOX Navarra para el 28M de 2023 ({pdf}), archivado por el Parlamento de Navarra. '
    'Los 12 ejes desarrollados (páginas 9 a 30) forman los bloques y cada viñeta cuenta como una propuesta ({n} en total); '
    'el resumen inicial (páginas 3 a 8) no se duplica. '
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
