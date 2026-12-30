"""Extrae el programa de Esquerra Republicana de Catalunya (ERC) para las generales del 12 de marzo de 2000.

El PDF (82 páginas, QuarkXPress, en catalán) tiene dos partes en dos columnas (x ≈ 72 y x ≈ 308):
- Páginas 1-4: portada, blanco y sumario.
- Páginas 5-12: «Programa marc», capítulos 1-4 (análisis político y posicionamiento; el capítulo 4,
  «Amb les mans lliures», junto con su párrafo de cierre al inicio de la pág. 13, va a la presentación).
- Páginas 13-15: capítulo 5 del Programa marc («Eixos bàsics d'actuació», 5.1-5.6), con propuestas en «•».
- Páginas 17-81: «Programa sectorial», cinco capítulos en 14 pt Heavy divididos en 20 áreas en 12 pt Heavy
  (1.1 Economia … 5.3 Política exterior). Las propuestas van en viñetas «•», salvo:
  - 3.5 Dona (págs. 52-55): todas las propuestas usan guion «–».
  - 7 rótulos cortos en «•» (p. 51 «Per un sistema universitari nacional» y pp. 79-80 en Política exterior)
    cuyos guiones «–» son las propuestas reales.
  - Subapartados sin viñetas donde cada párrafo es una propuesta: 1.3.2 tras «ERC proposarà:»,
    2.2.1.2 Ferrocarrils, 2.2.2.1 Ports, 2.2.2.2 Aeroports, 2.2.3.1 Correus, 2.2.3.2 Telecomunicacions,
    2.2.4 Xarxa hidrogràfica, 3.6.2 Associacionisme, 3.6.4 Política d'igualtat y 5.3.6 Política exterior i de seguretat.
- Se excluyen las listas con «•» puramente diagnósticas o descriptivas previas al bloque de propuestas
  (1.1.4, 3.2, 3.2.2, 3.3.3.2 análisis de la Ley de Extranjería y enmiendas del PP, 3.3.4, 4.1.1 y 5.1.6).

Uso: python scripts/programas/extract_erc_2000.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
from prog_lib import ejecutar, unir

# Rótulos en «•» que solo agrupan subpropuestas con «–» (no son propuestas por sí solos).
ROTULOS_CON_GUION = {
    'Per un sistema universitari nacional',
    'Institucions Europees',
    'Fons europeus',
    'Altres aspectes',
    'Drets dels pobles',
    'Deute extern',
    "Comerç d'armament",
    'Comerç d’armament',
}

# Subapartados donde el maquetador omitió la viñeta «•» y cada párrafo es una propuesta.
MODO_PARRAFO = {
    '1.3.2_prop',
    '2.2.1.2.',
    '2.2.2.1.',
    '2.2.2.2.',
    '2.2.3.1.',
    '2.2.3.2.',
    '2.2.4.',
    '3.6.2.',
    'Política d’igualtat',
    '5.3.6.',
}

# Subapartados cuyas viñetas «•» previas a la cabecera de propuestas (o íntegras) son diagnóstico/descripción.
SALTAR_HASTA_PROPUESTAS = {
    '1.1.4.',
    '3.2.',
    '3.2.2.',
    '3.3.3.2.',
    '3.3.4.',
    '4.1.1.',
    '5.1.6.',
}

MARCA_PROPUESTAS = re.compile(
    r'^(?:Les nostres propostes|ERC,?\s+doncs,?\s+proposa|Les nostres solucions|Propostes:?$)',
    re.I,
)

# Párrafos introductorios de subapartados que preceden a propuestas en modo párrafo (no son propuestas).
SALTAR_PARRAFOS = {
    'De totes les eines disponibles',
    'Un altre tema que ens preocupa',
    'En relació als ports i aeroports',
    'Les pèrdues econòmiques, les deficients',
}


def filas_pagina(pagina, numero):
    """Extrae las líneas lógicas de una página en dos columnas, uniendo fragmentos a la misma altura y."""
    cols = [[], []]
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                if not s['text'].strip():
                    continue
                y0 = s['bbox'][1]
                if y0 < 50 or y0 > 790:
                    continue
                col = 0 if s['bbox'][0] < 280 else 1
                cols[col].append(s)
    out = []
    for col_idx, spans in enumerate(cols):
        spans.sort(key=lambda s: (s['bbox'][1], s['bbox'][0]))
        grupos = []
        for s in spans:
            if grupos and abs(s['bbox'][1] - grupos[-1][0]['bbox'][1]) < 3.0:
                grupos[-1].append(s)
            else:
                grupos.append([s])
        base = 71.9 if col_idx == 0 else 307.6
        for g in grupos:
            g.sort(key=lambda s: s['bbox'][0])
            txt, fin = '', None
            for s in g:
                if fin is not None and s['bbox'][0] - fin > 1.2 and not txt.endswith(' ') and not s['text'].startswith(' '):
                    txt += ' '
                txt += s['text']
                fin = s['bbox'][2]
            txt = re.sub(r'\s+', ' ', txt).strip()
            f0 = g[0]
            out.append({
                'p': numero, 'col': col_idx, 'y': f0['bbox'][1],
                'dx': round(f0['bbox'][0] - base, 1),
                'fuente': f0['font'].split('-')[-1],
                'tamano': round(f0['size'], 1),
                'texto': txt,
            })
    return out


def unir_catalan(piezas):
    """Une líneas resolviendo particiones de palabra con guion (incluyendo ï, ü y l·l)."""
    res = ''
    for pieza in piezas:
        pieza = pieza.strip()
        if not pieza:
            continue
        if re.search(r'[a-záéíóúñàèòçïü·]-$', res) and re.match(r'[a-záéíóúñàèòçïü]', pieza):
            res = res[:-1] + pieza
        else:
            res = f'{res} {pieza}'.strip()
    return unir([res])


def quitar_marca(texto):
    return re.sub(r'^[•–-]\s*', '', texto).strip()


def parse(doc):
    apartados = []
    puntos = []
    actual = None          # propuesta en construcción
    en_dona = False        # 3.5 Dona usa «–» en lugar de «•»
    en_rotulo_guion = False
    en_parrafos = False
    en_sub_min = False     # subviñetas «•» en minúscula bajo una propuesta terminada en «:» (p. 14)
    saltar_vinetas = False
    sub_actual = ''

    def cerrar():
        nonlocal actual, en_sub_min
        if actual is not None:
            actual['piezas'] = [unir_catalan(actual['piezas'])]
            actual = None
        en_sub_min = False

    def nuevo_apartado(titulo, pagina):
        cerrar()
        titulo = re.sub(r'^\d+(?:\.\d+)?\.?\s+', '', titulo).strip()
        apartados.append({'titulo': titulo, 'pagina': pagina})

    def abrir_punto(texto, pagina, sub=''):
        nonlocal actual, en_sub_min
        cerrar()
        if texto and texto[0].islower() and not texto.startswith('mpulsar'):
            texto = texto[0].upper() + texto[1:]
        actual = {'apartado': len(apartados), 'pagina': pagina, 'piezas': [texto], '_sub': sub}
        puntos.append(actual)
        en_sub_min = False

    for numero in range(13, len(doc) + 1):
        filas = filas_pagina(doc[numero - 1], numero)
        prev_y, prev_col = None, None
        i = 0
        while i < len(filas):
            f = filas[i]
            t = f['texto']
            fn, sz, dx = f['fuente'], f['tamano'], f['dx']

            # Ignorar portadilla «PROGRAMA SECTORIAL»
            if fn == 'Hvy' and sz == 36.0:
                cerrar()
                i += 1
                continue

            # Capítulo 14 pt Heavy
            if fn == 'Hvy' and sz == 14.0:
                cerrar()
                en_dona = False
                en_rotulo_guion = False
                en_parrafos = False
                saltar_vinetas = False
                if t.startswith('5. EIXOS'):
                    nuevo_apartado("Eixos bàsics d'actuació", numero)
                prev_y, prev_col = f['y'], f['col']
                i += 1
                continue

            # Área principal 12 pt Heavy (1.1 .. 5.3; en p13-14 son 5.1 .. 5.6 del bloque 1)
            if fn == 'Hvy' and sz == 12.0:
                cerrar()
                titulo_l = [t]
                while i + 1 < len(filas) and filas[i + 1]['fuente'] == 'Hvy' and filas[i + 1]['tamano'] == 12.0 \
                        and filas[i + 1]['col'] == f['col'] and filas[i + 1]['y'] - filas[i]['y'] < 18 \
                        and not re.match(r'^\d+\.\d+', filas[i + 1]['texto']):
                    i += 1
                    titulo_l.append(filas[i]['texto'])
                titulo_full = unir_catalan(titulo_l)
                en_rotulo_guion = False
                en_parrafos = False
                saltar_vinetas = any(titulo_full.startswith(k) for k in SALTAR_HASTA_PROPUESTAS)
                if numero >= 17:
                    nuevo_apartado(titulo_full, numero)
                    en_dona = titulo_full.startswith('3.5.')
                sub_actual = titulo_full
                prev_y, prev_col = filas[i]['y'], filas[i]['col']
                i += 1
                continue

            # Subapartado 10 pt Heavy o 10 pt Demi
            if (fn == 'Hvy' and sz == 10.0) or (fn == 'Dem' and sz == 10.0):
                sub_l = [t]
                while i + 1 < len(filas) and filas[i + 1]['fuente'] == fn and filas[i + 1]['tamano'] == 10.0 \
                        and filas[i + 1]['col'] == f['col'] and filas[i + 1]['y'] - filas[i]['y'] < 16 \
                        and not re.match(r'^\d+\.\d+', filas[i + 1]['texto']):
                    i += 1
                    sub_l.append(filas[i]['texto'])
                sub_txt = unir_catalan(sub_l)
                cerrar()
                en_rotulo_guion = False
                en_parrafos = False
                if MARCA_PROPUESTAS.match(sub_txt):
                    saltar_vinetas = False
                elif re.match(r'^\d+\.\d+', sub_txt):
                    saltar_vinetas = any(sub_txt.startswith(k) for k in SALTAR_HASTA_PROPUESTAS)
                if sub_txt == 'ERC proposarà:' and sub_actual.startswith('1.3.2.'):
                    en_parrafos = True
                elif any(sub_txt.startswith(k) for k in MODO_PARRAFO):
                    en_parrafos = True
                if re.match(r'^\d+\.\d+', sub_txt) or sub_txt in (
                    'Habitatge', 'Família', 'Política d’igualtat', 'Polítiques d’immigració', 'Solidaritat',
                    'Treball', 'Agricultura, ramaderia i pesca', 'Indústria', 'Benestar social', 'Sanitat',
                    'Ensenyament', 'Cultura', 'Seguretat pública', 'Justícia', 'Política Territorial',
                    'Participació democràtica',
                ):
                    sub_actual = sub_txt
                prev_y, prev_col = filas[i]['y'], filas[i]['col']
                i += 1
                continue

            if not apartados:
                i += 1
                continue

            # 1) Sección 3.5 Dona: cada «– » abre una propuesta
            if en_dona:
                if t.startswith('–') or t.startswith('-'):
                    abrir_punto(quitar_marca(t), numero, sub_actual)
                elif actual is not None and dx > 10:
                    actual['piezas'].append(t)
                else:
                    cerrar()
                prev_y, prev_col = f['y'], f['col']
                i += 1
                continue

            # 2) Modo párrafo (subapartados donde faltaron viñetas «•»)
            if en_parrafos:
                if t.startswith('•'):
                    abrir_punto(quitar_marca(t), numero, sub_actual)
                else:
                    es_nuevo = (actual is None) or (prev_col == f['col'] and prev_y is not None and f['y'] - prev_y > 18)
                    if not es_nuevo and prev_col != f['col'] and actual is not None:
                        prev_t = actual['piezas'][-1]
                        if prev_t.endswith('.') and t[:1].isupper():
                            es_nuevo = True
                    if es_nuevo:
                        if any(t.startswith(s) for s in SALTAR_PARRAFOS):
                            cerrar()
                        else:
                            abrir_punto(t, numero, sub_actual)
                    elif actual is not None:
                        actual['piezas'].append(t)
                prev_y, prev_col = f['y'], f['col']
                i += 1
                continue

            # 3) Saltar viñetas diagnósticas/descriptivas previas a las propuestas
            if saltar_vinetas:
                cerrar()
                prev_y, prev_col = f['y'], f['col']
                i += 1
                continue

            # 4) Viñeta «•»
            if t.startswith('•'):
                cuerpo = quitar_marca(t)
                # Caso especial p.14 (5.3 Canvi social): subviñetas «•» en minúscula tras «:»
                if actual is not None and cuerpo[:1].islower() and (
                    actual['piezas'][-1].rstrip().endswith(':') or en_sub_min
                ):
                    actual['piezas'].append('— ' + cuerpo)
                    en_sub_min = True
                elif cuerpo in ROTULOS_CON_GUION:
                    cerrar()
                    en_rotulo_guion = True
                else:
                    en_rotulo_guion = False
                    abrir_punto(cuerpo, numero, sub_actual)
                prev_y, prev_col = f['y'], f['col']
                i += 1
                continue

            # 5) Guiones «–» o «-» (dx ≈ 14)
            if (t.startswith('–') or t.startswith('-')) and dx > 5:
                cuerpo = quitar_marca(t)
                if en_rotulo_guion:
                    abrir_punto(cuerpo, numero, sub_actual)
                elif actual is not None:
                    actual['piezas'].append('— ' + cuerpo)
                prev_y, prev_col = f['y'], f['col']
                i += 1
                continue

            # 6) Continuación sangrada de una viñeta o subguion (dx >= 8)
            if dx >= 8:
                if actual is not None:
                    actual['piezas'].append(t)
                prev_y, prev_col = f['y'], f['col']
                i += 1
                continue

            # 7) Prosa normal a dx ≈ 0 (diagnóstico o intro fuera de viñeta) -> cierra propuesta
            cerrar()
            en_rotulo_guion = False
            prev_y, prev_col = f['y'], f['col']
            i += 1

    cerrar()
    return apartados, puntos


def presentacion(doc):
    """Extrae el capítulo 4 del Programa marc («Amb les mans lliures», págs. 11-12 y cierre en pág. 13)."""
    parrafos = []
    actual = []
    for numero in (11, 12, 13):
        prev_y, prev_col = None, None
        for f in filas_pagina(doc[numero - 1], numero):
            if numero == 13:
                if f['fuente'] == 'Hvy' and f['tamano'] == 14.0:
                    continue
                if f['fuente'] == 'Hvy' and f['tamano'] == 12.0:
                    break
                actual.append(f['texto'])
                continue
            if f['fuente'] == 'Hvy' and f['tamano'] == 14.0:
                continue
            if f['fuente'] == 'Hvy' and f['tamano'] == 12.0:
                if actual:
                    parrafos.append(unir_catalan(actual))
                    actual = []
                if parrafos and re.match(r'^4\.\d+\.', parrafos[-1]) and not re.match(r'^4\.\d+\.', f['texto']):
                    parrafos[-1] = unir_catalan([parrafos[-1], f['texto']])
                else:
                    parrafos.append(f['texto'])
                prev_y, prev_col = f['y'], f['col']
                continue
            salto = prev_col == f['col'] and prev_y is not None and f['y'] - prev_y > 18
            if salto and actual:
                parrafos.append(unir_catalan(actual))
                actual = []
            actual.append(f['texto'])
            prev_y, prev_col = f['y'], f['col']
    if actual:
        parrafos.append(unir_catalan(actual))
    return '\n\n'.join(parrafos)


CFG = {
    'id': 'erc',
    'partido': 'Esquerra Republicana de Catalunya',
    'siglas': 'ERC',
    'comunidad': 'Cataluña',
    'resultados': ['erc'],
    'color': '#ffa51f',
    'claro': '#ffe9c7',
    'programa': 'Mans lliures · Programa electoral 2000',
    'subtitulo': 'Programa de les Eleccions al Congrés dels Diputats i al Senat de l’Estat espanyol (març 2000)',
    'elecciones': 'Elecciones generales · 12 de marzo de 2000',
    'pdf': '/programas/erc-programa-12m-2000.pdf',
    'fuente': 'https://static.esquerra.cat/uploads/20171218/e2000_programa.pdf',
    'paginas': 82,
    'fecha': '2011-06-30',
    'unidad': 'propuesta',
    'presentacion': presentacion,
    'presentacion_titulo': 'Amb les mans lliures',
    'retoques_titulos': {
        'energética': 'energètica',
        'Administrativa': 'administrativa',
        'Ramaderia i Pesca': 'ramaderia i pesca',
        'Biosfera': 'biosfera',
    },
    'observaciones': [
        'El texto se extrae directamente del PDF oficial de Esquerra Republicana de Catalunya (82 páginas, texto nativo en catalán; la fecha es la de exportación del archivo).',
        'El programa se divide en Programa marc (donde el capítulo 4 va a la presentación y el capítulo 5, Eixos bàsics d’actuació, abre las propuestas) y Programa sectorial (20 áreas temáticas). Las propuestas no van numeradas: se extraen las viñetas («•»), los guiones de 3.5 Dona y los subapartados sin viñetas numerados correlativamente por orden de aparición, descartando las listas diagnósticas previas.',
        'La categoría principal de cada propuesta se asigna a partir de su área temática y subapartado; los colectivos, palancas y territorios se detectan automáticamente.',
    ],
    'categorias': {
        1: 'territorio',        # Eixos bàsics d'actuació
        2: 'fiscalidad',        # 1.1 Economia
        3: 'innovacion',        # 1.2 Indústria
        4: 'energia',           # 1.3 Política energètica
        5: 'innovacion',        # 1.4 Comerç
        6: 'rural',             # 1.5 Agricultura, ramaderia i pesca
        7: 'empleo',            # 1.6 Treball
        8: 'territorio',        # 2.1 Ordenació territorial i administrativa
        9: 'infraestructuras',  # 2.2 Infraestructures, transports i comunicacions
        10: 'energia',          # 2.3 Política ambiental
        11: 'sanidad',          # 3.1 Sanitat
        12: 'social',           # 3.2 Benestar social
        13: 'social',           # 3.3 Igualtat social
        14: 'educacion',        # 3.4 Ensenyament
        15: 'social',           # 3.5 Dona
        16: 'social',           # 3.6 Els joves
        17: 'identidad',        # 4.1 Cultura
        18: 'identidad',        # 4.2 Política lingüística
        19: 'seguridad',        # 5.1 Seguretat i defensa
        20: 'justicia',         # 5.2 Justícia
        21: 'exterior',         # 5.3 Política exterior
    },
    'excepciones': {},
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
