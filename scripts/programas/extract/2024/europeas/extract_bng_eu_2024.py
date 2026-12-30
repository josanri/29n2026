"""Extrae el «Decálogo de principios e medidas urxentes» del BNG para las elecciones europeas (9J 2024, 23 páginas).

Maquetación del PDF (Adobe InDesign, tipografía Roboto, en gallego):
- Páginas 2 a 5: «0. Introdución» (`Roboto-Regular` 12 pt).
- Páginas 6 a 15: los diez principios del Decálogo («1.» a «10.» en `Roboto-Bold` 24 pt), recogidos como los diez
  primeros bloques (una medida principal por principio).
- Páginas 16 a 23: «11. Medidas urxentes», con 42 medidas con viñeta `•` agrupadas bajo sus subtítulos temáticos
  (`Roboto-Bold` 12 pt). Pies de página (9 pt azul) se omiten.

Uso: python scripts/programas/extract_bng_eu_2024.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

TOTAL = 43


def lineas_pag(pagina):
    filas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = sorted(l['spans'], key=lambda x: x['bbox'][0])
            txt = ''.join(x['text'] for x in s).replace('\xad', '').replace('\xa0', ' ').strip()
            if not txt or l['bbox'][1] > 760:
                continue
            filas.append({
                'y': l['bbox'][1], 'x': l['bbox'][0],
                'tamano': round(s[0]['size'], 1), 'fuente': s[0]['font'], 'texto': txt,
            })
    filas.sort(key=lambda f: (round(f['y'] / 2), f['x']))
    return filas


def presentacion(doc):
    piezas = []
    for numero in range(2, 6):
        for f in lineas_pag(doc[numero - 1]):
            if f['tamano'] == 12.0 and 'Regular' in f['fuente']:
                piezas.append(f['texto'])
    return unir(piezas)


def parse(doc):
    apartados, puntos, actual = [], [], None
    en_medidas = False
    for numero in range(6, len(doc) + 1):
        for f in lineas_pag(doc[numero - 1]):
            t = f['texto']
            if f['tamano'] == 24.0:
                m = re.match(r'^(\d+)\.\s*(.*)', t)
                if m:
                    num = int(m.group(1))
                    titulo = m.group(2).rstrip('.:')
                    apartados.append({'titulo': titulo, 'pagina': numero})
                    if num == 11:
                        en_medidas = True
                        actual = None
                    else:
                        en_medidas = False
                        actual = {'apartado': len(apartados), 'pagina': numero, 'titulo': titulo, 'piezas': []}
                        puntos.append(actual)
                elif apartados and apartados[-1]['pagina'] == numero:
                    extra = t.rstrip('.:')
                    apartados[-1]['titulo'] += ' ' + extra
                    if not en_medidas and actual is not None:
                        actual['titulo'] += ' ' + extra
                continue
            if not en_medidas:
                if actual is not None and f['tamano'] == 12.0:
                    actual['piezas'].append(t)
            else:
                if t.startswith('•'):
                    cuerpo = re.sub(r'^•\s*', '', t)
                    actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [cuerpo] if cuerpo else []}
                    puntos.append(actual)
                elif f['tamano'] == 12.0 and 'Bold' in f['fuente'] and len(t) < 80:
                    # Subtítulo temático dentro de «11. Medidas urxentes»
                    actual = None
                elif actual is not None and f['tamano'] == 12.0:
                    actual['piezas'].append(t)

    # Los diez principios llevan título explícito; las 42 medidas urgentes usan titulo_y_texto vía 'piezas'
    limpios = []
    for p in puntos:
        if 'titulo' in p:
            limpios.append({'apartado': p['apartado'], 'pagina': p['pagina'], 'titulo': p['titulo'], 'texto': unir(p['piezas'])})
        else:
            limpios.append(p)
    return apartados, limpios


CFG = {
    'id': 'bng', 'partido': 'Bloque Nacionalista Galego', 'siglas': 'BNG',
    'resultados': ['AHORA REPÚBLICAS'], 'comunidad': 'Galicia',
    'color': '#5bb5e6', 'claro': '#d6ecf9',
    'programa': 'Decálogo de principios e medidas urxentes',
    'subtitulo': 'Decálogo de principios e medidas urxentes do BNG para as eleccións europeas do 9 de xuño de 2024',
    'elecciones': 'Elecciones al Parlamento Europeo · 9 de junio de 2024',
    'pdf': '/programas/bng-europeas-2024.pdf', 'paginas': 23, 'fecha': '2024-05-07',
    'fuente': 'https://www.bng.gal/media/bnggaliza/files/2024/05/14/24_bng_programa_europeas_2.pdf',
    'total': TOTAL, 'unidad': 'medida', 'presentacion': presentacion,
    'presentacion_titulo': 'Introdución · A Unión Europea hoxe',
    'retoques_titulos': {'bng': 'BNG', 'galiza': 'Galiza', 'europa': 'Europa'},
    'observaciones': [
        'El documento en gallego se reproduce sin traducir: combina los diez principios del Decálogo (medidas 1 a 10) con las 42 medidas urgentes del capítulo 11 (medidas 11 a 52).',
    ],
    'categorias': {
        1: 'territorio', 2: 'exterior', 3: 'rural', 4: 'empleo', 5: 'infraestructuras',
        6: 'democracia', 7: 'exterior', 8: 'social', 9: 'identidad', 10: 'familia',
        11: 'exterior',
    },
    'excepciones': {},
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
