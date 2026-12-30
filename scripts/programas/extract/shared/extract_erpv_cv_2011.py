"""Extrae las propuestas del programa d'Esquerra Republicana del País Valencià (ERPV) para les Corts Valencianes de 2011 (185 páginas, valenciano).

Maquetación del PDF:
- Páginas 1-5: portada, índice (págs. 3-4) y presentación del Bloc 1.
- Páginas 6-185: 5 bloques (`BLOC 1` a `BLOC 5`) y 38 áreas temáticas. Cada área suele dividirse en `Diagnosi`, `Objectius` (con viñetas `•` de objetivos) y `Propostes` (o `Compromisos...`).
- Dentro de `Propostes`, las medidas usan letras (`a.`, `b.`, `a)`, o `a` suelto en `ArialMT` en Medi Ambient / Societat de la Informació), números (`1.`, `2.`...), viñetas `Wingdings`/`Symbol` o `o` (`CourierNewPSMT`) en Cooperació.

Uso: python scripts/programas/extract_erpv_cv_2011.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
    (1, 4, 'Respostes a la crisi'),
    (2, 50, 'El debat de les esquerres: polítiques socials'),
    (3, 105, 'Un país connectat en xarxa'),
    (4, 134, 'Identitat i republicanisme: els nostres valors'),
    (5, 163, 'Joventut: programa de les JERPV'),
]

# Capítulos exactos del índice: (bloque, pagina_pdf_inicio, titulo, categoria_base)
SECTIONS = [
    (1, 6, 'Treball i autònoms i autònomes', 'empleo'),
    (1, 15, 'Política econòmica', 'fiscalidad'),
    (1, 19, "Empreses d'indústria i serveis", 'innovacion'),
    (1, 24, 'Comerç', 'innovacion'),
    (1, 27, 'Consum', 'innovacion'),
    (1, 31, 'Turisme', 'innovacion'),
    (1, 35, 'Moda', 'innovacion'),
    (1, 37, 'Economia social', 'empleo'),
    (1, 40, 'Administració i funció pública', 'administracion'),
    (1, 44, 'Universitats i recerca', 'educacion'),
    (2, 51, 'Benestar social', 'social'),
    (2, 61, 'Educació', 'educacion'),
    (2, 72, 'Salut', 'sanidad'),
    (2, 79, "Polítiques d'immigració", 'inmigracion'),
    (2, 82, 'Justícia', 'justicia'),
    (2, 90, 'Seguretat', 'seguridad'),
    (2, 95, 'Agricultura, ramaderia, pesca i medi rural', 'rural'),
    (3, 105, 'Política territorial', 'territorio'),
    (3, 122, 'Medi ambient', 'energia'),
    (3, 130, 'Societat de la informació', 'innovacion'),
    (4, 135, 'Participació ciutadana, radicalitat democràtica i memòria històrica', 'democracia'),
    (4, 137, 'Moviments socials', 'democracia'),
    (4, 138, 'Polítiques per a gais i lesbianes', 'social'),
    (4, 140, 'Cultura', 'identidad'),
    (4, 145, 'Política lingüística', 'identidad'),
    (4, 148, 'Polítiques per a dones', 'social'),
    (4, 156, 'Política internacional i relacions exteriors', 'exterior'),
    (4, 158, 'Cooperació al desenvolupament i acció humanitària', 'exterior'),
    (4, 160, 'Laïcitat, el respecte a totes les opcions religioses i de pensament', 'democracia'),
    (4, 161, 'Esport', 'identidad'),
    (5, 164, 'Un jovent que volem decidir les nostres vides', 'democracia'),
    (5, 168, 'Joventut: Ocupació i treball', 'empleo'),
    (5, 171, 'Joventut: Educació, formació professional i universitats', 'educacion'),
    (5, 173, 'Joventut: Habitatge', 'vivienda'),
    (5, 175, 'Joventut: Cultura i societat de la informació', 'identidad'),
    (5, 178, 'Joventut: Salut', 'sanidad'),
    (5, 183, 'Joventut: Acció social', 'social'),
]

LETRA_RE = re.compile(r'^([a-z])([.)])(?:\s+(.*))?$')
BARE_LETRA_RE = re.compile(r'^[a-z]$')
NUM_RE = re.compile(r'^(\d{1,2})\.\s+(.*)$')


def spans_text(spans):
    out = ''
    prev = None
    for s in spans:
        piece = s['text']
        gap = s['bbox'][0] - prev['bbox'][2] if prev else 0
        if (out and not out.endswith((' ', '\t')) and not piece.startswith((' ', '\t'))
                and gap > 0.14 * s['size'] and not re.match(r'^[,.;:)]', piece)):
            out += ' '
        out += re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', piece)
        prev = s
    return out.replace('\xa0', ' ').strip()


def extract(pdf_path):
    doc = fitz.open(pdf_path)
    assert len(doc) == 185

    bloques = [
        {'id': bid, 'titulo': tit, 'lema': '', 'cita': '', 'intro': '', 'pagina': sp}
        for bid, sp, tit in BLOCKS
    ]
    secciones = []
    sec_by_start = []
    for bid, sp, tit, cat in SECTIONS:
        order = sum(1 for s in secciones if s['bloque'] == bid) + 1
        sid = f'{bid}.{order}'
        secciones.append({
            'id': sid, 'bloque': bid, 'titulo': tit, 'tituloFrase': tit,
            'intro': '', 'pagina': sp, 'subapartados': [],
        })
        sec_by_start.append((sp, bid, sid, cat))

    def sec_of(pno):
        cur = sec_by_start[0]
        for item in sec_by_start:
            if pno >= item[0]:
                cur = item
        return cur[1], cur[2], cur[3]

    medidas = []
    cur_sid = None
    cur_m = None
    cur_item_x = None
    in_propostes = False

    def flush_m():
        nonlocal cur_m, cur_item_x
        if cur_m is None:
            return
        completo = unir(cur_m['piezas']).strip()
        if len(completo) < 12:
            cur_m = None
            cur_item_x = None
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
        cur_item_x = None

    for pno in range(6, len(doc) + 1):
        bid, sid, cat = sec_of(pno)
        if sid != cur_sid:
            flush_m()
            cur_sid = sid
            # Capítulos sin epígrafe "Propostes" explícito pero con listas directas de propuestas
            in_propostes = sid in ('4.7', '4.8', '4.9', '5.1', '5.5', '5.6', '5.7')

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
                if y0 < 70 or y0 > 790:
                    continue
                sp = spans[0]
                t = spans_text(spans)
                if not t or 'PROGRAMA ELECTORAL' in t:
                    continue
                rows.append((y0, x0, sp['font'], sp['size'], t))

        rows.sort(key=lambda r: (r[0], r[1]))
        lines = []
        for r in rows:
            if lines and abs(lines[-1][0][0] - r[0]) < 3.5:
                lines[-1].append(r)
            else:
                lines.append([r])

        merged = []
        for grp in lines:
            grp.sort(key=lambda r: r[1])
            y0, x0, fn, sz, _ = grp[0]
            has_wing = any(r[2] == 'Wingdings' for r in grp)
            has_sym = any(r[2] == 'Symbol' and r[4].strip() == '•' for r in grp)
            has_o = any(r[2] == 'CourierNewPSMT' and r[4].strip() == 'o' for r in grp)
            has_bare = any(r[2] == 'ArialMT' and BARE_LETRA_RE.match(r[4].strip()) and r[1] < 115 for r in grp)
            parts = []
            for r in grp:
                if r[2] == 'Wingdings':
                    continue
                if r[2] == 'Symbol' and r[4].strip() == '•':
                    continue
                if r[2] == 'CourierNewPSMT' and r[4].strip() == 'o':
                    continue
                if r[2] == 'ArialMT' and BARE_LETRA_RE.match(r[4].strip()) and r[1] < 115:
                    continue
                parts.append(r[4])
            t = ' '.join(parts).strip()
            merged.append((y0, x0, fn, sz, t, has_wing, has_sym, has_o, has_bare))

        for y0, x0, fn, sz, t, has_wing, has_sym, has_o, has_bare in merged:
            low = t.lower()
            if 'Bold' in fn and (low in ('diagnosi', 'objectius') or low.startswith('objectius')):
                flush_m()
                in_propostes = False
                continue

            if 'Bold' in fn and ('propost' in low or low.startswith('compromisos')):
                flush_m()
                in_propostes = True
                continue

            if 'propostes' in low and ('són:' in low or low.endswith(':')):
                flush_m()
                in_propostes = True
                continue

            # En capítulos de JERPV (5.1, 5.5, 5.6, 5.7), las propuestas `a.`/`b.` siguen tras párrafos sin cabecera "Propostes"
            if not in_propostes and sid in ('5.1', '5.5', '5.6', '5.7') and LETRA_RE.match(t) and x0 < 140:
                in_propostes = True

            if not in_propostes:
                continue

            # En Cooperació (4.8), `•` son cabeceras y `o` son propuestas
            if sid == '4.8':
                if has_o:
                    flush_m()
                    cur_item_x = x0
                    cur_m = {'bloque': bid, 'seccion': sid, 'categoria': cat, 'pagina': pno, 'piezas': [t] if t else []}
                    continue
                elif has_sym:
                    flush_m()
                    continue

            # En Benestar Social (2.11) o Justícia (2.15), `o` en BoldItalic es un subepígrafe
            if has_o and 'Bold' in fn:
                flush_m()
                continue

            # En BoldItalic/Bold (títulos de bloque interno o subapartado): cerrar medida abierta
            if 'Bold' in fn and len(t) < 120 and not LETRA_RE.match(t) and not NUM_RE.match(t):
                flush_m()
                continue

            # Detectores de propuesta
            m_let = LETRA_RE.match(t) if x0 < 160 else None
            m_num = NUM_RE.match(t) if x0 < 160 else None

            if m_let:
                flush_m()
                cur_item_x = x0
                rest = (m_let.group(3) or '').strip()
                cur_m = {'bloque': bid, 'seccion': sid, 'categoria': cat, 'pagina': pno, 'piezas': [rest] if rest else []}
                continue

            if has_bare:
                flush_m()
                cur_item_x = x0
                cur_m = {'bloque': bid, 'seccion': sid, 'categoria': cat, 'pagina': pno, 'piezas': [t] if t else []}
                continue

            if m_num and (sid in ('1.2', '1.3', '1.9', '2.11', '2.12', '2.13', '2.14', '2.17', '3.1', '4.2', '4.3', '4.4', '4.5', '4.6', '4.9') or x0 >= 110):
                # Evitar falsos positivos con epígrafes internos cortos como "1. Salut" o "2. Combatrem..."
                if 'Bold' not in fn and len(t) > 25:
                    flush_m()
                    cur_item_x = x0
                    cur_m = {'bloque': bid, 'seccion': sid, 'categoria': cat, 'pagina': pno, 'piezas': [m_num.group(2).strip()]}
                    continue

            if (has_wing or has_sym) and x0 < 160:
                flush_m()
                cur_item_x = x0
                cur_m = {'bloque': bid, 'seccion': sid, 'categoria': cat, 'pagina': pno, 'piezas': [t] if t else []}
                continue

            if cur_m is not None:
                if not cur_m['piezas']:
                    cur_m['piezas'].append(t)
                    continue
                # Si vuelve al margen de prosa normal (x < 95 cuando el ítem estaba sangrado en x >= 110), cerrar
                if cur_item_x is not None and cur_item_x >= 110 and x0 < 105:
                    flush_m()
                elif cur_item_x is not None and cur_item_x < 110 and x0 < cur_item_x + 5:
                    flush_m()
                else:
                    cur_m['piezas'].append(t)

    flush_m()

    used_secs = {m['seccion'] for m in medidas}
    secciones = [s for s in secciones if s['id'] in used_secs]

    # Refinar categorías por contenido en secciones transversales
    for m in medidas:
        full = m['_completo'].lower()
        if m['seccion'] == '2.11' and any(w in full for w in ('famíli', 'infant', 'infància', 'conciliac', 'natalit')):
            m['categoria'] = 'familia'
        elif m['seccion'] == '2.15' and any(w in full for w in ('electoral', 'transparència', 'participaci')):
            m['categoria'] = 'democracia'
        elif m['seccion'] == '3.1':
            if any(w in full for w in ('habitatge', 'lloguer', 'vpo', 'hipotec')):
                m['categoria'] = 'vivienda'
            elif any(w in full for w in ('ferrocarril', 'tren', 'corredor', 'carreter', 'transport', 'mobilitat', 'aigua')):
                m['categoria'] = 'infraestructuras'
        elif m['seccion'] == '4.6' and any(w in full for w in ('violència masclista', 'violència de gènere', 'maltractament')):
            m['categoria'] = 'seguridad'

    # Extraer cifras clave
    cifras = []
    for valor, unidad, texto, contexto in [
        ('0,7', '%', 'Assolir el 0,7 % dels impostos propis i cedits per a cooperació el 2014', '0,7% dels impostos propis'),
        ('50', '%', 'Destinar el 50 % de la inversió de reactivació a economia verda', '50% de la inversió en mesures'),
        ('1.500', 'centres', 'Connectar 1.500 centres educatius amb fibra òptica el 2015', '1.500 centres d’educació'),
        ('500', 'centres', 'Connectar 500 centres de salut amb fibra òptica el 2015', '500 centres de salut'),
        ('40', '%', 'Augmentar fins a un 40 % l’ocupació al sector TIC', '40% més els treballadors'),
        ('5', 'anys', 'Facilitar l’accés a la nacionalitat amb 5 anys de residència', '5 anys de residencia'),
    ]:
        hits = [m for m in medidas if contexto in m['_completo']]
        if len(hits) == 1:
            m = hits[0]
            m['cifras'].append(frase_con(m['_completo'], contexto))
            cifras.append({'valor': valor, 'unidad': unidad, 'texto': texto, 'contexto': contexto, 'medida': m['n']})

    plazos = []
    for m in medidas:
        if 'finals de 2015' in m['_completo'] and m['plazo'] is None:
            m['plazo'] = '2015'
            plazos.append({'plazo': '2015', 'texto': m['titulo'], 'medida': m['n']})
            break
    for m in medidas:
        if 'any 2014' in m['_completo'] and m['plazo'] is None:
            m['plazo'] = '2014'
            plazos.append({'plazo': '2014', 'texto': m['titulo'], 'medida': m['n']})
            break

    for m in medidas:
        del m['_completo']

    programa = {
        'id': 'erpv',
        'partido': 'Esquerra Republicana del País Valencià',
        'siglas': 'ERPV',
        'comunidad': 'Comunitat Valenciana',
        'color': '#ffb232',
        'colorClaro': '#ffefc7',
        'vacio': False,
        'programa': 'Programa electoral. Eleccions a les Corts Valencianes 2011',
        'subtitulo': "Programa d'Esquerra Republicana del País Valencià per a les eleccions a les Corts Valencianes del 22 de maig de 2011",
        'elecciones': 'Eleccions a les Corts Valencianes · 22 de maig de 2011',
        'pdf': '/2011/autonomicas/comunitat-valenciana/programas/erpv-corts-2011.pdf',
        'fuentePdf': 'https://wayback.padicat.cat/wayback/20140513180535id_/http://www.esquerra.cat/partit/programes/cv2011_programa.pdf',
        'paginas': 185,
        'fechaPdf': '2011-05-19',
        'unidadMedida': 'proposta',
        'unidadMedidas': 'propostes',
        'observaciones': [
            'Programa oficial en valenciano de ERPV para las elecciones a las Corts Valencianes de 2011 (185 páginas), recuperado de PADICAT.',
            'Recoge los 5 bloques y las áreas temáticas del índice como secciones, extrayendo las propuestas concretas bajo «Propostes»/«Compromisos»; los apartados de «Diagnosi» y «Objectius» no se cuentan.',
        ],
        'presentacion': {
            'titulo': 'Bloc 1: Respostes a la crisi',
            'texto': "Programa electoral d'Esquerra Republicana del País Valencià (ERPV) i les JERPV per a les eleccions a les Corts Valencianes de 2011, estructurat en cinc blocs: respostes a la crisi, polítiques socials, país connectat en xarxa, identitat i republicanisme, i joventut.",
        },
        'cifras': cifras,
        'plazos': plazos,
        'ordenPlazos': sorted({p['plazo'] for p in plazos}),
        'verbos': [],
        'bloques': bloques,
        'secciones': secciones,
        'medidas': medidas,
    }
    programa['notaMetodo'] = (
        f"El texto se extrae del PDF oficial de ERPV de 2011 en valenciano ({programa['pdf']}). "
        f"Los 5 grandes bloques del índice forman los bloques, cada área temática es una sección y cada punto concreto bajo los epígrafes de propuestas "
        f"cuenta como una propuesta ({len(medidas)} en total); el título es su primera frase. La diagnosis y los objetivos generales no se cuentan. "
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
