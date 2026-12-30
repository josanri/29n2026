"""Extrae el programa electoral del BNG para las elecciones al Parlamento de Galiza del 21 de octubre de 2012 (87 páginas, gallego).

Maquetación del PDF (LibreOffice Writer, 87 páginas):
- Página 1: portada.
- Páginas 2-3: índice.
- Páginas 3-8: «I. Limiar» (diagnóstico «O fracaso do PP» y «Hai alternativa»; se recoge en la presentación).
- Páginas 8-87: capítulos II a V, organizados en bloques temáticos según sus secciones numeradas (títulos en DejaVuSans-Bold 16 pt, o 14 pt dentro de 6., 7., 8. y 2.).
- Las propuestas van encabezadas por guion «-» (a menudo en span propio) o por viñeta «o» en fuente CourierNewPSMT;
  los subpuntos «» (OpenSymbol) quedan integrados dentro de su propuesta. En 7.3 (prosa), se recoge el párrafo de compromiso.

Uso: python scripts/programas/extract_bng_galicia_2012.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
    ('A defensa e o alargamento do autogoberno', 'territorio'),
    ('Un novo sistema de financiamento para Galiza', 'territorio'),
    ('Un sistema tributario xusto', 'fiscalidad'),
    ('Un sistema financeiro ao servizo do desenvolvemento económico-social de Galiza', 'innovacion'),
    ('Unha política orzamentaria contra o desbaldimento e a privatización', 'administracion'),
    ('Economía produtiva de base industrial, coñecemento e innovación', 'innovacion'),
    ('Política enerxética propia, eficiente e sustentábel', 'energia'),
    ('Unha minaría sustentábel', 'energia'),
    ('Política agraria e desenvolvemento rural', 'rural'),
    ('Pesca e marisqueo', 'rural'),
    ('Comercio', 'innovacion'),
    ('Turismo', 'innovacion'),
    ('Un país ambientalmente protexido', 'energia'),
    ('Ordenación territorial, infraestruturas e transporte', 'infraestructuras'),
    ('Emprego digno e na terra', 'empleo'),
    ('Sanidade pública, universal e gratuíta', 'sanidad'),
    ('Ensino público galego de calidade', 'educacion'),
    ('Servizos sociais e atención á dependencia', 'social'),
    ('Políticas a prol da igualdade', 'social'),
    ('Mocidade con futuro na Galiza', 'social'),
    ('Asegurar o acceso á vivenda', 'vivienda'),
    ('Promoción do deporte', 'identidad'),
    ('Normalización da lingua e cultura nacionais', 'identidad'),
    ('Construción dunha administración máis racional', 'administracion'),
    ('Unha Europa dos pobos, política exterior e cooperación solidaria', 'exterior'),
    ('Restaurar a democracia e avanzar nas liberdades', 'democracia'),
]

# Mapeo de cabeceras (en minúsculas, inicio de título) al índice 1..26 de BLOQUES
TRIGGER = [
    ('1. a defensa e o alargamento', 1),
    ('2. un novo sistema de financiamento', 2),
    ('3. un sistema tributario', 3),
    ('4. un sistema financeiro', 4),
    ('5. unha política orzamentaria', 5),
    ('6.1. unha economía produtiva', 6),
    ('6.2. por política enerxética', 7),
    ('6.3. unha minaría', 8),
    ('6.4. política agraria', 9),
    ('6.5. pesca e marisqueo', 10),
    ('6.6. comercio', 11),
    ('6.7. turismo', 12),
    ('7. un país ambientalmente', 13),
    ('8. un territorio vertebrado', 14),
    ('1.emprego digno', 15),
    ('2.1. sanidade pública', 16),
    ('2.2. ensino público', 17),
    ('2.3. garantir os servizos', 18),
    ('1.políticas a prol da igualdade', 19),
    ('1.mocidade con futuro', 20),
    ('1.asegurar o acceso á vivenda', 21),
    ('1.promoción do deporte', 22),
    ('1. o compromiso activo', 23),
    ('3. a construción dunha administración', 24),
    ('4. a defensa dunha europa', 25),
    ('1. recuperar a democracia', 26),
]

SUBHEAD_RE = re.compile(r'^\d+\.\d+(?:\.\d+)?\.?\s+\S')


def _row_lines(page):
    raw = []
    for b in page.get_text('dict')['blocks']:
        if b.get('type') != 0:
            continue
        for l in b['lines']:
            spans = [s for s in l['spans'] if s['text'].strip()]
            if not spans:
                continue
            y0 = min(s['bbox'][1] for s in spans)
            x0 = min(s['bbox'][0] for s in spans)
            if y0 < 126 or y0 > 765:
                continue
            sz = max(round(s['size'], 1) for s in spans)
            fn = spans[0]['font']
            txt = ''.join(s['text'] for s in spans).replace('\xa0', ' ').strip()
            if txt and not re.fullmatch(r'\d{1,2}', txt):
                raw.append((y0, x0, sz, fn, txt))
    raw.sort(key=lambda t: (t[0], t[1]))
    rows = []
    for item in raw:
        if rows and abs(item[0] - rows[-1][0][0]) < 3.5:
            rows[-1].append(item)
        else:
            rows.append([item])
    res = []
    for row in rows:
        row.sort(key=lambda t: t[1])
        y0, x0, sz, fn, t0 = row[0]
        if len(row) >= 2 and t0 == '-':
            rest = ' '.join(t[4] for t in row[1:]).strip()
            res.append((y0, x0, row[1][2], row[1][3], '-', rest))
            continue
        joined = ' '.join(t[4] for t in row).strip()
        if fn == 'CourierNewPSMT' and joined.startswith('o'):
            res.append((y0, x0, sz, fn, 'o', joined[1:].strip()))
        elif fn == 'OpenSymbol':
            clean_sq = re.sub(r'^[\uf0a7\uf0b7•▪]\s*', '', joined).strip()
            res.append((y0, x0, sz, fn, 'sq', clean_sq))
        elif re.match(r'^-\s*[A-ZÁÉÍÓÚÑa-záéíóúñ]', joined) and not joined.startswith('--'):
            res.append((y0, x0, sz, fn, '-', joined[1:].strip()))
        else:
            res.append((y0, x0, sz, fn, None, joined))
    return res


def presentacion(doc):
    piezas = []
    for pno in range(3, 9):
        for y0, x0, sz, fn, mark, txt in _row_lines(doc[pno - 1]):
            if txt.startswith('II. CONFIANZA'):
                return unir(piezas)[:1600].rsplit(' ', 1)[0] + '…'
            if pno == 3 and 'I. LIMIAR' not in txt and not pieces_started(piezas):
                continue
            piezas.append(txt)
    texto = unir(piezas)
    return texto[:1600].rsplit(' ', 1)[0] + '…' if len(texto) > 1600 else texto


def pieces_started(piezas):
    return len(piezas) > 0


def parse(doc):
    apartados = []
    puntos = []
    ap_actual = 0
    sub_cat = None
    actual = None
    en_73 = False

    def cerrar():
        nonlocal actual
        if actual and ap_actual > 0:
            completo = unir(actual['piezas'])
            if len(completo) >= 15:
                puntos.append({
                    'apartado': actual['apartado'],
                    'pagina': actual['pagina'],
                    'piezas': actual['piezas'],
                    '_cat': actual['cat'],
                })
        actual = None

    for pno in range(9, len(doc) + 1):
        rows = _row_lines(doc[pno - 1])
        prev_y = None
        for y0, x0, sz, fn, mark, txt in rows:
            # Detectar novo bloque
            if 'Bold' in fn and sz >= 13.5:
                low = txt.lower()
                matched = None
                for prefix, idx in TRIGGER:
                    if low.startswith(prefix):
                        matched = idx
                        break
                if matched is not None:
                    cerrar()
                    en_73 = False
                    while len(apartados) + 1 < matched:
                        i = len(apartados) + 1
                        apartados.append({'titulo': BLOQUES[i - 1][0], 'pagina': pno})
                    if len(apartados) < matched:
                        apartados.append({'titulo': BLOQUES[matched - 1][0], 'pagina': pno})
                    ap_actual = matched
                    sub_cat = None
                    prev_y = y0
                    continue

                # Subtítulos en bloques mixtos
                if ap_actual == 13:  # 7. Un país ambientalmente protexido
                    en_73 = low.startswith('7.3.')
                    if low.startswith(('7.5.', '7.6.')):
                        sub_cat = 'rural'
                    else:
                        sub_cat = 'energia'
                elif ap_actual == 23 and low.startswith('2. o compromiso'):
                    sub_cat = 'identidad'
                elif ap_actual == 25 and low.startswith('5. unha política'):
                    sub_cat = 'exterior'
                elif ap_actual == 26 and low.startswith('2.avance'):
                    sub_cat = 'justicia'

                cerrar()
                prev_y = y0
                continue

            if ap_actual == 0:
                continue

            # Ignorar cabeceras de capítulo romano (18 pt) o subepígrafes 6.1.1 / Bold
            if ('Bold' in fn and sz >= 11.5) or SUBHEAD_RE.match(txt):
                # En 6.1.3 (p. 25-26) hai párrafos que comezan en Bold e seguen en regular
                if ap_actual == 6 and 'Bold' in fn and sz == 12.0 and not SUBHEAD_RE.match(txt):
                    if txt.startswith(('Nova Arquitectura', 'Programa de Articulación',
                                       'Programa de incorporación', 'Programa de investigación')):
                        cerrar()
                        actual = {'apartado': ap_actual, 'pagina': pno, 'piezas': [txt], 'cat': sub_cat}
                        prev_y = y0
                        continue
                cerrar()
                prev_y = y0
                continue

            # Sección 7.3 en prosa (p. 45)
            if en_73 and actual is None and mark is None:
                actual = {'apartado': ap_actual, 'pagina': pno, 'piezas': [txt], 'cat': 'energia'}
                prev_y = y0
                continue

            if mark in ('-', 'o'):
                cerrar()
                actual = {'apartado': ap_actual, 'pagina': pno, 'piezas': [txt], 'cat': sub_cat}
                prev_y = y0
                continue

            if mark == 'sq':
                if actual is not None:
                    actual['piezas'].append(f'– {txt}')
                prev_y = y0
                continue

            if actual is not None:
                gap = (y0 - prev_y) if prev_y is not None else 0.0
                if gap < 22.0:
                    actual['piezas'].append(txt)
                else:
                    cerrar()
            prev_y = y0

    cerrar()
    assert len(apartados) == len(BLOQUES), f'Esperados {len(BLOQUES)} bloques, atopados {len(apartados)}'
    usados = {p['apartado'] for p in puntos}
    assert not (set(range(1, len(apartados) + 1)) - usados), f'Bloques baleiros: {set(range(1, len(apartados)+1)) - usados}'

    exc = {}
    for idx, p in enumerate(puntos, 1):
        cat = p.pop('_cat')
        if cat and cat != BLOQUES[p['apartado'] - 1][1]:
            exc.setdefault(cat, []).append(idx)
    CFG['excepciones'] = exc
    return apartados, puntos


CFG = {
    'id': 'bng',
    'partido': 'Bloque Nacionalista Galego',
    'siglas': 'BNG',
    'comunidad': 'Galicia',
    'color': '#5bb5e6',
    'claro': '#cce8f8',
    'programa': 'Programa Electoral Galegas 2012',
    'subtitulo': 'Programa electoral do BNG para as eleccións ao Parlamento de Galiza do 21 de outubro de 2012',
    'elecciones': 'Elecciones al Parlamento de Galicia · 21 de octubre de 2012',
    'pdf': '/programas/bng-galegas-2012.pdf',
    'fuente': 'https://www.bng.gal/media/bnggaliza/files/2017/01/24/programa_bng_eleccions_galegas_2012.pdf',
    'paginas': 87,
    'fecha': '2012-10-01',
    'unidad': 'propuesta',
    'presentacion': presentacion,
    'presentacion_titulo': 'Limiar: hai alternativa',
    'observaciones': [
        'Programa electoral oficial do BNG para as eleccións ao Parlamento de Galiza do 21 de outubro de 2012 (87 páxinas), en galego orixinal sen tradución ao castelán.',
        'Recolle as propostas con guion («-») e viñeta («o») dos capítulos II a V; o capítulo I («Limiar») recóllese na presentación.',
    ],
    'categorias': {i: cat for i, (_, cat) in enumerate(BLOQUES, 1)},
    'excepciones': {},
    'cifras': [
        {'valor': '4 %', 'unidad': 'IVA superreducido',
         'texto': 'Aplicar el IVA superreducido del 4 % a todos los bienes de la cadena alimentaria',
         'contexto': 'tributación ao tipo superreducido do 4% de todos os bens'},
        {'valor': '100 millóns €', 'unidad': 'base impoñíbel',
         'texto': 'Gravame adicional en Sociedades para bases que superen los 100 millóns de euros',
         'contexto': 'bases impoñíbeis que superen os 100 millóns de euros'},
        {'valor': '6 %', 'unidad': 'do PIB en educación',
         'texto': 'Procurar atinxir o 6 % do PIB en investimento educativo',
         'contexto': 'procurando atinxir o 6 por 100 do PIB'},
        {'valor': '1,5 %', 'unidad': 'do PIB en universidade',
         'texto': 'Plano de financiamento universitario coa referencia do 1,5 % do PIB',
         'contexto': 'referencia do 1,5 por 100 do PIB'},
        {'valor': '40 %', 'unidad': 'reserva de solo',
         'texto': 'Retomar a reserva do 40 % de solo para vivenda protexida en concellos de máis de 20.000 hab.',
         'contexto': 'reserva dun 40 por 100 de solo para vivenda protexida'},
    ],
    'plazos': [
        {'plazo': 'Urxente', 'texto': 'Derrogación urxente do Decreto 79/2010 sobre o galego no ensino',
         'prueba': 'Derrogación urxente do Decreto 79/2010'},
    ],
    'orden_plazos': ['Urxente'],
    'deroga': {
        'Derrogar as subidas dos tipos impositivos no IVE': 'Subidas dos tipos do IVE',
        'Derrogación do Real Decreto-Lei 1/2012': 'Real Decreto-Lei 1/2012 (suspensión de primas ás renovábeis)',
        'Derrogación do Decreto 15/2011': 'Decreto 15/2011 (artes de pesca)',
        'Derrogación urxente do Decreto 79/2010': 'Decreto 79/2010 (plurilingüismo no ensino)',
        'Derrogación da actual lei sobre os medios públicos audiovisuais': 'Lei dos medios públicos audiovisuais de Galiza',
    },
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
