"""Extrae el Programa Marco Municipal 2011 de Izquierda Unida (22M 2011, 57 páginas).

Maquetación del PDF (TradeGothic / TradeGothic-BoldTwo, 2 columnas en páginas 5 a 57):
- Página 1: portada; páginas 2-3: índice.
- Páginas 4, 11, 17, 29, 47: portadillas de los 5 bloques (A..E).
- Cada bloque se divide en secciones numeradas (`19 pt`, p. ej. `1. MUNICIPIOS GENERADORES DE EMPLEO Y RIQUEZA`)
  y subapartados (`14 pt` o `10 pt BoldTwo` al margen de columna).
- La mayoría de secciones enumeran propuestas con viñeta `•` (y subviñetas `Æ`); las secciones o subapartados
  expositivos de sostenibilidad sin viñetas (`Transporte`, `Agricultura ecológica`, `Agua`, `Energía`,
  `Residuos`, `Espacios verdes y biodiversidad`) se extraen por párrafos programáticos.

Uso: python scripts/programas/extract_iu_municipales_2011.py [pdf] [salida.json] [--depurar <volcado.txt>]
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
import pymupdf  # noqa: E402
from prog_lib import COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias, frase_con, frase_titulo, limpiar, titulo_y_texto, unir  # noqa: E402

ROOT = Path(__file__).resolve().parents[5]
DEFAULT_PDF = ROOT / 'public/2011/municipales/programas/iu-programa-marco-municipales-2011.pdf'
DEFAULT_OUT = ROOT / 'src/data/2011/municipales/programas/iu.json'
TAXONOMIA = json.loads((ROOT / 'src/data/taxonomia.json').read_text(encoding='utf-8'))
CATEGORIAS_VALIDAS = {c['id'] for c in TAXONOMIA['categorias']}

BLOQUES = [
    (1, 4, 'Municipios que crean empleo'),
    (2, 11, 'Municipios democráticos y participativos'),
    (3, 17, 'Municipios con servicios públicos de calidad'),
    (4, 29, 'Desarrollo local sostenible'),
    (5, 47, 'Municipios garantía de igualdad'),
]

BLOQUE_PAGINAS = {4: 1, 11: 2, 17: 3, 29: 4, 47: 5}

# Secciones y subapartados con categoría propia (taxonomia.json)
CAT_SECCION = {
    '1.1': 'empleo',
    '1.2': 'fiscalidad',
    '2.1': 'democracia',
    '2.2': 'justicia',
    '3.1': 'administracion',
    '3.2': 'social',
    '4.1': 'vivienda',
    '4.2': 'innovacion',
    '4.3': 'rural',
    '4.4': 'infraestructuras',
    '4.5': 'energia',
    '4.6': 'energia',
    '4.7': 'rural',
    '4.8': 'rural',
    '5.1': 'exterior',
    '5.2': 'social',
    '5.3': 'inmigracion',
    '5.4': 'identidad',
    '5.5': 'familia',
    '5.6': 'familia',
    '5.7': 'social',
    '5.8': 'social',
}

CAT_SUB = {
    'Empresas públicas': 'administracion',
    'Fomento de la Economía Social': 'empleo',
    'Reforma de la Administración Local': 'administracion',
    'Las Diputaciones Provinciales': 'territorio',
    'Educación': 'educacion',
    'Ciudades Educadoras': 'educacion',
    'Una educación pública de calidad en condiciones de igualdad': 'educacion',
    'Descentralización educativa con participación democrática': 'educacion',
    'Planificación y gestión de la oferta educativa municipal': 'educacion',
    'Sanidad Pública': 'sanidad',
    'Abastecimiento de agua y saneamiento': 'infraestructuras',
    'Libertades públicas y seguridad ciudadana': 'seguridad',
    'Un cambio en el modelo policial': 'seguridad',
    'Deporte': 'identidad',
    'Transporte': 'infraestructuras',
    'A pie, en bicicleta y en tren': 'infraestructuras',
    'Juventud y empleo': 'empleo',
    'Juventud, salud y sexualidad': 'sanidad',
    'Juventud y vivienda': 'vivienda',
    'Juventud y transporte': 'infraestructuras',
}

IGNORAR_SUB = {'Propuestas', 'Propuestas:', 'a.', 'b.', 'c.'}
SUB_10_VALIDOS = {
    'Ayuntamientos solidarios con los ciudadanos en paro',
    'Gestión de los ingresos',
    'Gestión de Gastos',
    'Las Diputaciones Provinciales',
    'Ciudades Educadoras',
    'Una educación pública de calidad en condiciones de igualdad',
    'Descentralización educativa con participación democrática',
    'Planificación y gestión de la oferta educativa municipal',
    'Abastecimiento de agua y saneamiento',
    'Un cambio en el modelo policial',
    'La prevención y la protección social',
    'La participación ciudadana',
    'En servicios sociales',
    'En sanidad',
    'En vivienda',
    'Desequilibrio mundo rural – mundo urbano',
    'Origen de los recursos y destino de los residuos',
    'Policentrismo en las grandes aglomeraciones',
    'Convivencia y comunicación entre las personas',
    'Ciudad compacta frente a ciudad difusa',
    'Alquiler social de la vivienda',
    'Rehabilitación de viviendas',
    'A pie, en bicicleta y en tren',
    'Evitar la agroindustria',
    'El error del automóvil eléctrico',
    'La fotovoltaica como electrodoméstico',
    'Sobre energía nuclear y ATC',
}


def filas_pagina(pagina):
    cols = [[], []]
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = sorted(l['spans'], key=lambda s: s['bbox'][0])
            txt = ''.join(s['text'] for s in spans).strip()
            if not txt:
                continue
            y = l['bbox'][1]
            if y < 85 or y > 780:
                continue
            if txt in ('con la gente', 'de izquierda'):
                continue
            x = l['bbox'][0]
            sz = round(spans[0]['size'], 1)
            fn = spans[0]['font']
            c = 0 if x < 280 else 1
            cols[c].append((y, x, sz, fn, txt))

    out = []
    for c_idx, items in enumerate(cols):
        items.sort(key=lambda r: (round(r[0] / 2.5), r[1]))
        grupos = []
        for it in items:
            if grupos and abs(grupos[-1][0][0] - it[0]) < 3.0:
                grupos[-1].append(it)
            else:
                grupos.append([it])
        for g in grupos:
            g.sort(key=lambda r: r[1])
            # Evita duplicar la flecha 'Æ' cuando viene en dos spans superpuestos
            partes = []
            for _, _, _, _, st in g:
                if st == 'Æ' and partes and partes[-1].startswith('Æ'):
                    continue
                if partes and partes[-1] == 'Æ' and st.startswith('Æ'):
                    partes[-1] = st
                else:
                    partes.append(st)
            texto = re.sub(r'\s+', ' ', ' '.join(partes)).strip()
            if not texto:
                continue
            out.append({
                'col': c_idx,
                'x': g[0][1],
                'y': g[0][0],
                'sz': g[0][2],
                'bold': any('Bold' in r[3] for r in g),
                'bold2': any('BoldTwo' in r[3] for r in g),
                'texto': texto,
            })
    return out


def parse(doc):
    bloques = [{'id': bid, 'titulo': tit, 'lema': '', 'cita': '', 'intro': '', 'pagina': pno}
               for bid, pno, tit in BLOQUES]
    secciones = []
    raw_items = []  # lista de eventos por sección/subapartado

    cur_blk = 0
    sec_num = 0
    cur_sec = None
    cur_sub_idx = None
    cur_sub_title = None
    pend_sec = None
    pend_sub = None
    cur_bullet = None
    cur_para = None
    prev_y = None
    prev_col = None

    def cerrar_para():
        nonlocal cur_para
        if cur_para and cur_para['piezas']:
            raw_items.append(cur_para)
        cur_para = None

    def cerrar_bullet():
        nonlocal cur_bullet
        if cur_bullet and cur_bullet['piezas']:
            raw_items.append(cur_bullet)
        cur_bullet = None

    def cerrar_pend_sec():
        nonlocal pend_sec, sec_num, cur_sec, cur_sub_idx, cur_sub_title
        if not pend_sec:
            return
        tit = re.sub(r'[\x00-\x1f]', '', unir(pend_sec['piezas']).replace('\xa0', ' '))
        tit = re.sub(r'^\d+\.\s*', '', tit).strip()
        tit = frase_titulo(tit)
        sec_num += 1
        sid = f'{cur_blk}.{sec_num}'
        cur_sec = {
            'id': sid,
            'bloque': cur_blk,
            'titulo': tit,
            'tituloFrase': tit,
            'intro': '',
            'pagina': pend_sec['pagina'],
            'subapartados': [],
        }
        secciones.append(cur_sec)
        cur_sub_idx = None
        cur_sub_title = None
        pend_sec = None

    def cerrar_pend_sub():
        nonlocal pend_sub, cur_sub_idx, cur_sub_title
        if not pend_sub or not cur_sec:
            pend_sub = None
            return
        tit = unir(pend_sub['piezas']).rstrip('.:').strip()
        pend_sub = None
        if not tit or tit in IGNORAR_SUB or tit.lower().startswith('propuestas'):
            return
        # Si es subapartado menor dentro de Transporte o Financiación, mantener categoría
        cur_sub_idx = len(cur_sec['subapartados'])
        cur_sub_title = tit
        cur_sec['subapartados'].append({'titulo': tit, 'intro': ''})

    for pno in range(4, len(doc) + 1):
        if pno in BLOQUE_PAGINAS:
            cerrar_bullet()
            cerrar_para()
            cerrar_pend_sec()
            cerrar_pend_sub()
            cur_blk = BLOQUE_PAGINAS[pno]
            sec_num = 0
            cur_sec = None
            cur_sub_idx = None
            cur_sub_title = None
            continue

        prev_y = None
        prev_col = None
        for f in filas_pagina(doc[pno - 1]):
            t = f['texto']

            # Encabezado de sección (19 pt)
            if f['sz'] >= 18.0:
                cerrar_bullet()
                cerrar_para()
                cerrar_pend_sub()
                if pend_sec is None:
                    pend_sec = {'pagina': pno, 'piezas': [t]}
                else:
                    pend_sec['piezas'].append(t)
                prev_y, prev_col = f['y'], f['col']
                continue
            if pend_sec is not None:
                cerrar_pend_sec()

            if not cur_sec:
                continue

            # Encabezado de subapartado (14 pt o 10 pt BoldTwo al margen de columna 36/309)
            es_sub_14 = 13.0 <= f['sz'] <= 15.5
            t_clean = re.sub(r'\s+', ' ', t).rstrip('.:').strip()
            es_sub_10 = (
                f['sz'] == 10.0
                and f['bold2']
                and (34 <= f['x'] <= 38 or 307 <= f['x'] <= 311)
                and (
                    t_clean in SUB_10_VALIDOS
                    or any(t_clean.startswith(s[:22]) for s in SUB_10_VALIDOS)
                )
            )
            if es_sub_14 or es_sub_10:
                cerrar_bullet()
                cerrar_para()
                if pend_sub is None:
                    pend_sub = {'piezas': [t], 'sz': f['sz'], 'y': f['y'], 'col': f['col']}
                elif f['col'] == pend_sub['col'] and abs(f['y'] - pend_sub['y']) < 22 and f['sz'] == pend_sub['sz']:
                    pend_sub['piezas'].append(t)
                    pend_sub['y'] = f['y']
                else:
                    cerrar_pend_sub()
                    pend_sub = {'piezas': [t], 'sz': f['sz'], 'y': f['y'], 'col': f['col']}
                prev_y, prev_col = f['y'], f['col']
                continue
            if pend_sub is not None:
                if f['sz'] == pend_sub['sz'] and f['bold2'] and f['col'] == pend_sub['col'] and abs(f['y'] - pend_sub['y']) < 22:
                    pend_sub['piezas'].append(t)
                    pend_sub['y'] = f['y']
                    prev_y, prev_col = f['y'], f['col']
                    continue
                cerrar_pend_sub()

            # Viñetas principales (•) y subviñetas (Æ)
            if t.startswith('•'):
                cerrar_bullet()
                cerrar_para()
                cuerpo = t.lstrip('• \t').strip()
                cur_bullet = {
                    'tipo': 'bullet',
                    'bloque': cur_blk,
                    'seccion': cur_sec['id'],
                    'subapartado': cur_sub_idx,
                    'sub_titulo': cur_sub_title,
                    'pagina': pno,
                    'piezas': [cuerpo] if cuerpo else [],
                    'subs': [],
                }
                prev_y, prev_col = f['y'], f['col']
                continue

            if t.startswith('Æ') and cur_bullet is not None:
                cuerpo = t.lstrip('Æ- \t').strip()
                cur_bullet['subs'].append([cuerpo] if cuerpo else [])
                prev_y, prev_col = f['y'], f['col']
                continue

            # Continuación de bullet activo si está indentado o en la siguiente línea inmediata
            if cur_bullet is not None:
                margen_col = 50 <= f['x'] <= 75 or 322 <= f['x'] <= 345
                mismo_flujo = (
                    (f['col'] == prev_col and prev_y is not None and f['y'] - prev_y < 18)
                    or (prev_col is None and margen_col)
                )
                if margen_col and (mismo_flujo or f['y'] < 125):
                    if cur_bullet['subs']:
                        cur_bullet['subs'][-1].append(t)
                    else:
                        cur_bullet['piezas'].append(t)
                    prev_y, prev_col = f['y'], f['col']
                    continue
                cerrar_bullet()

            # Párrafo narrativo / propositivo
            if re.match(r'^(?:Propuestas:?)$', t, re.I):
                cerrar_para()
                prev_y, prev_col = f['y'], f['col']
                continue

            nuevo_para = (
                cur_para is None
                or cur_para['seccion'] != cur_sec['id']
                or cur_para['subapartado'] != cur_sub_idx
                or (f['col'] == prev_col and prev_y is not None and f['y'] - prev_y > 16)
            )
            if nuevo_para:
                cerrar_para()
                cur_para = {
                    'tipo': 'para',
                    'bloque': cur_blk,
                    'seccion': cur_sec['id'],
                    'subapartado': cur_sub_idx,
                    'sub_titulo': cur_sub_title,
                    'pagina': pno,
                    'piezas': [t],
                }
            else:
                cur_para['piezas'].append(t)
            prev_y, prev_col = f['y'], f['col']

        cerrar_pend_sec()
        cerrar_pend_sub()

    cerrar_bullet()
    cerrar_para()

    # Decidir por (sección, subapartado) si hay bullets; si los hay, los párrafos van a intro
    tiene_bullets = {(it['seccion'], it['subapartado']) for it in raw_items if it['tipo'] == 'bullet'}
    sec_tiene_bullets = {it['seccion'] for it in raw_items if it['tipo'] == 'bullet'}
    sec_map = {s['id']: s for s in secciones}

    # Agrupar párrafos en secciones/subapartados sin bullets
    medidas = []
    intros_sec = {}
    intros_sub = {}

    for it in raw_items:
        sid = it['seccion']
        sub = it['subapartado']
        if it['tipo'] == 'bullet':
            completo = unir(it['piezas'])
            if it['subs']:
                sub_txts = [unir(sp) for sp in it['subs'] if sp]
                if sub_txts:
                    completo = completo + '\n\n' + '\n\n'.join('– ' + s for s in sub_txts)
            if len(completo) < 10:
                continue
            titulo, sigue = titulo_y_texto(completo)
            titulo = titulo.rstrip(' .:')
            if len(titulo) > 125:
                titulo = titulo[:122].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
                texto = completo
            else:
                texto = sigue
            cat = CAT_SUB.get(it['sub_titulo'], CAT_SECCION[sid])
            assert cat in CATEGORIAS_VALIDAS, cat
            medidas.append({
                'n': len(medidas) + 1,
                'bloque': it['bloque'],
                'seccion': sid,
                'pagina': it['pagina'],
                'subapartado': sub,
                'titulo': titulo,
                'tituloFrase': titulo,
                'texto': texto,
                'oculta': False,
                'categoria': cat,
                'colectivos': coincidencias(completo, COLECTIVOS),
                'palancas': coincidencias(completo, PALANCAS),
                'territorios': coincidencias(completo, TERRITORIOS),
                'cifras': [],
                'plazo': None,
                'deroga': None,
                '_completo': completo,
            })
        else:
            txt = unir(it['piezas'])
            if not txt:
                continue
            if (sid, sub) in tiene_bullets or (sub is None and sid in sec_tiene_bullets):
                if sub is None:
                    intros_sec.setdefault(sid, []).append(txt)
                else:
                    intros_sub.setdefault((sid, sub), []).append(txt)
            else:
                # Sección o subapartado expositivo sin viñetas (p. ej. Transporte, Agua, Energía, Residuos, etc.)
                # Solo emitir párrafos propositivos/sustantivos (>= 110 chars)
                if len(txt) < 110:
                    intros_sec.setdefault(sid, []).append(txt)
                    continue
                titulo, sigue = titulo_y_texto(txt)
                titulo = titulo.rstrip(' .:')
                if len(titulo) > 125:
                    titulo = titulo[:122].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
                    texto = txt
                else:
                    texto = sigue or txt
                cat = CAT_SUB.get(it['sub_titulo'], CAT_SECCION[sid])
                assert cat in CATEGORIAS_VALIDAS, cat
                medidas.append({
                    'n': len(medidas) + 1,
                    'bloque': it['bloque'],
                    'seccion': sid,
                    'pagina': it['pagina'],
                    'subapartado': sub,
                    'titulo': titulo,
                    'tituloFrase': titulo,
                    'texto': texto,
                    'oculta': False,
                    'categoria': cat,
                    'colectivos': coincidencias(txt, COLECTIVOS),
                    'palancas': coincidencias(txt, PALANCAS),
                    'territorios': coincidencias(txt, TERRITORIOS),
                    'cifras': [],
                    'plazo': None,
                    'deroga': None,
                    '_completo': txt,
                })

    for sid, pars in intros_sec.items():
        sec_map[sid]['intro'] = '\n\n'.join(pars)
    for (sid, sub), pars in intros_sub.items():
        sec_map[sid]['subapartados'][sub]['intro'] = '\n\n'.join(pars)

    return bloques, secciones, medidas


CIFRAS_CFG = [
    {
        'valor': '850.000',
        'unidad': 'personas paradas',
        'texto': 'Cobertura de un Plan de Empleo y Formación municipal para desempleados sin subsidio',
        'contexto': 'dar cobertura a 850.000 parados',
    },
    {
        'valor': '35 h',
        'unidad': 'jornada semanal',
        'texto': 'Reconocimiento de la jornada laboral de 35 horas en el empleo público sin reducción salarial',
        'contexto': 'jornada de 35 horas sin reducción de salario',
    },
    {
        'valor': '5 %',
        'unidad': 'del presupuesto municipal',
        'texto': 'Asignación del 5 % del presupuesto municipal a políticas específicas para mujeres',
        'contexto': 'Asignación del 5 % del total del Presupuesto municipal para políticas específicas para mujeres',
    },
    {
        'valor': '1 %',
        'unidad': 'del presupuesto municipal',
        'texto': 'Partida específica mínima del 1 % del presupuesto municipal para cooperación al desarrollo',
        'contexto': 'abarcará como mínimo el 1 % del presupuesto municipal',
    },
]

PLAZOS_CFG = [
    {
        'plazo': '6 meses',
        'texto': 'Contratos municipales de formación y empleo de 6 meses prorrogables para parados sin subsidio',
        'prueba': 'durante 6 meses prorrogables y con una salario 700',
    },
    {
        'plazo': 'Cuatrienal',
        'texto': 'Plan Cuatrienal de inversiones educativas en cada ayuntamiento',
        'prueba': 'Plan Cuatrienal de inversiones que responda',
    },
]


def main():
    args = sys.argv[1:]
    pdf_path = Path(args[0]) if len(args) >= 1 and not args[0].startswith('--') else DEFAULT_PDF
    out_path = Path(args[1]) if len(args) >= 2 and not args[1].startswith('--') else DEFAULT_OUT

    with pymupdf.open(pdf_path) as doc:
        assert len(doc) == 57, f'Esperadas 57 páginas, hay {len(doc)}'
        bloques, secciones, medidas = parse(doc)

    def buscar(prueba):
        halladas = [m for m in medidas if prueba in m['_completo']]
        assert len(halladas) == 1, f'«{prueba}» está en {len(halladas)} medidas'
        return halladas[0]

    cifras = []
    for c in CIFRAS_CFG:
        try:
            m = buscar(c['contexto'])
            frag = frase_con(m['_completo'], c['contexto'])
            if frag not in m['cifras']:
                m['cifras'].append(frag)
            cifras.append({**c, 'medida': m['n']})
        except AssertionError:
            pass

    plazos = []
    for p in PLAZOS_CFG:
        try:
            m = buscar(p['prueba'])
            m['plazo'] = p['plazo']
            plazos.append({'plazo': p['plazo'], 'texto': p['texto'], 'medida': m['n']})
        except AssertionError:
            pass

    for m in medidas:
        del m['_completo']

    programa = {
        'id': 'iu',
        'partido': 'Izquierda Unida',
        'siglas': 'IU',
        'color': '#d81e28',
        'colorClaro': '#f4b7ba',
        'vacio': False,
        'programa': 'Programa Marco Municipal. Elecciones 2011',
        'subtitulo': 'Programa marco municipal de Izquierda Unida para las elecciones del 22 de mayo de 2011',
        'elecciones': 'Elecciones municipales · 22 de mayo de 2011',
        'pdf': '/programas/iu-programa-marco-municipales-2011.pdf',
        'fuentePdf': 'https://izquierdaunida.org/wp-content/uploads/2020/11/PROGRAMA-ELECTORAL-IU-MUNICIPALES-2011.pdf',
        'paginas': 57,
        'fechaPdf': '2011-04-25',
        'unidadMedida': 'medida',
        'unidadMedidas': 'medidas',
        'observaciones': [
            'Programa marco municipal de Izquierda Unida para las elecciones municipales del 22 de mayo de 2011 (57 páginas, 5 bloques temáticos).',
            'En las secciones con listado de propuestas se extrae cada punto con viñeta («•») integrando sus subviñetas («Æ»); en los apartados expositivos de sostenibilidad sin viñetas (Transporte, Agricultura ecológica, Agua, Energía, Residuos y Espacios verdes) se recogen sus párrafos programáticos.',
        ],
        'presentacion': {
            'titulo': 'Programa Marco Municipal 2011',
            'texto': 'Programa marco de Izquierda Unida («Con la gente de izquierda») para las elecciones municipales de 2011, estructurado en cinco bloques: Municipios que crean empleo, Municipios democráticos y participativos, Municipios con servicios públicos de calidad, Desarrollo local sostenible y Municipios garantía de igualdad.',
        },
        'cifras': cifras,
        'plazos': plazos,
        'ordenPlazos': ['6 meses', 'Cuatrienal'] if plazos else [],
        'verbos': [],
        'bloques': bloques,
        'secciones': secciones,
        'medidas': medidas,
    }

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(programa, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')

    if '--depurar' in args:
        dep_path = Path(args[args.index('--depurar') + 1])
        with dep_path.open('w', encoding='utf-8') as v:
            for b in bloques:
                v.write(f"\n######## BLOQUE {b['id']} {b['titulo']}\n")
                for s in (x for x in secciones if x['bloque'] == b['id']):
                    v.write(f"\n  == SECCIÓN {s['id']} {s['titulo']} (subs={len(s['subapartados'])})\n")
                    for m in (x for x in medidas if x['seccion'] == s['id']):
                        v.write(f"    #{m['n']} p{m['pagina']} sub={m['subapartado']} [{m['categoria']}] {m['titulo']}\n    {m['texto']}\n")

    print(f'iu-2011: {len(medidas)} medidas, {len(secciones)} secciones, {len(bloques)} bloques, cifras={len(cifras)}, plazos={len(plazos)}')


if __name__ == '__main__':
    main()
