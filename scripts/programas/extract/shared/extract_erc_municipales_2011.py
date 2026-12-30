"""Extrae el Programa marc Eleccions Municipals 2011 d'Esquerra Republicana de Catalunya (22M 2011, 80 páginas, catalán).

Maquetación del PDF (DINNextLTPro + HelveticaNeueLTPro-Lt):
- Página 7: «Introducció» (Marc Sanglas, Secretari de Política Municipal).
- Páginas 9 a 53: 4 bloques principales («Promoció local», «Espai cívic», «Cohesió social», «Ciutadania»),
  divididos en secciones numeradas (`14 pt Bold`, p. ej. `1. Turisme`) y subapartados (`12 pt`/`10.2 pt Bold`).
  Cada propuesta viene encabezada por raya (`—`). Los recuadros finales de «Experiències municipals» se omiten.
- Páginas 55 a 78: «Annex: Programa marc de les JERC» (9 apartados temáticos de juventud en párrafos propositivos).

Uso: python scripts/programas/extract_erc_municipales_2011.py [pdf] [salida.json] [--depurar <volcado.txt>]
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
import pymupdf  # noqa: E402
from cat_common import clasificar_titulo, ejecutar_programa, unir_lineas  # noqa: E402

BLOQUES_DEF = [
    (1, 9, 'Promoció local'),
    (2, 17, 'Espai cívic'),
    (3, 33, 'Cohesió social'),
    (4, 47, 'Ciutadania'),
    (5, 55, 'Annex: Programa marc de les JERC'),
]

BLOQUE_INICIO = {9: 1, 17: 2, 33: 3, 47: 4}

CAT_SECCION = {
    '1.1': 'innovacion',
    '1.2': 'empleo',
    '1.3': 'empleo',
    '1.4': 'administracion',
    '1.5': 'innovacion',
    '2.1': 'energia',
    '2.2': 'vivienda',
    '2.3': 'vivienda',
    '2.4': 'infraestructuras',
    '2.5': 'seguridad',
    '3.1': 'educacion',
    '3.2': 'identidad',
    '3.3': 'sanidad',
    '3.4': 'social',
    '3.5': 'inmigracion',
    '3.6': 'identidad',
    '3.7': 'identidad',
    '3.8': 'justicia',
    '4.1': 'social',
    '4.2': 'social',
    '4.3': 'exterior',
    '4.4': 'social',
    '4.5': 'democracia',
    '5.1': 'empleo',
    '5.2': 'educacion',
    '5.3': 'vivienda',
    '5.4': 'sanidad',
    '5.5': 'infraestructuras',
    '5.6': 'democracia',
    '5.7': 'social',
    '5.8': 'inmigracion',
    '5.9': 'identidad',
}

VERBO_ACCION_JERC = re.compile(
    r'^(?:Potenciar|Impulsar|Vetllar|Crear|Facilitar|Habilitar|Elaborar|Incentivar|Incorporar|Millorar|'
    r'Aprovar|Reforçar|Desenvolupar|Ampliar|Assegurar|Reduir|Exigir|Reclamar|Defensar|Donar|Oferir|'
    r'Reconèixer|Preveure|Recuperar|Obrir|Adaptar|Evitar|Eliminar|Mantenir|Estudiar|Realitzar|Organitzar|'
    r'Dissenyar|Constituir|Sensibilitzar|Treballar|Aplicar|Revisar|Regular|Integrar|Connectar|Dotar|'
    r'Convertir|Acompanyar|Assessorar|Col·laborar|Coordinar|Subvencionar|Bonificar|Eximir|Publicar|'
    r'Informar|Formar|Educar|Ajudar|Promoure|Garantir|Fomentar|Establir|Redirigir|Construir|'
    r'Reforçarem|Impulsarem|Crearem|Promourem|Garantirem|Vetllarem|Apostem|Cal )\b'
)


def filas_pagina(pagina):
    items = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = sorted(l['spans'], key=lambda s: s['bbox'][0])
            txt = ''.join(s['text'] for s in spans).strip()
            if not txt:
                continue
            y = l['bbox'][1]
            if y < 55 or y > 780:
                continue
            x = l['bbox'][0]
            sz = round(spans[0]['size'], 1)
            fn = spans[0]['font']
            if sz == 48.0 and txt.isdigit():
                continue
            items.append((y, x, sz, fn, txt))

    items.sort(key=lambda r: (round(r[0] / 2.5), r[1]))
    grupos = []
    for it in items:
        if grupos and abs(grupos[-1][0][0] - it[0]) < 3.0:
            grupos[-1].append(it)
        else:
            grupos.append([it])

    out = []
    for g in grupos:
        g.sort(key=lambda r: r[1])
        texto = ' '.join(r[4] for r in g).strip()
        out.append({
            'x': g[0][1],
            'y': g[0][0],
            'sz': g[0][2],
            'fn': g[0][3],
            'bold': any('Bold' in r[3] for r in g),
            'texto': texto,
        })
    return out


def presentacion(doc):
    piezas = []
    for f in filas_pagina(doc[6]):  # p. 7
        if f['sz'] == 9.5 and not f['bold'] and f['y'] < 730:
            piezas.append(f['texto'])
    return unir_lineas(piezas)


def parse(doc):
    bloques = [{'id': bid, 'titulo': tit, 'pagina': pno, 'intro': ''} for bid, pno, tit in BLOQUES_DEF]
    secciones = []
    medidas = []

    # --- Parte 1: Bloques 1..4 (pp. 9..53) ---
    cur_blk = 0
    sec_num = 0
    cur_sec = None
    cur_sub = None
    skip_exp = False
    actual = None
    intro_sec = []
    prev_y = None

    def cerrar_medida():
        nonlocal actual
        if actual and actual['piezas']:
            medidas.append({
                'bloque': actual['bloque'],
                'seccion': actual['seccion'],
                'subapartado': actual['subapartado'],
                'pagina': actual['pagina'],
                'piezas': actual['piezas'],
            })
        actual = None

    def volcar_intro():
        if cur_sec and intro_sec:
            txt = unir_lineas(intro_sec)
            if txt:
                cur_sec['intro'] = (cur_sec['intro'] + '\n\n' + txt).strip() if cur_sec['intro'] else txt
            intro_sec.clear()

    for pno in range(9, 54):
        if pno in BLOQUE_INICIO:
            cerrar_medida()
            volcar_intro()
            cur_blk = BLOQUE_INICIO[pno]
            sec_num = 0
            cur_sec = None
            cur_sub = None
            skip_exp = False

        prev_y = None
        for f in filas_pagina(doc[pno - 1]):
            t = f['texto']

            # Título del bloque (28 pt Light)
            if f['sz'] >= 26.0:
                continue

            # Experiències municipals (18 pt Light)
            if f['sz'] >= 17.0 and 'Experiències' in t:
                cerrar_medida()
                skip_exp = True
                continue

            # Sección numerada (14 pt Bold)
            if 13.5 <= f['sz'] <= 15.0 and f['bold']:
                m = re.match(r'^(\d+)\.\s*(.+)$', t)
                if m:
                    cerrar_medida()
                    volcar_intro()
                    skip_exp = False
                    sec_tit = m.group(2).strip()
                    if sec_tit.upper().startswith('JOVENTUT'):
                        # Remite al anexo de las JERC (bloque 5)
                        cur_sec = None
                        continue
                    sec_num += 1
                    sid = f'{cur_blk}.{sec_num}'
                    cur_sec = {
                        'id': sid,
                        'bloque': cur_blk,
                        'titulo': sec_tit,
                        'pagina': pno,
                        'categoria': CAT_SECCION.get(sid, clasificar_titulo(sec_tit)),
                        'subapartados': [],
                        'intro': '',
                    }
                    secciones.append(cur_sec)
                    cur_sub = None
                elif cur_sec and cur_sec['pagina'] == pno:
                    cur_sec['titulo'] += ' ' + t
                prev_y = f['y']
                continue

            if skip_exp or not cur_sec:
                prev_y = f['y']
                continue

            # Subapartados (12 pt Bold o 10.2 pt Bold)
            if (10.0 <= f['sz'] <= 12.5) and f['bold']:
                cerrar_medida()
                if cur_sec['subapartados'] and prev_y is not None and f['y'] - prev_y < 16:
                    cur_sec['subapartados'][-1]['titulo'] += ' ' + t
                else:
                    cur_sub = len(cur_sec['subapartados'])
                    cur_sec['subapartados'].append({'titulo': t, 'intro': ''})
                prev_y = f['y']
                continue

            # Propuestas encabezadas por '—'
            if t.startswith('—'):
                cerrar_medida()
                volcar_intro()
                cuerpo = t.lstrip('— \t').strip()
                actual = {
                    'bloque': cur_blk,
                    'seccion': cur_sec['id'],
                    'subapartado': cur_sub,
                    'pagina': pno,
                    'piezas': [cuerpo] if cuerpo else [],
                }
                prev_y = f['y']
                continue

            if actual is not None and f['sz'] == 9.5:
                # Si hay un salto vertical grande y empieza un párrafo introductorio no sangrado
                if prev_y is not None and f['y'] - prev_y > 18 and f['x'] < 102 and f['x'] not in (85.0, 85.1, 85.3, 85.4, 85.5, 85.6, 85.7, 85.8):
                    cerrar_medida()
                elif f['x'] < 75 and pno % 2 == 0 and f['y'] > 70:
                    # En página par, el cuerpo normal de texto (no bullet) empieza en x=68, el bullet en x=85
                    cerrar_medida()
                elif f['x'] < 105 and pno % 2 == 1 and f['y'] > 70:
                    # En página impar, texto normal en x=96, bullet en x=113
                    cerrar_medida()
                else:
                    actual['piezas'].append(t)
                    prev_y = f['y']
                    continue

            if actual is None and f['sz'] == 9.5:
                intro_sec.append(t)

            prev_y = f['y']

    cerrar_medida()
    volcar_intro()

    # --- Parte 2: Bloque 5 (Annex JERC, pp. 59..78) ---
    jerc_sec_num = 0
    jerc_sec = None
    jerc_sub = None
    jerc_paras = []  # lista de (sub_idx, pagina, piezas)
    cur_para = None

    def cerrar_jerc_para():
        nonlocal cur_para
        if cur_para and cur_para['piezas']:
            jerc_paras.append(cur_para)
        cur_para = None

    def cerrar_jerc_sec():
        nonlocal jerc_sec
        cerrar_jerc_para()
        if not jerc_sec or not jerc_paras:
            jerc_paras.clear()
            return
        # Separar párrafos introductorios iniciales de los párrafos de propuesta
        empezado = False
        intro_piezas = []
        for pr in jerc_paras:
            txt = unir_lineas(pr['piezas'])
            if not txt:
                continue
            if not empezado and not pr.get('es_guion') and pr['subapartado'] is None and not VERBO_ACCION_JERC.match(txt):
                intro_piezas.append(txt)
            else:
                empezado = True
                if len(txt) >= 20:
                    medidas.append({
                        'bloque': 5,
                        'seccion': jerc_sec['id'],
                        'subapartado': pr['subapartado'],
                        'pagina': pr['pagina'],
                        'completo': txt,
                    })
        if intro_piezas:
            jerc_sec['intro'] = '\n\n'.join(intro_piezas)
        jerc_paras.clear()

    for pno in range(59, len(doc) + 1):
        prev_y = None
        for f in filas_pagina(doc[pno - 1]):
            t = f['texto']
            if f['sz'] >= 26.0:
                cerrar_jerc_sec()
                jerc_sec_num += 1
                sid = f'5.{jerc_sec_num}'
                jerc_sec = {
                    'id': sid,
                    'bloque': 5,
                    'titulo': t,
                    'pagina': pno,
                    'categoria': CAT_SECCION.get(sid, clasificar_titulo(t)),
                    'subapartados': [],
                    'intro': '',
                }
                secciones.append(jerc_sec)
                jerc_sub = None
                prev_y = f['y']
                continue

            if not jerc_sec:
                continue

            if 10.0 <= f['sz'] <= 12.5 and f['bold']:
                cerrar_jerc_para()
                jerc_sub = len(jerc_sec['subapartados'])
                jerc_sec['subapartados'].append({'titulo': t, 'intro': ''})
                prev_y = f['y']
                continue

            if f['sz'] == 9.5:
                if t.startswith('—'):
                    cerrar_jerc_para()
                    cuerpo = t.lstrip('— \t').strip()
                    cur_para = {'subapartado': jerc_sub, 'pagina': pno, 'es_guion': True, 'piezas': [cuerpo] if cuerpo else []}
                elif cur_para is None or (prev_y is not None and f['y'] - prev_y > 16):
                    cerrar_jerc_para()
                    cur_para = {'subapartado': jerc_sub, 'pagina': pno, 'es_guion': False, 'piezas': [t]}
                else:
                    cur_para['piezas'].append(t)
                prev_y = f['y']

    cerrar_jerc_sec()
    return bloques, secciones, medidas


CFG = {
    'id': 'erc',
    'partido': 'Esquerra Republicana de Catalunya',
    'siglas': 'ERC',
    'comunidad': 'Cataluña',
    'color': '#ffb232',
    'claro': '#ffefc7',
    'programa': 'Programa marc Municipals 2011',
    'subtitulo': 'Programa marc d’Esquerra Republicana de Catalunya per a les eleccions municipals del 22 de maig de 2011',
    'elecciones': 'Elecciones municipales · 22 de mayo de 2011',
    'pdf': '/programas/erc-municipales-2011.pdf',
    'fuente': 'https://wayback.padicat.cat/wayback/20140513181458id_/http://www.esquerra.cat/partit/programes/m2011_programa.pdf',
    'paginas': 80,
    'fecha': '2011-03-11',
    'unidad': 'propuesta',
    'unidades': 'propuestas',
    'presentacion_titulo': 'Introducció (Marc Sanglas, Secretari de Política Municipal)',
    'presentacion': presentacion,
    'observaciones': [
        'Programa marc oficial d’Esquerra Republicana de Catalunya per a les eleccions municipals del 22 de maig de 2011 (80 pàgines, en català, arxivat a PADICAT).',
        'Recull les propostes amb guió («—») dels quatre eixos principals (Promoció local, Espai cívic, Cohesió social i Ciutadania), així com les propostes de l’Annex de les JERC (pàgines 55-78); els reculls d’«Experiències municipals» queden fora.',
    ],
    'cifras': [
        {
            'valor': '50 %',
            'unidad': 'reserva mínima de sòl per a HPO',
            'texto': 'Incrementar fins al 50 % la reserva mínima per a habitatge protegit en sòl adquirit',
            'contexto': 'incrementar la reserva mínima per habitatge protegit al 50%',
        },
        {
            'valor': '0,7 %',
            'unidad': 'dels tributs municipals',
            'texto': 'Dedicar el 0,7 % dels tributs municipals a cooperació al desenvolupament',
            'contexto': 'Dedicar el 0,7% dels tributs municipals a polítiques de cooperació',
        },
        {
            'valor': '16 %',
            'unidad': 'població immigrada',
            'texto': 'Llindar de referència per consensuar l’espai comú de convivència municipal',
            'contexto': 'cert percentatge d’immigració —16%—',
        },
    ],
    'plazos': [
        {
            'plazo': '4 anys',
            'texto': 'Pla director municipal de cooperació amb escenari econòmic per als propers 4 anys',
            'prueba': 'escenari econòmic per als propers 4 anys',
        },
    ],
    'orden_plazos': ['4 anys'],
    'deroga': {},
    'excepciones': {},
}


if __name__ == '__main__':
    ejecutar_programa(CFG, parse)
