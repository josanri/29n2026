"""Extrae «El programa de la gent» de Catalunya Sí que es Pot (27S de 2015, 327 páginas, catalán).

Copia de la Biblioteca del Parlament de Catalunya en Memòria Digital de Catalunya (id 27927).
El PDF (2015-09-11) tiene:
- Portada e índice (págs. 1-14), declaración inicial (págs. 15-19) y 4 grandes ejes (Economia, Drets socials,
  Democràcia, Ciutadania) subdivididos en 29 capítulos temáticos numerados (págs. 25-327).
- Las propuestas aparecen en listas numeradas («1. ...», «2. ...») o con viñeta («• ...») dentro de cada capítulo.

Uso: python scripts/programas/extract_csqep_cat_2015.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
    (1, 25, 'Rescat de les persones: ocupació, renda, habitatge i subministraments', 'social'),
    (2, 29, 'Canvi de model econòmic', 'innovacion'),
    (3, 72, 'Economia sostenible, ecologia i medi ambient', 'energia'),
    (4, 96, 'Ocupació, drets laborals i treball de cura', 'empleo'),
    (5, 114, 'Innovació, tecnologia, coneixement obert i universitats', 'innovacion'),
    (6, 125, 'Rescat ciutadà', 'social'),
    (7, 132, 'Serveis socials', 'social'),
    (8, 141, 'Salut: un dret, no un negoci', 'sanidad'),
    (9, 163, 'Educació al llarg de la vida', 'educacion'),
    (10, 177, 'Habitatge, dret fonamental', 'vivienda'),
    (11, 182, 'La cultura, eina d’empoderament', 'identidad'),
    (12, 201, 'L’esport, un dret de la ciutadania', 'identidad'),
    (13, 208, 'Una Catalunya sobirana per decidir el seu futur', 'territorio'),
    (14, 212, 'Política lingüística', 'identidad'),
    (15, 215, 'Radicalitat democràtica', 'democracia'),
    (16, 224, 'Catalunya, actor europeu i internacional', 'exterior'),
    (17, 235, 'Dret a la seguretat, seguretat dels drets', 'seguridad'),
    (18, 245, 'Justícia', 'justicia'),
    (19, 254, 'Mitjans de comunicació', 'identidad'),
    (20, 260, 'Laïcitat i ètica civil democràtica', 'democracia'),
    (21, 263, 'Memòria democràtica', 'identidad'),
    (22, 265, 'Governs locals i organització territorial', 'territorio'),
    (23, 268, 'Administració pública de qualitat', 'administracion'),
    (24, 275, 'Dones. Per una Catalunya feminista', 'social'),
    (25, 288, 'LGBTI', 'social'),
    (26, 297, 'Migracions', 'inmigracion'),
    (27, 308, 'Diversitat funcional i autonomia personal', 'social'),
    (28, 315, 'Gent gran', 'social'),
    (29, 316, 'Emancipació juvenil', 'social'),
]

PAGE_TO_BLOQUE = {pag: bid for bid, pag, _, _ in BLOQUES}


def limpia_cat(txt):
    txt = re.sub(r'ﬁ\s*', 'fi', txt)
    txt = re.sub(r'ﬂ\s*', 'fl', txt)
    txt = txt.replace('\xa0', ' ').replace('\t', ' ').replace('‐', '-')
    txt = re.sub(r'([A-Za-zÀ-ÿ])•([A-Za-zÀ-ÿ])', r'\1·\2', txt)
    return re.sub(r'\s+', ' ', txt).strip()


def parse(doc):
    apartados = [{'titulo': tit, 'pagina': pag} for _, pag, tit, _ in BLOQUES]
    puntos = []
    bloque = 0
    actual = None

    for pno in range(25, len(doc) + 1):
        if pno in PAGE_TO_BLOQUE:
            if actual:
                puntos.append(actual)
                actual = None
            bloque = PAGE_TO_BLOQUE[pno]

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
                if y0 < 55 or y0 > 780:
                    continue
                sz = max(s['size'] for s in spans)
                fn = spans[0]['font']
                col = spans[0]['color']
                txt = limpia_cat(''.join(s['text'] for s in spans))
                if not txt or re.fullmatch(r'\d{1,3}', txt) or txt.upper() in ('CATALUNYASÍ QUE ES POT', 'CATALUNYA SÍ QUE ES POT'):
                    continue
                lines.append((y0, x0, sz, col, fn, txt))
        lines.sort(key=lambda r: (round(r[0], 1), r[1]))
        # Merge same-line pieces
        merged = []
        for row in lines:
            if merged and abs(merged[-1][0] - row[0]) < 3.0:
                prev = merged[-1]
                merged[-1] = (prev[0], prev[1], max(prev[2], row[2]), prev[3], prev[4], f'{prev[5]} {row[5]}')
            else:
                merged.append(row)

        for y0, x0, sz, col, fn, txt in merged:
            m_num = re.match(r'^(\d{1,4})\.\s+(.*)$', txt)
            # In CSQEP 2015, every official numbered measure has its number in Intro 19pt (#c3b4a3)
            is_official_num = bool(m_num and not re.match(r'^\d+\.\d+', txt) and (col == 0xC3B4A3 or (sz >= 15 and 'Intro' in fn)))
            if is_official_num:
                if actual:
                    puntos.append(actual)
                body = m_num.group(2).strip()
                if body:
                    actual = {'apartado': bloque, 'pagina': pno, 'piezas': [body]}
                else:
                    actual = None
                continue

            # Skip headings (colored or large or Intro font)
            is_heading = (
                'Intro' in fn
                or sz >= 11.5
                or col in (0xD2232A, 0xC41E49, 0xC31E48, 0x75164B)
                or txt in ('Propostes', 'Objectius', 'Diagnosi')
                or ('Black' in fn and re.match(r'^\d+\.\d+', txt))
                or ('Bold' in fn and re.match(r'^\d+\.\d+', txt))
            )
            if is_heading:
                if actual:
                    puntos.append(actual)
                    actual = None
                continue

            if actual is not None:
                actual['piezas'].append(txt)

    if actual:
        puntos.append(actual)

    # Prune any empty blocks and renumber
    used = sorted({p['apartado'] for p in puntos})
    remap = {old: new for new, old in enumerate(used, 1)}
    new_apartados = [apartados[old - 1] for old in used]
    new_puntos = [{**p, 'apartado': remap[p['apartado']]} for p in puntos]
    CFG['categorias'] = {remap[old]: BLOQUES[old - 1][3] for old in used}
    return new_apartados, new_puntos


CFG = {
    'id': 'csqep',
    'partido': 'Catalunya Sí que es Pot',
    'siglas': 'CSQEP',
    'resultados': ['CatSíqueesPot', 'CSQEP'],
    'color': '#b7113c',
    'claro': '#ebb7c4',
    'programa': 'El programa de la gent',
    'subtitulo': 'Programa electoral de Catalunya Sí que es Pot per a les eleccions al Parlament de Catalunya del 27 de setembre de 2015',
    'elecciones': 'Elecciones al Parlament de Catalunya · 27 de septiembre de 2015',
    'pdf': '/programas/csqep-el-programa-de-la-gent-2015.pdf',
    'fuente': 'https://mdc.csuc.cat/digital/api/collection/eleccionsprog/id/27927/download',
    'paginas': 327,
    'fecha': '2015-09-11',
    'unidad': 'propuesta',
    'observaciones': [
        'Copia de la Biblioteca del Parlament de Catalunya en Memòria Digital de Catalunya (id 27927). En catalán, sin traducción al castellano. Recoge las propuestas numeradas y con viñeta de los 29 capítulos temáticos.',
    ],
    'presentacion': (
        '«El programa de la gent» és la proposta de Catalunya Sí que es Pot (ICV, EUiA, Podem i Equo) per al 27S de 2015. '
        'S’estructura en quatre grans eixos —Economia, Drets socials, Democràcia i Ciutadania— per fer front a '
        'l’emergència social, impulsar un nou model econòmic i ecològic i obrir un procés constituent català.'
    ),
    'categorias': {bid: cat for bid, _, _, cat in BLOQUES},
    'excepciones': {},
    'cifras': [
        {
            'valor': '3 %',
            'unidad': 'del PIB en gasto en I+D+i',
            'texto': 'Inversión en I+D+i',
            'contexto': 'elevar la despesa en R+D+i fins al 3 % del PIB',
        },
        {
            'valor': '-30 %',
            'unidad': 'uso de pesticidas agrícolas hasta 2020',
            'texto': 'Reducción de pesticidas',
            'contexto': 'reduir un 30% l’ús de pesticides en l’àmbit agrícola fins al 2020',
        },
        {
            'valor': '100 %',
            'unidad': 'energías renovables en 2050 (30 % en 2020)',
            'texto': 'Transición hacia renovables',
            'contexto': '100 % d’energies renovables el 2050',
        },
        {
            'valor': '35 h',
            'unidad': 'jornada laboral semanal sin reducción salarial',
            'texto': 'Reducción de jornada a 35 horas',
            'contexto': 'reducció legal de la jornada a 35 hores laborals setmanals',
        },
        {
            'valor': '55.000',
            'unidad': 'viviendas de alquiler en el parque público en 4 años',
            'texto': 'Ampliación del parque público de alquiler',
            'contexto': 'ampliar el nombre d’habitatges de lloguer del parc públic a 55.000',
        },
        {
            'valor': '15 %',
            'unidad': 'parque mínimo de viviendas principales con finalidad social',
            'texto': 'Objetivo de solidaridad urbana en vivienda',
            'contexto': 'parc mínim del 15 % d’habitatges principals',
        },
    ],
    'plazos': [
        {
            'plazo': 'Primeros 100 días',
            'texto': 'Despliegue urgente del Plan de Rescate Ciudadano',
            'prueba': 'durant els primers 100 dies de govern',
        },
        {
            'plazo': 'Primer medio año',
            'texto': 'Auditoría del sistema eléctrico',
            'prueba': 'en el primer mig any de legislatura, una auditoria del sistema elèctric',
        },
        {
            'plazo': '4 años',
            'texto': 'Ampliar el parque público de alquiler a 55.000 viviendas',
            'prueba': 'ampliar el nombre d’habitatges de lloguer del parc públic a 55.000',
        },
        {
            'plazo': 'Horizonte 2020',
            'texto': 'Plan por ley para el cierre progresivo de las centrales nucleares',
            'prueba': 'tancament de les centrals nuclears al territori de Catalunya, de forma progressiva, però en un horitzó temporal de l’any 2020',
        },
        {
            'plazo': '2050',
            'texto': 'Alcanzar el 100 % de energías renovables',
            'prueba': '100 % d’energies renovables el 2050',
        },
    ],
    'orden_plazos': ['Primeros 100 días', 'Primer medio año', '4 años', 'Horizonte 2020', '2050'],
    'deroga': {
        'derogació del Tractat d’Estabilitat, Coordinació i Governança (Fiscal Compact)': 'Pacto Fiscal europeo (Fiscal Compact)',
        'Paralització de l’aplicació de la LOMCE i la LOMLOU i demanda de la seva derogació': 'LOMCE y LOMLOU',
        'Exigir la derogació de la reforma de la Llei de l’avortament': 'Reforma de la Ley del Aborto',
        'Derogar l’increment de taxes universitàries': 'Incremento de tasas universitarias',
    },
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
