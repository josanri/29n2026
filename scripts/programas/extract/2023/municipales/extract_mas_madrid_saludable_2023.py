"""Extrae «Madrid saludable», capítulo del programa municipal de Más Madrid para la ciudad de Madrid (28M 2023, 8 páginas).

Maquetación del PDF (InDesign, WorkSans 12 pt):
- Página 1: portada. Página cabecera de 7 pt en las demás (se omite).
- Un párrafo introductorio a x = 57 y 24 propuestas numeradas: encabezado `N TÍTULO EN MAYÚSCULAS (códigos)` a x = 99,
  que puede seguir en líneas también en mayúsculas; después, el texto. Las viñetas del punto 22 empiezan por «-» (x = 113).
- «Sanidad,» es una etiqueta suelta del margen y se omite. Los números entre paréntesis son referencias internas
  de la plataforma de propuestas y no se copian en el título.

Uso: python scripts/programas/extract_mas_madrid_saludable_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
from prog_lib import ejecutar, unir, frase_titulo, limpiar

SIGLAS = {r'\bsamur pc\b': 'SAMUR PC', r'\bcdm\b': 'CDM', r'\bvih/sida\b': 'VIH/sida', r'\bmadrid salud\b': 'Madrid Salud',
          r'\bmadrid\b': 'Madrid', r'\bdeclaración de sevilla\b': 'Declaración de Sevilla', r'\bcam\b': 'CAM',
          r'\bred europea de ciudades saludables\b': 'Red Europea de Ciudades Saludables', r'\bope\b': 'OPE',
          r'\bcasa de apuestas\b': 'casas de apuestas', r'\bcasa\b': 'casa', r'\bcmsc\b': 'CMSc'}


def filas(pagina):
    brutas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = sorted(l['spans'], key=lambda x: x['bbox'][0])
            t = ''.join(x['text'] for x in s).strip()
            if t and round(s[0]['size']) == 12:
                brutas.append((l['bbox'][1], l['bbox'][0], t))
    brutas.sort()
    grupos = []
    for y, x, t in brutas:
        for g in grupos:
            if abs(g['y'] - y) < 3:
                g['p'].append((x, t))
                break
        else:
            grupos.append({'y': y, 'p': [(x, t)]})
    return [{'y': g['y'], 'x': sorted(g['p'])[0][0], 'texto': ' '.join(p[1] for p in sorted(g['p']))} for g in grupos]


def es_mayus(t):
    letras = re.sub(r'\(\d+\)|[^A-Za-zÁÉÍÓÚÑáéíóúñ]', '', t.replace('\xad', ''))
    return bool(letras) and letras == letras.upper()


def titulo_limpio(piezas):
    t = re.sub(r'\(\s*\d*\s*\)?', ' ', unir(piezas))
    t = re.sub(r'\s+', ' ', t).strip(' .(')
    t = frase_titulo(t)
    for patron, bien in SIGLAS.items():
        t = re.sub(patron, bien, t, flags=re.I)
    t = re.sub(r'(\. )([a-z])', lambda m: m.group(1) + m.group(2).upper(), t)
    return t[:1].upper() + t[1:]


def parse(doc):
    puntos, actual = [], None
    esperado = 1
    for numero in range(2, len(doc) + 1):
        previo = None
        for f in filas(doc[numero - 1]):
            t = f['texto']
            m = re.match(r'^(\d+)\s+(\S.*)$', t)
            if f['x'] > 95 and m and int(m.group(1)) == esperado and es_mayus(m.group(2)):
                actual = {'apartado': 1, 'pagina': numero, 'titulo_piezas': [m.group(2)], 'parrafos': [], 'estado': 'titulo'}
                puntos.append(actual)
                esperado += 1
                previo = f
                continue
            if actual is None or f['x'] < 95 or t.rstrip(',') == 'Sanidad':
                continue
            if actual['estado'] == 'titulo' and es_mayus(t) and not t.startswith('-'):
                actual['titulo_piezas'].append(t)
            else:
                actual['estado'] = 'texto'
                nuevo = previo is None or f['y'] - previo['y'] > 21 or t.startswith('-')
                if not actual['parrafos'] or (nuevo and actual['parrafos']):
                    actual['parrafos'].append([t])
                else:
                    actual['parrafos'][-1].append(t)
            previo = f
    resultado = []
    for p in puntos:
        parrafos = []
        for lineas in p['parrafos']:
            txt = unir(lineas)
            parrafos.append('– ' + txt.lstrip('-').strip() if lineas[0].startswith('-') else txt)
        resultado.append({'apartado': 1, 'pagina': p['pagina'], 'titulo': titulo_limpio(p['titulo_piezas']),
                          'texto': limpiar('\n\n'.join(parrafos))})
    return [{'titulo': 'Madrid saludable', 'pagina': 2}], resultado


def presentacion(doc):
    piezas = [f['texto'] for f in filas(doc[1]) if f['x'] < 95]
    return unir(piezas)


CFG = {
    'id': 'mas-madrid', 'partido': 'Más Madrid (Ciudad de Madrid)', 'siglas': 'Más Madrid', 'comunidad': 'Comunidad de Madrid',
    'color': '#0fdbb9', 'claro': '#c4f5ec',
    'programa': 'Madrid saludable',
    'subtitulo': 'Capítulo «Madrid saludable» del programa municipal de Más Madrid para la ciudad de Madrid, mayo de 2023',
    'elecciones': 'Elecciones municipales · 28 de mayo de 2023',
    'pdf': '/programas/mas-madrid-madrid-saludable-municipales-2023.pdf', 'paginas': 8, 'fecha': '2023-05-09',
    'fuente': 'https://programa.masmadrid.org/pdf/Ayuntamiento%20de%20Madrid/15-MadridSaludable.pdf',
    'total': 24, 'unidad': 'propuesta', 'presentacion': presentacion, 'presentacion_titulo': 'Madrid saludable',
    'observaciones': [
        'Solo se analiza el capítulo «Madrid saludable» (sanidad y deporte) del programa municipal de Más Madrid para la ciudad de Madrid; el resto de capítulos no está en este documento.',
        'Cada propuesta numerada del capítulo cuenta como una medida. Los números entre paréntesis que acompañan a algunos títulos en el PDF son referencias internas y no se reproducen.',
        'Las propuestas 4 y 6 repiten en parte el texto de las propuestas 5 y 7 tal como aparece en el PDF.',
    ],
    'categorias': {1: 'sanidad'},
    'excepciones': {'infraestructuras': [2, 15, 16, 17, 18], 'social': [4, 10, 12, 13, 14, 24], 'administracion': [20]},
    'cifras': [
        {'valor': '150 km', 'unidad': 'carriles bici', 'texto': 'desplegar 150 km de carriles bici protegidos en un año',
         'contexto': 'Desplegaremos en un año 150 km de carriles bici protegidos'},
        {'valor': '1 por 100.000', 'unidad': 'habitantes', 'texto': 'un Centro Municipal de Salud Comunitaria por distrito y después uno por cada 100.000 habitantes',
         'contexto': 'uno por cada 100.000 habitantes'},
        {'valor': '50 %', 'unidad': 'bases SAMUR PC', 'texto': 'abrir el 50 % de las bases del SAMUR PC en horario nocturno y fines de semana',
         'contexto': 'Abriremos el 50% de las bases del SAMUR PC'},
        {'valor': '100 %', 'unidad': 'tasa de reposición', 'texto': 'tasa de reposición del 100 % para Madrid Salud',
         'contexto': 'esencial con una tasa de reposición al 100%'},
    ],
    'plazos': [
        {'prueba': 'Desplegaremos en un año 150 km', 'plazo': 'Primer año', 'texto': 'red de carriles bici que conecte todos los distritos'},
        {'prueba': 'Solicitaremos de manera inmediata y negociación', 'plazo': 'Inmediato', 'texto': 'solicitar una OPE extraordinaria para Madrid Salud'},
        {'prueba': 'en el plazo de cuatro años', 'plazo': 'Cuatro años', 'texto': 'un Centro Municipal de Salud Comunitaria por cada 100.000 habitantes'},
    ],
    'orden_plazos': ['Inmediato', 'Primer año', 'Cuatro años'],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
