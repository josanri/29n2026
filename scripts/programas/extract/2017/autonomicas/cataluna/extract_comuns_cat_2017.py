"""Extrae el Programa Electoral de Catalunya en Comú-Podem (21D de 2017, 162 páginas, catalán).

Copia de la Biblioteca del Parlament de Catalunya en Memòria Digital de Catalunya (id 25242).
El PDF (2017-12-18) tiene:
- Portada (pág. 1), índice (págs. 2-8), «0. Les 25 prioritats per fer avançar Catalunya» (págs. 9-12).
- Introducción «Una nova agenda de país» (págs. 13-20) y 6 grandes bloques (I-VI, págs. 21-162):
  I. Recuperem l'agenda social, II. Pla de recuperació econòmica, III. Justícia ambiental,
  IV. Revolució democràtica i feminista, V. Una Catalunya inclusiva, VI. Un projecte de país des de tots els territoris.
- Cada propuesta está marcada con viñeta «•».

Uso: python scripts/programas/extract_comuns_cat_2017.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
from prog_lib import ejecutar  # noqa: E402

BLOQUES = [
    (1, 13, 'Una nova agenda de país (Marc constituent i Europa)', 'territorio'),
    (2, 21, 'I. Recuperem l’agenda social', 'social'),
    (3, 62, 'II. Pla de recuperació econòmica', 'empleo'),
    (4, 96, 'III. Justícia ambiental', 'energia'),
    (5, 111, 'IV. Revolució democràtica i feminista', 'democracia'),
    (6, 134, 'V. Una Catalunya inclusiva on tothom tingui cabuda', 'inmigracion'),
    (7, 146, 'VI. Un projecte de país des de tots els territoris', 'territorio'),
]

ROMAN_RE = re.compile(r'^(I|II|III|IV|V|VI)\.\s+[A-ZÀ-Ü]')
ROMAN_MAP = {'I': 2, 'II': 3, 'III': 4, 'IV': 5, 'V': 6, 'VI': 7}


def limpia_cat(txt):
    txt = txt.replace('ﬁ', 'fi').replace('ﬂ', 'fl').replace('\xa0', ' ').replace('\t', ' ').replace('‐', '-')
    txt = re.sub(r'([A-Za-zÀ-ÿ])•([A-Za-zÀ-ÿ])', r'\1·\2', txt)
    return re.sub(r'\s+', ' ', txt).strip()


def parse(doc):
    apartados = [{'titulo': tit, 'pagina': pag} for _, pag, tit, _ in BLOQUES]
    puntos = []
    bloque = 1
    actual = None

    for pno in range(13, len(doc) + 1):
        page = doc[pno - 1]
        lines = []
        for b in page.get_text('dict')['blocks']:
            if b.get('type') != 0:
                continue
            for l in b['lines']:
                spans = sorted((s for s in l['spans'] if s['text'].strip()), key=lambda s: s['bbox'][0])
                if not spans:
                    continue
                y0 = min(s['bbox'][1] for s in spans)
                x0 = min(s['bbox'][0] for s in spans)
                if y0 > 800:
                    continue
                sz = max(s['size'] for s in spans)
                fn = spans[0]['font']
                txt = limpia_cat(''.join(s['text'] for s in spans))
                if not txt or re.fullmatch(r'\d{1,3}', txt):
                    continue
                lines.append((y0, x0, sz, fn, txt))
        lines.sort(key=lambda r: (round(r[0], 1), r[1]))
        # Merge bullet glyph and text on same line
        merged = []
        for row in lines:
            if merged and abs(merged[-1][0] - row[0]) < 3.0:
                prev = merged[-1]
                merged[-1] = (prev[0], prev[1], max(prev[2], row[2]), prev[3], f'{prev[4]} {row[4]}')
            else:
                merged.append(row)

        for y0, x0, sz, fn, txt in merged:
            if 'Bebas' in fn:
                m = ROMAN_RE.match(txt)
                if m and sz >= 16:
                    if actual:
                        puntos.append(actual)
                        actual = None
                    bloque = ROMAN_MAP[m.group(1)]
                    apartados[bloque - 1]['pagina'] = pno
                else:
                    if actual:
                        puntos.append(actual)
                        actual = None
                continue

            if txt.startswith(('•', '▪', '– ', '- ')):
                if actual:
                    puntos.append(actual)
                body = re.sub(r'^[•▪–-]\s*', '', txt).strip()
                if body:
                    actual = {'apartado': bloque, 'pagina': pno, 'piezas': [body]}
                else:
                    actual = None
            elif actual is not None:
                actual['piezas'].append(txt)

    if actual:
        puntos.append(actual)

    return apartados, puntos


CFG = {
    'id': 'comuns',
    'partido': 'Catalunya en Comú-Podem',
    'siglas': 'CatECP',
    'resultados': ['CatComú-Podem', 'CatECP'],
    'color': '#912C45',
    'claro': '#e0bcc5',
    'programa': 'Programa electoral 21D',
    'subtitulo': 'Programa electoral de Catalunya en Comú-Podem per a les eleccions al Parlament de Catalunya del 21 de desembre de 2017',
    'elecciones': 'Elecciones al Parlament de Catalunya · 21 de diciembre de 2017',
    'pdf': '/programas/comuns-programa-cataluna-2017.pdf',
    'fuente': 'https://mdc.csuc.cat/digital/api/collection/eleccionsprog/id/25242/download',
    'paginas': 162,
    'fecha': '2017-12-18',
    'unidad': 'propuesta',
    'observaciones': [
        'Copia de la Biblioteca del Parlament de Catalunya en Memòria Digital de Catalunya (id 25242). En catalán, sin traducción al castellano. Recoge las propuestas con viñeta de la introducción («Una nova agenda de país») y de los seis bloques programáticos (I-VI).',
    ],
    'presentacion': (
        'Catalunya en Comú-Podem presenta per al 21 de desembre de 2017 una agenda de país basada en un referèndum '
        'acordat, un nou marc constituent d’àmplies majories, la recuperació de l’agenda social, un pla de recuperació '
        'econòmica, la justícia ambiental i la revolució democràtica i feminista.'
    ),
    'categorias': {bid: cat for bid, _, _, cat in BLOQUES},
    'excepciones': {},
    'cifras': [
        {
            'valor': '200 €',
            'unidad': 'mensuales de RGC por cada hijo al final de la legislatura',
            'texto': 'Renta Garantizada de Ciudadanía por hijo',
            'contexto': 'situar-la en 200 € mensuals al final de la legislatura',
        },
        {
            'valor': '50 %',
            'unidad': 'tipo marginal de IRPF para rentas superiores a 100.000 €',
            'texto': 'Tipo marginal para rentas altas',
            'contexto': 'tipus marginal del 50% per a rendes superiors a 100.000 € anuals',
        },
        {
            'valor': '15 %',
            'unidad': 'de parque de vivienda social en cada barrio o pueblo en 2030',
            'texto': 'Objetivo de vivienda social',
            'contexto': 'un 15% de parc d’habitatge social en el 2030',
        },
        {
            'valor': '1.500 M€',
            'unidad': 'recuperación mínima de recortes sanitarios en el mandato',
            'texto': 'Inversión en sanidad pública',
            'contexto': 'Recuperar durant el mandat com a mínim els 1.500 milions d’euros retallats',
        },
        {
            'valor': '25 %',
            'unidad': 'del presupuesto de salud para atención primaria',
            'texto': 'Peso de la atención primaria',
            'contexto': 'pressupost de l’atenció primària i comunitària (APiC) fins a un 25%',
        },
        {
            'valor': '60 €',
            'unidad': 'por habitante en presupuesto cultural al final del mandato',
            'texto': 'Presupuesto de cultura',
            'contexto': 'pressupost cultural de 60 € per habitant',
        },
        {
            'valor': '3 %',
            'unidad': 'del PIB en I+D+i en 2020',
            'texto': 'Inversión en investigación e innovación',
            'contexto': 'assolir l’objectiu d’un 3 % del PIB el 2020',
        },
        {
            'valor': '-80 %',
            'unidad': 'emisiones de gases de efecto invernadero en 2030',
            'texto': 'Reducción de emisiones contaminantes',
            'contexto': 'reducció dels gasos d’efecte hivernacle a Catalunya fins al 80% l’any 2030',
        },
    ],
    'plazos': [
        {
            'plazo': 'Inmediato',
            'texto': 'Constituir la comisión de seguimiento de la RGC',
            'prueba': 'Constituir, a l’inici de la legislatura i de manera immediata, la comissió de seguiment',
        },
        {
            'plazo': 'Final de legislatura',
            'texto': 'Situar la RGC por hijo en 200 € mensuales',
            'prueba': 'situar-la en 200 € mensuals al final de la legislatura',
        },
        {
            'plazo': '2020',
            'texto': 'Alcanzar el 3 % del PIB en I+D+i',
            'prueba': 'assolir l’objectiu d’un 3 % del PIB el 2020',
        },
        {
            'plazo': '2030',
            'texto': 'Garantizar un 15 % de parque de vivienda social por barrio o pueblo',
            'prueba': 'un 15% de parc d’habitatge social en el 2030',
        },
        {
            'plazo': '2030',
            'texto': 'Reducir un 80 % los gases de efecto invernadero',
            'prueba': 'reducció dels gasos d’efecte hivernacle a Catalunya fins al 80% l’any 2030',
        },
    ],
    'orden_plazos': ['Inmediato', 'Final de legislatura', '2020', '2030'],
    'deroga': {
        'Reclamar la derogació de la LOMCE i la LOMLOU': 'LOMCE y LOMLOU',
        'Derogar la reforma de les prestacions i subsidis de desocupació': 'Reforma de prestaciones por desempleo',
        'Derogar la llei de desindexació de l’economia espanyola': 'Ley de Desindexación',
        'Derogar l’última reforma legal del contracte de treball a temps parcial': 'Reforma del contrato a tiempo parcial',
        'Derogar les reformes de pensions de PP i PSOE': 'Reformas de pensiones de PP y PSOE',
        'Impugnar i aconseguir derogar el Pla hidrològic de l’Ebre': 'Plan Hidrológico del Ebro',
    },
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
