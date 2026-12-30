"""Extrae el programa de SAIn para las elecciones al Parlamento Europeo (26M 2019, 12 páginas).

Maquetación del PDF (`AvenirNextLTPro` / `AvenirLTPro-Black`, tamaño A5):
- Página 1: portada. Página 12: contraportada con lemas.
- Páginas 2 a 11: 3 bloques temáticos en rojo (`PARO Y PRECARIEDAD`, `INMIGRACIÓN`, `HAMBRE`), cada uno con texto
  introductorio seguido de «PROPUESTAS ELECTORALES» y subapartados (`T1.-`..`T10.`, `I1.-`..`I7.`, `H1.`..`H6.`)
  con propuestas numeradas (`1.`, `2.`, ...).

Uso: python scripts/programas/extract_sain_eu_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

BLOQUES_META = [
    ('Paro y precariedad', 2),
    ('Inmigración', 6),
    ('Hambre', 8),
]
SUB_RE = re.compile(r'^([TIH]\d{1,2})\s*[.-]+\s*(.*)$')
ITEM_RE = re.compile(r'^(\d{1,2})\.\s+(.*)$')
SUBLETRA_RE = re.compile(r'^([a-d])\.$')


def parse(doc):
    apartados = [
        {'titulo': tit, 'pagina': pag, 'secciones': [{'id': f'{i}.1', 'titulo': tit, 'pagina': pag, 'intro': '', 'subapartados': []}]}
        for i, (tit, pag) in enumerate(BLOQUES_META, 1)
    ]
    puntos = []

    blk = 0
    en_intro = False
    intro_piezas = []
    sub_idx = None
    en_sub_tit = False
    actual = None
    prefijo_grupo = ''
    en_letra = False

    def cerrar_intro():
        nonlocal en_intro, intro_piezas
        if en_intro and blk > 0 and intro_piezas:
            t = unir(intro_piezas)
            apartados[blk - 1]['intro'] = t
            apartados[blk - 1]['secciones'][0]['intro'] = t
        en_intro = False
        intro_piezas = []

    for pno in range(2, 12):
        filas = []
        for b in doc[pno - 1].get_text('dict')['blocks']:
            for l in b.get('lines', []):
                sp = sorted(l['spans'], key=lambda s: s['bbox'][0])
                txt = ''.join(s['text'] for s in sp).strip()
                if not txt or l['bbox'][1] > 555:
                    continue
                sz = round(sp[0]['size'], 1)
                if sz < 8.0:
                    continue  # notas al pie
                filas.append((l['bbox'][1], l['bbox'][0], sz, sp[0]['font'], txt))
        filas.sort()

        for y, x, sz, fn, t in filas:
            if sz >= 24.0 and 'Black' in fn:
                cerrar_intro()
                blk += 1
                en_intro = True
                sub_idx = None
                actual = None
                prefijo_grupo = ''
                continue
            if blk == 0:
                continue
            if t == 'PROPUESTAS ELECTORALES':
                cerrar_intro()
                continue
            if en_intro:
                intro_piezas.append(t)
                continue

            m_sub = SUB_RE.match(t)
            if m_sub and x < 50:
                sec = apartados[blk - 1]['secciones'][0]
                sec['subapartados'].append({'titulo': m_sub.group(2).strip(), 'intro': ''})
                sub_idx = len(sec['subapartados']) - 1
                en_sub_tit = True
                actual = None
                prefijo_grupo = ''
                en_letra = False
                continue

            # Continuación del título de H5 («…y devolver al alimento su valor como bien común.»)
            if t.startswith('…') and sub_idx is not None:
                sec = apartados[blk - 1]['secciones'][0]
                sec['subapartados'][sub_idx]['titulo'] = unir([sec['subapartados'][sub_idx]['titulo'], t.lstrip('…')])
                continue

            # Sub-encabezados dentro de T4 (Contratación:, Subcontratación:, Jornada laboral:, Salarios:)
            if x < 50 and t.endswith(':') and len(t) < 25 and not ITEM_RE.match(t):
                prefijo_grupo = t.rstrip(':')
                en_sub_tit = False
                actual = None
                continue

            m_it = ITEM_RE.match(t)
            if m_it and x < 50:
                en_sub_tit = False
                en_letra = False
                resto = m_it.group(2).strip()
                # En H3, el punto 5 «y potenciando en su lugar...» continúa la frase de H3.2
                if blk == 3 and resto.startswith('y potenciando en su lugar') and actual is not None:
                    actual['piezas'].append(resto)
                    continue
                if prefijo_grupo:
                    resto = f'{prefijo_grupo} — {resto}'
                actual = {
                    'apartado': blk,
                    'seccion': f'{blk}.1',
                    'subapartado': sub_idx,
                    'pagina': pno,
                    'piezas': [resto],
                }
                puntos.append(actual)
                continue

            if en_sub_tit and x < 50 and ('Demi' in fn) and sub_idx is not None:
                sec = apartados[blk - 1]['secciones'][0]
                sec['subapartados'][sub_idx]['titulo'] = unir([sec['subapartados'][sub_idx]['titulo'], t])
                continue

            en_sub_tit = False
            m_let = SUBLETRA_RE.match(t)
            if m_let and actual is not None:
                en_letra = True
                actual['piezas'].append(f'{m_let.group(1)})')
                continue

            if actual is not None:
                if en_letra and actual['piezas'] and re.match(r'^[a-d]\)$', actual['piezas'][-1]):
                    actual['piezas'][-1] = actual['piezas'][-1] + ' ' + t
                else:
                    actual['piezas'].append(t)

    cerrar_intro()
    return apartados, puntos


CFG = {
    'id': 'sain',
    'partido': 'Solidaridad y Autogestión Internacionalista',
    'siglas': 'SAIn',
    'color': '#0d9488',
    'claro': '#ccfbf1',
    'programa': 'Programa electoral. Elecciones europeas 2019',
    'subtitulo': 'Propuestas electorales de SAIn sobre paro y precariedad, inmigración y hambre',
    'elecciones': 'Elecciones al Parlamento Europeo · 26 de mayo de 2019',
    'pdf': '/programas/sain-europeas-2019.pdf',
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/parlamento_europeo/2019/sain.pdf',
    'fuenteNoOficial': True,
    'paginas': 12,
    'fecha': '2019-05-13',
    'total': None,
    'unidad': 'propuesta',
    'presentacion': (
        'Programa electoral de Solidaridad y Autogestión Internacionalista (SAIn) para las elecciones al Parlamento '
        'Europeo de 2019, estructurado en tres grandes ejes: paro y precariedad, inmigración y hambre.'
    ),
    'presentacion_titulo': 'Presentación',
    'observaciones': [
        'Copia conservada en el archivo electoral de la Generalitat Valenciana (Argos).',
        'Recoge todas las propuestas electorales numeradas dentro de los tres bloques temáticos (T1–T10 en Paro y precariedad, I1–I7 en Inmigración y H1–H6 en Hambre).',
    ],
    'categorias': {
        1: 'empleo',
        2: 'inmigracion',
        3: 'rural',
    },
    'excepciones': {
        'educacion': [3, 21, 22],
        'fiscalidad': [20],
        'justicia': [25, 27, 28, 29],
        'seguridad': [26, 51],
        'exterior': [39, 40, 41, 54, 55, 57, 58, 59, 70, 71, 72],
        'empleo': [49, 50],
        'democracia': [56],
    },
    'cifras': [
        {
            'valor': '83 %',
            'unidad': 'de votos favorables en el Parlamento Europeo a la iniciativa textil de 2017',
            'texto': 'Respaldo parlamentario citado para exigir legislación vinculante en el sector textil',
            'contexto': 'el 83% de la cámara a favor',
        },
    ],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {
        'Disposición Adicional Décima de la LO 4/2000': 'Disposición Adicional Décima de la LO 4/2000 (devoluciones en caliente)',
        'actual Ley de Extranjería': 'Ley de Extranjería',
    },
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
