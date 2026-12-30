"""Extrae las 100 propuestas del programa de Ciudadanos (Cs) para las Corts Valencianes de 2015 (13 páginas).

Maquetación del PDF (Word 2010):
- Páginas 1-4: portada, índice, preámbulo y principios básicos.
- Páginas 5-13: 8 bloques temáticos (`Arial Black` 14 pt azul `0x1f497d`) con subapartados en números romanos (`I.`, `II.`, ...) y 100 propuestas numeradas (`1.` a `100.`).

Uso: python scripts/programas/extract_cs_cv_2015.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
from extract_junts import limpiar, titulo_y_texto  # noqa: E402
from extract_pacma import COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias, frase_con  # noqa: E402
from prog_lib import unir  # noqa: E402
import fitz  # noqa: E402

BLOCKS = [
    (1, 'Administración transparente, abierta y al servicio de los ciudadanos', 'administracion', 5),
    (2, 'Política interior', 'seguridad', 6),
    (3, 'Economía, hacienda y presupuestos', 'empleo', 6),
    (4, 'Educación, cultura y deporte', 'educacion', 8),
    (5, 'Sanidad', 'sanidad', 10),
    (6, 'Políticas sociales y de igualdad', 'social', 11),
    (7, 'Infraestructuras, urbanismo y vivienda', 'infraestructuras', 11),
    (8, 'Agricultura y medioambiente', 'rural', 12),
]

SEC_CATEGORIES = {
    '1.1': 'democracia',
    '1.2': 'administracion',
    '1.3': 'administracion',
    '2.1': 'seguridad',
    '2.2': 'justicia',
    '3.1': 'empleo',
    '3.2': 'innovacion',
    '3.3': 'innovacion',
    '3.4': 'empleo',
    '3.5': 'innovacion',
    '3.6': 'fiscalidad',
    '3.7': 'innovacion',
    '4.1': 'educacion',
    '4.2': 'identidad',
    '4.3': 'identidad',
    '5.1': 'sanidad',
    '6.1': 'social',
    '7.1': 'infraestructuras',
    '7.2': 'vivienda',
    '8.1': 'rural',
    '8.2': 'energia',
}

EXCEPCIONES = {
    'emergencias': [10, 11],
    'identidad': [13],
    'territorio': [42, 44, 84],
    'seguridad': [79],
    'energia': [87, 99, 100],
    'infraestructuras': [82, 83, 96],
    'educacion': [95],
}

ROMAN_RE = re.compile(r'^([IVX]+)\.\s*(.*)$')
NUM_RE = re.compile(r'^(\d{1,3})\.(?:\s+(.*))?$')


def spans_text(spans):
    out = ''
    prev = None
    for s in spans:
        piece = s['text']
        gap = s['bbox'][0] - prev['bbox'][2] if prev else 0
        if (out and not out.endswith((' ', '\t')) and not piece.startswith((' ', '\t'))
                and gap > 0.14 * s['size'] and not re.match(r'^[,.;:)]', piece)):
            out += ' '
        out += piece
        prev = s
    return out.replace('\xa0', ' ').strip()


def extract(pdf_path):
    doc = fitz.open(pdf_path)
    assert len(doc) == 13

    bloques = [
        {'id': bid, 'titulo': tit, 'lema': '', 'cita': '', 'intro': '', 'pagina': pag}
        for bid, tit, _, pag in BLOCKS
    ]
    cat_by_block = {bid: cat for bid, _, cat, _ in BLOCKS}
    exc_map = {n: cat for cat, nums in EXCEPCIONES.items() for n in nums}

    secciones = []
    medidas = []

    cur_bid = 0
    cur_sec_id = None
    cur_m = None

    def flush_m():
        nonlocal cur_m
        if cur_m is None:
            return
        completo = unir(cur_m['piezas'])
        titulo, sigue = titulo_y_texto(completo)
        titulo = titulo.rstrip(' .:')
        if len(titulo) > 125:
            titulo = titulo[:122].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
            texto = completo
        else:
            texto = sigue
        bid = cur_m['bloque']
        sid = cur_m['seccion']
        medidas.append({
            'n': cur_m['n'],
            'bloque': bid,
            'seccion': sid,
            'subapartado': None,
            'pagina': cur_m['pagina'],
            'titulo': titulo,
            'tituloFrase': titulo,
            'texto': texto,
            'oculta': False,
            'categoria': exc_map.get(cur_m['n']) or SEC_CATEGORIES.get(sid) or cat_by_block[bid],
            'colectivos': coincidencias(completo, COLECTIVOS),
            'palancas': coincidencias(completo, PALANCAS),
            'territorios': coincidencias(completo, TERRITORIOS),
            'cifras': [],
            'plazo': None,
            'deroga': None,
            '_completo': completo,
        })
        cur_m = None

    def ensure_section(bid, tit, pno):
        nonlocal cur_sec_id
        for s in secciones:
            if s['bloque'] == bid and s['titulo'] == tit:
                cur_sec_id = s['id']
                return
        order = sum(1 for s in secciones if s['bloque'] == bid) + 1
        sid = f'{bid}.{order}'
        secciones.append({
            'id': sid, 'bloque': bid, 'titulo': tit, 'tituloFrase': tit,
            'intro': '', 'pagina': pno, 'subapartados': [],
        })
        cur_sec_id = sid

    block_titles = {
        'ADMINISTRACIÓN TRANSPARENTE, ABIERTA Y AL SERVICIO DE LOS CIUDADANOS': 1,
        'POLÍTICA INTERIOR': 2,
        'ECONOMÍA, HACIENDA Y PRESUPUESTOS': 3,
        'EDUCACIÓN, CULTURA Y DEPORTE': 4,
        'SANIDAD': 5,
        'POLÍTICAS SOCIALES Y DE IGUALDAD': 6,
        'INFRAESTRUCTURAS, URBANISMO Y VIVIENDA': 7,
        'AGRICULTURA Y MEDIOAMBIENTE': 8,
    }

    for pno in range(5, len(doc) + 1):
        page = doc[pno - 1]
        raw_lines = []
        for b in page.get_text('dict')['blocks']:
            if b.get('type') != 0:
                continue
            for l in b['lines']:
                spans = [s for s in l['spans'] if s['text'].strip()]
                if not spans:
                    continue
                x0, y0 = l['bbox'][0], l['bbox'][1]
                if y0 > 770:
                    continue
                sp = spans[0]
                t = spans_text(spans)
                if not t:
                    continue
                raw_lines.append((y0, x0, sp['font'], sp['size'], sp['color'], t))
        raw_lines.sort(key=lambda r: (round(r[0], 1), r[1]))

        merged = []
        for y0, x0, fn, sz, col, t in raw_lines:
            if merged and abs(merged[-1][0] - y0) <= 3.0 and x0 > merged[-1][1]:
                merged[-1] = (merged[-1][0], merged[-1][1], fn, max(merged[-1][3], sz), col, merged[-1][5] + ' ' + t)
            else:
                merged.append((y0, x0, fn, sz, col, t))

        i = 0
        while i < len(merged):
            y0, x0, fn, sz, col, t = merged[i]
            if 'Arial Black' in fn and col == 0x1f497d:
                flush_m()
                cand = t
                if i + 1 < len(merged) and 'Arial Black' in merged[i + 1][2] and merged[i + 1][4] == 0x1f497d:
                    cand = cand + ' ' + merged[i + 1][5]
                    i += 1
                cand_u = limpiar(cand).upper()
                if cand_u in block_titles:
                    cur_bid = block_titles[cand_u]
                    cur_sec_id = None
                    if cur_bid in (5, 6):
                        ensure_section(cur_bid, bloques[cur_bid - 1]['titulo'], pno)
                i += 1
                continue

            m_rom = ROMAN_RE.match(t) if col == 0x1f497d and x0 < 100 else None
            if m_rom:
                flush_m()
                rest = m_rom.group(2).strip()
                m_tit = re.match(r'^([A-ZÁÉÍÓÚÑÜ\s,+/-]+?)(?:\.\s*(.*))?$', rest)
                if m_tit and len(m_tit.group(1).strip()) >= 3:
                    sec_tit = m_tit.group(1).strip().capitalize()
                    sec_tit = sec_tit.replace('I+d+i', 'I+D+i')
                else:
                    sec_tit = rest.split('.', 1)[0].strip().capitalize()
                ensure_section(cur_bid, sec_tit, pno)
                i += 1
                continue

            m_num = NUM_RE.match(t)
            if m_num and x0 < 100:
                flush_m()
                if cur_sec_id is None:
                    ensure_section(cur_bid, bloques[cur_bid - 1]['titulo'], pno)
                cur_m = {
                    'n': int(m_num.group(1)),
                    'bloque': cur_bid,
                    'seccion': cur_sec_id,
                    'pagina': pno,
                    'piezas': [m_num.group(2).strip()] if m_num.group(2) else [],
                }
                i += 1
                continue

            if cur_m is not None:
                cur_m['piezas'].append(t)
            i += 1

    flush_m()
    assert [m['n'] for m in medidas] == list(range(1, 101)), f'Got {len(medidas)} measures'

    cifras = []
    for valor, unidad, texto, contexto in [
        ('24', 'horas', 'Resolver las peticiones de justicia gratuita en 24 horas', 'justicia gratuita en 24 horas'),
        ('24', 'horas', 'Sociedades pre-constituidas para iniciar su actividad en 24 horas', 'inicien su actividad en 24h'),
    ]:
        hits = [m for m in medidas if contexto in m['_completo']]
        assert len(hits) == 1, f'Cifra {contexto} -> {len(hits)}'
        m = hits[0]
        m['cifras'].append(frase_con(m['_completo'], contexto))
        cifras.append({'valor': valor, 'unidad': unidad, 'texto': texto, 'contexto': contexto, 'medida': m['n']})

    plazos = [
        {'plazo': '24 horas', 'texto': 'Resolver peticiones de justicia gratuita en 24 horas', 'medida': 17},
        {'plazo': '24 horas', 'texto': 'Iniciar actividad empresarial con sociedades pre-constituidas en 24 horas', 'medida': 36},
    ]
    medidas[16]['plazo'] = '24 horas'
    medidas[35]['plazo'] = '24 horas'

    for m in medidas:
        del m['_completo']

    pres = unir([doc[2].get_text('text').replace('Programa Electoral Comunidad Valenciana 2015', '')])
    pres = re.sub(r'^3\s+PREÁMBULO\s+', '', pres).strip()

    programa = {
        'id': 'cs',
        'partido': 'Ciudadanos',
        'siglas': 'Cs',
        'comunidad': 'Comunitat Valenciana',
        'color': '#eb6109',
        'colorClaro': '#fbd5bc',
        'vacio': False,
        'programa': 'Programa Electoral Comunidad Valenciana 2015',
        'subtitulo': '100 propuestas para un proyecto de buen gobierno',
        'elecciones': 'Elecciones a las Corts Valencianes · 24 de mayo de 2015',
        'pdf': '/2015/autonomicas/comunitat-valenciana/programas/cs-corts-2015.pdf',
        'fuentePdf': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/corts_valencianes/2015/ciudadanos_autonomicas2015.pdf',
        'paginas': 13,
        'fechaPdf': '2015-04-30',
        'unidadMedida': 'propuesta',
        'unidadMedidas': 'propuestas',
        'observaciones': [
            'Programa oficial de Ciudadanos para la Comunitat Valenciana de 2015 (13 páginas), archivado por la Biblioteca de la Generalitat Valenciana.',
            'Recoge las 100 propuestas numeradas distribuidas en 8 bloques temáticos y sus subsecciones (páginas 5 a 13); el preámbulo y los principios básicos iniciales no se cuentan como propuestas.',
        ],
        'presentacion': {'titulo': 'Preámbulo', 'texto': pres[:1200]},
        'cifras': cifras,
        'plazos': plazos,
        'ordenPlazos': ['24 horas'],
        'verbos': [],
        'bloques': bloques,
        'secciones': secciones,
        'medidas': medidas,
    }
    programa['notaMetodo'] = (
        f"El texto se extrae del PDF oficial de Ciudadanos para las elecciones a las Corts Valencianes de 2015 ({programa['pdf']}). "
        f"Cada uno de los 8 capítulos es un bloque, cada epígrafe en números romanos es una sección y cada propuesta numerada "
        f"cuenta como una propuesta ({len(medidas)} en total); el título es su primera frase. La categoría parte del bloque y la sección. "
        f"Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. "
        f"El número de página es el del PDF."
    )
    return programa


if __name__ == '__main__':
    prog = extract(sys.argv[1])
    out = sys.argv[2]
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(prog, f, ensure_ascii=False, indent=1)
        f.write('\n')
    if '--depurar' in sys.argv:
        idx = sys.argv.index('--depurar')
        with open(sys.argv[idx + 1], 'w', encoding='utf-8') as f:
            for s in prog['secciones']:
                f.write(f"\n  == SECCIÓN {s['id']} {s['titulo']} ==\n")
                for m in (m for m in prog['medidas'] if m['seccion'] == s['id']):
                    f.write(f"  #{m['n']} p{m['pagina']} [{m['categoria']}] {m['titulo']}\n  {m['texto']}\n")
    print(f"{len(prog['medidas'])} medidas, {len(prog['bloques'])} bloques, {len(prog['secciones'])} secciones")
