"""Extrae el programa de EAJ-PNV para las elecciones al Parlamento Europeo (7J 2009, 29 páginas).

Maquetación del PDF (Word, Times New Roman 12 pt):
- Página 1: índice.
- Páginas 2 a 5: capítulos 1 a 3 (introducción, contexto electoral y razones de la desafección -> presentación).
- Páginas 5 a 29: 15 capítulos programáticos (`4.-` a `18.-`); los capítulos con lista de viñetas (`SymbolMT` `•`)
  aportan cada propuesta por separado y los capítulos expositivos (5, 7, 11, 14–18) se recogen como un compromiso
  íntegro de bloque.

Uso: python scripts/programas/extract_pnv_eu_2009.py <pdf> <salida.json> [--depurar <volcado.txt>]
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


def filas_pag(pagina):
    raw = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = sorted(l['spans'], key=lambda x: x['bbox'][0])
            txt = ''.join(x['text'] for x in s).strip()
            if not txt or l['bbox'][1] < 45 or l['bbox'][1] > 785:
                continue
            if s[0]['font'] == 'Verdana' and re.match(r'^\d+$', txt):
                continue
            es_bullet = s[0]['font'] == 'SymbolMT' or txt.startswith(('•', '\uf0b7'))
            limpio = txt.lstrip('•\uf0b7 \t') if es_bullet else txt
            if not limpio:
                continue
            raw.append((l['bbox'][1], l['bbox'][0], round(s[0]['size'], 1), s[0]['font'], limpio, es_bullet))
    raw.sort(key=lambda r: r[0])
    grupos = []
    for r in raw:
        if grupos and abs(grupos[-1][0][0] - r[0]) < 3.5:
            grupos[-1].append(r)
        else:
            grupos.append([r])
    filas = []
    for g in grupos:
        g.sort(key=lambda r: r[1])
        es_bullet = any(r[5] for r in g)
        es_bold = all('Bold' in r[3] for r in g)
        texto = ' '.join(r[4] for r in g if r[4]).strip()
        filas.append({'y': g[0][0], 'x': g[0][1], 'es_bullet': es_bullet, 'es_bold': es_bold, 'texto': texto})
    return filas


def presentacion(doc):
    piezas = []
    for numero in range(2, 6):
        for f in filas_pag(doc[numero - 1]):
            if re.match(r'^4\s*\.\-', f['texto']):
                return unir(piezas)
            if not re.match(r'^[123]\s*\.\-', f['texto']):
                piezas.append(f['texto'])
    return unir(piezas)


def parse(doc):
    capitulos = []
    actual_cap = None
    for numero in range(5, len(doc) + 1):
        for f in filas_pag(doc[numero - 1]):
            t = f['texto']
            m = re.match(r'^(\d{1,2})\s*\.\-\s*(.+)', t)
            if m and int(m.group(1)) >= 4 and (f['es_bold'] or int(m.group(1)) == (actual_cap['num'] + 1 if actual_cap else 4)):
                num = int(m.group(1))
                tit = m.group(2).strip().rstrip('.')
                actual_cap = {'num': num, 'titulo': tit, 'pagina': numero, 'bullets': [], 'prosa': [], 'en_bullet': None}
                capitulos.append(actual_cap)
                continue
            if actual_cap is None:
                continue
            if f['es_bullet']:
                b = {'pagina': numero, 'piezas': [t]}
                actual_cap['bullets'].append(b)
                actual_cap['en_bullet'] = b
            elif actual_cap['en_bullet'] is not None and f['x'] >= 95:
                actual_cap['en_bullet']['piezas'].append(t)
            else:
                actual_cap['en_bullet'] = None
                actual_cap['prosa'].append(t)

    apartados, puntos = [], []
    for idx, cap in enumerate(capitulos, 1):
        apartados.append({'titulo': cap['titulo'], 'pagina': cap['pagina']})
        if cap['bullets']:
            for b in cap['bullets']:
                puntos.append({'apartado': idx, 'pagina': b['pagina'], 'piezas': b['piezas']})
        else:
            puntos.append({'apartado': idx, 'pagina': cap['pagina'], 'titulo': cap['titulo'], 'texto': unir(cap['prosa'])})
    return apartados, puntos


CFG = {
    'id': 'pnv', 'partido': 'EAJ-PNV', 'siglas': 'EAJ-PNV',
    'resultados': ['CEU'],
    'color': '#00833e', 'claro': '#a6dfc0',
    'programa': 'Programa electoral europeas-09',
    'subtitulo': 'Programa electoral de EAJ-PNV para las elecciones al Parlamento Europeo del 7 de junio de 2009 (Coalición por Europa)',
    'elecciones': 'Elecciones al Parlamento Europeo · 7 de junio de 2009',
    'pdf': '/programas/pnv-europeas-2009.pdf', 'paginas': 29, 'fecha': '2009-05-01',
    'fuente': 'https://www.eaj-pnv.eus/es/adjuntos-documentos/8515/pdf/programa-elecciones-europeas-2009-2014',
    'total': 78, 'unidad': 'medida', 'presentacion': presentacion,
    'presentacion_titulo': 'Nuestro proyecto europeo y contexto electoral',
    'retoques_titulos': {'Subsidiareidad': 'Subsidiariedad', 'climatico': 'climático', 'energia': 'energía', 'inmigracion': 'inmigración'},
    'observaciones': [
        'Recoge las propuestas con viñeta y los ejes expositivos de los 15 capítulos programáticos (4 a 18) del programa de EAJ-PNV para el 7J de 2009 (Coalición por Europa, CEU).',
    ],
    'categorias': {
        1: 'democracia', 2: 'democracia', 3: 'empleo', 4: 'infraestructuras', 5: 'exterior',
        6: 'energia', 7: 'rural', 8: 'inmigracion', 9: 'identidad', 10: 'innovacion',
        11: 'social', 12: 'territorio', 13: 'democracia', 14: 'democracia', 15: 'exterior',
    },
    'excepciones': {},
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
