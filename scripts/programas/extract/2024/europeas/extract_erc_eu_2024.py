"""Extrae el manifiesto de la Alianza Libre Europea (ALE/EFA) difundido por ERC para el 9J 2024 (32 páginas).

Maquetación del PDF (bilingüe: páginas 1–16 en catalán y páginas 17–32 en inglés; DM Sans + Franklin Gothic):
- Página 3: «Introducció» (presentación).
- Páginas 4 a 13 (mitad catalana): 5 grandes ejes (`FranklinGothicStd-ExtraC` 122 pt morado: `DEMOCRÀCIA`,
  `DIVERSITAT`, `SOSTENIBILITAT`, `SOLIDARITAT`, `PROSPERITAT`) con 16 prioridades destacadas (`15 pt` morado) y
  su exposición en `DMSans-Regular` 9,5 pt.

Uso: python scripts/programas/extract_erc_eu_2024.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

TOTAL = 16


def presentacion(doc):
    piezas = []
    for b in doc[2].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = sorted(l['spans'], key=lambda x: x['bbox'][0])
            txt = ''.join(x['text'] for x in s).strip()
            if txt and round(s[0]['size'], 1) == 9.5:
                piezas.append(txt)
    return unir(piezas)


def parse(doc):
    apartados, puntos = [], []
    # Cada eje ocupa un par de páginas: 4-5, 6-7, 8-9, 10-11, 12-13
    for p_ini in (4, 6, 8, 10, 12):
        # Título de bloque (122pt) en p_ini
        tit_bloque = ''
        for b in doc[p_ini - 1].get_text('dict')['blocks']:
            for l in b.get('lines', []):
                s = sorted(l['spans'], key=lambda x: x['bbox'][0])
                txt = ''.join(x['text'] for x in s).strip()
                if txt and round(s[0]['size'], 1) >= 100.0:
                    tit_bloque = txt
        apartados.append({'titulo': tit_bloque, 'pagina': p_ini})

        # Recoger el texto narrativo del eje (9.5pt) como contexto y los compromisos destacados (15pt morado)
        prosa = []
        prioridades = []
        for pno in (p_ini, p_ini + 1):
            for b in doc[pno - 1].get_text('dict')['blocks']:
                blines = []
                for l in b.get('lines', []):
                    s = sorted(l['spans'], key=lambda x: x['bbox'][0])
                    txt = ''.join(x['text'] for x in s).strip()
                    if not txt:
                        continue
                    blines.append((round(s[0]['size'], 1), s[0]['color'], txt))
                if not blines:
                    continue
                sz0, col0, _ = blines[0]
                if sz0 == 15.0 and col0 in (0x782a90, 0x662383):
                    tit = unir([x[2] for x in blines]).rstrip('.')
                    tit = tit[:1].upper() + tit[1:].lower()
                    tit = re.sub(r'\bue\b', 'UE', tit)
                    for sig in ('ucraïna', 'moldàvia', 'schengen', 'balcans', 'europa'):
                        tit = re.sub(rf'\b{sig}\b', sig.capitalize(), tit)
                    prioridades.append((pno, tit))
                elif sz0 == 9.5:
                    prosa.append(unir([x[2] for x in blines]))

        # Repartir los párrafos expositivos del eje entre sus prioridades para dar contexto completo
        n_pr = len(prioridades)
        for idx, (pno, tit) in enumerate(prioridades):
            if prosa:
                ini = (idx * len(prosa)) // n_pr
                fin = ((idx + 1) * len(prosa)) // n_pr
                texto = ' '.join(prosa[ini:fin]) if fin > ini else prosa[min(idx, len(prosa) - 1)]
            else:
                texto = tit
            puntos.append({
                'apartado': len(apartados), 'pagina': pno,
                'titulo': tit, 'texto': texto,
            })

    return apartados, puntos


CFG = {
    'id': 'erc', 'partido': 'Esquerra Republicana de Catalunya', 'siglas': 'ERC',
    'resultados': ['AHORA REPÚBLICAS'],
    'color': '#ffb232', 'claro': '#ffdfa8',
    'programa': 'Estem construïnt una Europa (Manifest ALE 2024)',
    'subtitulo': 'Manifiesto europeo de la Alianza Libre Europea (ALE/EFA) difundido por ERC para las elecciones del 9 de junio de 2024',
    'elecciones': 'Elecciones al Parlamento Europeo · 9 de junio de 2024',
    'pdf': '/programas/erc-ale-europeas-2024.pdf', 'paginas': 32, 'fecha': '2023-10-13',
    'fuente': 'https://static.esquerra.cat/arxius/ALE/ALE-manifest-CAT-ANG.pdf',
    'total': TOTAL, 'unidad': 'compromiso', 'presentacion': presentacion,
    'presentacion_titulo': 'Introducció',
    'retoques_titulos': {},
    'observaciones': [
        'Recoge las 16 prioridades de los 5 ejes de la mitad catalana (páginas 1 a 16) del manifiesto de la Alianza Libre Europea (ALE/EFA) difundido por ERC para el 9J de 2024 (concurrió en Ahora Repúblicas).',
    ],
    'categorias': {
        1: 'democracia', 2: 'identidad', 3: 'energia', 4: 'exterior', 5: 'empleo',
    },
    'excepciones': {},
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
