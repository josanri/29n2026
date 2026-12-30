"""Extrae el programa electoral del BNG para las elecciones al Parlamento de Galiza del 1 de marzo de 2009 (210 páginas, gallego).

Maquetación del PDF (Adobe InDesign CS3, 6 de febrero de 2009):
- Páginas 1-3: cubiertas.
- Páginas 4-5: índice.
- Páginas 6-8: «I. A forza que Galiza precisa» (introducción de balance y contexto; se recoge en la presentación).
- Páginas 9-210: capítulos II a XI, organizados aquí en bloques temáticos según sus grandes apartados (II a XI).
- Las propuestas van encabezadas por viñeta «•»; los subpuntos «a.», «b.» quedan integrados dentro de su propuesta.

Uso: python scripts/programas/extract_bng_galicia_2009.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

# Bloques temáticos siguiendo las divisiones principales del índice (capítulos II a XI)
BLOQUES = [
    ('II.', 'Avanzando no autogoberno e no impulso a un Estatuto de Nación para Galiza', 'territorio'),
    ('III.1.', 'O Sistema Galego de Benestar e acción social', 'social'),
    ('III.4.', 'Sanidade', 'sanidad'),
    ('III.5.', 'Igualdade', 'social'),
    ('III.6.', 'Mocidade', 'social'),
    ('III.7.', 'Emigración', 'exterior'),
    ('III.8.', 'Inmigración', 'inmigracion'),
    ('IV.1.', 'Economía baseada no coñecemento e apoio financeiro ao tecido produtivo', 'innovacion'),
    ('IV.3.', 'Política agraria e de desenvolvemento rural', 'rural'),
    ('IV.4.', 'Política pesqueira', 'rural'),
    ('IV.5.', 'Política enerxética e mineira', 'energia'),
    ('IV.6.', 'Comercio, artesanía, turismo e consumo', 'innovacion'),
    ('IV.9.', 'Unha Facenda adaptada á realidade do País', 'fiscalidad'),
    ('IV.10.', 'Crear emprego estábel en Galiza', 'empleo'),
    ('V.1.', 'Ensino non universitario e Universidade', 'educacion'),
    ('V.3.', 'Lingua', 'identidad'),
    ('V.4.', 'Cultura', 'identidad'),
    ('V.5.', 'Deporte', 'identidad'),
    ('VI.1.', 'Ordenación do territorio, infraestruturas e transporte', 'infraestructuras'),
    ('VII.1.', 'Acceso á vivenda e solo produtivo', 'vivienda'),
    ('VIII.', 'Avanzando na defensa do medio ambiente', 'energia'),
    ('IX.1.', 'Unha xustiza galega áxil e con garantías', 'justicia'),
    ('IX.2.', 'Seguranza', 'seguridad'),
    ('IX.3.', 'Administracións públicas: modernización dos servizos públicos', 'administracion'),
    ('X.', 'Medios de comunicación públicos e política informativa', 'identidad'),
    ('XI.', 'Galiza na esfera internacional', 'exterior'),
]

INICIOS = {clave: idx for idx, (clave, _, _) in enumerate(BLOQUES, 1)}
FOOTER_RE = re.compile(r'^p\.\s*\d{1,3}$', re.I)
SUBHEAD_RE = re.compile(r'^(?:[IVX]+\.(?:[IVX]+|\d+)(?:\.\d+)*\.?\s+)')


def presentacion(doc):
    piezas = []
    for pno in (6, 7, 8):
        for b in doc[pno - 1].get_text('dict')['blocks']:
            if b.get('type') != 0:
                continue
            for l in b['lines']:
                spans = [s for s in l['spans'] if s['text'].strip()]
                if not spans:
                    continue
                y0 = l['bbox'][1]
                if y0 > 755:
                    continue
                sz = max(round(s['size'], 1) for s in spans)
                txt = ''.join(s['text'] for s in spans).replace('\xa0', ' ').strip()
                if not txt or FOOTER_RE.match(txt) or sz >= 13.0:
                    continue
                if txt.startswith('•'):
                    continue
                piezas.append(txt)
    texto = unir(piezas)
    return texto[:1600].rsplit(' ', 1)[0] + '…' if len(texto) > 1600 else texto


def parse(doc):
    apartados = []
    puntos = []
    ap_actual = 0
    sub_cat = None
    actual = None
    saltar_balance = False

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
        lines = []
        for b in doc[pno - 1].get_text('dict')['blocks']:
            if b.get('type') != 0:
                continue
            for l in b['lines']:
                spans = [s for s in l['spans'] if s['text'].strip()]
                if not spans:
                    continue
                y0 = min(s['bbox'][1] for s in spans)
                x0 = min(s['bbox'][0] for s in spans)
                if y0 > 755:
                    continue
                sz = max(round(s['size'], 1) for s in spans)
                fn = spans[0]['font']
                txt = ''.join(s['text'] for s in spans).replace('\xa0', ' ').strip()
                if not txt or FOOTER_RE.match(txt):
                    continue
                lines.append((y0, x0, sz, 'Bold' in fn, txt))

        lines.sort(key=lambda t: (round(t[0] / 3.0), t[1]))
        prev_y = None
        for y0, x0, sz, bold, txt in lines:
            # Detectar novo bloque polo código de sección no PDF
            matched_blk = None
            if bold and sz >= 11.5:
                norm = re.sub(r'^([IVX]+)\.\s+(\d+)\.', r'\1.\2.', txt)
                for clave, idx in sorted(INICIOS.items(), key=lambda kv: -len(kv[0])):
                    if norm.startswith(clave) or re.match(rf'^{re.escape(clave.rstrip("."))}(?=\s|$)', norm):
                        matched_blk = idx
                        break

            # Caso especial: cabeceira do capítulo II (15 pt)
            if bold and sz >= 14.5 and txt.startswith('II.'):
                matched_blk = INICIOS['II.']
            if bold and sz >= 14.5 and txt.startswith('VIII.'):
                matched_blk = INICIOS['VIII.']
            if bold and sz >= 14.5 and txt.startswith('X.'):
                matched_blk = INICIOS['X.']
            if bold and sz >= 14.5 and txt.startswith('XI.'):
                matched_blk = INICIOS['XI.']

            if matched_blk is not None and len(apartados) < matched_blk:
                while len(apartados) + 1 < matched_blk:
                    # Por se algún título non aparecese, non debería ocorrer
                    idx_f = len(apartados) + 1
                    apartados.append({'titulo': BLOQUES[idx_f - 1][1], 'pagina': pno})
                cerrar()
                ap_actual = matched_blk
                apartados.append({'titulo': BLOQUES[ap_actual - 1][1], 'pagina': pno})
                sub_cat = None
                saltar_balance = False
                prev_y = y0
                continue

            if ap_actual == 0:
                continue

            # Afinar subcategorías en bloques mixtos
            if bold and sz >= 11.5:
                if txt.startswith('VI.1.'):
                    sub_cat = 'territorio'
                elif txt.startswith('VI.2.') or txt.startswith('VI. 3.') or txt.startswith('VI.3.'):
                    sub_cat = 'infraestructuras'
                elif txt.startswith('VII.1.'):
                    sub_cat = 'vivienda'
                elif txt.startswith('VII.2.'):
                    sub_cat = 'innovacion'
            if bold and sz >= 9.5 and txt.startswith(('VIII.7.', 'VIII.8.')):
                sub_cat = 'rural'
            elif bold and sz >= 9.5 and txt.startswith(('VIII.1.', 'VIII.2.', 'VIII.3.', 'VIII.4.', 'VIII.5.', 'VIII.6.', 'VIII.9.', 'VIII.10.')):
                sub_cat = 'energia'

            # Lista de balance pasado en Sanidade (p. 25 do PDF / p. 23 do programa)
            if 'No lado positivo destes anos sinalamos' in txt or 'As ameazas e necesidades continúan' in txt:
                cerrar()
                saltar_balance = True
                prev_y = y0
                continue
            if bold and (SUBHEAD_RE.match(txt) or sz >= 11.5):
                cerrar()
                saltar_balance = False
                prev_y = y0
                continue

            if txt.startswith('•'):
                if saltar_balance:
                    continue
                cerrar()
                cuerpo = txt[1:].strip()
                actual = {'apartado': ap_actual, 'pagina': pno, 'piezas': [cuerpo] if cuerpo else [], 'cat': sub_cat}
                prev_y = y0
                continue

            if actual is not None:
                gap = (y0 - prev_y) if prev_y is not None else 0.0
                # Subpuntos a., b., c. ou continuación da viñeta
                if re.match(r'^[a-z]\.\s+', txt) and x0 >= 103:
                    actual['piezas'].append(f'– {txt}')
                elif gap < 22.0 and (x0 >= 103 or not re.match(r'^[A-ZÁÉÍÓÚÑ]', txt) or gap < 15.0):
                    actual['piezas'].append(txt)
                else:
                    cerrar()
            prev_y = y0

    cerrar()
    assert len(apartados) == len(BLOQUES), f'Esperados {len(BLOQUES)} bloques, atopados {len(apartados)}'
    exc = {}
    for idx, p in enumerate(puntos, 1):
        cat = p.pop('_cat')
        if cat and cat != BLOQUES[p['apartado'] - 1][2]:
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
    'programa': 'Programa Electoral Galegas 2009',
    'subtitulo': 'Programa electoral do BNG para as eleccións ao Parlamento de Galiza do 1 de marzo de 2009',
    'elecciones': 'Elecciones al Parlamento de Galicia · 1 de marzo de 2009',
    'pdf': '/programas/bng-galegas-2009.pdf',
    'fuente': 'https://www.bng.gal/media//bnggaliza/files/2012/05/10//programa_galegas_2009.pdf',
    'paginas': 210,
    'fecha': '2009-02-06',
    'unidad': 'propuesta',
    'presentacion': presentacion,
    'presentacion_titulo': 'A forza que Galiza precisa',
    'observaciones': [
        'Programa electoral oficial do BNG para as eleccións ao Parlamento de Galiza do 1 de marzo de 2009 (210 páxinas), en galego orixinal sen tradución ao castelán.',
        'Recolle as propostas encabezadas por viñeta («•») nos capítulos II a XI; o capítulo I («A forza que Galiza precisa») e as listas de balance previo ábrense na presentación.',
    ],
    'categorias': {i: cat for i, (_, _, cat) in enumerate(BLOQUES, 1)},
    'excepciones': {},
    'cifras': [
        {'valor': '4 centros', 'unidad': 'hasta 60 plazas cada uno',
         'texto': 'Creación de 4 nuevos Centros de Atención a la Discapacidad (CAP)',
         'contexto': 'Creación de 4 novos Centros de Atención á Discapacidade'},
        {'valor': '30 %', 'unidad': 'reducción de internamiento',
         'texto': 'Reducir el internamiento de menores en un 30 % hasta 2010',
         'contexto': 'Reducir o internamento de menores nun 30 % até o ano 2010'},
        {'valor': '500 €/mes', 'unidad': 'por menor en acogimiento',
         'texto': 'Aumentar un 30 % el acogimiento familiar y elevar la cuantía a 500 €/menor/mes',
         'contexto': 'pasando a 500 euros/menor/mes'},
        {'valor': '70 %', 'unidad': 'de intervenciones sin ingreso',
         'texto': 'Alcanzar hasta el 70 % de intervenciones en Cirugía Mayor Ambulatoria',
         'contexto': 'realizar até un 70% das intervencións nesta modalidade'},
    ],
    'plazos': [
        {'plazo': 'Primer año', 'texto': 'Presentar en el primer año un nuevo sistema de financiación local para servicios sociales',
         'prueba': 'no primeiro ano da nova lexislatura, un novo sistema de financiamento'},
    ],
    'orden_plazos': ['Primer año'],
    'deroga': {
        'Derrogación do principio de estabilidade relativa': 'Principio de estabilidade relativa (pesca UE)',
    },
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
