"""Extrae o Programa de Governo do BNG para as eleccións ao Parlamento de Galiza do 21 de outubro de 2001 (336 páxinas).

PDF oficial en galego (LibreOffice Writer, dixitalizado polo BNG; data do programa: xullo de 2001).
Estrutura:
- Páxinas 1-2: portada e data («Xullo de 2001»).
- Páxinas 3-5: «Limiar» (presentación).
- Páxinas 6-329: 7 capítulos romanos («I. POLÍTICA MACROECONÓMICA DE DESENVOLVIMENTO AUTOCENTRADO» a
  «VII. POLÍTICA DE REXENERACIÓN DEMOCRÁTICA E INSTITUCIONAL»).
- Páxinas 330-336: índice (omítese).
- As propostas aparecen numeradas («1.», «2.»…) ou con viñeta («», «», «•», «–»); os parágrafos de diagnóstico
  en prosa e os títulos de subsección en maiúsculas non se contan.

Uso: python scripts/programas/extract_bng_galicia_2001.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from prog_lib import ejecutar, unir  # noqa: E402

BLOQUES = [
    (6, 42, 'Política macroeconómica de desenvolvimento autocentrado', 'innovacion'),
    (43, 59, 'Política laboral e de emprego', 'empleo'),
    (60, 94, 'Política de ordenación territorial, infraestruturas e meio ambiente', 'infraestructuras'),
    (95, 161, 'Política de ordenación sectorial da base produtiva', 'rural'),
    (162, 222, 'Política de igualdade e benestar social', 'social'),
    (223, 305, 'Política educativa, cultural e de normalización lingüística', 'educacion'),
    (306, 329, 'Política de rexeneración democrática e institucional', 'democracia'),
]

NUM_RE = re.compile(r'^(\d{1,3})\.\s+(.*)$')
SUBSEC_RE = re.compile(r'^(?:I|II|III|IV|V|VI|VII)\.\d+(?:\.\d+)*\.?\s*')
BULLETS = ('\uf02d', '\uf0b7', '•', '▪', '●', '·', '–', '—')


def _extraer_limiar(doc):
    piezas = []
    for pno in range(3, 6):
        for l in doc[pno - 1].get_text().splitlines():
            t = ' '.join(l.split()).strip()
            if not t or t.isdigit() or t == 'LIMIAR':
                continue
            piezas.append(t)
    return unir(piezas)


def parse(doc):
    assert len(doc) == 336, f'Esperadas 336 páxinas, hai {len(doc)}'
    apartados = [{'titulo': tit, 'pagina': sp} for sp, _, tit, _ in BLOQUES]
    puntos = []

    for ap_idx, (sp, ep, tit, _) in enumerate(BLOQUES, 1):
        cur = None

        def flush():
            nonlocal cur
            if cur:
                completo = unir(cur['piezas'])
                if len(completo) >= 25 and not completo.isupper():
                    puntos.append({
                        'apartado': ap_idx,
                        'pagina': cur['pagina'],
                        'piezas': cur['piezas'],
                    })
            cur = None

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
                    if y0 < 50 or y0 > 790:
                        continue
                    sz = max(round(s['size'], 1) for s in spans)
                    bold = any('Bold' in s['font'] for s in spans)
                    txt = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
                    if not txt or txt.isdigit():
                        continue
                    raw.append((y0, x0, sz, bold, txt))

            raw.sort(key=lambda t: (round(t[0] / 3.0), t[1]))
            lines = []
            i = 0
            while i < len(raw):
                y0, x0, sz, bold, txt = raw[i]
                if (txt in BULLETS or re.match(r'^\d{1,3}\.$', txt)) and i + 1 < len(raw) and abs(raw[i + 1][0] - y0) < 16.0:
                    ny0, nx0, nsz, nbold, ntxt = raw[i + 1]
                    if ntxt.isupper() and len(ntxt) < 95:
                        lines.append((y0, nx0, nsz, True, False, ntxt))
                    else:
                        lines.append((y0, nx0, nsz, nbold, True, ntxt))
                    i += 2
                elif any(txt.startswith(b + ' ') for b in BULLETS):
                    lines.append((y0, x0, sz, bold, True, txt[2:].strip()))
                    i += 1
                elif txt in BULLETS:
                    i += 1
                else:
                    nm = NUM_RE.match(txt)
                    if nm and nm.group(2).strip():
                        rest = nm.group(2).strip()
                        if rest.isupper() and len(rest) < 95:
                            lines.append((y0, x0, sz, True, False, rest))
                        else:
                            lines.append((y0, x0, sz, bold, True, rest))
                    else:
                        lines.append((y0, x0, sz, bold, False, txt))
                    i += 1

            prev_y = None
            for y0, x0, sz, bold, is_item, txt in lines:
                if not is_item and (sz >= 13.5 or SUBSEC_RE.match(txt) or (txt.isupper() and len(txt) < 95)):
                    flush()
                    prev_y = y0
                    continue

                if is_item:
                    flush()
                    cur = {'pagina': pno, 'piezas': [txt]}
                    prev_y = y0
                    continue

                gap = (y0 - prev_y) if prev_y is not None else 0.0
                if cur is not None and gap < 22.0:
                    cur['piezas'].append(txt)
                else:
                    flush()
                prev_y = y0

        flush()

    CFG['presentacion'] = _extraer_limiar(doc)
    return apartados, puntos


CFG = {
    'id': 'bng',
    'partido': 'Bloque Nacionalista Galego',
    'siglas': 'BNG',
    'color': '#5bb5e6',
    'claro': '#e8f6fd',
    'comunidad': 'Galicia',
    'programa': 'Programa de Governo 2001-2005',
    'subtitulo': 'Eleccións ao Parlamento de Galiza do 21 de outubro de 2001 (21O)',
    'elecciones': 'Elecciones al Parlamento de Galicia · 21 de octubre de 2001',
    'pdf': '/2001/autonomicas/galicia/programas/bng-programa-goberno-2001.pdf',
    'fuente': 'https://www.bng.gal/media/bnggaliza/files/2025/02/10/Programa_de-Governo_BNG_2001.pdf',
    'paginas': 336,
    'fecha': '2001-07',
    'total': 1843,
    'unidad': 'propuesta',
    'presentacion_titulo': 'Limiar',
    'presentacion': '',
    'observaciones': [
        'Programa de Goberno completo do BNG para as eleccións ao Parlamento de Galiza do 21 de outubro de 2001 (336 páxinas, datado en xullo de 2001), en galego orixinal sen tradución ao castelán.',
        'Cada punto numerado ou con viñeta dos 7 capítulos romanos (páxinas 6 a 329) conta como unha proposta; os parágrafos de diagnóstico en prosa, os encabezados en maiúsculas e o índice final (páxinas 330 a 336) non se contan.',
    ],
    'categorias': {i: cat for i, (_, _, _, cat) in enumerate(BLOQUES, 1)},
    'excepciones': {},
    'retoques_titulos': {},
    'cifras': [
        {'valor': '35 %', 'unidad': 'menos consumo enerxético',
         'texto': 'Diminución do consumo enerxético das Administracións no horizonte de 2010',
         'contexto': 'diminución do consumo enerxético das Administracións nun 35%'},
        {'valor': '150 / 200 km/h', 'unidad': 'velocidade ferroviaria',
         'texto': 'Velocidade media de 150 km/h na rede interior e superior a 200 km/h co exterior',
         'contexto': 'velocidade media para a rede interior deberá situar-se en 150 Km/hora'},
        {'valor': '+1 %', 'unidad': 'gasto sanitario público',
         'texto': 'Incrementar como mínimo nun 1 % o gasto sanitario público cara á media europea',
         'contexto': 'incrementar o Gasto Sanitário Público, como mínimo nun 1%'},
        {'valor': '24 horas', 'unidad': 'atención continuada (PACs)',
         'texto': 'Implantación completa da atención sanitaria continuada as 24 horas en toda Galiza',
         'contexto': 'Oferta de Atención Sanitária Continuada (PACs) as 24 horas'},
    ],
    'plazos': [
        {'plazo': 'Orzamento 2002', 'texto': 'Incorporación inmediata ao Orzamento Xeral do Estado de 2002 do previsto na LOFCA',
         'prueba': 'incorporación imediata ao orzamento xeral do Estado do 2002'},
        {'plazo': 'Primeiro ano de lexislatura', 'texto': 'Posta en funcionamento do Instituto de Estudos do Territorio (IET)',
         'prueba': 'no primeiro ano de lexislatura'},
        {'plazo': 'Horizonte 2010', 'texto': 'Reducir nun 35 % o consumo enerxético das Administracións',
         'prueba': 'No horizonte do ano 2010, diminución do consumo enerxético'},
    ],
    'orden_plazos': ['Orzamento 2002', 'Primeiro ano de lexislatura', 'Horizonte 2010'],
    'deroga': {
        'Derogación do princípio de estabilidade relativa': 'Princípio de estabilidade relativa pesqueira (UE)',
        'tendentes a derogaren o artigo 40 do Decreto 6/2000': 'Artigo 40 do Decreto 6/2000',
    },
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
