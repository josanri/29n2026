"""Extrae ICV-EUiA 2008 (Elecciones generales 9M 2008, PDF de PADICAT).

Uso: python scripts/programas/extract_2008_icv_euia.py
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
import pymupdf
from prog_lib import COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias

ROOT = Path(__file__).resolve().parents[5]
PDF_PATH = ROOT / 'public/2008/generales/programas/icv-euia-programa-9m-2008.pdf'
OUT_PATH = ROOT / 'src/data/2008/generales/programas/icv-euia.json'
FUENTE_URL = 'https://wayback.padicat.cat/ca/20090725174022id_/http://www.iniciativa.cat/protected_media/documents/1574/2008_programa_generals.pdf'


def clean_text(text: str) -> str:
    text = text.replace('\xad', '').replace('\xa0', ' ')
    lines = []
    for raw in text.splitlines():
        s = raw.strip()
        if not s or re.fullmatch(r'\d{1,3}', s):
            continue
        lines.append(s)
    out = []
    for s in lines:
        if out and out[-1].endswith('-') and re.match(r'^[a-záéíóúñàèòç·]', s):
            out[-1] = out[-1][:-1] + s
        else:
            out.append(s)
    return re.sub(r'[ \t]+', ' ', ' '.join(out)).strip()


def shorten(text: str, limit: int = 115) -> str:
    clean = re.sub(r'\s+', ' ', text).strip()
    if len(clean) <= limit:
        return clean
    return clean[:limit].rsplit(' ', 1)[0].rstrip(' ,;:.') + '…'


# (id, pdf_page, title)
BLOCK_DEFS = [
    (1, 4, 'Economia i ecologia'),
    (2, 74, 'Drets socials'),
    (3, 108, 'Societat del coneixement i dret a la cultura'),
    (4, 139, 'Model d’Estat, d’Unió Europea i política internacional'),
    (5, 214, 'Ciutadania i radicalitat democràtica'),
    (6, 243, 'Polítiques transversals'),
]

# (pdf_page, block_id, title, category) — pages verified from the PDF table of contents (printed + 1)
SECTION_DEFS = [
    (4, 1, 'Per una economia verda, una distribució justa de la riquesa i la qualitat en l’ocupació', 'empleo'),
    (27, 1, 'Per una política ecològica', 'energia'),
    (54, 1, 'Medi marí i pesca racional i sostenible', 'rural'),
    (56, 1, 'L’agricultura i la ramaderia, actius fonamentals del món rural', 'rural'),
    (69, 1, 'Per un model de consum responsable, sostenible i solidari', 'innovacion'),
    (74, 2, 'L’habitatge, un dret social fonamental', 'vivienda'),
    (81, 2, 'Per una política social inclusiva i solidària', 'social'),
    (93, 2, 'Per una sanitat de drets i deures', 'sanidad'),
    (100, 2, 'Seguretat pública, un element clau de l’Estat del benestar', 'seguridad'),
    (108, 3, 'L’educació: prioritat d’Estat per a ICV-EUiA', 'educacion'),
    (113, 3, 'Per un sistema universitari públic i de recerca de qualitat, al servei de la societat', 'educacion'),
    (119, 3, 'Una societat del coneixement cohesionada socialment i més justa', 'innovacion'),
    (126, 3, 'Per una cultura compromesa, universal i sostenible', 'identidad'),
    (135, 3, 'L’esport, un dret dels ciutadans i de les ciutadanes', 'identidad'),
    (139, 4, 'Cap un model d’Estat basat en el federalisme plurinacional', 'territorio'),
    (157, 4, 'Govern local: temps de municipalisme', 'administracion'),
    (160, 4, 'Llengua nacional: el català, dret de ciutadania', 'identidad'),
    (167, 4, 'Per l’exercici de la plena ciutadania europea en una UE dels pobles a l’avantguarda dels nous escenaris globals', 'exterior'),
    (187, 4, 'La cooperació internacional: un instrument per fer possible un altre món més just, sostenible i solidari', 'exterior'),
    (195, 4, 'Per la universalització dels drets humans i el foment de la pau', 'exterior'),
    (204, 4, 'Justícia i dret: un veritable impuls en la justícia al servei de les persones', 'justicia'),
    (214, 5, 'Per les llibertats personals i la laïcitat', 'democracia'),
    (223, 5, 'La memòria democràtica: un compromís ètic i polític inajornable', 'identidad'),
    (228, 5, 'Innovació democràtica i participació ciutadana', 'democracia'),
    (238, 5, 'Per uns mitjans de comunicació plurals i independents', 'democracia'),
    (243, 6, 'Feminitzar la societat: més polítiques de dones, més benestar per a les persones', 'social'),
    (260, 6, 'Per la igualtat de drets de les persones immigrants i el reconeixement de la diversitat', 'inmigracion'),
    (264, 6, 'Emancipació juvenil', 'familia'),
    (280, 6, 'Llibertats sexuals', 'social'),
]


def main():
    with pymupdf.open(PDF_PATH) as doc:
        page_count = len(doc)
        pages = [doc[i].get_text() for i in range(page_count)]
        meta = doc.metadata or {}

    blocks = [
        {'id': bid, 'titulo': title, 'lema': '', 'cita': '', 'intro': '', 'pagina': pno}
        for bid, pno, title in BLOCK_DEFS
    ]
    sections = []
    measures = []
    sec_counts = {bid: 0 for bid, _, _ in BLOCK_DEFS}

    for idx, (pno, bid, title, cat) in enumerate(SECTION_DEFS):
        end_p = SECTION_DEFS[idx + 1][0] if idx + 1 < len(SECTION_DEFS) else page_count + 1
        raw_chunk = '\n'.join(pages[pno - 1 : end_p - 1]) if end_p > pno else pages[pno - 1]
        body = clean_text(raw_chunk)
        sec_counts[bid] += 1
        sid = f'{bid}.{sec_counts[bid]}'
        sections.append({
            'id': sid,
            'bloque': bid,
            'titulo': title,
            'tituloFrase': title,
            'intro': '',
            'pagina': pno,
            'subapartados': [],
        })
        measures.append({
            'n': len(measures) + 1,
            'bloque': bid,
            'seccion': sid,
            'pagina': pno,
            'subapartado': None,
            'titulo': shorten(title),
            'tituloFrase': shorten(title),
            'texto': body or title,
            'oculta': False,
            'categoria': cat,
            'deroga': None,
            'cifras': [],
            'plazo': None,
            'colectivos': coincidencias(body, COLECTIVOS),
            'palancas': coincidencias(body, PALANCAS),
            'territorios': list(dict.fromkeys(['cataluna'] + coincidencias(body, TERRITORIOS))),
        })

    data = {
        'id': 'icv-euia',
        'partido': 'Iniciativa per Catalunya Verds - Esquerra Unida i Alternativa',
        'siglas': 'ICV-EUiA',
        'comunidad': 'Cataluña',
        'color': '#22c55e',
        'colorClaro': '#dcfce7',
        'coalicion': True,
        'resultados': [],
        'vacio': False,
        'programa': 'Programa electoral 2008',
        'subtitulo': 'Programa d’ICV-EUiA per a les Eleccions Generals del 9 de març de 2008',
        'elecciones': 'Elecciones generales · 9 de marzo de 2008',
        'pdf': '/programas/icv-euia-programa-9m-2008.pdf',
        'fuentePdf': FUENTE_URL,
        'fuenteNoOficial': True,
        'paginas': page_count,
        'fechaPdf': '2008-02-13',
        'unidadMedida': 'apartado',
        'unidadMedidas': 'apartados',
        'notaMetodo': (
            'Se agrupan los 29 apartados de los seis bloques del programa en catalán recuperado '
            'desde PADICAT (captura del 25 de julio de 2009 de la URL oficial de iniciativa.cat, {pdf}).'
        ),
        'observaciones': [
            'PDF original de 285 páginas en catalán recuperado desde el archivo catalán PADICAT (captura más antigua del 25 de julio de 2009).',
            'Calendario de capturas de PADICAT (11 capturas entre 2009 y 2014): https://wayback.padicat.cat/ca/*/http://www.iniciativa.cat/protected_media/documents/1574/2008_programa_generals.pdf',
            'ICV-EUiA concurrió en Cataluña dentro del espacio de Izquierda Unida en las elecciones generales de 2008.',
        ],
        'presentacion': {
            'titulo': 'Programa d’ICV-EUiA per a les Eleccions Generals del 9 de març de 2008',
            'texto': (
                'Programa electoral en català d’Iniciativa per Catalunya Verds - Esquerra Unida i Alternativa '
                '(ICV-EUiA) per a les eleccions generals del 9 de març de 2008, estructurat en sis blocs i '
                '29 apartats sobre economia i ecologia, drets socials, societat del coneixement i cultura, '
                'model d’Estat i política internacional, ciutadania i polítiques transversals.'
            ),
        },
        'cifras': [],
        'plazos': [],
        'ordenPlazos': [],
        'verbos': [],
        'bloques': blocks,
        'secciones': sections,
        'medidas': measures,
    }

    OUT_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'OK: {OUT_PATH.name} ({page_count} págs., {len(blocks)} bloques, {len(measures)} apartados, meta={meta})')


if __name__ == '__main__':
    main()
