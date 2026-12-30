"""Extrae el programa electoral de ERC para las elecciones generales de 1993 (99 pp., catalán OCR).

Fuente: https://wayback.padicat.cat/wayback/20140513181413id_/http://www.esquerra.cat/partit/programes/e1993_programaLR.pdf
Uso: python scripts/programas/extract_erc_1993.py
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
PDF = ROOT / 'public/1993/generales/programas/erc-programa-6j-1993.pdf'
OUT = ROOT / 'src/data/1993/generales/programas/erc.json'


def clean_ocr(text: str) -> str:
    text = text.replace('\xad', '').replace('\xa0', ' ')
    lines = []
    for raw in text.splitlines():
        s = raw.strip()
        if not s or re.fullmatch(r'[\d\s\.\|\-\—\_]+', s):
            continue
        lines.append(s)
    out = []
    for s in lines:
        if out and out[-1].endswith('-') and re.match(r'^[a-záéíóúñàèòç]', s):
            out[-1] = out[-1][:-1] + s
        else:
            out.append(s)
    return re.sub(r'[ \t]+', ' ', ' '.join(out)).strip()


def main():
    with pymupdf.open(PDF) as doc:
        page_count = len(doc)
        pages = [doc[i].get_text() for i in range(page_count)]

    intro = clean_ocr(pages[2])

    # PDF pages match printed pages closely (~offset 0-1, verify via headings)
    def find_p(needle, lo=9, hi=99):
        for i in range(lo - 1, min(hi, page_count)):
            if re.search(needle, pages[i], re.I):
                return i + 1
        return None

    p_b1 = find_p(r'Quatre raons', 9, 15) or 11
    p_b1_2 = find_p(r'nova legislatura', 11, 18) or 12
    p_env = find_p(r'medi ambient.*marc', 18, 25) or 20
    p_eco = find_p(r'Per un futur de progr|2\.1\s*Economia', 24, 32) or 26
    p_jus = find_p(r'Just.cia i dret', 45, 55) or 49
    p_cul = find_p(r'2\.3\s*Cultura', 52, 60) or 55
    p_mit = find_p(r'Mitjans de comunicaci', 56, 64) or 59
    p_lin = find_p(r'pol.tica ling', 59, 67) or 62
    p_ens = find_p(r'2\.6\s*Ensenyament', 61, 69) or 64
    p_ben = find_p(r'Benestar social|Benestar sodal', 67, 75) or 70
    p_esp = find_p(r'2\.8\s*Esport', 81, 88) or 85
    p_ord = find_p(r'Ordenaci. territorial|Ordenad. territorial', 83, 90) or 86
    p_ext = find_p(r'3\.2\s*Pol.tica exterior', 88, 95) or 91
    p_def = find_p(r'3\.3\s*Defensa', 92, 99) or 95

    blocks_def = [
        (1, p_b1, 'Pels catalans, per Catalunya'),
        (2, p_env, "Pel medi ambient, marc de l'activitat humana"),
        (3, p_eco, 'Per un futur de progrés'),
        (4, p_ord, "Per un país sobirà dins d'Europa"),
    ]
    section_defs = [
        (p_b1, 1, 'Quatre raons importants per ser a Madrid', 'democracia'),
        (p_b1_2, 1, "La veu d'ERC en la nova legislatura", 'territorio'),
        (p_env, 2, 'Atmosfera, aigua, energia, residus i espais naturals', 'energia'),
        (p_eco, 3, 'Economia, sectors productius i treballadors', 'empleo'),
        (p_jus, 3, 'Justícia i dret', 'justicia'),
        (p_cul, 3, 'Cultura', 'identidad'),
        (p_mit, 3, 'Mitjans de comunicació', 'identidad'),
        (p_lin, 3, 'Mesures per a una política lingüística normalitzadora', 'identidad'),
        (p_ens, 3, 'Ensenyament, universitat i política científica', 'educacion'),
        (p_ben, 3, 'Benestar social, sanitat i drets de les persones', 'social'),
        (p_esp, 3, 'Esport', 'identidad'),
        (p_ord, 4, 'Ordenació territorial, infraestructures i política municipal', 'infraestructuras'),
        (p_ext, 4, 'Política exterior i Unió Europea', 'exterior'),
        (p_def, 4, 'Defensa i seguretat', 'defensa'),
    ]
    section_defs.sort(key=lambda x: x[0])

    blocks = [
        {'id': bid, 'titulo': title, 'lema': '', 'cita': '', 'intro': '', 'pagina': pno}
        for bid, pno, title in blocks_def
    ]
    sections = []
    measures = []
    sec_counts = {bid: 0 for bid, _, _ in blocks_def}

    for idx, (pno, bid, title, cat) in enumerate(section_defs):
        end_p = section_defs[idx + 1][0] if idx + 1 < len(section_defs) else page_count + 1
        chunk = '\n'.join(pages[pno - 1 : max(pno, end_p - 1)])
        body = clean_ocr(chunk)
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
            'titulo': title,
            'tituloFrase': title,
            'texto': body or title,
            'oculta': False,
            'categoria': cat,
            'deroga': None,
            'cifras': [],
            'plazo': None,
            'colectivos': coincidencias(body, COLECTIVOS),
            'palancas': coincidencias(body, PALANCAS),
            'territorios': list(dict.fromkeys(['Cataluña'] + coincidencias(body, TERRITORIOS))),
        })

    program = {
        'id': 'erc',
        'partido': 'Esquerra Republicana de Catalunya',
        'siglas': 'ERC',
        'comunidad': 'Cataluña',
        'color': '#ffb232',
        'colorClaro': '#ffefc7',
        'coalicion': False,
        'vacio': False,
        'programa': 'Pels catalans, per Catalunya. Cap a la Independència',
        'subtitulo': "Programa electoral d'Esquerra Republicana de Catalunya per a les eleccions a les Corts espanyoles del 6 de juny de 1993",
        'elecciones': 'Elecciones generales · 6 de junio de 1993',
        'pdf': '/programas/erc-programa-6j-1993.pdf',
        'fuentePdf': 'https://wayback.padicat.cat/wayback/20140513181413id_/http://www.esquerra.cat/partit/programes/e1993_programaLR.pdf',
        'paginas': page_count,
        'fechaPdf': '1993-06-01',
        'unidadMedida': 'apartado',
        'unidadMedidas': 'apartados',
        'observaciones': [
            'Folleto escaneado en catalán (99 páginas) con capa de texto OCR de PADICAT: puede contener erratas de reconocimiento óptico; el texto literal completo está en el PDF original.',
            'Se agrupan los capítulos principales del índice en 4 bloques y 14 apartados.'
        ],
        'presentacion': {'titulo': 'Presentació', 'texto': intro},
        'cifras': [], 'plazos': [], 'ordenPlazos': [], 'verbos': [],
        'bloques': blocks, 'secciones': sections, 'medidas': measures,
    }
    OUT.write_text(json.dumps(program, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'erc-1993: {len(measures)} apartados, {len(blocks)} bloques, {page_count} páginas')


if __name__ == '__main__':
    main()
