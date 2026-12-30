"""Extrae el programa de Volt para las elecciones al Parlamento Europeo (26M 2019, 202 páginas).

Maquetación del PDF (`ArialMT` / `Arial-BoldMT`, morado `0x9900ff` / `0x9a00ff`):
- Página 1: portada. Páginas 2–3: nota de Volt España y presentación («¿Qué es Volt?», visión, valores).
- Páginas 4–9: índice.
- Páginas 10–202: 6 desafíos (`Desafío 1` a `Desafío 5` y `Desafío +1`) en `Arial-BoldMT` 24 pt morado,
  con apartados romanos (`I.`, `II.`, ... en 18 pt morado), subapartados (`A.`, `B.`, ... y `1.`, `2.`, ... en
  13.9/12 pt morado) y propuestas encabezadas por flecha `➢` (`SegoeUISymbol`) con subviñetas `o` (`CourierNewPSMT`).
  Los superíndices de notas al pie (`size <= 8.5` en líneas de cuerpo) y el aparato de notas al pie se omiten.

Uso: python scripts/programas/extract_volt_eu_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
from clasificacion import completar
from gva_common import clasificar_medida
from prog_lib import ejecutar, unir

DESAFIO_TITULOS = {
    1: 'Desafío 1: Estado inteligente (Smart State)',
    2: 'Desafío 2: Renacimiento económico',
    3: 'Desafío 3: Igualdad social',
    4: 'Desafío 4: Equilibrio global',
    5: 'Desafío 5: Participación ciudadana',
    6: 'Desafío +1: Reforma de la Unión Europea',
}
ROMANO_RE = re.compile(r'^(I|II|III|IV|V|VI|VII|VIII)\.\s*(.*)$')
SUB_RE = re.compile(r'^(?:[A-K]|\d{1,2})\.\s+.+$')
PURPLE = (0x9900ff, 0x9a00ff, 0x800080)


def _filas_pag(pagina, cuerpo=True):
    filas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            y = l['bbox'][1]
            if y > 765:
                continue
            spans = [s for s in sorted(l['spans'], key=lambda s: s['bbox'][0]) if s['text'].strip()]
            if not spans:
                continue
            # Las notas al pie usan Calibri / TimesNewRomanPSMT o tamaño <= 10.5 pt
            if cuerpo and not any(('Arial' in s['font'] or 'Segoe' in s['font'] or 'Courier' in s['font']) and s['size'] >= 10.8 for s in spans):
                continue
            max_sz = max(s['size'] for s in spans)
            if cuerpo and max_sz < 10.8:
                continue
            piezas = []
            for s in spans:
                if max_sz >= 11.0 and s['size'] <= 8.5 and re.fullmatch(r'[\d.,\s]+', s['text'].strip()):
                    continue
                if cuerpo and s['font'] in ('Calibri', 'TimesNewRomanPSMT') and s['size'] <= 10.5:
                    continue
                piezas.append(s['text'])
            txt = ''.join(piezas).strip()
            if not txt:
                continue
            s0 = spans[0]
            filas.append((y, l['bbox'][0], round(max_sz, 1), s0['font'], s0['color'], txt))
    filas.sort()
    return filas


def presentacion(doc):
    piezas = []
    for pno in (2, 3):
        for y, x, sz, fn, col, txt in _filas_pag(doc[pno - 1], cuerpo=False):
            if sz >= 10.8:
                piezas.append(txt)
    return unir(piezas)


def parse(doc):
    apartados = []
    puntos = []

    blk = 0
    en_vision = False
    vision_piezas = []
    sec_actual = None
    sub_idx = None
    en_cab = None  # ('blk' | 'sec' | 'sub', obj)
    intro_sec = []
    actual = None

    def cerrar_vision():
        nonlocal en_vision, vision_piezas
        if en_vision and apartados and vision_piezas:
            apartados[-1]['intro'] = unir(vision_piezas)
        en_vision = False
        vision_piezas = []

    def cerrar_intro_sec():
        nonlocal intro_sec
        if sec_actual is not None and intro_sec and not sec_actual['intro']:
            sec_actual['intro'] = unir(intro_sec)
        intro_sec = []

    for pno in range(10, len(doc) + 1):
        for y, x, sz, fn, col, txt in _filas_pag(doc[pno - 1], cuerpo=True):
            # Título de Desafío (24 pt morado)
            if sz >= 22.0 and col in PURPLE:
                if txt.startswith('Desafío'):
                    cerrar_vision()
                    cerrar_intro_sec()
                    blk += 1
                    apartados.append({
                        'titulo': DESAFIO_TITULOS[blk],
                        'pagina': pno,
                        'intro': '',
                        'secciones': [],
                    })
                    sec_actual = None
                    sub_idx = None
                    actual = None
                    en_cab = ('blk', apartados[-1])
                continue

            if blk == 0:
                continue

            # «Visión» (18 pt morado)
            if sz >= 17.0 and col in PURPLE and (txt == 'Visión' or re.match(r'^I\.\s+Visión para Europa', txt) or (blk == 6 and txt == 'I.')):
                cerrar_vision()
                cerrar_intro_sec()
                en_vision = True
                sec_actual = None
                sub_idx = None
                actual = None
                en_cab = None
                continue
            if en_vision and sz >= 17.0 and col in PURPLE and txt == 'Visión para Europa':
                continue

            # Sección romana (18 pt morado)
            if sz >= 17.0 and col in PURPLE:
                cerrar_vision()
                cerrar_intro_sec()
                m_rom = ROMANO_RE.match(txt)
                if m_rom:
                    sid = f"{blk}.{len(apartados[-1]['secciones']) + 1}"
                    tit = m_rom.group(2).strip()
                    sec_actual = {
                        'id': sid,
                        'titulo': tit,
                        'pagina': pno,
                        'intro': '',
                        'subapartados': [],
                    }
                    apartados[-1]['secciones'].append(sec_actual)
                    sub_idx = None
                    actual = None
                    en_cab = ('sec', sec_actual)
                    continue
                if en_cab and en_cab[0] == 'sec':
                    en_cab[1]['titulo'] = unir([en_cab[1]['titulo'], txt])
                    continue

            # Subapartados (13.9 o 12.0 pt Bold morado)
            if col in PURPLE and 'Bold' in fn and 11.5 <= sz <= 14.5:
                if SUB_RE.match(txt) and sec_actual is not None:
                    cerrar_intro_sec()
                    tit_sub = re.sub(r'^(?:[A-K]|\d{1,2})\.\s+', '', txt).strip()
                    sec_actual['subapartados'].append({'titulo': tit_sub, 'intro': ''})
                    sub_idx = len(sec_actual['subapartados']) - 1
                    actual = None
                    en_cab = ('sub', sec_actual['subapartados'][-1])
                    continue
                if en_cab and en_cab[0] == 'sub':
                    en_cab[1]['titulo'] = unir([en_cab[1]['titulo'], txt])
                    continue

            en_cab = None

            # Propuesta principal con flecha «➢»
            if 'SegoeUISymbol' in fn or txt.startswith('➢'):
                cerrar_vision()
                cerrar_intro_sec()
                if sec_actual is None:
                    sid = f'{blk}.1'
                    sec_actual = {'id': sid, 'titulo': apartados[-1]['titulo'], 'pagina': pno, 'intro': '', 'subapartados': []}
                    apartados[-1]['secciones'].append(sec_actual)
                resto = txt.lstrip('➢ \t')
                actual = {
                    'apartado': blk,
                    'seccion': sec_actual['id'],
                    'subapartado': sub_idx,
                    'pagina': pno,
                    'piezas': [resto] if resto else [],
                }
                puntos.append(actual)
                continue

            # Subviñeta «o »
            if 'CourierNew' in fn and txt.startswith('o '):
                if actual is not None:
                    actual['piezas'].append('— ' + txt[2:].strip())
                continue

            if en_vision:
                vision_piezas.append(txt)
            elif actual is not None:
                actual['piezas'].append(txt)
            elif sec_actual is not None and sub_idx is None:
                intro_sec.append(txt)

    cerrar_vision()
    cerrar_intro_sec()

    # Descartar secciones sin medidas si las hubiera
    usadas = {p['seccion'] for p in puntos}
    for ap in apartados:
        ap['secciones'] = [s for s in ap['secciones'] if s['id'] in usadas]

    return apartados, puntos


CFG = {
    'id': 'volt',
    'partido': 'Volt Europa',
    'siglas': 'Volt',
    'color': '#502379',
    'claro': '#e0d3ec',
    'programa': 'Programa Electoral Elecciones Europeas 2019',
    'subtitulo': 'Agenda Europea de Volt España para las elecciones al Parlamento Europeo de 2019',
    'elecciones': 'Elecciones al Parlamento Europeo · 26 de mayo de 2019',
    'pdf': '/programas/volt-europeas-2019.pdf',
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/parlamento_europeo/2019/volt.pdf',
    'fuenteNoOficial': True,
    'paginas': 202,
    'fecha': '2019-02-27',
    'total': None,
    'unidad': 'propuesta',
    'presentacion': presentacion,
    'presentacion_titulo': '¿Qué es Volt?',
    'observaciones': [
        'Copia conservada en el archivo electoral de la Generalitat Valenciana (Argos).',
        'Recoge todas las propuestas señaladas con viñeta de flecha (➢) e integradas con sus subpuntos (o) en los 6 desafíos del programa paneuropeo de Volt (Desafíos 1 a 5 y Desafío +1).',
    ],
    'categorias': {
        1: 'administracion',
        2: 'innovacion',
        3: 'social',
        4: 'energia',
        5: 'democracia',
        6: 'exterior',
    },
    'categorias_seccion': {
        '1.1': 'administracion', '1.2': 'educacion', '1.3': 'sanidad', '1.4': 'justicia', '1.5': 'innovacion', '1.6': 'innovacion',
        '2.1': 'innovacion', '2.2': 'innovacion', '2.3': 'innovacion', '2.4': 'empleo', '2.5': 'social', '2.6': 'exterior', '2.7': 'fiscalidad', '2.8': 'infraestructuras',
        '3.1': 'social', '3.2': 'social', '3.3': 'social', '3.4': 'sanidad',
        '4.1': 'energia', '4.2': 'inmigracion', '4.3': 'exterior',
        '5.1': 'identidad', '5.2': 'democracia',
        '6.1': 'democracia', '6.2': 'administracion', '6.3': 'seguridad', '6.4': 'exterior', '6.5': 'defensa',
    },
    'excepciones': {},
    'cifras': [
        {
            'valor': '50 %',
            'unidad': 'de representación de mujeres en las empresas públicas',
            'texto': 'Cuota mínima del 50 % de mujeres en las empresas de titularidad pública',
            'contexto': '50% de representación',
        },
        {
            'valor': '40 %',
            'unidad': 'de ahorro energético obligatorio para 2030',
            'texto': 'Elevar el objetivo vinculante de eficiencia energética de la UE al 40 % en 2030',
            'contexto': 'alcanzando un 40% de forma obligatoria',
        },
    ],
    'plazos': [
        {
            'plazo': '2030',
            'texto': 'Ahorro energético obligatorio del 40 % en la Unión Europea para el año 2030',
            'prueba': 'alcanzando un 40% de forma obligatoria',
        },
    ],
    'orden_plazos': ['2030'],
    'deroga': {},
}

if __name__ == '__main__':
    import json, sys, fitz
    _doc = fitz.open(sys.argv[1])
    _ap, _pts = parse(_doc)
    sec_cats = CFG['categorias_seccion']
    exc = {}
    for idx_m, p in enumerate(_pts, 1):
        txt = unir(p['piezas'])
        def_cat = sec_cats.get(p['seccion'], CFG['categorias'][p['apartado']])
        cat = clasificar_medida(txt, def_cat)
        if cat != def_cat:
            exc.setdefault(cat, []).append(idx_m)
    CFG['excepciones'] = exc
    ejecutar(CFG, parse)
    ruta = sys.argv[2]
    data = json.loads(open(ruta, encoding='utf-8').read())
    for m in data['medidas']:
        completar(m)
    open(ruta, 'w', encoding='utf-8', newline='\n').write(json.dumps(data, ensure_ascii=False, indent=1) + '\n')
