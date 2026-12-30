"""Extrae el programa de PACMA para las elecciones al Parlamento Europeo (26M 2019, 97 páginas).

Maquetación del PDF (`Lato` 12 pt e `ITCAvantGardeStd-Demi` 12 pt):
- Página 1: portada. Páginas 2–6: índice. Páginas 7–8: presentación. Página 9: en blanco.
- Páginas 10–97: 3 compromisos (`1. Nuestro compromiso con el bienestar y la protección de los animales`,
  `2. Nuestro compromiso con el medio ambiente`, `3. Nuestro compromiso con la justicia social`) con epígrafes
  numerados y propuestas desarrolladas en prosa y viñetas `-`.

La fuente `Lato` del PDF guarda algunas ligaduras (`ti`, `tí`, `fí`, `ft`) con el código Unicode de otro glifo
(`cauPvidad`, `ar0culo`, `msica`, `so•ware`). Se corrigen por identificador de glifo mediante `get_texttrace()`.

Uso: python scripts/programas/extract_pacma_eu_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
import unicodedata
from clasificacion import completar
from gva_common import clasificar_medida
from prog_lib import ejecutar, unir

LIGADURAS = {
    ('Lato-Regular', 105): 'ti',
    ('Lato-Regular', 106): 'tí',
    ('Lato-Regular', 101): 'fí',
    ('Lato-Regular', 36): 'ft',
    ('Lato-Bold', 92): 'ti',
    ('Lato-Bold', 93): 'tí',
    ('Lato-Bold', 88): 'fí',
    ('Lato-Bold', 31): 'ft',
}

BLOQUES_NOMBRES = {
    1: 'Bienestar y protección de los animales',
    2: 'Medio ambiente',
    3: 'Justicia social',
}

CODIGO_RE = re.compile(r'^(\d+(?:\.\d+)*)\.\s*(.*)$')


def limpiar_ligaduras(texto):
    for lig, rep in (('ﬁ', 'fi'), ('ﬂ', 'fl'), ('ﬀ', 'ff'), ('ﬃ', 'ffi')):
        texto = texto.replace(lig, rep)
    return re.sub(r'\s+', ' ', unicodedata.normalize('NFC', texto)).strip()


def lineas_reparadas(doc, desde, hasta):
    for pno in range(desde, hasta + 1):
        pagina = doc[pno - 1]
        arreglos = {}
        for span in pagina.get_texttrace():
            for ch in span['chars']:
                real = LIGADURAS.get((span['font'], ch[1]))
                if real:
                    arreglos[(round(ch[2][0]), round(ch[2][1]))] = real
        piezas = []
        for b in pagina.get_text('rawdict')['blocks']:
            for l in b.get('lines', []):
                for sp in l['spans']:
                    txt = ''.join(
                        arreglos.get((round(c['origin'][0]), round(c['origin'][1])), c['c'])
                        for c in sp['chars']
                    )
                    if txt.strip():
                        piezas.append({
                            'y': sp['origin'][1], 'x': sp['bbox'][0], 'x1': sp['bbox'][2],
                            'texto': txt, 'fuente': sp['font'], 'tam': round(sp['size'], 1),
                        })
        piezas.sort(key=lambda p: p['y'])
        filas = []
        for p in piezas:
            if filas and abs(filas[-1][0]['y'] - p['y']) < 4.0:
                filas[-1].append(p)
            else:
                filas.append([p])
        for fila in filas:
            fila.sort(key=lambda p: p['x'])
            texto = ''
            for ant, p in zip([None] + fila[:-1], fila):
                if ant and p['x'] - ant['x1'] > 1.5 and not texto.endswith(' '):
                    texto += ' '
                texto += p['texto']
            texto = limpiar_ligaduras(texto)
            if texto:
                yield {'pagina': pno, 'y': fila[0]['y'], 'x': fila[0]['x'], 'fuente': fila[0]['fuente'], 'tam': fila[0]['tam'], 'texto': texto}


def presentacion(doc):
    piezas = []
    for f in lineas_reparadas(doc, 7, 8):
        if f['texto'] == 'PRESENTACIÓN':
            continue
        piezas.append(f['texto'])
    return unir(piezas)


def parse(doc):
    apartados = []
    nodos = []
    actual_blk = 0
    actual_nodo = None
    en_cab_blk = False
    en_cab_nodo = False
    intro_blk = []

    for f in lineas_reparadas(doc, 10, len(doc)):
        t = f['texto']
        fn = f['fuente']
        x = f['x']
        pno = f['pagina']

        if 'ITCAvantGarde' in fn:
            m = re.match(r'^(\d)\.\s*(.*)$', t)
            if m:
                actual_blk = int(m.group(1))
                apartados.append({'titulo': BLOQUES_NOMBRES[actual_blk], 'pagina': pno, 'intro': ''})
                en_cab_blk = True
                en_cab_nodo = False
                actual_nodo = None
                intro_blk = []
                continue
            if en_cab_blk:
                continue

        en_cab_blk = False
        if actual_blk == 0:
            continue

        # Viñeta «-» en x ~ 103
        if t == '-' and x >= 95:
            en_cab_nodo = False
            continue
        if t.startswith('- ') and x >= 95:
            en_cab_nodo = False
            if actual_nodo is not None:
                actual_nodo['piezas'].append('— ' + t[2:].strip())
            continue

        # Detectar cabeceras numeradas (en bloque 1: x>=100; en bloque 2: x>=118; en bloque 3: x>=83 con Lato-Bold para 1..7 o x~85 con número+título en x~121)
        m_cod = CODIGO_RE.match(t)
        es_cabecera = False
        if m_cod:
            cod = m_cod.group(1)
            if actual_blk == 1 and x >= 100 and ('.' in cod or int(cod) <= 6):
                es_cabecera = True
            elif actual_blk == 2 and x >= 118 and ('.' in cod or int(cod) <= 14):
                es_cabecera = True
            elif actual_blk == 3 and (
                ('.' in cod and x <= 90 and len(t) > len(cod) + 2) or
                ('.' not in cod and 'Bold' in fn and x <= 90 and int(cod) <= 7)
            ):
                es_cabecera = True

        if es_cabecera and m_cod:
            cod = m_cod.group(1)
            tit = m_cod.group(2).strip()
            if intro_blk and not apartados[-1]['intro']:
                apartados[-1]['intro'] = unir(intro_blk)
                intro_blk = []
            actual_nodo = {
                'codigo': cod,
                'nivel': cod.count('.') + 1,
                'apartado': actual_blk,
                'pagina': pno,
                'tit_piezas': [tit] if tit else [],
                'piezas': [],
            }
            nodos.append(actual_nodo)
            en_cab_nodo = True
            continue

        # Continuación de título de cabecera (líneas justo debajo con x >= 118 y sin cuerpo aún)
        if en_cab_nodo and actual_nodo is not None and not actual_nodo['piezas'] and x >= 115:
            actual_nodo['tit_piezas'].append(t)
            continue

        en_cab_nodo = False
        if actual_nodo is None:
            intro_blk.append(t)
        else:
            if x >= 115 and actual_nodo['piezas'] and (t[:1].isupper() or actual_nodo['piezas'][-1].startswith('— ')):
                # Continuación o nueva viñeta
                if not actual_nodo['piezas'][-1].endswith(('.', ':', ')', '”')) or t[:1].islower():
                    actual_nodo['piezas'].append(t)
                else:
                    actual_nodo['piezas'].append('— ' + t)
            else:
                actual_nodo['piezas'].append(t)

    # Construir secciones y subapartados a partir de los nodos de nivel 1
    codigos_por_blk = {}
    for n in nodos:
        codigos_por_blk.setdefault(n['apartado'], set()).add(n['codigo'])

    for b_idx, ap in enumerate(apartados, 1):
        ap['secciones'] = []
        nodos_blk = [n for n in nodos if n['apartado'] == b_idx]
        # Nivel 1 de cada bloque: secciones
        secs = [n for n in nodos_blk if n['nivel'] == 1]
        for s in secs:
            sid = f"{b_idx}.{s['codigo']}"
            s_tit = unir(s['tit_piezas']).rstrip('.')
            ap['secciones'].append({
                'id': sid,
                'titulo': s_tit,
                'pagina': s['pagina'],
                'intro': '',
                'subapartados': [],
            })

    # Seleccionar las medidas (nodos con texto sustantivo que no son mero contenedor, o que tienen texto propio aunque tengan subnodos como 2.8)
    puntos = []
    sec_lookup = {s['id']: s for ap in apartados for s in ap['secciones']}
    for n in nodos:
        b = n['apartado']
        top_cod = n['codigo'].split('.')[0]
        sid = f'{b}.{top_cod}'
        sec = sec_lookup[sid]
        tiene_hijos = any(
            other['apartado'] == b and other['codigo'].startswith(n['codigo'] + '.')
            for other in nodos
        )
        texto = unir(n['piezas'])
        tit = unir(n['tit_piezas']).rstrip('.')
        if tiene_hijos:
            if n['nivel'] == 1 and texto and not any(k in texto.lower() for k in ('proponemos', 'solicitaremos', 'incluir')):
                sec['intro'] = texto
                continue
            if n['nivel'] == 1 and texto:
                sec['intro'] = texto
                # Solo crear medida si el propio contenedor tiene una propuesta explícita (p. ej. 2.8 caza)
                if n['codigo'] == '2' and b == 1:
                    continue
            if not texto:
                continue
            # Nivel 2 con hijos (1.2.8): guardar como subapartado + medida
        sub_idx = None
        if n['nivel'] >= 2:
            sec['subapartados'].append({'titulo': tit, 'intro': ''})
            sub_idx = len(sec['subapartados']) - 1
        puntos.append({
            'apartado': b,
            'seccion': sid,
            'subapartado': sub_idx,
            'pagina': n['pagina'],
            'titulo': tit,
            'texto': texto,
        })

    return apartados, puntos


CFG = {
    'id': 'pacma',
    'partido': 'Partido Animalista Contra el Maltrato Animal',
    'siglas': 'PACMA',
    'color': '#a5be1e',
    'claro': '#e8f0bf',
    'programa': 'Programa Electoral Elecciones Europeas 2019',
    'subtitulo': 'Compromiso electoral de PACMA con los animales, el medio ambiente y la justicia social',
    'elecciones': 'Elecciones al Parlamento Europeo · 26 de mayo de 2019',
    'pdf': '/programas/pacma-europeas-2019.pdf',
    'fuente': 'https://pacma.es/wp-content/uploads/2023/03/2019-05-Elecciones-europeas.pdf',
    'paginas': 97,
    'fecha': '2019-05-13',
    'total': None,
    'unidad': 'propuesta',
    'presentacion': presentacion,
    'presentacion_titulo': 'Presentación',
    'observaciones': [
        'Recoge las propuestas de los tres compromisos del programa electoral oficial de PACMA para las elecciones europeas del 26M de 2019 (Bienestar animal, Medio ambiente y Justicia social).',
        'La taxonomía común no tiene categoría específica de protección animal; cada propuesta se asigna a la categoría más cercana (justicia, rural, identidad, energía, etc.).',
    ],
    'categorias': {1: 'justicia', 2: 'energia', 3: 'social'},
    'excepciones': {},
    'cifras': [
        {
            'valor': '60 %',
            'unidad': 'reducción mínima de emisiones del transporte para 2050',
            'texto': 'Objetivo de descarbonización del transporte respecto a 1990',
            'contexto': 'al menos un 60%, respecto a los niveles',
        },
        {
            'valor': '130 M€',
            'unidad': 'al año en ayudas europeas a ganaderías de lidia',
            'texto': 'Fin de las subvenciones de la PAC a las ganaderías de toros de lidia',
            'contexto': '130 millones de euros al año',
        },
        {
            'valor': '40 M€',
            'unidad': 'anuales en dietas para gastos generales de los eurodiputados',
            'texto': 'Fiscalización y control de las dietas para gastos generales (GEA) en el Parlamento Europeo',
            'contexto': 'cerca de 40 millones de euros para gastos generales',
        },
    ],
    'plazos': [
        {
            'plazo': '2020',
            'texto': 'Reforma de la PAC post-2020 hacia un modelo agroecológico sostenible y justo',
            'prueba': 'PAC post-2020',
        },
        {
            'plazo': '2050',
            'texto': 'Reducir las emisiones del transporte al menos un 60 % respecto a 1990',
            'prueba': 'al menos un 60%, respecto a los niveles',
        },
    ],
    'orden_plazos': ['2020', '2050'],
    'deroga': {},
}

if __name__ == '__main__':
    import json, sys, fitz
    _doc = fitz.open(sys.argv[1])
    _ap, _pts = parse(_doc)
    exc = {}
    for idx_m, p in enumerate(_pts, 1):
        def_cat = CFG['categorias'][p['apartado']]
        cat = clasificar_medida(p['titulo'] + '. ' + p['texto'], def_cat)
        if cat != def_cat:
            exc.setdefault(cat, []).append(idx_m)
    CFG['excepciones'] = exc
    ejecutar(CFG, parse)
    ruta = sys.argv[2]
    data = json.loads(open(ruta, encoding='utf-8').read())
    for m in data['medidas']:
        completar(m)
    open(ruta, 'w', encoding='utf-8', newline='\n').write(json.dumps(data, ensure_ascii=False, indent=1) + '\n')
