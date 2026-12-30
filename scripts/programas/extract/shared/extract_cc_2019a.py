"""Extrae el programa de Coalición Canaria-PNC para las elecciones generales del 28 de abril de 2019 (58 páginas).

Estructura del PDF:
- Páginas 1 a 4: portada e índice.
- Páginas 5 a 15: «MANIFIESTO: Canarias se la juega el 28 de abril. 50 razones para luchar por Canarias» (resumen inicial).
- Páginas 17 a 20: «1.- INTRODUCCIÓN» -> `presentacion`.
- Páginas 21 a 57: capítulos «2.-» a «15.-» (14 bloques temáticos) con secciones «2.1.-» a «15.1.-»:
  * Se omite «8.1.- BALANCE» (balance de la legislatura).
  * En «2.1.-» (Nuevo Estatuto y Nuevo REF), los apartados 1.- a 4.- resumen la Ley 8/2018 aprobada y pasan a `intro`;
    las viñetas posteriores («consignación ANUAL en los PGE» y «Comisión Canarias-Estado») se recogen como propuestas.
  * Las secciones con viñetas «•» o listas numeradas («2.2.-», «10.2.-») recogen cada ítem como propuesta; los párrafos
    previos pasan a `intro`.
  * Las secciones en prosa sin viñetas («2.3.-», «3.1.-», «3.2.-», «7.2.-», «8.3.-», «10.3.-», «12.1.-», «13.1.-», «13.2.-»)
    recogen sus párrafos propositivos por orden de aparición, igual que en el programa de CC de 2015.

Uso: python scripts/programas/extract_cc_2019a.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
import fitz  # noqa: E402
from prog_lib import COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias, frase_con, limpiar, titulo_y_texto, unir  # noqa: E402

CATEGORIA_BLOQUE = {
    1: 'territorio',
    2: 'democracia',
    3: 'empleo',
    4: 'educacion',
    5: 'social',
    6: 'social',
    7: 'social',
    8: 'identidad',
    9: 'innovacion',
    10: 'infraestructuras',
    11: 'energia',
    12: 'exterior',
    13: 'inmigracion',
    14: 'justicia',
}

CATEGORIA_SECCION = {
    '1.1': 'territorio',
    '1.2': 'territorio',
    '1.3': 'territorio',
    '2.1': 'democracia',
    '2.2': 'exterior',
    '3.1': 'empleo',
    '4.1': 'educacion',
    '5.1': 'social',
    '6.1': 'social',
    '6.2': 'justicia',
    '7.1': 'seguridad',
    '7.2': 'social',
    '8.1': 'identidad',
    '9.1': 'innovacion',
    '9.2': 'innovacion',
    '9.3': 'rural',
    '9.4': 'innovacion',
    '9.5': 'fiscalidad',
    '10.1': 'infraestructuras',
    '11.1': 'energia',
    '12.1': 'exterior',
    '12.2': 'exterior',
    '13.1': 'inmigracion',
    '14.1': 'justicia',
}

# Secciones con viñetas (•) o numeradas (1., 2., ...); las restantes van en prosa.
SECCIONES_NUMERADAS = {'2.2', '10.2'}

CIFRAS = [
    {'valor': '800 M€', 'unidad': 'al año', 'texto': 'déficit anual de financiación autonómica que denuncia para Canarias',
     'contexto': '800 millones de euros menos'},
    {'valor': '42 M€', 'unidad': 'al año', 'texto': 'dotación para el convenio del Plan Especial de Infraestructura Educativa',
     'contexto': 'dotado con 42 millones de euros anuales'},
    {'valor': '50 %', 'unidad': 'cofinanciación estatal', 'texto': 'aportación mínima del Estado al Plan de Infraestructuras Turísticas (PITCAM)',
     'contexto': 'cofinanciar, al menos al 50%'},
    {'valor': '100 %', 'unidad': 'en mercancías y POSEI', 'texto': 'bonificación del transporte de mercancías y aportación nacional al POSEI adicional',
     'contexto': '100% de la aportación nacional'},
    {'valor': '4.500 L', 'unidad': 'de capacidad', 'texto': 'helicóptero Kamov permanente en Canarias contra incendios',
     'contexto': 'capacidad de carga de 4.500 litros'},
]

PLAZOS = [
    {'plazo': 'Anual', 'texto': 'Consignación anual en los PGE para el POSEI adicional',
     'prueba': 'una dotación suficiente para garantizar el 100% de la aportación nacional'},
]

DEROGA = {}


def limpiar_titulo(texto, prefijo_re):
    t = re.sub(prefijo_re, '', texto).strip().rstrip('.')
    if t.isupper():
        return t[:1].upper() + t[1:].lower()
    return t[:1].upper() + t[1:]


def lineas_pag(pagina):
    filas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = sorted(l['spans'], key=lambda s: s['bbox'][0])
            txt = ''.join(s['text'] for s in spans).strip()
            if not txt:
                continue
            s0 = spans[0]
            if l['bbox'][1] < 65 or l['bbox'][1] > 790:
                continue
            if txt == 'PROGRAMA ELECTORAL' or 'LuchamosporCanarias' in txt:
                continue
            filas.append({
                'x': l['bbox'][0], 'y': l['bbox'][1],
                'fuente': s0['font'], 'tamano': round(s0['size'], 1),
                'color': s0['color'], 'texto': txt,
            })
    filas.sort(key=lambda r: (r['y'], r['x']))
    bandas = []
    for r in filas:
        if bandas and abs(r['y'] - bandas[-1][0]['y']) < 4.0:
            bandas[-1].append(r)
        else:
            bandas.append([r])
    out = []
    for b_filas in bandas:
        b_filas.sort(key=lambda r: r['x'])
        out.extend(b_filas)
    return out


def presentacion(doc):
    piezas = []
    for pno in range(17, 21):
        for f in lineas_pag(doc[pno - 1]):
            if f['tamano'] == 18.0 and f['texto'].startswith('1.-'):
                continue
            if f['tamano'] == 10.0:
                piezas.append(f['texto'])
    return unir(piezas)


def parse(doc):
    bloques = []
    secciones = []
    medidas = []

    bloque_actual = None
    sec_actual = None
    sec_raw_id = None
    actual = None
    en_cuerpo = False
    intro_buf = []
    en_21_demandas = False
    ignorar_sec = False
    cap_en_curso = None
    sec_en_curso = None
    ultimo_y = None
    ultima_pag = None

    def flush_intro():
        nonlocal intro_buf
        if intro_buf and sec_actual is not None:
            txt = unir(intro_buf)
            if txt:
                sec_actual['intro'] = (sec_actual['intro'] + '\n\n' + txt).strip() if sec_actual['intro'] else txt
        intro_buf = []

    def cerrar_medida():
        nonlocal actual
        if actual is not None:
            txt = unir(actual['piezas'])
            if txt:
                medidas.append({
                    'bloque': actual['bloque'], 'seccion': actual['seccion'],
                    'pagina': actual['pagina'], 'texto_completo': txt,
                })
            actual = None

    for pno in range(21, 58):
        for f in lineas_pag(doc[pno - 1]):
            t = limpiar(re.sub(r'[\x00-\x1f\x7f]', ' ', f['texto']))
            if not t:
                continue

            # Capítulo principal («2.- LUCHAMOS POR...» en DIN-Light 18 pt)
            if f['tamano'] == 18.0 and 'Light' in f['fuente']:
                m_cap = re.match(r'^(\d+)\.-\s*(.+)$', t)
                if m_cap:
                    cerrar_medida()
                    flush_intro()
                    bid = len(bloques) + 1
                    tit = limpiar_titulo(t, r'^\d+\.-\s*')
                    bloque_actual = {'id': bid, 'titulo': tit, 'lema': '', 'cita': '', 'intro': '', 'pagina': pno, '_raw': t}
                    bloques.append(bloque_actual)
                    cap_en_curso = pno
                    sec_actual = None
                    ignorar_sec = False
                    en_21_demandas = False
                    continue
                elif cap_en_curso == pno and bloque_actual is not None:
                    bloque_actual['_raw'] += ' ' + t
                    bloque_actual['titulo'] = limpiar_titulo(bloque_actual['_raw'], r'^\d+\.-\s*')
                    continue
            cap_en_curso = None

            # Sección («2.1.- ...», «8.3. ...» en DIN 12 pt)
            if f['fuente'] == 'DIN' and f['tamano'] == 12.0:
                m_sec = re.match(r'^(\d+\.\d+)\.?\s*-?\s*(.+)$', t)
                if m_sec:
                    cerrar_medida()
                    flush_intro()
                    sec_raw_id = m_sec.group(1)
                    if sec_raw_id == '8.1':  # 8.1.- BALANCE
                        ignorar_sec = True
                        sec_actual = None
                        continue
                    ignorar_sec = False
                    ord_s = sum(1 for s in secciones if s['bloque'] == bloque_actual['id']) + 1
                    tit = limpiar_titulo(t, r'^\d+\.\d+\.?\s*-?\s*')
                    sec_actual = {
                        'id': f"{bloque_actual['id']}.{ord_s}", 'bloque': bloque_actual['id'],
                        'titulo': tit, 'tituloFrase': tit, 'intro': '', 'pagina': pno,
                        'subapartados': [], '_raw': t, '_tiene_items': False,
                    }
                    secciones.append(sec_actual)
                    sec_en_curso = pno
                    en_21_demandas = False
                    ultimo_y = None
                    continue
                elif sec_en_curso == pno and sec_actual is not None and not ignorar_sec:
                    sec_actual['_raw'] += ' ' + t
                    tit = limpiar_titulo(sec_actual['_raw'], r'^\d+\.\d+\.?\s*-?\s*')
                    sec_actual['titulo'] = tit
                    sec_actual['tituloFrase'] = tit
                    continue
            sec_en_curso = None

            if ignorar_sec or sec_actual is None:
                continue

            # Caso especial 2.1: recoger propuestas desde «consignación ANUAL en los Presupuestos»
            if sec_raw_id == '2.1':
                if not en_21_demandas:
                    if 'consignación ANUAL en los Presupuestos' in t:
                        en_21_demandas = True
                        flush_intro()
                    else:
                        intro_buf.append(t)
                        continue
                if t == '•' or t.startswith('•'):
                    cerrar_medida()
                    resto = t.lstrip('•').strip()
                    actual = {'bloque': sec_actual['bloque'], 'seccion': sec_actual['id'], 'pagina': pno, 'piezas': [resto] if resto else []}
                    sec_actual['_tiene_items'] = True
                elif t.startswith('Estos nuevos compromisos'):
                    cerrar_medida()
                elif actual is not None:
                    actual['piezas'].append(t)
                continue

            # Secciones con lista numerada (2.2 y 10.2)
            if sec_raw_id in SECCIONES_NUMERADAS:
                m_num = re.match(r'^(\d+)\.\s+(.+)$', t)
                if m_num and 'Black' in f['fuente'] and f['x'] < 80:
                    flush_intro()
                    cerrar_medida()
                    sec_actual['_tiene_items'] = True
                    actual = {'bloque': sec_actual['bloque'], 'seccion': sec_actual['id'], 'pagina': pno, 'piezas': [m_num.group(2)]}
                    continue
                if actual is not None:
                    if re.match(r'^[a-j]\.\s*$', t):
                        continue
                    if re.match(r'^[a-j]\.\s+\S', t):
                        actual['piezas'].append('– ' + t)
                    else:
                        actual['piezas'].append(t)
                else:
                    intro_buf.append(t)
                continue

            # Viñetas •
            if t == '•' or t.startswith('•'):
                flush_intro()
                cerrar_medida()
                sec_actual['_tiene_items'] = True
                resto = t.lstrip('•').strip()
                actual = {'bloque': sec_actual['bloque'], 'seccion': sec_actual['id'], 'pagina': pno, 'piezas': [resto] if resto else []}
                ultimo_y, ultima_pag = f['y'], pno
                continue

            # Si la sección ya tiene viñetas abiertas, continuar viñeta o cerrar ante párrafo narrativo final
            if sec_actual['_tiene_items']:
                if actual is not None and f['x'] >= 115:
                    actual['piezas'].append(t)
                else:
                    cerrar_medida()
                continue

            # Sección sin viñetas (todavía): podría ser intro antes de viñetas o sección íntegramente en prosa.
            # Guardamos en `intro_buf` con metadatos de párrafo para decidir al cerrar la sección si fue prosa.
            hueco = (f['y'] - ultimo_y) if (ultimo_y is not None and ultima_pag == pno) else 99
            if not intro_buf or isinstance(intro_buf[-1], str):
                pass
            intro_buf.append((pno, f['y'], hueco, f['fuente'], t))
            ultimo_y, ultima_pag = f['y'], pno

    # Nota: en las secciones sin viñetas (2.3, 3.1, 3.2, 7.2, 8.3, 10.3, 12.1, 13.1, 13.2), `intro_buf` contiene tuplas.
    cerrar_medida()
    return bloques, secciones, medidas


def parse_completo(doc):
    # Reemplazar manejo uniforme por secciones para distinguir secciones con viñetas de secciones en prosa
    bloques = []
    secciones = []
    medidas = []

    bloque_actual = None
    sec_actual = None
    sec_raw_id = None
    ignorar_sec = False
    cap_en_curso = None
    sec_en_curso = None
    filas_por_sec = []  # lista de (sec_dict, raw_id, [filas])

    for pno in range(21, 58):
        for f in lineas_pag(doc[pno - 1]):
            t = limpiar(re.sub(r'[\x00-\x1f\x7f]', ' ', f['texto']))
            if not t:
                continue

            if f['tamano'] == 18.0 and 'Light' in f['fuente']:
                m_cap = re.match(r'^(\d+)\.-\s*(.+)$', t)
                if m_cap:
                    bid = len(bloques) + 1
                    tit = limpiar_titulo(t, r'^\d+\.-\s*')
                    bloque_actual = {'id': bid, 'titulo': tit, 'lema': '', 'cita': '', 'intro': '', 'pagina': pno, '_raw': t}
                    bloques.append(bloque_actual)
                    cap_en_curso = pno
                    sec_actual = None
                    ignorar_sec = False
                    continue
                elif cap_en_curso == pno and bloque_actual is not None:
                    bloque_actual['_raw'] += ' ' + t
                    bloque_actual['titulo'] = limpiar_titulo(bloque_actual['_raw'], r'^\d+\.-\s*')
                    continue
            cap_en_curso = None

            if f['fuente'] == 'DIN' and f['tamano'] == 12.0:
                m_sec = re.match(r'^(\d+\.\d+)\.?\s*-?\s*(.+)$', t)
                if m_sec:
                    sec_raw_id = m_sec.group(1)
                    if sec_raw_id == '8.1':
                        ignorar_sec = True
                        sec_actual = None
                        continue
                    ignorar_sec = False
                    ord_s = sum(1 for s in secciones if s['bloque'] == bloque_actual['id']) + 1
                    tit = limpiar_titulo(t, r'^\d+\.\d+\.?\s*-?\s*')
                    sec_actual = {
                        'id': f"{bloque_actual['id']}.{ord_s}", 'bloque': bloque_actual['id'],
                        'titulo': tit, 'tituloFrase': tit, 'intro': '', 'pagina': pno,
                        'subapartados': [], '_raw': t,
                    }
                    secciones.append(sec_actual)
                    filas_por_sec.append((sec_actual, sec_raw_id, []))
                    sec_en_curso = pno
                    continue
                elif sec_en_curso == pno and sec_actual is not None and not ignorar_sec:
                    sec_actual['_raw'] += ' ' + t
                    tit = limpiar_titulo(sec_actual['_raw'], r'^\d+\.\d+\.?\s*-?\s*')
                    sec_actual['titulo'] = tit
                    sec_actual['tituloFrase'] = tit
                    continue
            sec_en_curso = None

            if ignorar_sec or sec_actual is None:
                continue
            filas_por_sec[-1][2].append({**f, 'texto': t, 'pagina': pno})

    for b in bloques:
        b.pop('_raw', None)
    for s in secciones:
        s.pop('_raw', None)

    for sec, raw_id, filas in filas_por_sec:
        if raw_id == '2.1':
            en_dem = False
            intro_l = []
            act = None
            for f in filas:
                t = f['texto']
                if not en_dem:
                    if 'consignación ANUAL en los Presupuestos' in t:
                        en_dem = True
                    else:
                        intro_l.append(t)
                    continue
                if t == '•' or t.startswith('•'):
                    if act:
                        medidas.append({'bloque': sec['bloque'], 'seccion': sec['id'], 'pagina': act['p'], 'txt': unir(act['l'])})
                    resto = t.lstrip('•').strip()
                    act = {'p': f['pagina'], 'l': [resto] if resto else []}
                elif t.startswith('Estos nuevos compromisos'):
                    if act:
                        medidas.append({'bloque': sec['bloque'], 'seccion': sec['id'], 'pagina': act['p'], 'txt': unir(act['l'])})
                        act = None
                elif act is not None and f['x'] >= 115:
                    act['l'].append(t)
            if act:
                medidas.append({'bloque': sec['bloque'], 'seccion': sec['id'], 'pagina': act['p'], 'txt': unir(act['l'])})
            sec['intro'] = unir(intro_l)
            continue

        if raw_id in SECCIONES_NUMERADAS:
            intro_l = []
            act = None
            for f in filas:
                t = f['texto']
                m_num = re.match(r'^(\d+)\.\s+(.+)$', t)
                if m_num and 'Black' in f['fuente'] and f['x'] < 80:
                    if act:
                        medidas.append({'bloque': sec['bloque'], 'seccion': sec['id'], 'pagina': act['p'], 'txt': unir(act['l'])})
                    act = {'p': f['pagina'], 'l': [m_num.group(2)]}
                elif act is not None:
                    if re.match(r'^[a-j]\.\s*$', t):
                        continue
                    if re.match(r'^[a-j]\.\s+\S', t):
                        act['l'].append('– ' + t)
                    else:
                        act['l'].append(t)
                else:
                    intro_l.append(t)
            if act:
                medidas.append({'bloque': sec['bloque'], 'seccion': sec['id'], 'pagina': act['p'], 'txt': unir(act['l'])})
            sec['intro'] = unir(intro_l)
            continue

        tiene_vinetas = any(f['texto'] == '•' or f['texto'].startswith('•') for f in filas)
        if tiene_vinetas:
            intro_l = []
            act = None
            for f in filas:
                t = f['texto']
                if t == '•' or t.startswith('•'):
                    if act:
                        medidas.append({'bloque': sec['bloque'], 'seccion': sec['id'], 'pagina': act['p'], 'txt': unir(act['l'])})
                    resto = t.lstrip('•').strip()
                    act = {'p': f['pagina'], 'l': [resto] if resto else []}
                elif act is not None and f['x'] >= 115:
                    act['l'].append(t)
                elif act is None:
                    intro_l.append(t)
                else:
                    # Párrafo final de cierre después de viñetas (si aparece)
                    if act:
                        medidas.append({'bloque': sec['bloque'], 'seccion': sec['id'], 'pagina': act['p'], 'txt': unir(act['l'])})
                        act = None
            if act:
                medidas.append({'bloque': sec['bloque'], 'seccion': sec['id'], 'pagina': act['p'], 'txt': unir(act['l'])})
            sec['intro'] = unir(intro_l)
            continue

        # Sección en prosa sin viñetas: agrupar párrafos por salto vertical > 16 pt
        parrafos = []
        act_p = None
        ult_y = None
        ult_pag = None
        for f in filas:
            t = f['texto']
            if t == '>>>':
                continue
            # Subtítulos en mayúsculas cortas (en 12.1)
            if t.isupper() and len(t) > 6 and f['tamano'] == 10.0 and not t.endswith('.'):
                continue
            if ult_pag == f['pagina']:
                nuevo = act_p is None or (f['y'] - ult_y) > 16
            else:
                nuevo = act_p is None or bool(re.search(r'[.!?»"]$', act_p['l'][-1]))
            if nuevo:
                act_p = {'p': f['pagina'], 'l': [t]}
                parrafos.append(act_p)
            else:
                act_p['l'].append(t)
            ult_y, ult_pag = f['y'], f['pagina']

        for p_item in parrafos:
            txt = unir(p_item['l'])
            if txt:
                medidas.append({'bloque': sec['bloque'], 'seccion': sec['id'], 'pagina': p_item['p'], 'txt': txt})

    return bloques, secciones, medidas


def construir(doc):
    bloques, secciones, raw_medidas = parse_completo(doc)
    medidas = []
    for n, m in enumerate(raw_medidas, 1):
        comp = m['txt']
        tit, sigue = titulo_y_texto(comp)
        tit = tit.rstrip(' .:')
        if len(tit) > 125:
            tit = tit[:122].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
            texto = comp
        else:
            texto = sigue if sigue else tit
        cat = CATEGORIA_SECCION.get(m['seccion']) or CATEGORIA_BLOQUE[m['bloque']]
        # Ajustes puntuales
        c_low = comp.lower()
        if m['seccion'] == '1.1':
            if 'empleo' in c_low:
                cat = 'empleo'
            elif 'pobreza' in c_low:
                cat = 'social'
            elif 'banda ancha' in c_low or 'agua' in c_low:
                cat = 'infraestructuras'
            elif 'agrari' in c_low or 'posei' in c_low:
                cat = 'rural'
        elif m['seccion'] == '6.1':
            if any(w in c_low for w in ('vivienda', 'alquiler', 'desahucio', 'edificatoria', 'rehabilitación')):
                cat = 'vivienda'
            elif any(w in c_low for w in ('infancia', 'menores extutelados')):
                cat = 'familia'
        elif m['seccion'] == '6.2':  # Bienestar animal (en CC 2019: Código civil y protección)
            cat = 'justicia' if 'código civil' in c_low or 'jurídico' in c_low else 'rural'
        elif m['seccion'] == '11.1' and ('incendio' in c_low or 'kamov' in c_low or 'salvamento' in c_low):
            cat = 'emergencias'
        elif m['seccion'] == '13.1' and 'venezuela' in c_low:
            cat = 'exterior'
        elif m['seccion'] == '14.1':
            if 'protección civil' in c_low or 'extinción de incendios' in c_low:
                cat = 'emergencias'
            elif 'policía' in c_low or 'guardia civil' in c_low or 'violencia' in c_low or 'seguridad' in c_low:
                cat = 'seguridad'

        medidas.append({
            'n': n, 'bloque': m['bloque'], 'seccion': m['seccion'], 'pagina': m['pagina'],
            'subapartado': None, 'titulo': tit, 'tituloFrase': tit, 'texto': texto, 'oculta': False,
            'categoria': cat,
            'colectivos': coincidencias(comp, COLECTIVOS),
            'palancas': coincidencias(comp, PALANCAS),
            'territorios': coincidencias(comp, TERRITORIOS),
            'cifras': [], 'plazo': None, 'deroga': None,
            '_completo': comp,
        })

    def buscar(prueba):
        halladas = [m for m in medidas if prueba in m['_completo']]
        assert len(halladas) == 1, f'«{prueba}» está en {len(halladas)} medidas'
        return halladas[0]

    cifras = []
    for c in CIFRAS:
        m = buscar(c['contexto'])
        txt_c = frase_con(m['_completo'], c['contexto'])
        if txt_c not in m['cifras']:
            m['cifras'].append(txt_c)
        cifras.append({**c, 'medida': m['n']})

    plazos = []
    for p in PLAZOS:
        m = buscar(p['prueba'])
        m['plazo'] = p['plazo']
        plazos.append({'plazo': p['plazo'], 'texto': p['texto'], 'medida': m['n']})

    for prueba, ley in DEROGA.items():
        m = buscar(prueba)
        m['deroga'] = ley

    for m in medidas:
        del m['_completo']

    return {
        'id': 'cc',
        'partido': 'Coalición Canaria',
        'siglas': 'CC',
        'comunidad': 'Canarias',
        'color': '#f4d03f',
        'colorClaro': '#fcf3cf',
        'vacio': False,
        'programa': 'Luchamos por Canarias',
        'subtitulo': 'Programa electoral de CC-PNC para las elecciones generales del 28 de abril de 2019',
        'elecciones': 'Elecciones generales · 28 de abril de 2019',
        'pdf': '/programas/cc-programa-28a-2019.pdf',
        'fuentePdf': 'https://coalicioncanaria.org/wp-content/uploads/cc-pdf/programas-electorales/02%20Programa%20Electoral%20Elecciones%20Generales%202019.pdf',
        'paginas': 58,
        'fechaPdf': '2019-04-23',
        'unidadMedida': 'propuesta',
        'unidadMedidas': 'propuestas',
        'observaciones': [
            'Se extraen los capítulos temáticos 2 a 15 del programa desarrollado (páginas 21 a 57), pasando el capítulo 1 («Introducción») a la presentación y excluyendo el apartado «8.1.- Balance» y la exposición de la Ley 8/2018 del REF previa a las consignaciones presupuestarias.',
            'En las secciones redactadas en prosa sin viñetas (2.3, 3.1, 3.2, 7.2, 8.3, 10.3, 12.1, 13.1 y 13.2) cada párrafo se recoge como propuesta por orden de aparición.',
        ],
        'presentacion': {'titulo': 'Introducción', 'texto': presentacion(doc)},
        'cifras': cifras,
        'plazos': plazos,
        'ordenPlazos': ['Anual'],
        'verbos': [],
        'bloques': bloques,
        'secciones': secciones,
        'medidas': medidas,
    }


def main():
    args = sys.argv[1:]
    doc = fitz.open(args[0])
    assert len(doc) == 58, f'Esperadas 58 páginas, hay {len(doc)}'
    programa = construir(doc)
    with open(args[1], 'w', encoding='utf-8', newline='\n') as f:
        json.dump(programa, f, ensure_ascii=False, indent=1)
        f.write('\n')
    if '--depurar' in args:
        with open(args[args.index('--depurar') + 1], 'w', encoding='utf-8') as v:
            for b in programa['bloques']:
                v.write(f"\n######## BLOQUE {b['id']} {b['titulo']}\n")
            for m in programa['medidas']:
                v.write(f"#{m['n']} p{m['pagina']} s={m['seccion']} [{m['categoria']}] {m['titulo']}\n{m['texto']}\n")
    print(f"{len(programa['medidas'])} medidas, {len(programa['bloques'])} bloques, {len(programa['secciones'])} secciones")


if __name__ == '__main__':
    main()
