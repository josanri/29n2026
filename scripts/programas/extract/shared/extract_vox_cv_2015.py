"""Extrae las 52 medidas de VOX para las elecciones autonómicas de 2015 («Las 52 medidas de mejora VOX para todas las Comunidades Autónomas de España», 8 páginas).

Maquetación del PDF:
- Documento común de 8 páginas con 52 medidas numeradas (`1.` a `52.` o `21.-` a `46.-`) agrupadas bajo epígrafes en verde `0x92d050`/`0x9bbb59` (14 pt), más las 2 primeras medidas sobre organización territorial en el preámbulo de la pág. 1.
- Pie repetido (`W: www.voxespaña.es`, `T: @vox_es`, `FB: /vox.espana`) en `y > 790`.

Uso: python scripts/programas/extract_vox_cv_2015.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
from prog_lib import ejecutar  # noqa: E402

NUM_RE = re.compile(r'^(\d{1,2})\.\s*-?\s*(.*)$')

BLOQUES_FIJOS = [
    (1, 1, 'Modelo territorial y devolución de competencias'),
    (2, 2, 'Reducir los impuestos al ciudadano y las empresas'),
    (3, 3, 'Comunidades autónomas más transparentes y abiertas al ciudadano'),
    (4, 3, 'Personal de comunidades autónomas y función pública'),
    (5, 4, 'Educación en libertad'),
    (6, 5, 'Sanidad en equilibrio y de garantía'),
    (7, 7, 'Justicia universal e igualdad de derechos'),
    (8, 7, 'Cultura, comercio, deporte y medio ambiente'),
]


def parse(doc):
    apartados = [{'titulo': tit, 'pagina': pag} for _, pag, tit in BLOQUES_FIJOS]

    def bloque_de(n):
        if n <= 2:
            return 1
        if n <= 9:
            return 2
        if n <= 15:
            return 3
        if n <= 20:
            return 4
        if n <= 31:
            return 5
        if n <= 42:
            return 6
        if n <= 45:
            return 7
        return 8

    items = {}
    actual_n = None

    for pno in range(1, len(doc) + 1):
        page = doc[pno - 1]
        rows = []
        for b in page.get_text('dict')['blocks']:
            if b.get('type') != 0:
                continue
            for l in b['lines']:
                spans = [s for s in l['spans'] if s['text'].strip()]
                if not spans:
                    continue
                x0, y0 = l['bbox'][0], l['bbox'][1]
                if y0 > 790:
                    continue
                sp = spans[0]
                t = ''.join(s['text'] for s in spans).strip()
                if not t:
                    continue
                rows.append((y0, x0, sp['size'], sp['color'], t))
        rows.sort(key=lambda r: (r[0], r[1]))

        # Group pieces on the same line (abs(y - first_y) < 3.5) and sort by x within each line
        lines = []
        for r in rows:
            if lines and abs(lines[-1][0][0] - r[0]) < 3.5:
                lines[-1].append(r)
            else:
                lines.append([r])
        merged = []
        for grp in lines:
            grp.sort(key=lambda r: r[1])
            y0, x0, sz, col, _ = grp[0]
            sz = max(r[2] for r in grp)
            t = ' '.join(r[4] for r in grp)
            merged.append((y0, x0, sz, col, t))

        for y0, x0, sz, col, t in merged:
            if sz >= 13.5 or col in (0x92d050, 0x9bbb59):
                if actual_n in (2, 20, 31, 42, 45):
                    actual_n = None
                continue
            m = NUM_RE.match(t)
            if m and x0 < 115:
                n = int(m.group(1))
                actual_n = n
                items[n] = {'apartado': bloque_de(n), 'pagina': pno, 'piezas': [m.group(2)]}
                continue
            if actual_n is not None:
                if actual_n == 1 and t.startswith('En todo caso, VOX quiere'):
                    actual_n = None
                elif actual_n == 2 and t.startswith('VOX tiene un compromiso'):
                    actual_n = None
                else:
                    items[actual_n]['piezas'].append(t)

    puntos = [items[n] for n in sorted(items)]
    return apartados, puntos


def get_presentacion(doc):
    return (
        'Las 52 medidas de mejora de VOX para todas las Comunidades Autónomas de España '
        '(educación, sanidad, regeneración económica e impuestos), presentadas para las elecciones autonómicas del 24 de mayo de 2015.'
    )


CFG = {
    'id': 'vox',
    'partido': 'VOX',
    'siglas': 'VOX',
    'comunidad': 'Comunitat Valenciana',
    'color': '#63be21',
    'claro': '#d2efbe',
    'programa': 'Las 52 medidas de mejora VOX para todas las Comunidades Autónomas',
    'subtitulo': 'Programa marco autonómico de VOX para las elecciones a las Corts Valencianes del 24 de mayo de 2015',
    'elecciones': 'Elecciones a las Corts Valencianes · 24 de mayo de 2015',
    'pdf': '/2015/autonomicas/comunitat-valenciana/programas/vox-corts-2015.pdf',
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/corts_valencianes/2015/vox_autonomicas2015.pdf',
    'paginas': 8,
    'fecha': '2015-05-04',
    'unidad': 'medida',
    'total': 52,
    'observaciones': [
        'Programa marco autonómico común de 8 páginas archivado por la Biblioteca de la Generalitat Valenciana para las elecciones a las Corts Valencianes de 2015.',
        'Recoge literalmente las 52 medidas numeradas del documento, agrupadas en 8 bloques según sus epígrafes temáticos.',
    ],
    'presentacion': get_presentacion,
    'presentacion_titulo': 'Presentación',
    'categorias': {
        1: 'territorio',
        2: 'fiscalidad',
        3: 'democracia',
        4: 'administracion',
        5: 'educacion',
        6: 'sanidad',
        7: 'justicia',
        8: 'identidad',
    },
    'excepciones': {
        'territorio': [7],
        'administracion': [8, 9, 15],
        'energia': [48],
        'innovacion': [49, 51],
    },
    'cifras': [
        {'valor': '17', 'unidad': 'parlamentos', 'texto': 'Suprimir los 17 parlamentos y gobiernos autonómicos', 'contexto': 'no deberán existir 17 parlamentos'},
        {'valor': '2', 'unidad': 'años', 'texto': 'Limitar el nombramiento de asesores a un máximo de 2 años', 'contexto': 'período máximo de dos años'},
        {'valor': '3-4', 'unidad': 'días/semana', 'texto': 'FP dual con al menos 3 o 4 días semanales en la empresa', 'contexto': 'al menos 3 ó 4 días a la semana'},
    ],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {
        'leyes llamadas de inmersión lingüística': 'Leyes de inmersión lingüística',
    },
}

NOTA = (
    'El texto se extrae del documento oficial de VOX archivado por la Biblioteca de la Generalitat Valenciana ({pdf}). '
    'Cada una de las 52 medidas numeradas cuenta como una medida ({n} en total), agrupadas en 8 bloques temáticos; '
    'el título es su primera frase. La categoría parte del bloque. Los colectivos, las palancas y los territorios se detectan '
    'con palabras clave, por eso son una aproximación. El número de página es el del PDF.'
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
