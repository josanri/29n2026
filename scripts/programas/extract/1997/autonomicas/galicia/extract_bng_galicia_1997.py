"""Extrae el programa de gobierno del BNG para las elecciones al Parlamento de Galiza de 1997 (315 páginas, gallego).

Maquetación del PDF (LibreOffice Writer, digitalizado por el BNG):
- Página 1: portada.
- Páginas 2-315: 9 capítulos romanos (`I. POLÍTICA ECONÓMICA` a `IX. POLÍTICA INSTITUCIONAL`).
- Las propuestas están numeradas (`1.`, `2.`, `3.`...) dentro de cada apartado; los subtítulos de sección en mayúsculas y la cabecera repetida («PROGRAMA DE GOVERNO DO BLOQUE NACIONALISTA GALEGO») se omiten.

Uso: python scripts/programas/extract_bng_galicia_1997.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
    (2, 103, 'Política económica', 'innovacion'),
    (104, 155, 'Política de ordenación territorial, infraestruturas e vivenda', 'infraestructuras'),
    (156, 172, 'Meio ambiente', 'energia'),
    (173, 235, 'Política educativa e cultural', 'educacion'),
    (236, 240, 'Política lingüística', 'identidad'),
    (241, 278, 'Política laboral e social', 'social'),
    (279, 285, 'Política sobre a problemática das mulleres', 'social'),
    (286, 294, 'Política sobre a problemática da mocidade', 'social'),
    (295, 315, 'Política institucional', 'democracia'),
]

NUM_RE = re.compile(r'^(\d{1,3})\.\s*(.*)$')
SUBSEC_RE = re.compile(r'^\d+\.\d+\.?\s+[A-ZÁÉÍÓÚÑ]')
HDR_RE = re.compile(r'^PROGRAMA DE GOVERNO DO BLOQUE NACIONALISTA GALEGO$', re.I)


def parse(doc):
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
                    if y0 < 55 or y0 > 790:
                        continue
                    sz = max(round(s['size'], 1) for s in spans)
                    bold = any('Bold' in s['font'] for s in spans)
                    txt = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
                    if not txt or txt.isdigit() or HDR_RE.match(txt):
                        continue
                    raw.append((y0, x0, sz, bold, txt))

            raw.sort(key=lambda t: (round(t[0] / 3.0), t[1]))
            # Pair standalone "N." or Symbol bullet (\uf02d, \uf0b7, •) with text on same or very close y
            lines = []
            i = 0
            while i < len(raw):
                y0, x0, sz, bold, txt = raw[i]
                if (txt in ('\uf02d', '\uf0b7', '•', '▪', '●', '·') or re.match(r'^\d{1,3}\.$', txt)) and i + 1 < len(raw) and abs(raw[i + 1][0] - y0) < 16.0:
                    ny0, nx0, nsz, nbold, ntxt = raw[i + 1]
                    if ntxt.isupper() and len(ntxt) < 95:
                        lines.append((y0, nx0, nsz, True, False, ntxt))
                    else:
                        lines.append((y0, nx0, nsz, nbold, True, ntxt))
                    i += 2
                elif txt.startswith(('\uf02d ', '\uf0b7 ', '• ')):
                    lines.append((y0, x0, sz, bold, True, txt[2:].strip()))
                    i += 1
                elif txt in ('\uf02d', '\uf0b7', '•', '▪', '●', '·'):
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

    return apartados, puntos


CFG = {
    'id': 'bng',
    'partido': 'Bloque Nacionalista Galego',
    'siglas': 'BNG',
    'color': '#5bb5e6',
    'claro': '#e8f6fd',
    'comunidad': 'Galicia',
    'programa': 'Programa de Governo 1997',
    'subtitulo': 'Elecións Autonómicas de 1997 (19O)',
    'elecciones': 'Elecciones al Parlamento de Galicia (19 de octubre de 1997)',
    'pdf': '/1997/autonomicas/galicia/programas/bng-programa-galicia-1997.pdf',
    'fuente': 'https://www.bng.gal/media/bnggaliza/files/2025/02/10/Progama_Galegas_1997.pdf',
    'paginas': 315,
    'fecha': '1997-10',
    'unidad': 'propuesta',
    'presentacion': '',
    'presentacion_titulo': 'Presentación',
    'observaciones': [
        'Programa de Gobierno completo del BNG para las elecciones al Parlamento de Galicia del 19 de octubre de 1997 (315 páginas), en gallego original sin traducción al castellano.',
        'Cada punto numerado en los 9 capítulos romanos (páginas 2 a 315) cuenta como una propuesta; los párrafos de diagnóstico en prosa y los encabezados de subsección en mayúsculas no se cuentan.',
    ],
    'categorias': {i: cat for i, (_, _, _, cat) in enumerate(BLOQUES, 1)},
    'excepciones': {},
    'retoques_titulos': {},
    'cifras': [
        {
            'valor': '12%',
            'unidad': 'fondos europeos',
            'texto': 'Elevar al menos al 12 % del total estatal la participación gallega en fondos estructurales europeos',
            'contexto': 'fondos europeus de carácter estrutural até cando menos o 12%',
        },
        {
            'valor': '85-90%',
            'unidad': 'depuración',
            'texto': 'Alcanzar en 4 años el 85-90 % de la población gallega con depuración de aguas residuales',
            'contexto': '85-90% da poboación galega teña depuración de auga residual',
        },
        {
            'valor': '50%',
            'unidad': 'más horario gallego',
            'texto': 'Incrementar en un 50 % el tiempo dedicado a actualidad y temática gallega en medios públicos',
            'contexto': 'Incrementar nun 50% a atención horária á actualidade e á temática galega',
        },
        {
            'valor': '15%',
            'unidad': 'residencias',
            'texto': 'Cubrir con residencias universitarias al menos el 15 % del alumnado matriculado',
            'contexto': 'residéncias universitárias cubrirán como mínimo o 15%',
        },
    ],
    'plazos': [
        {
            'plazo': 'Inmediato',
            'texto': 'Adoptar medidas de normalización lingüística en el ámbito jurídico (notarías, registros y juzgados)',
            'prueba': 'Adoptar, de inmediato accións inequívocas dunha progresiva e real normalización',
        },
        {
            'plazo': '18 meses',
            'texto': 'Elaborar y aprobar un Plan para la Igualdad de Oportunidades y de Trato para las mujeres',
            'prueba': 'nun prazo non superior a 18 meses, un Plano para a Igualdade',
        },
        {
            'plazo': '4 años',
            'texto': 'Alcanzar el 85-90 % de la población con depuración de aguas residuales',
            'prueba': 'Conseguir nun prazo de 4 anos que o 85-90% da poboación galega teña depuración',
        },
    ],
    'orden_plazos': ['Inmediato', '18 meses', '4 años'],
    'deroga': {
        'Derogarán-se as leis de servizos sociais e de familia': 'Leyes de servicios sociales y de familia',
    },
}

NOTA = (
    'El texto se extrae del PDF oficial del BNG para las elecciones autonómicas de 1997 ({pdf}), en gallego original. '
    'Los 9 capítulos romanos (páginas 2 a 315) forman los bloques y cada punto numerado cuenta como una propuesta ({n} en total); '
    'los párrafos de diagnóstico en prosa y los títulos de subsección no se cuentan. '
    'La categoría es la del bloque. Los colectivos, las palancas y los territorios se detectan con palabras clave. '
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
