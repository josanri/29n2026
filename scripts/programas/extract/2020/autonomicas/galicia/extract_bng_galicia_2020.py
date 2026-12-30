"""Extrae el programa electoral del BNG para las elecciones al Parlamento de Galicia del 12 de julio de 2020 (198 páginas, gallego).

Maquetación del PDF:
- Páginas 3-7: índice; páginas 8-9: Introdución.
- Páginas 10-198: 22 bloques temáticos con número y titular en 36 pt (`1` a `22`).
- Cada propuesta está marcada con viñeta (`•`, `—`, `–` o `-` seguida de mayúscula).
- Los párrafos introductorios en prosa y los subapartados (`1.1.`, `6.1.`, etc.) no se cuentan como medidas.

Uso: python scripts/programas/extract_bng_galicia_2020.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

BULLET_RE = re.compile(r'^(?:[•—–]|-\s*(?=[A-ZÁÉÍÓÚÑ]))\s*(.+)$')
SUBHEAD_RE = re.compile(r'^\d+\.\d+(?:\.\d+)?\.?\s+\S')


def parse(doc):
    apartados = []
    puntos = []
    cur_ap = 0
    cur_item = None
    pending_num = None
    pending_title = []
    pending_pg = None

    def flush_item():
        nonlocal cur_item
        if cur_item and cur_ap > 0:
            if cur_item.get('kind') == 'bold' and not cur_item.get('has_regular'):
                cur_item = None
                return
            completo = unir(cur_item['piezas'])
            if len(completo) >= 20:
                puntos.append({
                    'apartado': cur_ap,
                    'pagina': cur_item['pagina'],
                    'piezas': cur_item['piezas'],
                })
        cur_item = None

    def flush_blk():
        nonlocal pending_num, pending_title, pending_pg, cur_ap
        if pending_num is None:
            return
        apartados.append({'titulo': unir(pending_title), 'pagina': pending_pg})
        cur_ap = len(apartados)
        pending_num = None
        pending_title = []
        pending_pg = None

    for pno in range(10, len(doc) + 1):
        page = doc[pno - 1]
        lines = []
        for b in page.get_text('dict')['blocks']:
            if b['type'] != 0:
                continue
            for l in b['lines']:
                spans = [s for s in l['spans'] if s['text'].strip()]
                if not spans:
                    continue
                x0, y0, x1, y1 = l['bbox']
                txt = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
                if not txt:
                    continue
                sz = max(round(s['size'], 1) for s in spans)
                b0 = any(k in spans[0]['font'] for k in ('Bold', 'SemiBold', 'Heavy', 'Black'))
                has_reg = any(not any(k in s['font'] for k in ('Bold', 'SemiBold', 'Heavy', 'Black')) for s in spans)
                if sz <= 9.0 or txt.startswith('Programa electoral do BNG'):
                    continue
                lines.append((y0, x0, sz, b0, has_reg, txt))

        lines.sort(key=lambda t: (t[0], t[1]))
        prev_y = None
        for y0, x0, sz, b0, has_reg, txt in lines:
            if sz >= 24.0:
                flush_item()
                if re.match(r'^\d{1,2}$', txt):
                    flush_blk()
                    pending_num = int(txt)
                    pending_title = []
                    pending_pg = pno
                elif pending_num is not None:
                    pending_title.append(txt)
                prev_y = y0
                continue

            if pending_num is not None:
                flush_blk()
            if cur_ap == 0:
                continue

            if SUBHEAD_RE.match(txt) or (sz >= 13.5 and b0):
                flush_item()
                prev_y = y0
                continue

            m_b = BULLET_RE.match(txt)
            if m_b:
                flush_item()
                cur_item = {'kind': 'bullet', 'pagina': pno, 'piezas': [m_b.group(1).strip()], 'has_regular': True}
                prev_y = y0
                continue

            gap = (y0 - prev_y) if prev_y is not None else 99.0
            if cur_item is not None and gap > 20.0:
                flush_item()

            if cur_item is None and sz == 12.0 and b0 and gap > 20.0:
                cur_item = {'kind': 'bold', 'pagina': pno, 'piezas': [txt], 'has_regular': has_reg}
                prev_y = y0
                continue

            if cur_item is not None:
                cur_item['piezas'].append(txt)
                if has_reg:
                    cur_item['has_regular'] = True
            prev_y = y0

    flush_item()
    return apartados, puntos


CFG = {
    'id': 'bng',
    'partido': 'Bloque Nacionalista Galego',
    'siglas': 'BNG',
    'color': '#5bb5e6',
    'claro': '#e8f6fd',
    'comunidad': 'Galicia',
    'programa': 'Programa electoral do BNG. Galegas Xullo 2020',
    'subtitulo': 'Eleccións ao Parlamento de Galiza 2020 (12X)',
    'elecciones': 'Elecciones al Parlamento de Galicia (12 de julio de 2020)',
    'pdf': '/2020/autonomicas/galicia/programas/bng-programa-galicia-2020.pdf',
    'fuente': 'https://www.bng.gal/media/bnggaliza/files/2020/06/15/programa_galegas_2020.pdf',
    'paginas': 198,
    'fecha': '2020-06',
    'unidad': 'propuesta',
    'presentacion': '',
    'presentacion_titulo': 'Introdución',
    'observaciones': [
        'Programa electoral completo del BNG para las elecciones al Parlamento de Galicia del 12 de julio de 2020 (198 páginas), en gallego sin traducción al castellano.',
        'Recoge 22 bloques temáticos (páginas 10 a 198); cada propuesta con viñeta cuenta como una medida y los párrafos introductorios en prosa no se cuentan.',
    ],
    'categorias': {
        1: 'territorio',
        2: 'fiscalidad',
        3: 'innovacion',
        4: 'rural',
        5: 'empleo',
        6: 'sanidad',
        7: 'social',
        8: 'educacion',
        9: 'vivienda',
        10: 'seguridad',
        11: 'social',
        12: 'energia',
        13: 'infraestructuras',
        14: 'identidad',
        15: 'identidad',
        16: 'democracia',
        17: 'democracia',
        18: 'innovacion',
        19: 'identidad',
        20: 'exterior',
        21: 'familia',
        22: 'democracia',
    },
    'retoques_titulos': {},
    'excepciones': {},
    'cifras': [
        {'valor': '200 M€', 'unidad': 'Plan de Mellora de Atención Primaria',
         'texto': '200 millones de euros para el Plan de Mellora de Atención Primaria',
         'contexto': '200 millóns de euros para reforzar a porta de entrada da sanidade pública'},
        {'valor': '25 %', 'unidad': 'presupuesto sanitario para Atención Primaria',
         'texto': 'aumentar la inversión en Atención Primaria hasta llegar al 25 % del presupuesto sanitario',
         'contexto': 'chegar ao 25% do orzamento'},
        {'valor': '300.000 €', 'unidad': 'mínimo exento Imposto de Patrimonio',
         'texto': 'rebajar el mínimo exento del Impuesto de Patrimonio a 300.000 euros excluida la vivienda habitual',
         'contexto': 'patrimonios superiores a 300.000 euros'},
        {'valor': '100.000 €', 'unidad': 'tramo superior IRPF',
         'texto': 'modificar los tipos del IRPF para que las rentas superiores a 100.000 euros anuales aporten más',
         'contexto': 'rendas superiores a 100.000 euros anuais'},
        {'valor': '38 M€', 'unidad': 'devolución sobrecusto tarifario',
         'texto': 'reclamar al Gobierno central 38 millones de euros por el sobrecoste tarifario eléctrico',
         'contexto': 'sobrecusto tarifario doméstico e profesional de 38 millóns'},
        {'valor': '3 %', 'unidad': 'barrera electoral',
         'texto': 'rebajar al 3 % la barrera electoral e instaurar el derecho a voto a los 16 años',
         'contexto': 'rebaixa ao 3% da barreira electoral'},
    ],
    'plazos': [
        {'prueba': 'Plan de Desenvolvemento Rural 2021—2027',
         'plazo': '2021-2027', 'texto': 'Plan de Desenvolvemento Rural para incorporación de mocidade'},
        {'prueba': 'PAC 2021—2027',
         'plazo': '2021-2027', 'texto': 'Ecoesquemas en la Política Agraria Común'},
    ],
    'orden_plazos': ['2021-2027'],
    'deroga': {
        'derrogación das reformas laborais': 'Reformas laborais estatais',
        'derrogando as últimas reformas do sistema público de pensións': 'Últimas reformas do sistema público de pensións',
        'Nova Lei de Garantías de Prestación Sanitaria, derrogando a actual': 'Lei de Garantías de Prestación Sanitaria',
        'derrogación de medidas autoritarias como a chamada': 'Lei da mordaza',
    },
}

NOTA = (
    'El texto se extrae del PDF oficial del BNG para las elecciones gallegas de julio de 2020 ({pdf}), en gallego original. '
    'Cada uno de los 22 capítulos (páginas 10 a 198) es un bloque y cada ítem con viñeta cuenta como una propuesta ({n} en total); '
    'el título es su primera frase. La introducción (páginas 8 y 9) y los párrafos de diagnóstico en prosa no se cuentan como medidas. '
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
