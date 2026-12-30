"""Extrae el programa del PCTE para las elecciones al Parlamento Europeo (26M 2019, 14 páginas).

Maquetación del PDF (`Gotham`):
- Página 1: portada. Páginas 2 y 3: título «60 poderosas razones...» e introducción.
- Páginas 4 a 9: 11 epígrafes temáticos (`Gotham-Bold` 16 pt negro) que agrupan 60 puntos numerados (`1|` a `60|`
  en `Gotham-Bold` 20 pt rojo `0xe30519`).
- Páginas 10 a 14: anexo «Llamamiento de los Partidos Comunistas y Obreros de Europa» (36 partidos firmantes).

Uso: python scripts/programas/extract_pcte_eu_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

TOTAL = 60


def presentacion(doc):
    piezas = []
    for pno in (2, 3):
        for b in doc[pno - 1].get_text('dict')['blocks']:
            for l in b.get('lines', []):
                sp = sorted(l['spans'], key=lambda s: s['bbox'][0])
                txt = ''.join(s['text'] for s in sp).strip()
                if not txt or l['bbox'][1] > 760:
                    continue
                sz = round(sp[0]['size'], 1)
                if sz == 9.0 or sz == 60.4:
                    piezas.append(txt)
    # Unir la capitular «E» + «n estas Elecciones...»
    texto = unir(piezas)
    return re.sub(r'^E\s+n\s+', 'En ', texto)


def parse(doc):
    apartados = []
    puntos = []
    actual = None
    en_titulo = False

    for pno in range(4, 10):
        filas = []
        for b in doc[pno - 1].get_text('dict')['blocks']:
            for l in b.get('lines', []):
                sp = sorted(l['spans'], key=lambda s: s['bbox'][0])
                txt = ''.join(s['text'] for s in sp).strip()
                if not txt or l['bbox'][1] > 765:
                    continue
                filas.append((l['bbox'][1], round(sp[0]['size'], 1), sp[0]['color'], txt))
        filas.sort()
        for y, sz, col, t in filas:
            if sz == 16.0 and col == 0xe30519:
                continue
            if sz == 16.0 and col == 0x0:
                if t.startswith('Rompamos con la UE') or t.startswith('Por un país'):
                    en_titulo = False
                    actual = None
                    continue
                if en_titulo and apartados:
                    apartados[-1]['titulo'] += ' ' + t
                else:
                    apartados.append({'titulo': t, 'pagina': pno})
                    en_titulo = True
                actual = None
                continue
            en_titulo = False
            if sz == 20.0 and col == 0xe30519:
                m = re.match(r'^(\d{1,2})\|$', t)
                if m:
                    num = int(m.group(1))
                    assert num == len(puntos) + 1, f'Esperada razón {len(puntos) + 1}, hallada {num} en p.{pno}'
                    actual = {'apartado': len(apartados), 'pagina': pno, 'piezas': []}
                    puntos.append(actual)
                continue
            if actual is not None and sz == 9.0:
                actual['piezas'].append(t)

    return apartados, puntos


CFG = {
    'id': 'pcte',
    'partido': 'Partido Comunista de los Trabajadores de España',
    'siglas': 'PCTE',
    'color': '#b91c1c',
    'claro': '#fecaca',
    'programa': '60 poderosas razones para sacar a España de la Unión Europea, el Euro y la OTAN',
    'subtitulo': 'Programa electoral del PCTE para las elecciones al Parlamento Europeo de mayo de 2019',
    'elecciones': 'Elecciones al Parlamento Europeo · 26 de mayo de 2019',
    'pdf': '/programas/pcte-europeas-2019.pdf',
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/parlamento_europeo/2019/pcte.pdf',
    'fuenteNoOficial': True,
    'paginas': 14,
    'fecha': '2019-05-09',
    'total': TOTAL,
    'unidad': 'propuesta',
    'presentacion': presentacion,
    'presentacion_titulo': '60 poderosas razones para sacar a España de la UE, el Euro y la OTAN',
    'observaciones': [
        'Copia conservada en el archivo electoral de la Generalitat Valenciana (Argos).',
        'Recoge las 60 razones numeradas en 11 bloques temáticos (páginas 4 a 9). Las páginas 10 a 14 reproducen el «Llamamiento de los Partidos Comunistas y Obreros de Europa» suscrito por 36 organizaciones.',
    ],
    'categorias': {
        1: 'exterior',
        2: 'empleo',
        3: 'empleo',
        4: 'defensa',
        5: 'inmigracion',
        6: 'administracion',
        7: 'social',
        8: 'democracia',
        9: 'exterior',
        10: 'rural',
        11: 'identidad',
    },
    'excepciones': {
        'justicia': [12, 13],
        'educacion': [16, 40],
        'seguridad': [18],
        'inmigracion': [10, 20],
        'sanidad': [39],
        'fiscalidad': [45],
        'energia': [47, 55],
        'innovacion': [54, 57, 58],
    },
    'cifras': [
        {
            'valor': '22 millones',
            'unidad': 'de trabajadores de terceros países en la UE',
            'texto': 'Cifra de trabajadores extracomunitarios citada en la crítica laboral',
            'contexto': 'más de 22 millones de trabajadores y trabajadoras de terceros países',
        },
        {
            'valor': '58 %',
            'unidad': 'reducción de barcos con licencia pesquera desde 1986',
            'texto': 'Descenso de 22.300 a 9.200 embarcaciones pesqueras en España',
            'contexto': '9.200 embarcaciones, un 58% menos',
        },
        {
            'valor': '100.000 M€',
            'unidad': 'presupuesto de Horizonte Europa considerado insuficiente',
            'texto': 'Presupuesto marco europeo de investigación citado en el programa',
            'contexto': '100.000 millones de euros para todos los países miembros',
        },
    ],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
