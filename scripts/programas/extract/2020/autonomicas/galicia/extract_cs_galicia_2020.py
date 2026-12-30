"""Extrae el programa electoral de Ciudadanos para las elecciones al Parlamento de Galicia del 12 de julio de 2020 (51 páginas).

Maquetación del PDF:
- Páginas 3-50: 8 bloques temáticos con titular de 20 pt (`1. Una economía competitiva...` a `8. Una Galicia más conectada...`).
- Subapartados en 13 pt (`1.1.`, `1.2.`, etc.), omitidos como encabezados de sección.
- 253 propuestas numeradas (`1.` a `253.`) con primera frase en negrita (11 pt).

Uso: python scripts/programas/extract_cs_galicia_2020.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
    pending_num = None
    pending_blk = []
    pending_blk_pg = None

    def flush_item():
        nonlocal cur_item
        if cur_item and cur_ap > 0:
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
        m = re.match(r'^(\d+)\.\s*(.+)$', titulo)
        if m:
            titulo = m.group(2).strip()
        apartados.append({'titulo': titulo, 'pagina': pending_blk_pg})
        cur_ap = len(apartados)
        pending_blk = []
        pending_blk_pg = None

    for pno in range(3, len(doc) + 1):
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
                if y0 >= 775:
                    continue
                txt = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
                if not txt:
                    continue
                sz = max(round(s['size'], 1) for s in spans)
                bold = any('Bold' in s['font'] for s in spans)
                raw.append((y0, x0, sz, bold, txt))

        raw.sort(key=lambda t: (round(t[0] / 3.0), t[1]))
        merged = []
        for y0, x0, sz, bold, txt in raw:
            if merged and abs(y0 - merged[-1][0]) < 3.0 and abs(sz - merged[-1][2]) < 1.0:
                p = merged[-1]
                merged[-1] = (p[0], p[1], max(p[2], sz), p[3] or bold, p[4] + ' ' + txt)
            else:
                merged.append((y0, x0, sz, bold, txt))

        for y0, x0, sz, bold, txt in merged:
            if sz >= 18.0:
                flush_item()
                if not pending_blk:
                    pending_blk_pg = pno
                pending_blk.append(txt)
                continue
            if pending_blk:
                flush_blk()
            if sz >= 12.5:
                flush_item()
                continue
            if cur_ap == 0:
                continue

            if re.match(r'^(\d{1,3})\.$', txt):
                flush_item()
                pending_num = (int(txt[:-1]), pno)
                continue

            if pending_num is not None:
                _, pg = pending_num
                pending_num = None
                cur_item = {'pagina': pg, 'piezas': [txt]}
                continue

            m_prop = re.match(r'^(\d{1,3})\.\s*(.+)$', txt)
            if m_prop and bold:
                rest = m_prop.group(2).strip()
                if not re.match(r'^\d+\.', rest):
                    flush_item()
                    cur_item = {'pagina': pno, 'piezas': [rest]}
                    continue

            if cur_item is not None:
                cur_item['piezas'].append(txt)

    flush_item()
    return apartados, puntos


CFG = {
    'id': 'cs',
    'partido': 'Ciudadanos',
    'siglas': 'Cs',
    'color': '#eb6109',
    'claro': '#fff0e6',
    'comunidad': 'Galicia',
    'programa': 'Programa Galicia 2020',
    'subtitulo': 'Elecciones al Parlamento de Galicia 2020 (12J)',
    'elecciones': 'Elecciones al Parlamento de Galicia (12 de julio de 2020)',
    'pdf': '/2020/autonomicas/galicia/programas/cs-programa-galicia-2020.pdf',
    'fuente': 'https://www.ciudadanos-cs.org/var/public/documentos/2020-07/programa-cs-elecciones-gallegas.pdf',
    'paginas': 51,
    'fecha': '2020-07',
    'unidad': 'propuesta',
    'presentacion': '',
    'presentacion_titulo': 'Presentación',
    'observaciones': [
        'Programa electoral completo de Ciudadanos para las elecciones al Parlamento de Galicia del 12 de julio de 2020 (51 páginas).',
        'Recoge 253 propuestas numeradas distribuidas en 8 bloques temáticos; la introducción inicial (página 2) no se cuenta como medida.',
    ],
    'categorias': {
        1: 'empleo',
        2: 'rural',
        3: 'democracia',
        4: 'sanidad',
        5: 'educacion',
        6: 'identidad',
        7: 'social',
        8: 'infraestructuras',
    },
    'retoques_titulos': {},
    'excepciones': {},
    'cifras': [
        {'valor': '100 %', 'unidad': 'bonificación Sucesiones y Donaciones',
         'texto': 'bonificación del 100 % en el Impuesto de Sucesiones y Donaciones entre parientes directos',
         'contexto': 'Bonificaremos el 100% del Impuesto de Sucesiones y Donaciones entre parientes directos'},
        {'valor': '30 días', 'unidad': 'plazo máximo de pago a proveedores',
         'texto': 'garantizar que los proveedores de la Xunta cobren en un plazo máximo de 30 días',
         'contexto': 'cobren en un plazo máximo de 30 días'},
        {'valor': '2 años', 'unidad': 'tarifa plana autónomos',
         'texto': 'extender a 2 años la tarifa plana para los nuevos autónomos en Galicia',
         'contexto': 'Extenderemos a 2 años la tarifa plana para los nuevos autónomos'},
        {'valor': '65 %', 'unidad': 'reciclaje residuos municipales 2030',
         'texto': 'reciclar el 65 % de los residuos municipales antes de 2030',
         'contexto': 'reciclar el 65% de los residuos municipales antes de 2030'},
        {'valor': '0-3 años', 'unidad': 'gratuidad Educación Infantil',
         'texto': 'avanzar hacia la universalización y gratuidad de la Educación Infantil de 0 a 3 años',
         'contexto': 'universalización y la gratuidad de la Educación Infantil de 0 a 3 años'},
    ],
    'plazos': [
        {'prueba': 'proveedores de la Xunta de Galicia cobren en un plazo máximo de 30 días',
         'plazo': '30 días', 'texto': 'Pago a proveedores de la Xunta de Galicia'},
        {'prueba': 'Plan Estratégico de Impulso al Comercio de Galicia 2020-2025',
         'plazo': '2020-2025', 'texto': 'Plan Estratégico de Impulso al Comercio de Galicia'},
        {'prueba': 'rehaVIta) para el periodo 2020-2025',
         'plazo': '2020-2025', 'texto': 'Programa Gallego de Rehabilitación, Alquiler y Acceso a la Vivienda (rehaVIta)'},
        {'prueba': 'reciclar el 65% de los residuos municipales antes de 2030',
         'plazo': 'Antes de 2030', 'texto': 'Objetivo de reciclaje del 65 % de residuos municipales'},
    ],
    'orden_plazos': ['30 días', '2020-2025', 'Antes de 2030'],
    'deroga': {},
}

NOTA = (
    'El texto se extrae del PDF oficial de Ciudadanos para las elecciones gallegas del 12J de 2020 ({pdf}). '
    'Cada uno de los 8 bloques temáticos (páginas 3 a 50) es un bloque y cada propuesta numerada cuenta como una propuesta ({n} en total); '
    'el título es su primera frase. La introducción (página 2) y los subapartados se omiten como medidas. '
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
