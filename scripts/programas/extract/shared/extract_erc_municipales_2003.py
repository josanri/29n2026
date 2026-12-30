"""Extrae el Programa marc Eleccions Municipals 2003 d'Esquerra Republicana de Catalunya (25M 2003, 102 pp., catalán).

Maquetación del PDF (ArialMT / Arial-BoldMT):
- Página 3: índice; página 4: «Presentació» (Jaume Oliveras, Secretari de Política Municipal).
- Páginas 5 a 10: «Manifest municipalista 2003» (4 ejes programáticos).
- Páginas 11 a 102: 5 bloques («L'ajuntament», «La ciutat sostenible», «La ciutat emprenadora», «La ciutat de les
  persones», «La ciutat participativa») con 22 secciones temáticas. Cada sección culmina en un bloque
  «ACTUACIONS SIGNIFICATIVES EN L'ÀMBIT DE ...» con las propuestas concretas (sangradas en `x >= 100`).

Uso: python scripts/programas/extract_erc_municipales_2003.py [pdf] [salida.json] [--depurar <volcado.txt>]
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
    (1, 11, "L'Ajuntament"),
    (2, 20, 'La ciutat sostenible'),
    (3, 48, 'La ciutat emprenadora'),
    (4, 57, 'La ciutat de les persones'),
    (5, 97, 'La ciutat participativa'),
]

SECCIONES_DEF = [
    ('1.1', 1, 'Les hisendes locals', 'fiscalidad', 11, 'HISENDA LOCAL'),
    ('1.2', 1, 'Recursos humans i organització', 'administracion', 19, 'RECURSOS HUMANS'),
    ('2.1', 2, 'Urbanisme', 'vivienda', 20, 'URBANISME'),
    ('2.2', 2, 'Medi ambient', 'energia', 36, 'MEDI AMBIENT'),
    ('2.3', 2, 'Habitatge', 'vivienda', 40, 'HABITATGE'),
    ('2.4', 2, 'Serveis viaris i transport públic', 'infraestructuras', 45, 'SERVEIS VIARIS'),
    ('3.1', 3, 'Comerç', 'empleo', 48, 'COMERÇ'),
    ('3.2', 3, 'Turisme', 'innovacion', 52, 'TURISME'),
    ('3.3', 3, 'Promoció econòmica i ocupació', 'empleo', 52, 'PROMOCIÓ ECONÒMICA'),
    ('3.4', 3, 'Agricultura i pesca', 'rural', 56, 'AGRICULTURA'),
    ('4.1', 4, 'Serveis socials', 'social', 57, 'SERVEIS SOCIALS'),
    ('4.2', 4, 'Sanitat i salubritat pública', 'sanidad', 70, 'SANITAT'),
    ('4.3', 4, 'Esports', 'identidad', 72, 'ESPORT'),
    ('4.4', 4, 'Educació', 'educacion', 75, 'EDUCATIU'),
    ('4.5', 4, 'Cultura', 'identidad', 80, 'CULTURA'),
    ('4.6', 4, 'Política lingüística', 'identidad', 84, 'POLÍTICA LINGÜÍSTICA'),
    ('4.7', 4, 'Joventut', 'familia', 86, 'JOVENTUT'),
    ('4.8', 4, 'Cooperació al desenvolupament', 'exterior', 92, 'COOPERACIÓ'),
    ('4.9', 4, 'Seguretat ciutadana i protecció civil', 'seguridad', 93, 'SEGURETAT CIUTADANA'),
    ('5.1', 5, 'Participació ciutadana', 'democracia', 97, 'PARTICIPACIÓ'),
    ('5.2', 5, 'Informació i comunicació', 'identidad', 99, 'INFORMACIÓ I LA'),
    ('5.3', 5, 'Noves tecnologies', 'innovacion', 100, 'NOVES TECNOLOGIES'),
]

BLOQUE_TITULOS_UP = {
    "L'AJUNTAMENT",
    'LA CIUTAT SOSTENIBLE',
    'LA CIUTAT EMPRENADORA',
    'LA CIUTAT DE LES PERSONES',
    'LA CIUTAT PARTICIPATIVA',
}


def filas_pagina(pagina):
    items = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = sorted(l['spans'], key=lambda s: s['bbox'][0])
            txt = ''.join(s['text'] for s in spans).strip()
            if not txt:
                continue
            y = l['bbox'][1]
            if y < 55 or y > 775:
                continue
            items.append((y, l['bbox'][0], round(spans[0]['size'], 1), spans[0]['font'], txt))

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
        if '¡Error!' in texto:
            texto = re.sub(r'¡Error![^.]+\.', '', texto).strip()
        if not texto:
            continue
        out.append({
            'x': g[0][1],
            'y': g[0][0],
            'sz': g[0][2],
            'bold': any('Bold' in r[3] for r in g),
            'texto': texto,
        })
    return out


def presentacion(doc):
    piezas = []
    for f in filas_pagina(doc[3]):  # p. 4
        if not f['bold'] and f['y'] < 595:
            piezas.append(f['texto'])
    return unir_lineas(piezas)


def parse(doc):
    bloques = [{'id': bid, 'titulo': tit, 'pagina': pno, 'intro': ''} for bid, pno, tit in BLOQUES_DEF]
    secciones = [
        {
            'id': sid,
            'bloque': bid,
            'titulo': tit,
            'pagina': pno,
            'categoria': cat,
            'subapartados': [],
            'intro': '',
        }
        for sid, bid, tit, cat, pno, _ in SECCIONES_DEF
    ]
    sec_by_kw = [(kw, sid) for sid, _, _, _, _, kw in SECCIONES_DEF]
    sec_map = {s['id']: s for s in secciones}
    medidas = []

    cur_sec_id = None
    in_act = False
    pend_act = False
    cur_para = None
    raw_paras = []  # (sec_id, pagina, bold_first, piezas)

    def cerrar_para():
        nonlocal cur_para
        if cur_para and cur_para['piezas']:
            raw_paras.append(cur_para)
        cur_para = None

    for pno in range(11, len(doc) + 1):
        prev_y = None
        for f in filas_pagina(doc[pno - 1]):
            t = f['texto']

            # Ignorar títulos de bloque en mayúsculas o cabeceras de diagnóstico intermedias
            if f['bold'] and (t.upper() in BLOQUE_TITULOS_UP or (t.upper() in ('RECURSOS HUMANS I ORGANITZACIÓ', 'HABITATGE') and pno in (19, 40))):
                cerrar_para()
                in_act = False
                pend_act = False
                prev_y = f['y']
                continue

            # Inicio de «ACTUACIONS SIGNIFICATIVES EN L'ÀMBIT ...»
            if f['bold'] and 'ACTUACIONS SIGNIFICATIVES' in t.upper():
                cerrar_para()
                in_act = True
                pend_act = True
                # Identificar a qué sección pertenece
                matched = None
                for kw, sid in sec_by_kw:
                    if kw in t.upper():
                        matched = sid
                        break
                if matched:
                    cur_sec_id = matched
                prev_y = f['y']
                continue

            if pend_act and f['bold'] and t.isupper():
                for kw, sid in sec_by_kw:
                    if kw in t.upper():
                        cur_sec_id = sid
                        break
                pend_act = False
                prev_y = f['y']
                continue
            pend_act = False

            if not in_act or not cur_sec_id:
                prev_y = f['y']
                continue

            # Fin del bloque de actuaciones si aparece un subtítulo de diagnóstico de la siguiente sección en x=85
            if f['x'] < 92 and not f['bold'] and re.match(r'^[A-ZÀ-Ú]', t) and len(t) > 35:
                # Comprobar si es prosa expositiva de transición fuera de ACTUACIONS
                if cur_para is None or (prev_y is not None and f['y'] - prev_y > 18):
                    # Mantener solo si son letras a) b) c) o guiones; si es prosa larga en x=85 tras ACTUACIONS, ignorar
                    pass

            # Dentro de ACTUACIONS SIGNIFICATIVES, cada párrafo en x >= 85 separado por dy > 16 es un punto o título
            nuevo = cur_para is None or (prev_y is not None and f['y'] - prev_y > 16)
            if nuevo:
                cerrar_para()
                cur_para = {
                    'sec': cur_sec_id,
                    'pagina': pno,
                    'x': f['x'],
                    'bold': f['bold'],
                    'piezas': [t],
                }
            else:
                cur_para['piezas'].append(t)
            prev_y = f['y']

    cerrar_para()

    # Agrupar títulos breves en negrita (subapartados o enunciados) con sus propuestas
    por_sec = {}
    for rp in raw_paras:
        por_sec.setdefault(rp['sec'], []).append(rp)

    for sid, _, _, _, _, _ in SECCIONES_DEF:
        sec_obj = sec_map[sid]
        lista = por_sec.get(sid, [])
        cur_sub = None
        i = 0
        while i < len(lista):
            rp = lista[i]
            txt = unir_lineas(rp['piezas'])
            if not txt or txt in ('–', '-', '•', ''):
                i += 1
                continue
            # Si es un epígrafe corto sin verbo/punto al final en negrita y le sigue texto normal, úsalo como subapartado o título
            es_etiqueta = rp['bold'] and len(txt) < 70 and not txt.endswith('.') and not txt.endswith(':')
            if es_etiqueta and i + 1 < len(lista) and not lista[i + 1]['bold']:
                # Si la siguiente línea también es corta (una lista de subpuntos) o párrafo normal
                cur_sub = len(sec_obj['subapartados'])
                sec_obj['subapartados'].append({'titulo': txt, 'intro': ''})
                i += 1
                continue
            if txt.endswith(':') and len(txt) < 90 and i + 1 < len(lista):
                # Encabezado introductorio de sublista; fusionar con el siguiente si es corto o abrir subapartado
                cur_sub = len(sec_obj['subapartados'])
                sec_obj['subapartados'].append({'titulo': txt.rstrip(':'), 'intro': ''})
                i += 1
                continue
            # Filtrar líneas residuales muy cortas
            if len(txt) < 18:
                i += 1
                continue
            # Ignorar párrafos puramente descriptivos que ya pertenecen a la siguiente sección antes de ACTUACIONS
            if txt.startswith(('En el segle XXI', 'La presència de', 'Davant d’aquesta')):
                i += 1
                continue
            medidas.append({
                'bloque': sec_obj['bloque'],
                'seccion': sid,
                'subapartado': cur_sub,
                'pagina': rp['pagina'],
                'completo': txt,
            })
            i += 1

    return bloques, secciones, medidas


CFG = {
    'id': 'erc',
    'partido': 'Esquerra Republicana de Catalunya',
    'siglas': 'ERC',
    'comunidad': 'Cataluña',
    'color': '#ffb232',
    'claro': '#ffefc7',
    'programa': 'Programa marc Eleccions Municipals 2003',
    'subtitulo': 'Programa marc d’Esquerra Republicana de Catalunya per a les eleccions municipals del 25 de maig de 2003',
    'elecciones': 'Elecciones municipales · 25 de mayo de 2003',
    'pdf': '/programas/erc-municipales-2003.pdf',
    'fuente': 'https://wayback.padicat.cat/wayback/20140513180519id_/http://www.esquerra.cat/partit/programes/m2003_programa.pdf',
    'paginas': 102,
    'fecha': '2005-12-15',
    'unidad': 'propuesta',
    'unidades': 'propuestas',
    'presentacion_titulo': 'Presentació (Jaume Oliveras, Secretari de Política Municipal)',
    'presentacion': presentacion,
    'observaciones': [
        'Programa marc oficial d’Esquerra Republicana de Catalunya per a les eleccions municipals del 25 de maig de 2003 (102 pàgines, en català, arxivat a PADICAT; la data del fitxer PDF remet a la digitalització posterior).',
        'S’estructura en 5 grans blocs (L’Ajuntament, La ciutat sostenible, La ciutat emprenadora, La ciutat de les persones i La ciutat participativa) i recull les actuacions significatives de les 22 seccions temàtiques.',
    ],
    'cifras': [
        {
            'valor': '0,7 %',
            'unidad': 'del pressupost municipal',
            'texto': 'Destinar com a mínim el 0,7 % del pressupost municipal a cooperació al desenvolupament',
            'contexto': '0,7% (com a mínim) del pressupost municipal',
        },
        {
            'valor': '10.000',
            'unidad': 'habitants',
            'texto': 'Introduir un sistema homologat de qualitat en servei públic en municipis de més de 10.000 habitants',
            'contexto': 'municipis de més de 10.000 habitants',
        },
    ],
    'plazos': [
        {
            'plazo': '4 anys',
            'texto': 'Programa d’inversions a 4 anys amb el cost íntegre i el seu finançament',
            'prueba': 'programa d’inversions a 4 anys',
        },
        {
            'plazo': '3 mesos',
            'texto': 'Termini màxim de resposta a les peticions ciutadanes per escrit',
            'prueba': 'termini de 3 mesos la petició',
        },
    ],
    'orden_plazos': ['3 mesos', '4 anys'],
    'deroga': {},
    'excepciones': {},
}


if __name__ == '__main__':
    ejecutar_programa(CFG, parse)
