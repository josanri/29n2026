"""Extrae el Programa Político Marco del P-Lib (aprobado el 25/09/2010, archivado en p-lib.es el 11/11/2011).

Fuente Wayback:
  https://web.archive.org/web/20111111182729id_/http://www.p-lib.es:80/wp-content/uploads/2010/10/PPM.pdf
Uso: python scripts/programas/extract_plib_2011.py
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
from pathlib import Path

import pymupdf
from prog_lib import COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias

ROOT = Path(__file__).resolve().parents[5]
PDF = ROOT / 'public/2011/generales/programas/p-lib-programa-20n-2011.pdf'
OUT = ROOT / 'src/data/2011/generales/programas/p-lib.json'

HEADER_RE = re.compile(r'^Programa Político Marco del Partido de la Libertad Individual')
CH_RE = re.compile(r'^([1-8])\.\s+([A-ZÁÉÍÓÚÑ].+)$')
SEC_NUM_RE = re.compile(r'^([1-8]\.\d+(?:\.\d+)?)\.\s*$')
SEC_RE = re.compile(r'^([1-8]\.\d+(?:\.\d+)?)\.\s+(.+)$')

CH_CAT = {
    1: 'democracia',
    2: 'democracia',
    3: 'democracia',
    4: 'fiscalidad',
    5: 'territorio',
    6: 'social',
    7: 'exterior',
    8: 'energia',
}

CAT_RULES = [
    (r'impuest|irpf|iva|fiscal|sociedades|tribut|cotizac', 'fiscalidad'),
    (r'energ|nuclear|medio\s*ambient|clim|agua|emision|animal', 'energia'),
    (r'sanidad|salud|medicament|hospital', 'sanidad'),
    (r'educac|universid|escuel|beca|profesor', 'educacion'),
    (r'viviend|alquiler|suelo|urbanis', 'vivienda'),
    (r'empleo|laboral|salari|sindical|autónom|desemple|trabajador', 'empleo'),
    (r'pensi|jubilac|dependenc|discapacidad|mayores|pobreza', 'social'),
    (r'justici|penal|juez|fiscalía|delit|código|tribunal', 'justicia'),
    (r'seguridad|policí|terroris|defensa|militar|ejército|armas', 'defensa'),
    (r'inmigrac|nacionalidad|extranjer|fronter|asilo', 'inmigracion'),
    (r'exterior|diplom|consular|cooperación|unión europea|ue\b|vaticano', 'exterior'),
    (r'lengua|cultura|patrimoni|deporte|identidad', 'identidad'),
    (r'agricul|pesca|ganader|rural', 'rural'),
    (r'infraestructur|transporte|carreter|ferrocarril|aeropuerto|puerto|telecom', 'infraestructuras'),
    (r'autonómic|territori|local|municipio|diputaci|descentraliz', 'territorio'),
    (r'empresa|mercado|desregula|subvenci|competenci|innovac|i\+d', 'innovacion'),
]


def pick_cat(title: str, body: str, fallback: str) -> str:
    low = (title + ' ' + body[:300]).lower()
    for pat, cat in CAT_RULES:
        if re.search(pat, low):
            return cat
    return fallback


def clean_lines(raw: str) -> str:
    lines = []
    for line in raw.splitlines():
        s = line.strip()
        if not s or HEADER_RE.match(s) or re.fullmatch(r'\d{1,3}', s):
            continue
        lines.append(s)
    out = []
    for s in lines:
        if out and out[-1].endswith('-') and re.match(r'^[a-záéíóúñ]', s):
            out[-1] = out[-1][:-1] + s
        else:
            out.append(s)
    return re.sub(r'[ \t]+', ' ', ' '.join(out)).strip()


def main():
    with pymupdf.open(PDF) as doc:
        page_count = len(doc)
        pages = [doc[i].get_text() for i in range(page_count)]

    intro_text = clean_lines('\n'.join(pages[5:13]))

    blocks = []
    sections = []
    measures = []

    cur_block = None
    cur_sec = None
    cur_buf = []
    cur_sec_page = 14
    sec_counter = {}

    def flush():
        nonlocal cur_buf
        if not cur_sec:
            cur_buf = []
            return
        body = clean_lines('\n'.join(cur_buf))
        cur_buf = []
        if not body and len(cur_sec['titulo']) < 3:
            return
        cat = pick_cat(cur_sec['titulo'], body, CH_CAT.get(cur_block['id'], 'democracia'))
        measures.append({
            'n': len(measures) + 1,
            'bloque': cur_block['id'],
            'seccion': cur_sec['id'],
            'pagina': cur_sec_page,
            'subapartado': None,
            'titulo': cur_sec['titulo'],
            'tituloFrase': cur_sec['titulo'],
            'texto': body or cur_sec['titulo'],
            'oculta': False,
            'categoria': cat,
            'deroga': None,
            'cifras': [],
            'plazo': None,
            'colectivos': coincidencias(body, COLECTIVOS),
            'palancas': coincidencias(body, PALANCAS),
            'territorios': coincidencias(body, TERRITORIOS),
        })

    pending_sec_num = None
    for pno in range(14, page_count + 1):
        for raw in pages[pno - 1].splitlines():
            s = raw.strip()
            if not s or HEADER_RE.match(s) or re.fullmatch(r'\d{1,3}', s):
                continue

            if pending_sec_num is not None:
                sec_counter[cur_block['id']] += 1
                sid = f"{cur_block['id']}.{sec_counter[cur_block['id']]}"
                stitle = s.rstrip('.')
                cur_sec_page = pno
                cur_sec = {
                    'id': sid,
                    'bloque': cur_block['id'],
                    'titulo': stitle,
                    'tituloFrase': stitle,
                    'intro': '',
                    'pagina': pno,
                    'subapartados': [],
                }
                sections.append(cur_sec)
                pending_sec_num = None
                continue

            m_ch = CH_RE.match(s)
            if m_ch and int(m_ch.group(1)) == (cur_block['id'] + 1 if cur_block else 1):
                flush()
                bid = int(m_ch.group(1))
                cur_block = {
                    'id': bid,
                    'titulo': m_ch.group(2).strip(),
                    'lema': '',
                    'cita': '',
                    'intro': '',
                    'pagina': pno,
                }
                blocks.append(cur_block)
                sec_counter[bid] = 0
                cur_sec = None
                continue

            if not cur_block:
                continue

            m_snum = SEC_NUM_RE.match(s)
            if m_snum and int(m_snum.group(1).split('.')[0]) == cur_block['id']:
                flush()
                pending_sec_num = m_snum.group(1)
                continue

            m_sec = SEC_RE.match(s)
            if m_sec and int(m_sec.group(1).split('.')[0]) == cur_block['id']:
                flush()
                sec_counter[cur_block['id']] += 1
                sid = f"{cur_block['id']}.{sec_counter[cur_block['id']]}"
                stitle = m_sec.group(2).strip().rstrip('.')
                cur_sec_page = pno
                cur_sec = {
                    'id': sid,
                    'bloque': cur_block['id'],
                    'titulo': stitle,
                    'tituloFrase': stitle,
                    'intro': '',
                    'pagina': pno,
                    'subapartados': [],
                }
                sections.append(cur_sec)
                continue

            if cur_sec is not None:
                cur_buf.append(s)

    flush()

    program = {
        'id': 'p-lib',
        'partido': 'Partido de la Libertad Individual',
        'siglas': 'P-LIB',
        'color': '#1c3f95',
        'colorClaro': '#c6cfea',
        'vacio': False,
        'programa': 'Devolver el poder al ciudadano (Programa Político Marco)',
        'subtitulo': 'Programa Político Marco aprobado por el I Congreso del P-Lib (25 de septiembre de 2010), conservado en la web del partido antes del 20N de 2011',
        'elecciones': 'Elecciones generales · 20 de noviembre de 2011',
        'pdf': '/programas/p-lib-programa-20n-2011.pdf',
        'fuentePdf': 'https://web.archive.org/web/20111111182729id_/http://www.p-lib.es:80/wp-content/uploads/2010/10/PPM.pdf',
        'paginas': page_count,
        'fechaPdf': '2010-09-25',
        'unidadMedida': 'apartado',
        'unidadMedidas': 'apartados',
        'notaMetodo': 'Se extraen los 8 capítulos y todos los apartados y subapartados numerados del Programa Político Marco de 2010 (PDF de 84 páginas archivado en Wayback el 11 de noviembre de 2011).',
        'observaciones': [
            'Copia del PDF oficial archivado en p-lib.es el 11 de noviembre de 2011 (nueve días antes de las elecciones generales del 20N).',
            'Se trata del Programa Político Marco aprobado en el I Congreso del P-Lib el 25 de septiembre de 2010; queda pendiente confirmar si fue su único documento programático definitivo para el 20N.'
        ],
        'presentacion': {
            'titulo': 'Preámbulo',
            'texto': intro_text,
        },
        'cifras': [],
        'plazos': [],
        'ordenPlazos': [],
        'verbos': [],
        'bloques': blocks,
        'secciones': sections,
        'medidas': measures,
    }

    OUT.write_text(json.dumps(program, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'p-lib-2011: {len(measures)} apartados, {len(blocks)} bloques, {len(sections)} secciones, {page_count} páginas')


if __name__ == '__main__':
    main()
