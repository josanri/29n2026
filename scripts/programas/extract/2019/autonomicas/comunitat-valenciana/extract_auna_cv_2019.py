"""Extrae las propuestas del programa de AUNA Comunitat Valenciana para las Corts Valencianes de 2019 (59 páginas).

Maquetación del PDF:
- Fuente Eras Demi 14 pt. Cada tema empieza con un título en Eras Bold de 25 a 28 pt, a menudo en dos líneas (separadas unos 35 a 45 pt).
  Las páginas 1 a 6 son portada, índice y presentación.
- Cada propuesta es una viñeta («\\uf0e8», x ~ 68) con el texto en la misma línea; el texto sigue a x ~ 82.
  Los párrafos sin viñeta no cuentan, salvo en los temas que no usan viñetas (se cuentan los párrafos con verbo de compromiso).
- Los títulos tienen mayúsculas sueltas en medio de la palabra («CUltura»); se pasan a minúsculas.
- Pie con el número de página (y > 790).

Uso: python scripts/programas/extract_auna_cv_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
from prog_lib import ejecutar, unir

PRIMERA = 7
VINETA = re.compile(r'^[\uf0e8\uf0b7•]\s*(.*)$')
COMPROMISO = re.compile(r'\b(?:\w+(?:aremos|eremos|iremos|dremos)|proponemos|propone|impulsar|crear|creación|potenciar|garantizar|establecer|'
                        r'elaborar|desarrollar|fomentar|promover|aumentar|reducir)\b', re.I)


def lineas(pagina):
    res = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            t = re.sub(r'\s+', ' ', ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ')).strip()
            y = l['bbox'][1]
            if t and 40 < y < 790:
                res.append({'y': y, 'x': l['bbox'][0], 'texto': t, 'tam': round(l['spans'][0]['size']), 'bold': 'Bold' in l['spans'][0]['font']})
    return sorted(res, key=lambda r: r['y'])


def parse(doc):
    apartados, bloques = [], []
    for numero in range(PRIMERA, len(doc) + 1):
        y_ant, cabecera = None, False
        for r in lineas(doc[numero - 1]):
            if r['bold'] and r['tam'] >= 25:
                titulo = re.sub(r'(?<=[a-záéíóú])([A-ZÁÉÍÓÚ])', lambda m: m.group(1).lower(), r['texto'])
                titulo = re.sub(r'\b([A-Z])U(?=[a-záéíóú])', r'\1u', titulo)
                if cabecera and y_ant is not None and r['y'] - y_ant < 55:
                    apartados[-1]['titulo'] += ' ' + titulo
                else:
                    apartados.append({'titulo': titulo, 'pagina': numero})
                    bloques.append([])
                cabecera, y_ant = True, r['y']
                continue
            cabecera = False
            if not apartados:
                continue
            m = VINETA.match(r['texto'])
            if m:
                bloques[-1].append({'pagina': numero, 'vineta': True, 'piezas': [m.group(1)], 'y': r['y']})
            elif bloques[-1] and y_ant is not None and r['y'] - y_ant < 30 and bloques[-1][-1]['pagina'] == numero:
                bloques[-1][-1]['piezas'].append(r['texto'])
            elif bloques[-1] and y_ant is None and bloques[-1][-1]['vineta'] is not None and bloques[-1][-1]['pagina'] == numero - 1:
                bloques[-1][-1]['piezas'].append(r['texto'])
            else:
                bloques[-1].append({'pagina': numero, 'vineta': False, 'piezas': [r['texto']], 'y': r['y']})
            y_ant = r['y']
    puntos, usados = [], []
    for i, grupo in enumerate(bloques, 1):
        con_vineta = [g for g in grupo if g['vineta']]
        elegidos = con_vineta if len(con_vineta) >= 5 else [g for g in grupo if g['vineta'] or COMPROMISO.search(' '.join(g['piezas']))]
        elegidos = [g for g in elegidos if len(' '.join(g['piezas'])) > 25]
        if not elegidos:
            continue
        usados.append(i)
        for g in elegidos:
            texto = unir(g['piezas'])
            titulo = re.split(r'(?<=[a-záéíóúñ0-9)])[.:]\s', texto, maxsplit=1)[0].rstrip('.:')
            if len(titulo) > 120:
                titulo = titulo[:117].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
            puntos.append({'apartado': len(usados), 'pagina': g['pagina'], 'titulo': titulo, 'texto': texto})
    return [apartados[i - 1] for i in usados], puntos


CFG = {
    'id': 'auna', 'partido': 'AUNA Comunitat Valenciana', 'siglas': 'AUNA',
    'comunidad': 'Comunitat Valenciana', 'color': '#1d4f91', 'claro': '#b9cde6',
    'programa': 'Programa electoral 2019-2023',
    'subtitulo': 'Programa de AUNA Comunitat Valenciana para las elecciones a las Corts Valencianes del 28 de abril de 2019',
    'elecciones': 'Elecciones a las Corts Valencianes · 28 de abril de 2019',
    'pdf': '/programas/auna-programa-corts-2019.pdf', 'paginas': 59,
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/corts_valencianes/2019/AUNA_CV.pdf',
    'unidad': 'propuesta', 'presentacion': '', 'presentacion_titulo': 'Programa electoral',
    'observaciones': [
        'El PDF procede de la Biblioteca de la Generalitat Valenciana, no de la web del partido.',
        'Cada viñeta se cuenta como una propuesta. En los temas sin viñetas se cuentan los párrafos que formulan un compromiso. La presentación no se cuenta.',
    ],
    'retoques_titulos': {'limpieza publica': 'limpieza pública'},
    'categorias': {1: 'identidad', 2: 'social', 3: 'empleo', 4: 'social', 5: 'familia', 6: 'infraestructuras', 7: 'social', 8: 'social', 9: 'energia', 10: 'sanidad', 11: 'seguridad', 12: 'administracion', 13: 'social', 14: 'justicia', 15: 'vivienda'},
    'excepciones': {}, 'cifras': [], 'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF del programa de AUNA Comunitat Valenciana ({pdf}). Cada tema es un bloque. Cada viñeta es una '
        'propuesta ({n} en total); en los temas sin viñetas se cuentan los párrafos que formulan un compromiso. El título es la primera '
        'frase. La presentación no se cuenta. La categoría es la del tema. Los colectivos, las palancas y los territorios se detectan '
        'con palabras clave, por eso son una aproximación. El número de página es el del PDF.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA.replace('{pdf}', CFG['pdf']).replace('{n}', str(len(datos['medidas'])))
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
