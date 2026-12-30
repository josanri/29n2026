"""Extrae las propuestas del programa del PSPV-PSOE para las elecciones a las Corts Valencianes de 2007 (225 páginas, valenciano).

Maquetación del PDF:
- Páginas 1-7: portada, índice (págs. 2-3), introducción («Tots guanyem amb el canvi», págs. 4-6) y portada de bloque (pág. 7).
- Páginas 8-225: 20 capítulos (`Capítol 1` a `Capítol 20`, 18 pt rojo `0xff0000`), subdivididos en secciones (`14 pt` rojo `0xff0000`).
- Las propuestas están marcadas con viñetas de fuente `TTE28D2828t00` (`\x01`–`\x04`), `Symbol` (`•`), `TTE293D7E8t00` (`14 pt 0x800000`) o numeración (`1.`, `2.`...) bajo «Les nostres propostes:». Las viñetas `Z` de diagnóstico previas a «Les nostres propostes:» y los subguiones `-` anidados dentro de una propuesta (que se integran en su texto) no se separan como medidas aparte.

Uso: python scripts/programas/extract_pspv_cv_2007.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

CHAPTERS = [
    (1, 8, 'Economia I: Una nova política econòmica', 'innovacion'),
    (2, 26, 'Economia II: Noves polítiques sectorials', 'innovacion'),
    (3, 42, 'Habitatge', 'vivienda'),
    (4, 48, 'Educació', 'educacion'),
    (5, 70, 'Salut', 'sanidad'),
    (6, 94, 'Igualtat', 'social'),
    (7, 102, 'Benestar Social i Immigració', 'social'),
    (8, 118, 'Joventut', 'social'),
    (9, 129, 'Esport', 'identidad'),
    (10, 139, 'Cultura', 'identidad'),
    (11, 153, 'Ràdio Televisió Valenciana i Sector Audiovisual', 'identidad'),
    (12, 158, 'Política lingüística', 'identidad'),
    (13, 165, 'Ordenació del Territori', 'territorio'),
    (14, 171, 'Urbanisme', 'vivienda'),
    (15, 179, 'Medi Ambient', 'energia'),
    (16, 189, 'Infrastructures', 'infraestructuras'),
    (17, 199, 'Bon Govern i Administracions Públiques', 'democracia'),
    (18, 210, 'Seguretat Ciutadana', 'seguridad'),
    (19, 214, 'Justícia', 'justicia'),
    (20, 218, 'Cooperació al desenvolupament i Relacions Externes', 'exterior'),
]

SECTION_CATS = [
    ('emple', 'empleo'), ('ocupació', 'empleo'), ('laboral', 'empleo'), ('autònoms', 'empleo'),
    ('fiscal', 'fiscalidad'), ('sector públic', 'administracion'), ('administracions públiques', 'administracion'),
    ('ajuntaments', 'administracion'), ('equilibri territorial', 'territorio'),
    ('agricultura', 'rural'), ('ramaderia', 'rural'), ('muntanyes', 'rural'),
    ('aigua', 'infraestructuras'), ('consumidors', 'innovacion'),
    ('immigració', 'inmigracion'), ('famílies', 'familia'), ('infància', 'familia'),
    ('habitatge', 'vivienda'), ('lleng', 'identidad'), ('lingüística', 'identidad'),
    ('canvi climàtic', 'energia'), ('residus', 'energia'), ('sostenibilitat', 'energia'),
    ('patrimoni natural', 'energia'), ('seguretat', 'seguridad'), ('justícia', 'justicia'),
    ('cooperació', 'exterior'), ('unió europea', 'exterior'),
]

NUM_RE = re.compile(r'^(\d{1,2})\.\s*(.*)$')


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


def cat_of(sec_title, fallback):
    low = sec_title.lower()
    for kw, cat in SECTION_CATS:
        if kw in low:
            return cat
    return fallback


def extract(pdf_path):
    doc = fitz.open(pdf_path)
    assert len(doc) == 225

    bloques = [
        {'id': cid, 'titulo': tit, 'lema': '', 'cita': '', 'intro': '', 'pagina': sp}
        for cid, sp, tit, _ in CHAPTERS
    ]
    cap_cat = {cid: cat for cid, _, _, cat in CHAPTERS}

    def cap_of(pno):
        c = 1
        for cid, sp, _, _ in CHAPTERS:
            if pno >= sp:
                c = cid
        return c

    secciones = []
    medidas = []

    cur_cid = 0
    cur_sec_id = None
    cur_sec_cat = None
    cur_m = None
    cur_bullet_x = None
    in_propostes = False
    allow_num_propostes = False

    def ensure_sec(cid, tit, pno):
        nonlocal cur_sec_id, cur_sec_cat
        tit = limpiar(tit).rstrip(':').strip()
        for s in secciones:
            if s['bloque'] == cid and s['titulo'] == tit:
                cur_sec_id = s['id']
                cur_sec_cat = cat_of(tit, cap_cat[cid])
                return
        order = sum(1 for s in secciones if s['bloque'] == cid) + 1
        sid = f'{cid}.{order}'
        secciones.append({
            'id': sid, 'bloque': cid, 'titulo': tit, 'tituloFrase': tit,
            'intro': '', 'pagina': pno, 'subapartados': [],
        })
        cur_sec_id = sid
        cur_sec_cat = cat_of(tit, cap_cat[cid])

    def flush_m():
        nonlocal cur_m, cur_bullet_x
        if cur_m is None:
            return
        completo = unir(cur_m['piezas']).strip()
        if len(completo) < 12:
            cur_m = None
            cur_bullet_x = None
            return
        titulo, sigue = titulo_y_texto(completo)
        titulo = titulo.rstrip(' .:')
        if len(titulo) > 125:
            titulo = titulo[:122].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
            texto = completo
        else:
            texto = sigue
        medidas.append({
            'n': len(medidas) + 1,
            'bloque': cur_m['bloque'],
            'seccion': cur_m['seccion'],
            'subapartado': None,
            'pagina': cur_m['pagina'],
            'titulo': titulo,
            'tituloFrase': titulo,
            'texto': texto,
            'oculta': False,
            'categoria': cur_m['categoria'],
            'colectivos': coincidencias(completo, COLECTIVOS),
            'palancas': coincidencias(completo, PALANCAS),
            'territorios': coincidencias(completo, TERRITORIOS),
            'cifras': [],
            'plazo': None,
            'deroga': None,
            '_completo': completo,
        })
        cur_m = None
        cur_bullet_x = None

    # Páginas separadoras de bloque (sin contenido)
    divider_pages = {7, 41, 117, 164, 198}

    for pno in range(8, len(doc) + 1):
        if pno in divider_pages:
            continue
        cid = cap_of(pno)
        if cid != cur_cid:
            flush_m()
            cur_cid = cid
            cur_sec_id = None
            cur_sec_cat = cap_cat[cid]
            in_propostes = False
            allow_num_propostes = False

        page = doc[pno - 1]
        rows = []
        for b in page.get_text('dict')['blocks']:
            if b.get('type') != 0:
                continue
            for l in b['lines']:
                spans = [s for s in l['spans'] if s['text'].strip()]
                if not spans:
                    continue
                x0, y0 = l['bbox'][0], l['bbox'][1]
                if y0 < 85 or y0 > 785:
                    continue
                sp = spans[0]
                t = spans_text(spans)
                if not t:
                    continue
                rows.append((y0, x0, sp['font'], sp['size'], sp['color'], t))

        rows.sort(key=lambda r: (r[0], r[1]))
        lines = []
        for r in rows:
            if lines and abs(lines[-1][0][0] - r[0]) < 4.0:
                lines[-1].append(r)
            else:
                lines.append([r])

        merged = []
        for grp in lines:
            grp.sort(key=lambda r: r[1])
            y0, x0, fn, sz, col, _ = grp[0]
            # Si empieza por un glyph de viñeta Wingdings/Symbol, guardamos su fuente y x0
            text_parts = []
            has_wing = False
            has_sym = False
            has_darkred = False
            for r in grp:
                if r[2] == 'TTE28D2828t00':
                    has_wing = True
                    # Extraer texto si viene mezclado tras el código de control
                    cleaned = re.sub(r'^[\x01-\x08]+\s*', '', r[5]).strip()
                    if cleaned:
                        text_parts.append(cleaned)
                elif r[2] == 'Symbol' and r[5].strip() in ('•', '♦'):
                    has_sym = True
                elif r[2] == 'Symbol' and r[5].strip().startswith(('•', '♦')):
                    has_sym = True
                    cleaned = r[5].strip()[1:].strip()
                    if cleaned:
                        text_parts.append(cleaned)
                else:
                    if r[2] == 'TTE293D7E8t00' and r[4] == 0x800000:
                        has_darkred = True
                    text_parts.append(re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', r[5]))
            t = ' '.join(text_parts).strip()
            merged.append((y0, x0, fn, sz, col, t, has_wing, has_sym, has_darkred))

        # Ignorar páginas de portada de capítulo (contienen ÍNDEX)
        if any(r[5] == 'ÍNDEX' and r[4] == 0xff0000 for r in merged):
            flush_m()
            continue

        i = 0
        while i < len(merged):
            y0, x0, fn, sz, col, t, has_wing, has_sym, has_darkred = merged[i]

            if sz >= 17 and col == 0xff0000:
                flush_m()
                i += 1
                continue

            # Sección 14pt rojo
            if sz >= 13.5 and col == 0xff0000 and not has_darkred:
                flush_m()
                cand = t
                while i + 1 < len(merged) and merged[i + 1][3] >= 13.5 and merged[i + 1][4] == 0xff0000 and not merged[i + 1][8]:
                    i += 1
                    cand += ' ' + merged[i][5]
                if cand.upper() not in ('BENESTAR SOCIAL',):
                    ensure_sec(cid, cand, pno)
                    in_propostes = True
                    allow_num_propostes = False
                i += 1
                continue

            # Marcador "Les nostres propostes" o "proposem..."
            if col == 0xff0000 and 'propost' in t.lower() and sz >= 11:
                flush_m()
                in_propostes = True
                allow_num_propostes = True
                i += 1
                continue

            if not in_propostes and cid in (13, 16, 18, 19, 20) and (has_wing or has_sym):
                in_propostes = True

            # Viñetas de propuesta: Wingdings, Symbol o darkred de primer nivel
            if has_wing or has_sym or (has_darkred and x0 < 120):
                # Si es un sub-bullet darkred anidado bajo una propuesta abierta con "que:" o ":", añadirlo como texto
                if has_darkred and cur_m is not None and cur_m['piezas'] and cur_m['piezas'][-1].rstrip().endswith(':'):
                    if t:
                        cur_m['piezas'].append(t)
                    i += 1
                    continue
                flush_m()
                if cur_sec_id is None:
                    ensure_sec(cid, bloques[cid - 1]['titulo'], pno)
                cur_bullet_x = x0
                cur_m = {
                    'bloque': cid, 'seccion': cur_sec_id, 'categoria': cur_sec_cat,
                    'pagina': pno, 'piezas': [t] if t else [],
                }
                i += 1
                continue

            # Propuestas numeradas (e.g. Cap 18 Seguretat, Cap 20 Cooperació)
            m_num = NUM_RE.match(t) if (allow_num_propostes or cid in (18, 20)) and x0 < 100 and col == 0x0 else None
            if m_num and not has_darkred:
                flush_m()
                if cur_sec_id is None:
                    ensure_sec(cid, bloques[cid - 1]['titulo'], pno)
                cur_bullet_x = x0
                rest = m_num.group(2).strip()
                cur_m = {
                    'bloque': cid, 'seccion': cur_sec_id, 'categoria': cur_sec_cat,
                    'pagina': pno, 'piezas': [rest] if rest else [],
                }
                i += 1
                continue

            if cur_m is not None:
                # Sub-guion `-` anidado dentro de la propuesta
                if t.startswith('-') and x0 >= 105:
                    sub_t = t[1:].strip()
                    if sub_t:
                        if cur_m['piezas'] and not cur_m['piezas'][-1].endswith(('.', ':', ';')):
                            cur_m['piezas'][-1] += '.'
                        cur_m['piezas'].append(sub_t)
                    i += 1
                    continue
                if not cur_m['piezas']:
                    cur_m['piezas'].append(t)
                    i += 1
                    continue
                # Si vuelve al margen izquierdo de prosa normal (x < 100 cuando el bullet estaba en x >= 85) y es negrita o texto sin sangría
                if x0 < 100 and (cur_bullet_x >= 90 or fn in ('TTE28E4E28t00', 'TTE28E2668t00') or col == 0xff0000):
                    flush_m()
                elif x0 < 100 and cur_bullet_x < 90:
                    # En PSPV 2007, las viñetas a x=85.1 sangran su texto en x=113.4; un regreso a x=85.1 es un párrafo nuevo
                    flush_m()
                else:
                    cur_m['piezas'].append(t)

            i += 1

    flush_m()

    # Podar secciones vacías
    used_secs = {m['seccion'] for m in medidas}
    secciones = [s for s in secciones if s['id'] in used_secs]

    # Refinar categorías por texto en medidas clave
    for m in medidas:
        full = m['_completo'].lower()
        if any(w in full for w in ('violència de gènere', 'maltractament', 'malos tratos')):
            m['categoria'] = 'seguridad'
        elif any(w in full for w in ('habitatge', 'lloguer', 'vpo', 'sòl residencial')) and m['bloque'] not in (3, 14):
            m['categoria'] = 'vivienda'

    # Extraer cifras clave
    cifras = []
    for valor, unidad, texto, contexto in [
        ('2', '% PIB', 'Aconseguir que la I+D+i represente el 2 % del PIB valencià', '2% del PIB valencià'),
        ('10.000', 'habitatges', 'Oferir 10.000 habitatges de lloguer a un preu assequible', '10.000 habitatges'),
        ('50', '%', 'Reservar el 50 % de l’edificabilitat residencial per a habitatge assequible', "50% de l'edificabilitat"),
        ('1', '%', 'Destinar l’1 % dels pressupostos a cooperació al desenvolupament', "1% dels Pressupostos Consolidats"),
    ]:
        hits = [m for m in medidas if contexto in m['_completo']]
        if len(hits) == 1:
            m = hits[0]
            m['cifras'].append(frase_con(m['_completo'], contexto))
            cifras.append({'valor': valor, 'unidad': unidad, 'texto': texto, 'contexto': contexto, 'medida': m['n']})
    if not cifras:
        for m in medidas:
            mm = re.search(r'(\d[\d.,]*)\s*%', m['_completo'])
            if mm:
                ctx = mm.group(0)
                m['cifras'].append(frase_con(m['_completo'], ctx))
                cifras.append({'valor': mm.group(1), 'unidad': '%', 'texto': m['titulo'], 'contexto': ctx, 'medida': m['n']})
                if len(cifras) >= 4:
                    break

    plazos = []
    for m in medidas:
        if 'final de la legislatura' in m['_completo'].lower() and m['plazo'] is None:
            m['plazo'] = 'Legislatura'
            plazos.append({'plazo': 'Legislatura', 'texto': m['titulo'], 'medida': m['n']})
            break

    for m in medidas:
        del m['_completo']

    programa = {
        'id': 'pspv',
        'partido': 'PSPV-PSOE',
        'siglas': 'PSPV-PSOE',
        'comunidad': 'Comunitat Valenciana',
        'color': '#e30613',
        'colorClaro': '#f7b4b8',
        'vacio': False,
        'programa': 'Mirem avant. Tu, la nostra prioritat',
        'subtitulo': 'Programa electoral del PSPV-PSOE per a les eleccions a les Corts Valencianes del 27 de maig de 2007',
        'elecciones': 'Eleccions a les Corts Valencianes · 27 de maig de 2007',
        'pdf': '/2007/autonomicas/comunitat-valenciana/programas/pspv-corts-2007.pdf',
        'fuentePdf': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/pspv2007.pdf',
        'paginas': 225,
        'fechaPdf': '2007-04-11',
        'unidadMedida': 'proposta',
        'unidadMedidas': 'propostes',
        'observaciones': [
            'Programa oficial del PSPV-PSOE en valenciano para las elecciones autonómicas y municipales de 2007 (225 páginas), archivado por la Biblioteca de la Generalitat Valenciana.',
            'Recoge los 20 capítulos temáticos como bloques, sus epígrafes como secciones y las propuestas formuladas en viñetas y listas numeradas; los diagnósticos y balances previos no se cuentan.',
        ],
        'presentacion': {
            'titulo': 'Introducció: Tots guanyem amb el canvi',
            'texto': 'Mirem avant. Tu, la nostra prioritat: programa electoral del PSPV-PSOE per a passar de la societat del ciment a la societat del coneixement, amb més qualitat de serveis públics, transparència i cohesió territorial.',
        },
        'cifras': cifras,
        'plazos': plazos,
        'ordenPlazos': [p['plazo'] for p in plazos[:1]],
        'verbos': [],
        'bloques': bloques,
        'secciones': secciones,
        'medidas': medidas,
    }
    programa['notaMetodo'] = (
        f"El texto se extrae del PDF oficial del PSPV-PSOE de 2007 en valenciano ({programa['pdf']}). "
        f"Cada uno de los 20 capítulos es un bloque, sus epígrafes son secciones y cada viñeta o punto numerado bajo las propuestas "
        f"cuenta como una propuesta ({len(medidas)} en total); el título es su primera frase. "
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
                    f.write(f"  #{m['n']} p{m['pagina']} [{m['categoria']}] {m['titulo']}\n")
    print(f"{len(prog['medidas'])} medidas, {len(prog['bloques'])} bloques, {len(prog['secciones'])} secciones, {len(prog['cifras'])} cifras")
