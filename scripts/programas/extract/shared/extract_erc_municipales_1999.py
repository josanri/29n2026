"""Extrae el Programa marc Eleccions Municipals 1999 d'Esquerra Republicana de Catalunya (13J 1999, 70 pp., catalán OCR).

Maquetación del PDF (doble columna con cabeceras de sección centradas a ancho completo):
- Página 3: «Sumari»; página 5: «I. Presentació» (Jaume Oliveras, Secretari de Política Municipal).
- Páginas 6 a 9: «II. L'Esquerra municipal avança — Manifest Municipalista 1999» (con viñetas `•`).
- Páginas 10 a 69: «III. Programa municipal sectorial» con 22 secciones numeradas (`1. Urbanisme` .. `22. Règim
  interior i personal`) y propuestas con viñeta `•` (cada página se divide en bandas horizontales cuando hay una
  cabecera centrada de sección para leer primero las dos columnas superiores y después las dos inferiores).

Uso: python scripts/programas/extract_erc_municipales_1999.py [pdf] [salida.json] [--depurar <volcado.txt>]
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
from cat_common import clasificar_titulo, ejecutar_programa, frase_titulo, unir_lineas  # noqa: E402

BLOQUES_DEF = [
    (1, 6, 'Manifest Municipalista 1999'),
    (2, 10, 'Programa municipal sectorial'),
]

SECCIONES_SECTORIAL = [
    (1, 'Urbanisme', 'vivienda'),
    (2, 'Habitatge', 'vivienda'),
    (3, 'Serveis viaris i transport públic', 'infraestructuras'),
    (4, 'Agricultura i pesca', 'rural'),
    (5, 'Medi ambient', 'energia'),
    (6, 'Sanitat i salubritat pública', 'sanidad'),
    (7, 'Serveis socials', 'social'),
    (8, 'Ensenyament', 'educacion'),
    (9, 'Esports', 'identidad'),
    (10, 'Cultura', 'identidad'),
    (11, 'Política lingüística', 'identidad'),
    (12, 'Dona', 'social'),
    (13, 'Joventut', 'familia'),
    (14, 'Cooperació', 'exterior'),
    (15, 'Promoció econòmica i ocupació', 'empleo'),
    (16, 'Comerç', 'empleo'),
    (17, 'Hisenda', 'fiscalidad'),
    (18, 'Turisme', 'innovacion'),
    (19, 'Participació ciutadana', 'democracia'),
    (20, 'Informació i comunicació. Noves tecnologies', 'innovacion'),
    (21, 'Seguretat ciutadana i protecció civil', 'seguridad'),
    (22, 'Règim interior i personal', 'administracion'),
]

# Expresión para detectar cabeceras centradas de las 22 secciones (tolerando OCR: 'S. MEDI', '14~ COOPERACIÓ')
SEC_BANNER_RE = re.compile(
    r'^(?:(\d{1,2}|S)\s*[\.~]?\s*)(URBANISME|HABITATGE|SERVEIS VIARIS|AGRICULTURA|MEDI AMBIENT|SANITAT|'
    r'SERVEIS SOCIALS|ENSENYAMENT|ESPORTS|CULTURA|POL[ÍI]TICA LING[ÜU][ÍI]STICA|DONA|JOVENTUT|'
    r'COOPERACI[ÓO]|PROMOCI[ÓO] ECON[ÒOÓ]MICA|COMER[ÇC]|HISENDA|TURISME|PARTICIPACI[ÓO] CIUTADANA|'
    r'INFORMACI[ÓO] I COMUNICACI[ÓO]|SEGURETAT CIUTADANA|R[ÈE]GIM INTERIOR)\b',
    re.I,
)


def filas_bandas(pagina):
    """Devuelve las líneas ordenadas por bandas horizontales (cortando en cabeceras de sección centradas)
    y, dentro de cada banda, columna izquierda seguida de columna derecha."""
    raw = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = sorted(l['spans'], key=lambda s: s['bbox'][0])
            txt = ''.join(s['text'] for s in spans).strip()
            if not txt:
                continue
            y = l['bbox'][1]
            if y < 40 or y > 805:
                continue
            if txt in ('Programa Sectorial', 'Manifest Municipalista', 'Manifest Munlcipal/sta', '111. PROGRAMA MUNICIPAL SECTORIAL'):
                continue
            if re.fullmatch(r'\d{1,2}', txt) and y > 795:
                continue
            x = l['bbox'][0]
            sz = round(spans[0]['size'], 1)
            fn = spans[0]['font']
            raw.append((y, x, sz, fn, txt))

    # Agrupar spans muy cercanos verticalmente
    raw.sort(key=lambda r: (round(r[0] / 3.0), r[1]))
    grupos = []
    for r in raw:
        if grupos and abs(grupos[-1][0][0] - r[0]) < 4.0 and abs(grupos[-1][0][1] - r[1]) < 220:
            # Solo unir en la misma línea si están en la misma columna o pertenecen a una cabecera centrada
            if (grupos[-1][0][1] < 280 and r[1] < 280) or (grupos[-1][0][1] >= 280 and r[1] >= 280) or (110 <= grupos[-1][0][1] <= 260):
                grupos[-1].append(r)
                continue
        grupos.append([r])

    lineas = []
    cortes_y = []
    for g in grupos:
        g.sort(key=lambda r: r[1])
        texto = ' '.join(r[4] for r in g).strip()
        x0, y0, sz0 = g[0][1], g[0][0], g[0][2]
        bold = any('Bold' in r[3] for r in g)
        # Detectar si es cabecera centrada de sección sectorial
        es_banner = False
        m_ban = SEC_BANNER_RE.match(texto)
        if m_ban and (texto.isupper() or sz0 >= 12.0 or 120 <= x0 <= 260):
            es_banner = True
            cortes_y.append(y0)
        lineas.append({
            'x': x0,
            'y': y0,
            'sz': sz0,
            'bold': bold,
            'banner': es_banner,
            'texto': texto,
        })

    cortes_y = sorted(set(cortes_y))
    # Asignar banda: cada corte inicia una banda nueva
    for it in lineas:
        if it['banner']:
            it['band'] = sum(1 for cy in cortes_y if cy <= it['y']) * 2 - 1
            it['col'] = 0
        else:
            b_idx = sum(1 for cy in cortes_y if cy < it['y']) * 2
            it['band'] = b_idx
            it['col'] = 0 if it['x'] < 292 else 1

    return sorted(lineas, key=lambda r: (r['band'], r['col'], r['y']))


def presentacion(doc):
    piezas = []
    for f in filas_bandas(doc[4]):  # p. 5
        if f['y'] > 85 and f['y'] < 630 and not f['bold']:
            piezas.append(f['texto'])
    return unir_lineas(piezas)


def parse(doc):
    bloques = [{'id': bid, 'titulo': tit, 'pagina': pno, 'intro': ''} for bid, pno, tit in BLOQUES_DEF]
    secciones = [
        {
            'id': '1.1',
            'bloque': 1,
            'titulo': "L'Esquerra municipal avança",
            'pagina': 6,
            'categoria': 'territorio',
            'subapartados': [],
            'intro': '',
        }
    ]
    sec_num_map = {}
    for num, tit, cat in SECCIONES_SECTORIAL:
        sid = f'2.{num}'
        sec_obj = {
            'id': sid,
            'bloque': 2,
            'titulo': tit,
            'pagina': 10,
            'categoria': cat,
            'subapartados': [],
            'intro': '',
        }
        secciones.append(sec_obj)
        sec_num_map[num] = sec_obj

    medidas = []
    cur_blk = 1
    cur_sec = secciones[0]
    cur_sub = None
    actual = None
    intro_piezas = []
    prev_y = None
    prev_col = None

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
        if cur_sec and intro_piezas:
            txt = unir_lineas(intro_piezas)
            if txt:
                cur_sec['intro'] = (cur_sec['intro'] + '\n\n' + txt).strip() if cur_sec['intro'] else txt
            intro_piezas.clear()

    for pno in range(6, 70):
        if pno == 9:
            # Portadilla de III. PROGRAMA MUNICIPAL SECTORIAL
            continue
        if pno == 10:
            cerrar_medida()
            volcar_intro()
            cur_blk = 2
            cur_sec = sec_num_map[1]
            cur_sub = None

        prev_y = None
        prev_col = None
        for f in filas_bandas(doc[pno - 1]):
            t = f['texto']

            # Banner de sección sectorial (1..22)
            if f['banner']:
                m_ban = SEC_BANNER_RE.match(t)
                if m_ban:
                    raw_n = m_ban.group(1)
                    num = 5 if raw_n.upper() == 'S' else int(raw_n)
                    if num in sec_num_map:
                        cerrar_medida()
                        volcar_intro()
                        cur_blk = 2
                        cur_sec = sec_num_map[num]
                        if cur_sec['pagina'] == 10 and num > 1:
                            cur_sec['pagina'] = pno
                        cur_sub = None
                prev_y, prev_col = f['y'], f['col']
                continue

            # Ignorar cabecera inicial del bloque 1
            if pno == 6 and f['y'] < 85:
                continue

            # Subapartados en negrita (p. ej. `2.1. Ajuntaments oberts...`, `1.1. L'activitat urbanística`, `4.1. Principals...`)
            if f['bold'] and re.match(r'^\d+(?:\.\s*\d+){1,2}\.?\s+[A-ZÀ-Ú]', t) and len(t) < 85:
                cerrar_medida()
                sub_tit = re.sub(r'^\d+(?:\.\s*\d+){1,2}\.?\s*', '', t).strip().rstrip(':')
                cur_sub = len(cur_sec['subapartados'])
                cur_sec['subapartados'].append({'titulo': sub_tit, 'intro': ''})
                prev_y, prev_col = f['y'], f['col']
                continue

            # Subtítulos en cursiva o sub-subapartados (X.Y.Z.)
            if re.match(r'^\d+\.\d+\.\d+\.?\s+[A-ZÀ-Ú]', t) and len(t) < 80:
                cerrar_medida()
                prev_y, prev_col = f['y'], f['col']
                continue

            # Propuestas con viñeta • (en la pág. 6 las viñetas son el diagnóstico previo del Manifest)
            if t.startswith('•') and pno >= 7:
                cerrar_medida()
                volcar_intro()
                cuerpo = t.lstrip('• \t').strip()
                actual = {
                    'bloque': cur_blk,
                    'seccion': cur_sec['id'],
                    'subapartado': cur_sub,
                    'pagina': pno,
                    'piezas': [cuerpo] if cuerpo else [],
                }
                prev_y, prev_col = f['y'], f['col']
                continue

            # Continuación del bullet activo
            if actual is not None:
                # Si hay un salto vertical grande y la línea está en x normal (no párrafo de bullet), o cambia a texto narrativo
                if prev_col == f['col'] and prev_y is not None and f['y'] - prev_y > 19:
                    cerrar_medida()
                    intro_piezas.append(t)
                else:
                    actual['piezas'].append(t)
            else:
                intro_piezas.append(t)

            prev_y, prev_col = f['y'], f['col']

    cerrar_medida()
    volcar_intro()
    return bloques, secciones, medidas


CFG = {
    'id': 'erc',
    'partido': 'Esquerra Republicana de Catalunya',
    'siglas': 'ERC',
    'comunidad': 'Cataluña',
    'color': '#ffb232',
    'claro': '#ffefc7',
    'programa': 'Programa marc Eleccions Municipals 1999',
    'subtitulo': 'Programa marc d’Esquerra Republicana de Catalunya per a les eleccions municipals del 13 de juny de 1999',
    'elecciones': 'Elecciones municipales · 13 de junio de 1999',
    'pdf': '/programas/erc-municipales-1999.pdf',
    'fuente': 'https://wayback.padicat.cat/wayback/20140513181336id_/http://www.esquerra.cat/partit/programes/m1999_programaLR.pdf',
    'paginas': 70,
    'fecha': '1999-06-01',
    'unidad': 'propuesta',
    'unidades': 'propuestas',
    'presentacion_titulo': 'Presentació (Jaume Oliveras, Secretari de Política Municipal)',
    'presentacion': presentacion,
    'observaciones': [
        'Digitalització de la Biblioteca Fundació Josep Irla arxivada a PADICAT (70 pàgines, en català, amb capa de text OCR que pot contenir errates menors de reconeixement).',
        'Recull les propostes amb pic («•») del Manifest Municipalista 1999 i dels 22 àmbits del Programa municipal sectorial.',
    ],
    'cifras': [
        {
            'valor': '20.000',
            'unidad': 'habitants',
            'texto': 'Prevenció i extinció d’incendis obligatòria per als municipis de més de 20.000 habitants',
            'contexto': 'municipis amb més de 20.000 habitants',
        },
    ],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
    'excepciones': {},
}


if __name__ == '__main__':
    ejecutar_programa(CFG, parse)
