"""Extrae el Programa marc Eleccions Municipals 1991 d'Esquerra Republicana de Catalunya (26M 1991, 56 pp., catalán OCR).

Maquetación del PDF (doble columna en páginas 3 a 56):
- Página 2: portada interior e «ÍNDEX».
- Página 3: «PRESENTACIÓ» (los redactores explican los objetivos: describir competencias municipales e incorporar
  al final de cada área un conjunto de recomendaciones, propuestas, experiencias y reflexiones).
- Páginas 4 a 6: Bloque 1 — «MARC POLÍTIC GENERAL» (`ERC per a la gent d'esquerres`, `ERC per a la gent nacionalista`,
  `ERC per a la gent republicana`).
- Páginas 7 a 56: Bloque 2 — «PROPOSTES DE TREBALL» (programas sectoriales):
  `Urbanisme`, `Serveis`, `Economia i Hisenda`, `Cultura`, `Seguretat ciutadana i policia local`, `Serveis socials`,
  `Joventut i municipalisme`, `Esports`, `Medi ambient`, `Política lingüística municipal`, `Sanitat`.

Para las áreas con exposición legal previa (Urbanisme, Serveis, Economia i Hisenda, Seguretat, Serveis socials,
Joventut), se recogen las propuestas, recomendaciones y puntos programáticos concretos, evitando copiar el articulado
estatal descriptivo.

Uso: python scripts/programas/extract_erc_municipales_1991.py [pdf] [salida.json] [--depurar <volcado.txt>]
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
from cat_common import clasificar_titulo, ejecutar_programa, unir_lineas  # noqa: E402

BLOQUES_DEF = [
    (1, 4, 'Marc polític general'),
    (2, 7, 'Propostes de treball'),
]

OCR_REEMPLAZOS = [
    ('Polltica', 'Política'),
    ('polltica', 'política'),
    ('es- . tatals', 'estatals'),
    ('jovenM', 'joventut'),
    ('JovenM', 'Joventut'),
    ('col.lec', 'col·lec'),
    ('Col.lec', 'Col·lec'),
    ('col.lab', 'col·lab'),
    ('Col.lab', 'Col·lab'),
    ('instal.lac', 'instal·lac'),
    ('Instal.lac', 'Instal·lac'),
    ('lnstal.lac', 'instal·lac'),
    ('pel.líc', 'pel·líc'),
    ('pel.lic', 'pel·líc'),
    ('paral.lel', 'paral·lel'),
    ('Paral.lel', 'Paral·lel'),
    ('il.leg', 'il·leg'),
    ('il.lus', 'il·lus'),
    ('intel.lig', 'intel·lig'),
    ('sol.lic', 'sol·lic'),
    ('satèl.lit', 'satèl·lit'),
    ('parcel.l', 'parcel·l'),
    ('GREACIÓ', 'CREACIÓ'),
    ('Gonsolidació', 'Consolidació'),
    ('Creacló', 'Creació'),
    ('Aealització', 'Realització'),
    ('GATALANITZACIÓ', 'CATALANITZACIÓ'),
    ('POUTICA', 'POLÍTICA'),
    ('Polftica', 'Política'),
    ('polftica', 'política'),
    ('POLmCA', 'POLÍTICA'),
    ('LINGUISTICA', 'LINGÜÍSTICA'),
    ('UNGÜÍSTICA', 'LINGÜÍSTICA'),
    ('Ungüística', 'Lingüística'),
    ('lingüístlca', 'lingüística'),
    ('eociollngürstlca', 'sociolingüística'),
    ('eerveia', 'serveis'),
    ('eociala', 'socials'),
    ('Coneell', 'Consell'),
    ('Conaell', 'Consell'),
    ('Ajuntamenta', 'Ajuntaments'),
    ('Ajuntamente', 'Ajuntaments'),
    ('eolidaria', 'solidaris'),
    ('eoli<Mrie', 'solidaris'),
    ('lgueftat', 'igualtat'),
    ('respectuoeoe', 'respectuosos'),
    ('Uengua', 'llengua'),
    ('Uei ', 'Llei '),
    ('del5', 'dels'),
    ('del2', 'del 2'),
    ('del1975', 'del 1975'),
    ('eón ', 'són '),
    ('eficaç', 'eficaç'),
    ('exempcions', 'exempcions'),
    ('excempcions', 'exempcions'),
    ('d’auttenclal', 'assistencial'),
    ('auttenclal', 'assistencial'),
    ('Efensa ecològica', 'Defensa ecològica'),
    ('Control de Hrvela', 'Control de serveis'),
    ('Prevencl6', 'Prevenció'),
    ('Dinamttzacl6', 'Dinamització'),
    ('Aasoclaclonlame', 'Associacionisme'),
    ('enHnyament', 'ensenyament'),
    ('EnHnyament', 'Ensenyament'),
    ('Qual1tat', 'Qualitat'),
    ('Quall1at', 'Qualitat'),
    ('Sòc1o', 'Socio'),
    ('sòcia-cultural', 'socio-cultural'),
    ('sòcio-cultural', 'socio-cultural'),
    ('f~,Jncionar', 'funcionar'),
    ('gui"Ji', 'guiï'),
    ('gu"!i', 'guiï'),
    ('mun1c1p1s', 'municipis'),
    ('mumc1p1', 'municipi'),
    ('mumc1p1s', 'municipis'),
    ('propmoció', 'promoció'),
    ('sazlut', 'salut'),
    ('desVIacions', 'desviacions'),
    ('necesltat', 'necessitat'),
    ('aspectres', 'aspectes'),
    ('comargues', 'comarques'),
    ('Munjcjpjs', 'Municipis'),
    ('cclubs', 'clubs'),
    ('cal_i ', 'cal i '),
    ('nùmero', 'número'),
    ('fòrmula', 'fórmula'),
    ('Fòrmula', 'Fórmula'),
    ('recolzar', 'recolzar'),
    ('s’està •', 's’està a'),
    ('eocietat', 'societat'),
    ('aiguin', 'siguin'),
    ('iguale', 'iguals'),
    ('eociat', 'social'),
    ('minusvàlida', 'minusvàlids'),
    ('malalta de la SIDA', 'malalts de la SIDA'),
    ('foces', 'fixes'),
    ('muniçipele', 'municipals'),
    ('èntasi', 'èmfasi'),
    ('llusament', 'il·lusament'),
    ('paliar', 'pal·liar'),
    ('cumpliment', 'compliment'),
    ('al33/33/33', 'al 33/33/33'),
    ('Ja Constitució', 'la Constitució'),
    ('Ja retenció', 'la retenció'),
    ('Ja Junta', 'la Junta'),
    ('Ja creació', 'la creació'),
    ('Ja gestió', 'la gestió'),
    ('Ja millora', 'la millora'),
    ('Ja prestació', 'la prestació'),
    ('Ja població', 'la població'),
    ('Ja participació', 'la participació'),
    ('Prevencl6', 'Prevenció'),
    ('obl¡g.toria', 'obligatòria'),
    ('ingre 11 oe', 'ingressos'),
    ('paguL', 'pagui.'),
    ('Subvenciona.', 'Subvencions.'),
    ('preue eòn prohibitiu&', 'preus són prohibitius'),
    ('drogodepencies', 'drogodependències'),
    ('matemo-infantils', 'materno-infantils'),
    ('sòcio-cultural', 'socio-cultural'),
    ('sòcio-econòmic', 'socio-econòmic'),
    ('es- . tatals', 'estatals'),
    ('1 O %', '10 %'),
    ('del50%', 'del 50%'),
    ('trHigiene', 'Higiene'),
    ('l’Assltència', 'l’Assistència'),
    ("l'Assltència", "l'Assistència"),
    ('geo-gràfica', 'geogràfica'),
    ('sòcio-sanltaris', 'socio-sanitaris'),
    ('eolitari', 'solitari'),
]


def unir_limpio(piezas, desguionar=True):
    return corregir_ocr(unir_lineas(piezas, desguionar=desguionar))


def corregir_ocr(txt):
    for a, b in OCR_REEMPLAZOS:
        txt = txt.replace(a, b)
    # ' I ' en medio de frase en minúsculas suele ser conjunción 'i' mal reconocida por OCR
    txt = re.sub(r'(?<=[a-zà-ÿ0-9,)])\s+I\s+(?=[a-zà-ÿ])', ' i ', txt)
    txt = re.sub(r'^\s*[•·]\s*', '', txt)
    return re.sub(r'\s{2,}', ' ', txt).strip()


def filas_pagina(pagina, y_min=55, y_max=765):
    # Separar span por span antes de agrupar en líneas para evitar fusiones entre las dos columnas
    cols = [[], []]
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l.get('spans', []):
                txt = s['text'].strip()
                if not txt:
                    continue
                y = s['bbox'][1]
                if y < y_min or y > y_max:
                    continue
                if re.match(r'^[\s._\-~·•,;:\'"]+$', txt):
                    continue
                x = s['bbox'][0]
                sz = round(s['size'], 1)
                bold = 'Bold' in s['font']
                c = 0 if x < 276 else 1
                cols[c].append((y, x, sz, bold, txt))

    out = []
    for c_idx, items in enumerate(cols):
        items.sort(key=lambda r: (round(r[0] / 3.0), r[1]))
        grupos = []
        for it in items:
            if grupos and abs(grupos[-1][0][0] - it[0]) < 5.5:
                grupos[-1].append(it)
            else:
                grupos.append([it])
        for g in grupos:
            g.sort(key=lambda r: r[1])
            texto = ' '.join(r[4] for r in g).strip()
            if not texto or re.match(r'^[\s._\-~·•,;:\'"]+$', texto):
                continue
            if re.match(r'^[-–—\s]*\d{1,2}[-–—\s]*$', texto) and (g[0][0] < 70 or g[0][0] > 720):
                continue
            out.append({
                'col': c_idx,
                'x': g[0][1],
                'y': g[0][0],
                'sz': max(r[2] for r in g),
                'bold': any(r[3] for r in g),
                'texto': corregir_ocr(texto),
            })
    return out


def texto_pagina_cols(pagina, pred=None, y_min=55, y_max=765):
    """Devuelve texto unido de columnas filtradas por `pred(f)`."""
    piezas = [f['texto'] for f in filas_pagina(pagina, y_min=y_min, y_max=y_max) if pred is None or pred(f)]
    return unir_limpio(piezas)


def parrafos_rango(filas_seq, min_gap=18.0):
    """Agrupa filas consecutivas en párrafos según huecos verticales, cambio de columna o inicio con viñeta/número."""
    paras = []
    cur = None
    prev_y = None
    prev_col = None

    def flush():
        nonlocal cur
        if cur and cur['piezas']:
            paras.append((cur['pagina'], cur['tipo'], unir_limpio(cur['piezas'])))
        cur = None

    for pno, f in filas_seq:
        t = f['texto']
        es_star = t.startswith('*')
        es_num = bool(re.match(r'^(?:\d+(?:\.\d+)*|[a-k]|1r|2n|3r|4t|5è)\s*[-.)]\s*', t))
        es_guion = bool(re.match(r'^-\s*[A-Za-zÀ-ÿ0-9]', t)) and not t.startswith('- ')
        es_sangria = (f['col'] == 0 and f['x'] >= 46.5) or (f['col'] == 1 and f['x'] >= 301.5)

        if es_star:
            flush()
            cuerpo = t.lstrip('* ').strip()
            cur = {'pagina': pno, 'tipo': 'star', 'piezas': [cuerpo] if cuerpo else []}
        elif es_num:
            flush()
            cur = {'pagina': pno, 'tipo': 'num', 'piezas': [t]}
        elif es_guion:
            flush()
            cuerpo = re.sub(r'^-\s*', '', t).strip()
            cur = {'pagina': pno, 'tipo': 'guion', 'piezas': [cuerpo] if cuerpo else []}
        else:
            salto = (
                cur is None
                or (es_sangria and cur['piezas'] and cur['piezas'][-1].rstrip().endswith(('.', '?', '!')))
                or (f['col'] == prev_col and prev_y is not None and f['y'] - prev_y > min_gap)
            )
            if salto:
                flush()
                cur = {'pagina': pno, 'tipo': 'para', 'piezas': [t]}
            else:
                cur['piezas'].append(t)
        prev_y = f['y']
        prev_col = f['col']

    flush()
    return paras


def dividir_por_marcadores(filas_seq, patrones, default_sub=None):
    """Divide una secuencia (pno, fila) en segmentos etiquetados por una lista de `(clave, regex)`."""
    grupos = []
    cur_key = default_sub
    buf = []
    for pno, f in filas_seq:
        t = f['texto']
        matched = None
        for key, pat in patrones:
            if re.search(pat, t, re.I):
                matched = key
                break
        if matched is not None:
            if buf or cur_key is not None:
                grupos.append((cur_key, buf))
            cur_key = matched
            buf = [(pno, f)]
        else:
            buf.append((pno, f))
    if buf or cur_key is not None:
        grupos.append((cur_key, buf))
    return grupos


def presentacion(doc):
    filas = [f for f in filas_pagina(doc[2]) if f['col'] == 0 and f['sz'] < 18.0]
    p1 = [f['texto'] for f in filas if f['y'] < 495]
    p2 = [f['texto'] for f in filas if f['y'] > 510]
    t1 = unir_lineas(p1)
    t2 = unir_lineas(p2)
    return f'{t1}\n\nL’ús del Programa Marc: {t2}' if t2 else t1


def parse(doc):
    bloques = [
        {'id': 1, 'titulo': 'Marc polític general', 'pagina': 4, 'intro': ''},
        {'id': 2, 'titulo': 'Propostes de treball', 'pagina': 7, 'intro': ''},
    ]

    # Intro del bloque 2 (página 7: Àrea d'Urbanisme i Serveis)
    bloques[1]['intro'] = texto_pagina_cols(doc[6], pred=lambda f: f['y'] > 540)

    secciones = []
    medidas = []

    def nueva_sec(sid, bid, tit, pno, cat=None, intro=''):
        s = {
            'id': sid,
            'bloque': bid,
            'titulo': tit,
            'pagina': pno,
            'categoria': cat or clasificar_titulo(tit),
            'subapartados': [],
            'intro': intro,
        }
        secciones.append(s)
        return s

    def add_sub(sec, tit, intro=''):
        idx = len(sec['subapartados'])
        sec['subapartados'].append({'titulo': tit, 'intro': intro})
        return idx

    def add_med(sec, sub_idx, pno, completo=None, titulo=None, texto=None):
        if completo is not None:
            m = {
                'bloque': sec['bloque'],
                'seccion': sec['id'],
                'subapartado': sub_idx,
                'pagina': pno,
                'completo': completo,
            }
        else:
            m = {
                'bloque': sec['bloque'],
                'seccion': sec['id'],
                'subapartado': sub_idx,
                'pagina': pno,
                'titulo': titulo,
                'texto': texto,
            }
        medidas.append(m)

    # ------------------------------------------------------------------
    # BLOQUE 1: MARC POLÍTIC GENERAL (pp. 4-6)
    # ------------------------------------------------------------------
    sec_esq = nueva_sec('1.1', 1, "ERC per a la gent d’esquerres", 4, 'social')
    sec_nac = nueva_sec('1.2', 1, 'ERC per a la gent nacionalista', 5, 'territorio')
    sec_rep = nueva_sec('1.3', 1, 'ERC per a la gent republicana', 6, 'democracia')

    bloques[0]['intro'] = texto_pagina_cols(doc[3], pred=lambda f: f['col'] == 0 and 125 <= f['y'] < 278)

    # Recoger filas ordenadas p. 4-6
    filas_1 = []
    for pno in (4, 5, 6):
        for f in filas_pagina(doc[pno - 1]):
            if pno == 4 and f['col'] == 0 and f['y'] < 280:
                continue
            if f['sz'] >= 18.0:
                continue
            filas_1.append((pno, f))

    # Separar por los 3 epígrafes del Marc Polític General
    grupos_1 = dividir_por_marcadores(
        filas_1,
        [
            ('esq', r'ERC per a la gent d.esquerres'),
            ('nac', r'ERC per a la gent nacionalista'),
            ('rep', r'ERC per a la gent republicana'),
        ],
    )
    mapa_sec_1 = {'esq': sec_esq, 'nac': sec_nac, 'rep': sec_rep}

    for clave, flist in grupos_1:
        sec = mapa_sec_1.get(clave)
        if not sec:
            continue
        # Quitar línea de cabecera del epígrafe y partir por puntos numerados 1-/2-/3-/4-
        cuerpo_filas = flist[1:]
        sub_pts = dividir_por_marcadores(cuerpo_filas, [('pt', r'^[1-4]\s*-')])
        for _, pt_filas in sub_pts:
            if not pt_filas:
                continue
            # El título del subapartado está en la primera línea antes del punto (a veces salta a la 2.ª línea)
            first_idx = 0
            tit_raw = re.sub(r'^[1-4]\s*-\s*', '', pt_filas[0][1]['texto'])
            if 'oberts amb la cuHura' in tit_raw and len(pt_filas) > 1 and pt_filas[1][1]['texto'].startswith('catalana'):
                tit_raw = tit_raw.replace('cuHura', 'cultura') + ' ' + pt_filas[1][1]['texto']
                first_idx = 1
            m_tit = re.match(r'^([^.]+?\.)\s*(.*)$', tit_raw)
            if m_tit:
                sub_tit = m_tit.group(1).rstrip('.')
                rest = m_tit.group(2).strip()
            else:
                m_sp = re.match(r'^(Ajuntaments oberts amb la cultura catalana)\s*(.*)$', tit_raw)
                if m_sp:
                    sub_tit = m_sp.group(1)
                    rest = m_sp.group(2).strip()
                else:
                    sub_tit = tit_raw[:60]
                    rest = ''
            sub_idx = add_sub(sec, sub_tit)
            # Reemplazar línea(s) de cabecera por el resto tras el título
            pt_body = []
            if rest:
                f0 = dict(pt_filas[first_idx][1], texto=rest)
                pt_body.append((pt_filas[first_idx][0], f0))
            pt_body.extend(pt_filas[first_idx + 1 :])
            # Unir líneas en párrafos pero mantener '*' como medidas propias
            paras = parrafos_rango(pt_body, min_gap=20.0)
            # Si son párrafos continuos sin '*' y miden corto, combinar o emitir por párrafo sustantivo
            for pno, tipo, txt in paras:
                # Omitir notas bibliográficas internas entre paréntesis
                if txt.startswith('(NOTA') or len(txt) < 35:
                    continue
                if re.match(r'^Els regidors d.ERC hem de treballar|^Són mesures positives|^L.objectiu ha de ser|^En aquest sentit|^Amb aquest', txt):
                    add_med(sec, sub_idx, pno, completo=txt)
                elif tipo == 'star':
                    add_med(sec, sub_idx, pno, completo=txt)
                else:
                    # En Marc Polític General cada párrafo tiene tesis/propuesta concreta; evitar párrafos puramente de transición
                    if txt.endswith(':') or txt.endswith('com:'):
                        continue
                    # Fusionar párrafos cortos descriptivos de apertura con el punto o emitir propuesta sustantiva
                    add_med(sec, sub_idx, pno, completo=txt)

    # ------------------------------------------------------------------
    # BLOQUE 2: PROPOSTES DE TREBALL (SECCIONES SECTORIALES)
    # ------------------------------------------------------------------

    # 2.1 URBANISME (pp. 8-13): Consideracions (p.11), Polítiques sectorials (p.12), Disciplina (pp.12-13)
    sec_urb = nueva_sec(
        '2.1',
        2,
        'Urbanisme',
        8,
        'vivienda',
        intro=(
            'L’àrea d’urbanisme té encomanades tres grans funcions: planificar l’ordenació del territori i de la ciutat, '
            'gestionar aquest creixement i mantenir la disciplina urbanística (pp. 8-10).'
        ),
    )
    # Consideracions (p. 11)
    urb_cons = [(11, f) for f in filas_pagina(doc[10]) if f['col'] == 0 and f['y'] >= 250]
    if urb_cons:
        s_idx = add_sub(sec_urb, 'Consideracions sobre el planejament i el PGOU')
        for pno, _, txt in parrafos_rango(urb_cons[1:]):
            if len(txt) >= 50:
                add_med(sec_urb, s_idx, pno, completo=txt)

    # Polítiques sectorials i SAM (p. 12 col 0)
    urb_pol = [(12, f) for f in filas_pagina(doc[11]) if f['col'] == 0 and f['y'] >= 95]
    pol_grps = dividir_por_marcadores(
        urb_pol,
        [
            ('2.1.1 Política de sòl', r'^2\.1\.1'),
            ('2.1.2 Política d’habitatge', r'^2\.1\.2'),
            ('2.1.3 Política d’equipaments', r'^2\.1\.3'),
            ('2.2 Eines de gestió: les SAM', r'^2\.2\b'),
        ],
    )
    for k, fl in pol_grps:
        if k is None:
            # Intro de 2.1
            s_idx = add_sub(sec_urb, 'Polítiques sectorials urbanístiques')
            txt = unir_lineas([x[1]['texto'] for x in fl[1:]])
            if txt:
                add_med(sec_urb, s_idx, 12, titulo='Redacció de polítiques sectorials específiques', texto=txt)
        else:
            s_idx = add_sub(sec_urb, k)
            for pno, _, txt in parrafos_rango(fl[1:]):
                if len(txt) >= 40:
                    add_med(sec_urb, s_idx, pno, completo=txt)

    # Disciplina urbanística (p. 12 col 1 + p. 13 col 0 y 1 arriba)
    urb_disc = (
        [(12, f) for f in filas_pagina(doc[11]) if f['col'] == 1 and f['y'] >= 350]
        + [(13, f) for f in filas_pagina(doc[12]) if f['col'] == 0]
        + [(13, f) for f in filas_pagina(doc[12]) if f['col'] == 1 and f['y'] < 515]
    )
    disc_grps = dividir_por_marcadores(
        urb_disc,
        [
            ('3.a Serveis municipals d’inspecció', r'^3\.a\.'),
            ('3.b Recerca de l’efectivitat', r'^3\.b\.'),
            ('3.c Urbanitzacions il·legals', r'^3\.c\.'),
            ('3.d Obres sense llicència o amb llicència il·legal', r'^3\.d\.'),
            ('Zones verdes i revisió d’actes', r'^·?Obres|^REVISI'),
        ],
    )
    for k, fl in disc_grps:
        if k is None:
            continue
        s_idx = add_sub(sec_urb, k)
        # Quitar línea(s) de cabecera
        body_start = 1
        if len(fl) > 1 and fl[1][1]['sz'] >= 11.5:
            body_start = 2
        for pno, _, txt in parrafos_rango(fl[body_start:]):
            if len(txt) >= 40 and not txt.endswith(':'):
                add_med(sec_urb, s_idx, pno, completo=txt)

    # 2.2 SERVEIS (pp. 14-18)
    sec_srv = nueva_sec(
        '2.2',
        2,
        'Serveis',
        14,
        'infraestructuras',
        intro=texto_pagina_cols(doc[13], pred=lambda f: f['y'] >= 145 and f['y'] < 625 and not (f['col'] == 0 and f['y'] > 620)),
    )
    srv_filas = (
        [(14, f) for f in filas_pagina(doc[13]) if (f['col'] == 0 and f['y'] >= 625) or (f['col'] == 1 and f['y'] >= 145)]
        + [(pno, f) for pno in (15, 16, 17) for f in filas_pagina(doc[pno - 1])]
        + [(18, f) for f in filas_pagina(doc[17]) if f['y'] < 200]
    )
    # Quitar 'AREA D'ECONOMIA i HISENDA' que empieza a y~223 en p. 18 (ya filtrado por y<200)
    srv_grps = dividir_por_marcadores(
        srv_filas,
        [
            ('1. El cicle de l’aigua', r'^1\.\s+El cicle'),
            ('2. Transport urbà de passatgers', r'^2\.\s+El Transport'),
            ('3. Enllumenat públic', r'^3\.\s+Enllumenat'),
            ('4. Escorxador', r'^4\.\s+Escorxador'),
            ('5. Neteja, recollida i tractament de residus', r'^5\.\s+Neteja'),
            ('6. Cementiri', r'^6\.\s+Cementiri'),
            ('7. Pavimentació, via pública, parcs i jardins', r'^7\.\s+La pavimentaci'),
            ('8. Servei d’aparcaments de pagament', r'^8\.\s+Servei d.aparcaments'),
        ],
    )
    for k, fl in srv_grps:
        if k is None:
            continue
        s_idx = add_sub(sec_srv, k)
        # Mantener párrafos prescriptivos / propositivos (cal, convé, és aconsellable, ERC, s'ha de, potenciar, obligat, etc.) y bullets '*'
        body = [x for x in fl[1:] if not (x[1]['sz'] >= 11.5 and x[1]['y'] < 450 and x[0] in (16, 17))]
        for pno, tipo, txt in parrafos_rango(body, min_gap=16.0):
            if len(txt) < 35 or txt.endswith(':'):
                continue
            if tipo == 'para' and txt.endswith(':'):
                continue
            # Filtrar cabeceras sueltas sin cuerpo o enunciados incompletos menores
            if len(txt) < 30:
                continue
            add_med(sec_srv, s_idx, pno, completo=txt)

    # 2.3 ECONOMIA I HISENDA (pp. 18-30) -> V. Bases per una política econòmica municipal (pp. 29-30)
    sec_eco = nueva_sec(
        '2.3',
        2,
        'Economia i Hisenda',
        18,
        'fiscalidad',
        intro=(
            'Els apartats I-IV (pp. 18-29) detallen el marc jurídic, el pressupost municipal, els recursos de les hisendes locals, '
            'la comptabilitat, la tresoreria i la fiscalització. L’apartat V recull les bases d’una política econòmica municipal d’Esquerra.'
        ),
    )
    eco_filas = (
        [(29, f) for f in filas_pagina(doc[28]) if f['col'] == 1 and f['y'] >= 575]
        + [(30, f) for f in filas_pagina(doc[29])]
    )
    eco_grps = dividir_por_marcadores(
        eco_filas,
        [
            ('1. Política municipal macroeconòmica', r'^1\.\s+Pol.*macroecon'),
            ('2. Política econòmica municipal microeconòmica', r'^Pol[íil]tica\s*$|^Pol.*microecon'),
        ],
    )
    for k, fl in eco_grps:
        if k is None:
            continue
        s_idx = add_sub(sec_eco, k)
        for pno, tipo, txt in parrafos_rango(fl[1:], min_gap=18.0):
            if tipo == 'star':
                add_med(sec_eco, s_idx, pno, completo=txt)

    # 2.4 CULTURA (pp. 31-34)
    sec_cul = nueva_sec(
        '2.4',
        2,
        'Cultura',
        31,
        'identidad',
        intro=texto_pagina_cols(doc[30], pred=lambda f: f['col'] == 0 and f['y'] >= 145 and f['y'] < 405),
    )
    cul_filas = (
        [(33, f) for f in filas_pagina(doc[32]) if (f['col'] == 0 and f['y'] >= 285) or (f['col'] == 1 and f['y'] >= 260)]
        + [(34, f) for f in filas_pagina(doc[33]) if f['y'] < 250]
    )
    cul_grps = dividir_por_marcadores(
        cul_filas,
        [
            ('Macro-àrea i participació', r'^MAC\s*RO-ÀREA'),
            ('Animació sòcio-cultural', r'^ANIMACIÓ'),
            ('Coordinació societat civil-administració', r'^COORDINACIÓ'),
            ('Idees concretes d’actuació', r'^IDEES CONCRETES'),
        ],
    )
    for k, fl in cul_grps:
        if k is None:
            continue
        s_idx = add_sub(sec_cul, k)
        # Limpiar subcabeceras en mayúsculas en el primer grupo
        skip_n = 2 if k == 'Coordinació societat civil-administració' else 1
        for pno, tipo, txt in parrafos_rango(fl[skip_n:], min_gap=14.0):
            if txt in ('PARTICIPACIÓ.', 'PARTICIPACIÓ') or len(txt) < 35:
                continue
            if tipo == 'num' or re.search(r'(?:impulsar|potenciar|creació|cal|es farà|des d.ERC)', txt, re.I):
                add_med(sec_cul, s_idx, pno, completo=re.sub(r'^\d+\s*--?\s*', '', txt))

    # 2.5 SEGURETAT CIUTADANA I POLICIA LOCAL (pp. 34-36) -> Proposta d'ERC (pp. 35-36)
    sec_seg = nueva_sec(
        '2.5',
        2,
        'Seguretat ciutadana i policia local',
        34,
        'seguridad',
        intro=(
            'Anàlisi de les competències municipals i autonòmiques i de l’estat dels cossos policials (pp. 34-35), '
            'seguit de la proposta d’ERC per a un nou model policial.'
        ),
    )
    seg_filas = (
        [(35, f) for f in filas_pagina(doc[34]) if f['col'] == 1 and f['y'] >= 515]
        + [(36, f) for f in filas_pagina(doc[35]) if f['col'] == 0 and f['y'] < 200]
    )
    seg_grps = dividir_por_marcadores(
        seg_filas,
        [
            ('1. Un nou model policial', r'^1\s+Un Nou Model|Un Nou Model Policial'),
            ('2. Una policia demòcrata al servei del poble', r'^2\s+Una policia demòcrata'),
            ('3. Una policia preparada i moderna', r'^3,?\s+Una policia preparada'),
            ('4. Una policia rural o comarcal', r'^4\s+Una policia rural'),
        ],
    )
    for k, fl in seg_grps:
        if k is None:
            continue
        s_idx = add_sub(sec_seg, k)
        for pno, _, txt in parrafos_rango(fl[1:], min_gap=16.0):
            if len(txt) >= 50:
                add_med(sec_seg, s_idx, pno, completo=txt)

    # 2.6 SERVEIS SOCIALS (pp. 36-39) -> La política social municipal d'ERC (pp. 38-39)
    sec_soc = nueva_sec(
        '2.6',
        2,
        'Serveis socials',
        36,
        'social',
        intro='Marc conceptual i jurídic dels serveis socials a Catalunya (Llei 26/85) i principis d’actuació d’ERC (pp. 36-38).',
    )
    soc_filas = (
        [(38, f) for f in filas_pagina(doc[37]) if (f['col'] == 0 and f['y'] >= 220) or (f['col'] == 1)]
        + [(39, f) for f in filas_pagina(doc[38]) if f['col'] == 0 and f['y'] < 160]
    )
    soc_grps = dividir_por_marcadores(
        soc_filas,
        [
            ('Principis de la política social municipal', r'^Els principia|^1-Conèjxer'),
            ('Estructura dels serveis socials', r'^Com estructurar'),
        ],
    )
    for k, fl in soc_grps:
        if k is None:
            s_idx = add_sub(sec_soc, 'Principis de la política social municipal')
            items = fl
        else:
            s_idx = add_sub(sec_soc, k)
            items = fl[1:]
        sub_pts = dividir_por_marcadores(
            items,
            [('it', r'^(?:[1-5]\s*-|[~a-d]\s*-|trServeis|e-Centres|d-Qentres)')],
        )
        for _, pfl in sub_pts:
            if not pfl:
                continue
            txt = unir_limpio([x[1]['texto'] for x in pfl])
            txt = re.sub(r'^(?:[1-5]|[~a-d])\s*-\s*', '', txt)
            txt = re.sub(r'^(?:tr|e-|d-)([A-Z])', r'\1', txt)
            if len(txt) >= 40 and not txt.startswith('Segons la llei'):
                add_med(sec_soc, s_idx, pfl[0][0], completo=txt)

    # 2.7 JOVENTUT I MUNICIPALISME (pp. 39-45) -> 4.2 Programa Marc de Política Juvenil (pp. 44-45)
    sec_jov = nueva_sec(
        '2.7',
        2,
        'Joventut i municipalisme',
        39,
        'familia',
        intro='Anàlisi del paper del regidor de Joventut i de les unitats administratives juvenils (pp. 39-44), seguit del Programa Marc de Política Juvenil 1991.',
    )
    jov_filas = (
        [(44, f) for f in filas_pagina(doc[43]) if f['col'] == 1 and f['y'] >= 145]
        + [(45, f) for f in filas_pagina(doc[44]) if f['y'] < 540]
    )
    jov_grps = dividir_por_marcadores(
        jov_filas,
        [
            ('Associacionisme', r'^Associacionisme$'),
            ('Ocupació', r'^Ocupació$'),
            ('Ensenyament', r'^Ensenyament$'),
            ('Serveis', r'^Servei[sa]$'),
            ('Salut, qualitat de vida i benestar social', r'^Salu[t1],?\s+Qual'),
        ],
    )
    for k, fl in jov_grps:
        if k is None:
            continue
        s_idx = add_sub(sec_jov, k)
        items = dividir_por_marcadores(fl[1:], [('num', r'^(?:\d+|s|e|1D)-')])
        for _, pfl in items:
            if not pfl:
                continue
            txt = unir_limpio([x[1]['texto'] for x in pfl])
            txt = re.sub(r'^(?:\d+|s|e|1D)\s*-\s*', '', txt)
            if len(txt) >= 25:
                add_med(sec_jov, s_idx, pfl[0][0], completo=txt)

    # 2.8 ESPORTS (pp. 45-47)
    sec_esp = nueva_sec(
        '2.8',
        2,
        'Esports',
        45,
        'identidad',
        intro=texto_pagina_cols(doc[44], pred=lambda f: f['col'] == 0 and f['y'] >= 615) + ' ' + texto_pagina_cols(doc[45], pred=lambda f: f['col'] == 0 and f['y'] < 220),
    )
    esp_filas = (
        [(46, f) for f in filas_pagina(doc[45]) if (f['col'] == 0 and f['y'] >= 230) or f['col'] == 1]
        + [(47, f) for f in filas_pagina(doc[46]) if f['y'] < 210]
    )
    s_esp = add_sub(sec_esp, 'Coordinadora comarcal i objectius esportius')
    for pno, tipo, txt in parrafos_rango(esp_filas, min_gap=15.0):
        if len(txt) < 35 or txt.startswith('OBJECTIU'):
            continue
        if tipo in ('guion',) or re.search(r'(?:Creació|Cal|Coordinador|suport|50%|esport|instal·lac)', txt, re.I):
            add_med(sec_esp, s_esp, pno, completo=txt)

    # 2.9 MEDI AMBIENT (pp. 47-48)
    sec_amb = nueva_sec(
        '2.9',
        2,
        'Medi ambient',
        47,
        'energia',
        intro=texto_pagina_cols(doc[46], pred=lambda f: f['y'] >= 270),
    )
    amb_filas = [(48, f) for f in filas_pagina(doc[47]) if f['y'] >= 195]
    amb_grps = dividir_por_marcadores(
        amb_filas,
        [
            ('Política ambiental municipal', r'^Política ambiental'),
            ('Tractament d’aigües', r'^Tractament d.aigües'),
            ('Contaminació atmosfèrica', r'^Contaminació atmosfèrica'),
            ('Ordenances municipals i sorolls', r'^les ordenances municipals|^Control de sorolls'),
        ],
    )
    for k, fl in amb_grps:
        if k is None:
            continue
        s_idx = add_sub(sec_amb, k)
        for pno, _, txt in parrafos_rango(fl[1:], min_gap=16.0):
            if len(txt) >= 50 and re.search(r'(?:ha d|han d|convé|política|competències|assenyalaran|ordenances|cal )', txt, re.I):
                add_med(sec_amb, s_idx, pno, completo=txt)

    # 2.10 POLÍTICA LINGÜÍSTICA MUNICIPAL (pp. 49-51)
    sec_lin = nueva_sec(
        '2.10',
        2,
        'Política lingüística municipal',
        49,
        'identidad',
        intro=texto_pagina_cols(doc[48], pred=lambda f: f['col'] == 0 and 300 <= f['y'] < 535),
    )
    lin_filas = (
        [(49, f) for f in filas_pagina(doc[48]) if (f['col'] == 0 and f['y'] >= 535) or (f['col'] == 1 and f['y'] >= 290)]
        + [(50, f) for f in filas_pagina(doc[49])]
        + [(51, f) for f in filas_pagina(doc[50]) if f['y'] < 350]
    )
    lin_grps = dividir_por_marcadores(
        lin_filas,
        [
            ('1. Adaptació i convicció de l’actuació política', r'^1-Vartables'),
            ('2. Organisme específic de normalització', r'^2-0rganisme'),
            ('3. Coneixement de la realitat sociolingüística', r'^3-Conelxement'),
            ('4. El regidor de Normalització Lingüística', r'^4-La figura'),
            ('5. Política globalitzadora', r'^[s5]-Política globalitzadora'),
            ('6. Normalització lingüística interior i exterior', r'^[&6]-Normalització'),
            ('7. Projecte lingüístic nacional dels municipis', r'^7-EI projecte'),
            ('8. Integració lingüística local i nacional', r'^8-lntegració'),
        ],
    )
    for k, fl in lin_grps:
        if k is None:
            continue
        s_idx = add_sub(sec_lin, k)
        # Quitar líneas de cabecera del bloque
        body = [x for x in fl[1:] if x[1]['sz'] < 11.7 or x[1]['texto'].startswith(('6.1', '6.2', '-'))]
        for pno, tipo, txt in parrafos_rango(body, min_gap=15.0):
            if len(txt) < 25 or re.match(r'^6\.[12]\s', txt):
                continue
            add_med(sec_lin, s_idx, pno, completo=re.sub(r'^(?:\d+-|[a-z]-)\s*', '', txt))

    # 2.11 SANITAT (pp. 51-56)
    sec_san = nueva_sec(
        '2.11',
        2,
        'Sanitat',
        51,
        'sanidad',
        intro=texto_pagina_cols(doc[50], pred=lambda f: f['y'] >= 610) + '\n\n' + texto_pagina_cols(doc[51], pred=lambda f: f['col'] == 0 and f['y'] < 135),
    )
    san_filas = (
        [(52, f) for f in filas_pagina(doc[51]) if (f['col'] == 0 and f['y'] >= 135) or f['col'] == 1]
        + [(pno, f) for pno in (53, 54, 55, 56) for f in filas_pagina(doc[pno - 1])]
    )
    san_grps = dividir_por_marcadores(
        san_filas,
        [
            ('1. Planificació i gestió dels serveis sanitaris', r'^1\.\s+PLANIFICACIÓ'),
            ('2. Medi ambient i salut', r'^2\.\s+MEDI AMBIENT'),
            ('3. Promoció de la salut i educació sanitària', r'^3\.\s+PROMOCIÓ'),
        ],
    )
    for k, fl in san_grps:
        if k is None:
            continue
        s_idx = add_sub(sec_san, k)
        for pno, tipo, txt in parrafos_rango(fl[1:], min_gap=15.0):
            if re.match(r'^(?:1\.[123]|2\.[123]|3\.[123])\.?\s+[A-ZÀ-Ú]', txt) and len(txt) < 65:
                continue
            if txt in ('EDUCACIÓ SANITÀRIA', 'Control de proveïment d’aigües Higiene alimentària') and len(txt) < 55:
                pass
            if len(txt) < 25 or (txt.startswith(('2.1.', '2.2.', '2.3.', '3.1.', '3.2.', '3.3.', 'EDUCACIÓ SANITÀRIA')) and len(txt) < 55):
                continue
            txt_clean = re.sub(r'^(?:\d+\.\s*\d+\.\s*\d+\.?|\d+[rtèn]\.|[a-k]\s*-)\s*', '', txt)
            if len(txt_clean) >= 22 and not re.match(r'^(?:1\.[123]|2\.[123]|3\.[123])\.?\s+', txt_clean):
                add_med(sec_san, s_idx, pno, completo=txt_clean)

    return bloques, secciones, medidas


CFG = {
    'id': 'erc',
    'partido': 'Esquerra Republicana de Catalunya',
    'siglas': 'ERC',
    'comunidad': 'Cataluña',
    'color': '#ffb232',
    'claro': '#ffefc7',
    'programa': 'Programa Marc. Eleccions Municipals 1991',
    'subtitulo': 'Programa marc d’Esquerra Republicana de Catalunya per a les eleccions municipals del 26 de maig de 1991',
    'elecciones': 'Elecciones municipales · 26 de mayo de 1991',
    'pdf': '/programas/erc-municipales-1991.pdf',
    'fuente': 'https://wayback.padicat.cat/wayback/20140513180852id_/http://www.esquerra.cat/partit/programes/m1991_programa.pdf',
    'paginas': 56,
    'fecha': '1991-05-01',
    'unidad': 'propuesta',
    'unidades': 'propuestas',
    'presentacion_titulo': 'Presentació',
    'presentacion': presentacion,
    'observaciones': [
        'Digitalització de la Biblioteca Fundació Josep Irla arxivada a PADICAT (56 pàgines, en català, amb capa de text OCR que pot contenir errates menors de reconeixement).',
        'Recull les propostes del Marc Polític General i les recomanacions, propostes i objectius programàtics de les àrees sectorials (Urbanisme, Serveis, Economia i Hisenda, Cultura, Seguretat, Serveis Socials, Joventut, Esports, Medi Ambient, Política Lingüística i Sanitat).',
    ],
    'cifras': [
        {
            'valor': '0,5 %',
            'unidad': 'del pressupost municipal',
            'texto': 'Generalitzar les aportacions municipals al Tercer Món fins al 0,5 % del pressupost municipal',
            'contexto': "L'objectiu ha de ser el 0.5% del total del pressupost municipal",
        },
        {
            'valor': '50/25/25',
            'unidad': 'repartiment de recursos',
            'texto': 'Avançar cap a un repartiment federal dels ingressos públics del 50/25/25 i evolucionar cap al 33/33/33',
            'contexto': 'distribució típica dels estats federals 50/25/25',
        },
        {
            'valor': '25 %',
            'unidad': 'retenció d’interessos',
            'texto': 'Abolir la retenció del 25 % dels interessos bancaris dels comptes municipals per l’Estat',
            'contexto': 'retenció del 25 % del interessos bancaris dels comptes municipals',
        },
        {
            'valor': '50 %',
            'unidad': 'del cost esportiu',
            'texto': 'Aportació pressupostària del 50 % per part dels municipis a les coordinadores comarcals d’esports',
            'contexto': "Aportació pressupostària d'un 50% del cost",
        },
    ],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
    'excepciones': {},
}


if __name__ == '__main__':
    ejecutar_programa(CFG, parse)
