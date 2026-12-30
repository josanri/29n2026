"""Extrae el Programa Marco de Ciudadanos para las elecciones autonómicas y municipales del 28 de mayo de 2023
(14 páginas).

Es un manifiesto en prosa: no tiene medidas numeradas ni viñetas. Maquetación del PDF (WorkSans 12 pt):
- Página 1: portada. Páginas 2-3: introducción («Un proyecto liberal y progresista para una España mejor»), sin
  encabezado de apartado numerado. Se usa como presentación.
- Seis apartados que empiezan por «POR…» (`WorkSans-Bold` 14-16 pt; a veces, una pieza por palabra a la misma altura):
  plan de vida, familias, futuro (pacto intergeneracional, educación, pensiones), Estado de bienestar, economía
  competitiva y administración eficaz. Cada uno es un bloque con una sección.
- Cuerpo en párrafos (WorkSans 12 pt, x = 85), con negritas sueltas dentro del texto. Los párrafos se separan por un
  hueco vertical mayor que el interlineado; un párrafo que cruza de página se une si la página no acaba en punto.
- Cabecera («Programa Marco / Mayo 2023», y < 85) y número de página (y > 770): se omiten.

Criterio (programa sin medidas numeradas): cada párrafo que contiene un compromiso (verbos en futuro de
compromiso: «nos comprometemos», «vamos a», «-aremos», «-eremos», «-iremos») es una propuesta. El título es la primera frase que
expresa el compromiso y el texto, el párrafo entero. Los párrafos que solo diagnostican no cuentan.

Uso: python scripts/programas/extract_cs_municipales_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
from prog_lib import ejecutar, limpiar, unir

COMPROMISO = re.compile(
    r'\b(nos comprometemos|comprometemos|vamos a|prioridad en nuestro programa|[a-záéíóúñ]+(?:aremos|eremos|iremos)|'
    r'ser[áa]n? (?:facilitadores|siempre|prioridad)|nuestros gobiernos|nuestras? (?:iniciativas|acci[óo]n pol[íi]tica))\b',
    re.I)


def lineas_pag(pagina):
    piezas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = sorted(l['spans'], key=lambda x: x['bbox'][0])
            txt = ''.join(x['text'] for x in s).strip()
            if not txt or l['bbox'][1] < 85 or l['bbox'][1] > 770:
                continue
            piezas.append({'y': round(l['bbox'][1]), 'x': l['bbox'][0], 'tamano': round(s[0]['size'], 1),
                           'fuente': s[0]['font'], 'texto': txt})
    filas = []
    for p in sorted(piezas, key=lambda r: (r['y'], r['x'])):
        if filas and abs(filas[-1]['y'] - p['y']) <= 2:
            filas[-1]['texto'] += ' ' + p['texto']
            filas[-1]['tamano'] = max(filas[-1]['tamano'], p['tamano'])
        else:
            filas.append(dict(p))
    return filas


def parse(doc):
    apartados, parrafos = [], []
    actual = None
    previa_y = None
    for numero in range(2, len(doc) + 1):
        previa_y = None
        for f in lineas_pag(doc[numero - 1]):
            t = f['texto']
            if f['tamano'] >= 14.0 and f['fuente'].endswith('Bold') and t.startswith(('POR ', 'UN PROYECTO')):
                if t.startswith('UN PROYECTO'):
                    apartados.append({'titulo': 'Introducción', 'pagina': numero, 'intro': True})
                else:
                    apartados.append({'titulo': t, 'pagina': numero, 'intro': False})
                actual = None
                previa_y = f['y']
                continue
            if f['tamano'] >= 14.0 and f['fuente'].endswith('Bold') and apartados and previa_y is not None \
                    and f['y'] - previa_y < 24:
                apartados[-1]['titulo'] += ' ' + t
                previa_y = f['y']
                continue
            nuevo = actual is None or (previa_y is not None and f['y'] - previa_y > 24) or \
                (previa_y is None and re.search(r'[.!?:]$', actual['piezas'][-1]))
            if nuevo:
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': []}
                parrafos.append(actual)
            actual['piezas'].append(t)
            previa_y = f['y']
    return apartados, parrafos


def separar(apartados, parrafos):
    """Descarta la introducción (presentación) y los párrafos sin compromiso; devuelve apartados y puntos."""
    intro = unir([x for p in parrafos if apartados[p['apartado'] - 1]['intro'] for x in p['piezas']])
    nuevos, puntos, mapa = [], [], {}
    for p in parrafos:
        ap = apartados[p['apartado'] - 1]
        if ap['intro']:
            continue
        texto = unir(p['piezas'])
        frases = re.split(r'(?<=[.!?])\s+(?=[A-ZÁÉÍÓÚÑ¡¿])', texto)
        if texto.startswith('Este programa marco'):
            continue
        compromisos = [f for f in frases if COMPROMISO.search(f)]
        if not compromisos:
            continue
        if p['apartado'] not in mapa:
            nuevos.append({'titulo': re.sub(r'\s+', ' ', ap['titulo']).strip(), 'pagina': ap['pagina']})
            mapa[p['apartado']] = len(nuevos)
        titulo = compromisos[0].rstrip(' .:')
        if len(titulo) > 125:
            titulo = titulo[:122].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
        puntos.append({'apartado': mapa[p['apartado']], 'pagina': p['pagina'], 'titulo': titulo, 'texto': texto})
    return intro, nuevos, puntos


CFG = {
    'id': 'cs', 'partido': 'Ciudadanos', 'siglas': 'Cs',
    'color': '#f48f1d', 'claro': '#fce3c6',
    'programa': 'Programa Marco 28M',
    'subtitulo': 'Programa marco de Ciudadanos para las elecciones autonómicas y municipales del 28 de mayo de 2023',
    'elecciones': 'Elecciones municipales y autonómicas · 28 de mayo de 2023',
    'pdf': '/programas/cs-programa-marco-28m-2023.pdf', 'paginas': 14,
    'fuente': 'https://www.ciudadanos-cs.org/var/public/sections/programa-electoral-elecciones.2023-28m-marco/programa-marco-elecciones-28m-2023.pdf?_v=1',
    'unidad': 'propuesta',
    'observaciones': [
        'Es un manifiesto en prosa de 14 páginas, sin medidas numeradas ni viñetas: cada párrafo que contiene un '
        'compromiso («nos comprometemos», «vamos a», verbos en futuro de compromiso) cuenta como una propuesta; el título '
        'es la primera frase del compromiso. Los párrafos que solo diagnostican no cuentan.',
        'Es el programa marco de Ciudadanos para el conjunto de las elecciones autonómicas y municipales del 28M; cada '
        'candidatura concretó después su propio programa.',
    ],
    'presentacion_titulo': 'Un proyecto liberal y progresista para una España mejor',
}


def main():
    import sys
    args = sys.argv[1:]
    import json
    from prog_lib import construir, fitz
    doc = fitz.open(args[0])
    assert len(doc) == CFG['paginas']
    apartados, parrafos = parse(doc)
    assert len(apartados) == 7, len(apartados)
    intro, bloques, puntos = separar(apartados, parrafos)
    cats = {i: next(c for k, c in CATEGORIAS.items() if b['titulo'].startswith(k)) for i, b in enumerate(bloques, 1)}
    cfg = {**CFG, 'presentacion': intro, 'categorias': cats, 'excepciones': EXCEPCIONES, 'cifras': [], 'cifras_medida': [],
           'plazos': [], 'orden_plazos': [], 'deroga': {}}
    programa = construir(cfg, bloques, puntos)
    with open(args[1], 'w', encoding='utf-8', newline='\n') as salida:
        json.dump(programa, salida, ensure_ascii=False, indent=1)
        salida.write('\n')
    if '--depurar' in args:
        with open(args[args.index('--depurar') + 1], 'w', encoding='utf-8') as v:
            v.write(f"PRESENTACION\n{intro}\n")
            for b in programa['bloques']:
                v.write(f"\n######## BLOQUE {b['id']} {b['titulo']}\n")
                for m in (m for m in programa['medidas'] if m['bloque'] == b['id']):
                    v.write(f"#{m['n']} p{m['pagina']} [{m['categoria']}] {m['titulo']}\n{m['texto']}\n")
    print(f"{len(programa['medidas'])} propuestas, {len(programa['bloques'])} bloques")


EXCEPCIONES = {'sanidad': [3, 8], 'educacion': [9], 'exterior': [12], 'democracia': [16]}
CATEGORIAS = {
    'POR EL PLAN DE VIDA': 'democracia', 'POR LAS FAMILIAS': 'familia', 'POR EL FUTURO': 'educacion',
    'POR UN ESTADO DE BIENESTAR': 'social', 'POR UNA ECONOM': 'empleo', 'POR UNA ADMINISTRACI': 'administracion',
}

if __name__ == '__main__':
    main()
