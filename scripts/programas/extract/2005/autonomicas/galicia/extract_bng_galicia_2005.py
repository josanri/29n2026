"""Extrae el programa de gobierno del BNG para las elecciones al Parlamento de Galiza de 2005 (271 páginas, gallego).

Maquetación del PDF (Word / Acrobat Distiller 5.0):
- Páginas 1-7: portada, índice (págs. 3-4), carta introductoria (pág. 5) y capítulo I introductorio (págs. 6-7).
- Páginas 8-271: capítulos II a VIII, organizados en 16 bloques temáticos según el índice.
- Las propuestas aparecen con viñeta `\x89` (glifo de viñeta en el PDF) o numeradas (`1.`, `2.`...).
- En capítulos puramente en prosa (como el capítulo II sobre el Estatuto), se extraen los párrafos con compromiso.
- El pie de página («Bloque Nacionalista Galego – Programa de Goberno - Autonómicas 2005») se omite.

Uso: python scripts/programas/extract_bng_galicia_2005.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
    (8, 14, 'Un novo Estatuto de nación', 'territorio'),
    (15, 25, 'Crear emprego estábel na Galiza', 'empleo'),
    (26, 40, 'Mellorar a protección social', 'social'),
    (41, 47, 'A saúde sen espera', 'sanidad'),
    (48, 49, '20.000 vivendas protexidas en catro anos', 'vivienda'),
    (50, 85, 'Emigración, inmigración, igualdade, mocidade e deporte', 'social'),
    (86, 105, 'Ensino público e universidade', 'educacion'),
    (106, 124, 'Galiza en galego e cultura', 'identidad'),
    (125, 146, 'Economía produtiva e industrialización', 'innovacion'),
    (147, 157, 'Novas tecnoloxías e sector audiovisual', 'innovacion'),
    (158, 204, 'Política agraria, desenvolvemento rural e pesca', 'rural'),
    (205, 214, 'Enerxía, turismo, comercio e consumo', 'energia'),
    (215, 223, 'Mellorar o financiamento público', 'fiscalidad'),
    (224, 233, 'Territorio, infraestruturas e transporte', 'infraestructuras'),
    (234, 246, 'Unha Galiza sustentábel', 'energia'),
    (247, 271, 'Máis democracia e liberdades', 'democracia'),
]

NUM_RE = re.compile(r'^(\d{1,3})\.\s*(.*)$')
BUL_RE = re.compile(r'^[\x89•▪●\uf0b7]\s*(.+)$')
SEC_RE = re.compile(r'^(?:[IVX]+\.\d*(?:\.\d+)*\.?\s+|[IVX]+\.$)')
FOOTER_RE = re.compile(r'^Bloque Nacionalista Galego\s*[–-]\s*Programa de Goberno', re.I)
COMPROMISO_RE = re.compile(
    r'\b(comprométese|comprometémonos|defendemos|propoñemos|impulsaremos|crearemos|'
    r'garantiremos|estableceremos|aprobaremos|promoveremos|esixiremos|demandaremos|'
    r'reclamamos|precisamos|cómpre|debe|deben|terá|terán|establecerá|garantirá)\b',
    re.I,
)


def parse(doc):
    apartados = [{'titulo': tit, 'pagina': sp} for sp, _, tit, _ in BLOQUES]
    puntos = []

    for ap_idx, (sp, ep, tit, _) in enumerate(BLOQUES, 1):
        ch_items = []
        ch_paras = []
        cur_item = None
        cur_para = None

        def flush_item():
            nonlocal cur_item
            if cur_item:
                completo = unir(cur_item['piezas'])
                if len(completo) >= 20:
                    ch_items.append({
                        'apartado': ap_idx,
                        'pagina': cur_item['pagina'],
                        'piezas': cur_item['piezas'],
                    })
            cur_item = None

        def flush_para():
            nonlocal cur_para
            if cur_para:
                completo = unir(cur_para['piezas'])
                if len(completo) >= 40 and COMPROMISO_RE.search(completo):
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
                    if y0 > 765 or y0 < 40:
                        continue
                    sz = max(round(s['size'], 1) for s in spans)
                    bold = any('Bold' in s['font'] for s in spans)
                    txt = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
                    if not txt or txt.isdigit() or FOOTER_RE.match(txt):
                        continue
                    raw.append((y0, x0, sz, bold, txt))

            raw.sort(key=lambda t: (round(t[0] / 3.0), t[1]))
            # Pair standalone number or bullet with text on same y
            lines = []
            i = 0
            while i < len(raw):
                y0, x0, sz, bold, txt = raw[i]
                if (txt in ('\x89', '•', '▪', '●', '\uf0b7') or re.match(r'^\d{1,3}\.$', txt)) and i + 1 < len(raw) and abs(raw[i + 1][0] - y0) < 4.5:
                    ny0, nx0, nsz, nbold, ntxt = raw[i + 1]
                    lines.append((y0, nx0, nsz, nbold, True, ntxt))
                    i += 2
                else:
                    bm = BUL_RE.match(txt)
                    if bm:
                        lines.append((y0, x0, sz, bold, True, bm.group(1).strip()))
                    else:
                        nm = NUM_RE.match(txt)
                        if nm and nm.group(2).strip():
                            lines.append((y0, x0, sz, bold, True, nm.group(2).strip()))
                        elif txt in ('\x89', '•', '▪', '●', '\uf0b7'):
                            pass
                        else:
                            lines.append((y0, x0, sz, bold, False, txt))
                    i += 1

            prev_y = None
            for y0, x0, sz, bold, is_item, txt in lines:
                if not is_item and (sz >= 13.0 or SEC_RE.match(txt) or (bold and txt.isupper() and len(txt) < 90)):
                    flush_item()
                    flush_para()
                    prev_y = y0
                    continue

                if is_item:
                    flush_item()
                    flush_para()
                    cur_item = {'pagina': pno, 'piezas': [txt]}
                    prev_y = y0
                    continue

                gap = (y0 - prev_y) if prev_y is not None else 0.0
                if cur_item is not None and gap < 20.0:
                    cur_item['piezas'].append(txt)
                else:
                    flush_item()
                    if cur_para is None or gap >= 18.0:
                        flush_para()
                        cur_para = {'pagina': pno, 'piezas': [txt]}
                    else:
                        cur_para['piezas'].append(txt)
                prev_y = y0

        flush_item()
        flush_para()

        if ch_items:
            puntos.extend(ch_items)
        else:
            puntos.extend(ch_paras)

    return apartados, puntos


CFG = {
    'id': 'bng',
    'partido': 'Bloque Nacionalista Galego',
    'siglas': 'BNG',
    'color': '#5bb5e6',
    'claro': '#e8f6fd',
    'comunidad': 'Galicia',
    'programa': 'Programa de Goberno 2005',
    'subtitulo': 'Eleccións ao Parlamento de Galiza, xuño 2005 (19J)',
    'elecciones': 'Elecciones al Parlamento de Galicia (19 de junio de 2005)',
    'pdf': '/2005/autonomicas/galicia/programas/bng-programa-galicia-2005.pdf',
    'fuente': 'https://www.bng.gal/media/bnggaliza/files/2012/05/10/ProgramaBNG2005.pdf',
    'paginas': 271,
    'fecha': '2005-05-19',
    'unidad': 'propuesta',
    'presentacion': '',
    'presentacion_titulo': 'O noso compromiso cun país novo',
    'observaciones': [
        'Programa de Gobierno completo del BNG para las elecciones al Parlamento de Galicia del 19 de junio de 2005 (271 páginas), en gallego original sin traducción al castellano.',
        'Cada punto con viñeta o numerado en los capítulos II a VIII cuenta como una propuesta; en el capítulo II (redactado en prosa) se cuentan los párrafos con compromiso.',
    ],
    'categorias': {i: cat for i, (_, _, _, cat) in enumerate(BLOQUES, 1)},
    'excepciones': {},
    'retoques_titulos': {},
    'cifras': [
        {
            'valor': '10.000',
            'unidad': 'plazas',
            'texto': 'Incrementar en 10.000 las plazas en residencias (75 % asistidas y 25 % para válidos)',
            'contexto': 'Incrementar en 10.000 as prazas en Residencia',
        },
        {
            'valor': '100%',
            'unidad': 'cobertura',
            'texto': 'Garantizar el acceso a la analgesia epidural en el 100 % de la red sanitaria pública',
            'contexto': 'acceso á epidural no 100 % da rede sanitaria pública',
        },
        {
            'valor': '1,2%',
            'unidad': '% del PIB',
            'texto': 'Alcanzar una inversión pública en enseñanza superior del 1,2 % del PIB',
            'contexto': 'alcanzar o 1,2 % do PIB',
        },
        {
            'valor': '2%',
            'unidad': '% del PIB',
            'texto': 'Converger con la media europea dedicando el 2 % del PIB a I+D+i en 2010',
            'contexto': '2 % do PIB para o financiamento do I+D+i en 2010',
        },
        {
            'valor': '5%',
            'unidad': 'reserva empleo',
            'texto': 'Reserva efectiva del 5 % de las plazas públicas ofertadas para personas con discapacidad',
            'contexto': 'Reserva efectiva do 5 % dos postos de traballo',
        },
        {
            'valor': '60%',
            'unidad': 'emisión en gallego',
            'texto': 'Establecer un mínimo horario superior al 60 % de emisión en lengua gallega',
            'contexto': 'superior ao 60 % do tempo total de emisión',
        },
    ],
    'plazos': [
        {
            'plazo': 'Inmediato',
            'texto': 'Iniciar inventarios periódicos de emisiones contaminantes a la atmósfera',
            'prueba': 'Iniciar, de forma inmediata, a realización periódica dos inventarios',
        },
        {
            'plazo': 'Inmediato',
            'texto': 'Publicar en Internet todas las adjudicaciones de contratos públicos',
            'prueba': 'Publicación inmediata a través de Internet das adxudicacións de contratos',
        },
        {
            'plazo': '2006',
            'texto': 'Fijar una reducción del 1 % anual de residuos generados a partir de 2006',
            'prueba': 'redución dun 1 % anual a partir de 2006',
        },
        {
            'plazo': '2010',
            'texto': 'Alcanzar el 2 % del PIB en financiación de I+D+i',
            'prueba': '2 % do PIB para o financiamento do I+D+i en 2010',
        },
    ],
    'orden_plazos': ['Inmediato', '2006', '2010'],
    'deroga': {},
}

NOTA = (
    'El texto se extrae del PDF oficial del BNG para las elecciones autonómicas de 2005 ({pdf}), en gallego original. '
    'Los 16 bloques temáticos derivados del índice (páginas 8 a 271) organizan las propuestas marcadas con viñeta o numeradas '
    '({n} en total; en el bloque inicial en prosa se cuentan los párrafos con compromiso). '
    'La carta inicial y el capítulo I introductorio (páginas 5 a 7) no se cuentan. '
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
