"""Extrae el «Programa de Lucha 2023-2027» del PCTE para las generales del 23 de julio de 2023.

El PDF (24 páginas, InDesign) no es un programa de medidas numeradas:
- Páginas 1 a 5: portada, presentación y «¿Por qué apoyar al PCTE?». Fuera.
- Páginas 6 a 8 («¿A qué aspiramos?»): 14 aspiraciones numeradas («1. A que…»), cada una una medida.
- Páginas 9 a 21: un apartado por tema (títulos en GothamCondensed-XBlack de 52 puntos, en rojo), con un diagnóstico y,
  tras «Por tanto, proponemos:», viñetas «·»: cada viñeta es una medida.
- Páginas 22 y 23 («Retomar las herramientas»): sin viñetas. Seis párrafos que empiezan por «En los centros…» o
  «Llamamos a…» son las propuestas de organización: cada uno es una medida.
- Texto en Gotham-Book de 14 puntos. Las palabras se parten con un guion blando (U+00AD) al final de línea: se unen
  sin espacio. Un título de apartado puede ir en dos líneas (de 43 puntos de separación).
- Una medida sigue en la línea siguiente si la distancia es menor de 22 puntos, o si es la primera línea de otra
  página y la medida no ha terminado en punto.

Uso: python scripts/programas/extract_pcte_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fitz  # noqa: E402

from extract_junts import limpiar, titulo_y_texto  # noqa: E402
from extract_pacma import COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias, frase_con  # noqa: E402

PARTIDO = 'Partido Comunista de los Trabajadores de España'
SIGLAS = 'PCTE'
COLOR = '#e3061a'
CLARO = '#f28f98'
PAGINAS = 24
FUENTE = 'https://www.pcte.es/wp-content/uploads/2023/07/PROGRAMA%20DE%20LUCHA%202023-2027.pdf'
PDF_PUBLICO = '/programas/pcte-programa-de-lucha-23j-2023.pdf'
INICIO_ASPIRACIONES = 6
INICIO_TEMAS = 10
INICIO_PARRAFOS = 22
ARRANQUE_PARRAFO = re.compile(r'^(En los centros de|En los lugares de|Llamamos a)')
TOTAL = None  # se fija al leer el volcado

# Categoría base de cada apartado y excepciones por propuesta. Las 14 aspiraciones (apartado 1) se clasifican una a una.
CATEGORIAS = {2: 'empleo', 3: 'energia', 4: 'rural', 5: 'sanidad', 6: 'vivienda', 7: 'empleo', 8: 'familia',
              9: 'identidad', 10: 'exterior', 11: 'democracia', 12: 'inmigracion', 13: 'democracia'}
EXCEPCIONES = {
    'empleo': [1, 2, 3, 33, 36],
    'social': [9, 10, 14, 47],
    'rural': [4],
    'energia': [5],
    'educacion': [6, 28, 29],
    'sanidad': [7, 22],
    'vivienda': [8],
    'identidad': [11],
    'exterior': [12, 37, 52],
    'democracia': [13],
    'innovacion': [17],
    'administracion': [21],
    'infraestructuras': [23],
    'seguridad': [30, 32],
    'familia': [31, 34],
    'defensa': [38, 39],
    'inmigracion': [44, 45, 46, 53],
}
CIFRAS = [
    {'valor': '35', 'unidad': 'horas semanales', 'texto': 'como máximo de jornada laboral obligatoria',
     'contexto': 'las 35 horas en cómputo semanal'},
    {'valor': '5', 'unidad': 'semanas', 'texto': 'de vacaciones pagadas como mínimo cada año',
     'contexto': 'cinco semanas anuales'},
    {'valor': '60', 'unidad': 'años', 'texto': 'de edad legal de jubilación, con carácter general',
     'contexto': 'en los 60 años con carácter general'},
    {'valor': '55', 'unidad': 'años', 'texto': 'de edad de jubilación en los trabajos especialmente duros',
     'contexto': 'en los 55 en trabajos especialmente duros'},
]
CIFRAS_MEDIDA: list[str] = []
PLAZOS = [
    {'plazo': 'Inmediato', 'texto': 'Cerrar todas las bases militares extranjeras en España',
     'prueba': 'el cierre inmediato de todas las bases'},
]
ORDEN_PLAZOS = ['Inmediato']
DEROGA: dict[str, str] = {}

SOFT = '­'


def unir(piezas):
    resultado = ''
    for pieza in piezas:
        pieza = pieza.strip()
        if resultado.endswith(SOFT):
            resultado = resultado[:-1] + pieza
        else:
            resultado = f'{resultado} {pieza}'.strip()
    return limpiar(resultado.replace(SOFT, ''))


def lineas(doc, numero):
    """Líneas de la página, con su `y`, ordenadas de arriba abajo. Un título tiene `titulo=True`."""
    resultado = []
    for b in doc[numero - 1].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = sorted(l['spans'], key=lambda s: s['bbox'][0])
            texto = ''.join(s['text'] for s in spans)
            if not texto.strip():
                continue
            grande = max(s['size'] for s in spans)
            resultado.append({'pagina': numero, 'y': l['bbox'][1], 'x': l['bbox'][0], 'texto': texto.rstrip(),
                              'titulo': grande > 40})
    return sorted(resultado, key=lambda f: f['y'])


def extraer(doc):
    apartados, medidas = [], []
    actual = None  # medida abierta
    ultimo_y = None
    ultima_pagina = None
    apartado_aspiraciones = {'titulo': '¿A qué aspiramos?', 'pagina': INICIO_ASPIRACIONES}
    apartados.append(apartado_aspiraciones)
    en_aspiraciones = True
    for numero in range(INICIO_ASPIRACIONES, 24):
        filas = lineas(doc, numero)
        titulos = [f for f in filas if f['titulo']]
        if numero >= INICIO_TEMAS:
            grupos = []
            for t in titulos:
                if grupos and t['y'] - grupos[-1][-1]['y'] < 60:
                    grupos[-1].append(t)
                else:
                    grupos.append([t])
            nombres = {id(g[0]): g for g in grupos}
        else:
            nombres = {}
        saltar = {id(t) for t in titulos}
        for fila in filas:
            if fila['titulo']:
                if id(fila) in nombres:
                    grupo = nombres[id(fila)]
                    apartados.append({'titulo': limpiar(' '.join(g['texto'] for g in grupo)), 'pagina': numero})
                    en_aspiraciones = False
                    actual = None
                continue
            texto = fila['texto'].strip()
            if numero < INICIO_TEMAS:
                if not en_aspiraciones:
                    continue
            nuevo = None
            if en_aspiraciones:
                m = re.match(r'^(\d{1,2})\.\s+(.*)', texto)
                if m and int(m[1]) == sum(1 for x in medidas if x['apartado'] == 1) + 1:
                    nuevo = m[2]
            elif texto.startswith('·'):
                nuevo = texto.lstrip('· ').strip()
            elif numero >= INICIO_PARRAFOS and ARRANQUE_PARRAFO.match(texto):
                nuevo = texto
            if nuevo is not None:
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [nuevo]}
                medidas.append(actual)
            elif actual is not None:
                mismo = ultima_pagina == numero
                cerca = mismo and ultimo_y is not None and fila['y'] - ultimo_y < 22
                sigue = (not mismo) and not actual['piezas'][-1].rstrip().endswith(('.', ';', '…', '?'))
                if cerca or sigue:
                    actual['piezas'].append(texto)
                else:
                    actual = None
            ultimo_y, ultima_pagina = fila['y'], numero
    return apartados, medidas


def frase_titulo(texto):
    texto = texto.strip().rstrip('.').strip()
    texto = texto[:1].upper() + texto[1:].lower() if texto.isupper() else texto
    for mal, bien in (('Pcte', 'PCTE'),):
        texto = texto.replace(mal, bien)
    return texto


def construir(pdf):
    doc = fitz.open(pdf)
    assert len(doc) == PAGINAS, f'Esperadas {PAGINAS} páginas, hay {len(doc)}'
    apartados, puntos = extraer(doc)
    bloques = [{'id': i, 'titulo': frase_titulo(a['titulo']), 'lema': '', 'cita': '', 'intro': '',
                'pagina': a['pagina']} for i, a in enumerate(apartados, 1)]
    secciones = [{'id': f'{i}.1', 'bloque': i, 'titulo': b['titulo'], 'tituloFrase': b['titulo'], 'intro': '',
                  'pagina': b['pagina'], 'subapartados': []} for i, b in enumerate(bloques, 1)]
    excepciones = {n: c for c, lista in EXCEPCIONES.items() for n in lista}
    medidas = []
    for n, p in enumerate(puntos, 1):
        completo = unir(p['piezas'])
        titulo, sigue = titulo_y_texto(completo)
        titulo = titulo.rstrip(' .:')
        if len(titulo) > 125:
            titulo = titulo[:122].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
            texto = completo
        else:
            texto = sigue
        i = p['apartado']
        categoria = excepciones.get(n) or CATEGORIAS.get(i, 'democracia')
        medidas.append({
            'n': n, 'bloque': i, 'seccion': f'{i}.1', 'subapartado': None, 'pagina': p['pagina'],
            'titulo': titulo, 'tituloFrase': titulo, 'texto': texto, 'oculta': False, 'categoria': categoria,
            'colectivos': coincidencias(completo, COLECTIVOS), 'palancas': coincidencias(completo, PALANCAS),
            'territorios': coincidencias(completo, TERRITORIOS), 'cifras': [], 'plazo': None, 'deroga': None,
            '_completo': completo,
        })
    assert TOTAL is None or len(medidas) == TOTAL, f'Esperadas {TOTAL} medidas, hay {len(medidas)}'
    usados = {m['bloque'] for m in medidas}
    assert usados == set(range(1, len(bloques) + 1)), f'Apartados sin medidas: {set(range(1, len(bloques) + 1)) - usados}'

    def buscar(prueba):
        halladas = [m for m in medidas if prueba in m['_completo']]
        assert len(halladas) == 1, f'«{prueba}» está en {len(halladas)} medidas'
        return halladas[0]

    cifras, plazos = [], []
    for cifra in CIFRAS:
        m = buscar(cifra['contexto'])
        c = frase_con(m['_completo'], cifra['contexto'])
        if c not in m['cifras']:
            m['cifras'].append(c)
        cifras.append({**cifra, 'medida': m['n']})
    for prueba in CIFRAS_MEDIDA:
        m = buscar(prueba)
        c = frase_con(m['_completo'], prueba)
        if c not in m['cifras']:
            m['cifras'].append(c)
    for plazo in PLAZOS:
        m = buscar(plazo['prueba'])
        assert not m['plazo'], f"La medida {m['n']} tiene dos plazos"
        m['plazo'] = plazo['plazo']
        plazos.append({'plazo': plazo['plazo'], 'texto': plazo['texto'], 'medida': m['n']})
    for prueba, ley in DEROGA.items():
        m = buscar(prueba)
        assert 'derog' in m['_completo'].lower(), f"La medida {m['n']} no dice «derog»"
        m['deroga'] = ley
    for m in medidas:
        del m['_completo']

    return {
        'id': 'pcte', 'partido': PARTIDO, 'siglas': SIGLAS, 'color': COLOR, 'colorClaro': CLARO,
        'vacio': False, 'programa': 'Programa de lucha 2023-2027',
        'subtitulo': 'Programa de lucha del PCTE para las elecciones generales de 2023',
        'elecciones': 'Elecciones generales · 23 de julio de 2023',
        'pdf': PDF_PUBLICO, 'fuentePdf': FUENTE, 'paginas': PAGINAS, 'fechaPdf': '2023-07-09',
        'unidadMedida': 'propuesta', 'unidadMedidas': 'propuestas',
        'observaciones': [
            'El propio partido dice que «esto no es un programa electoral. Es un programa de lucha». No numera '
            'las propuestas: las 14 aspiraciones llevan su número del PDF; las demás son las viñetas de «Por tanto, '
            'proponemos» y los seis párrafos de organización de «Retomar las herramientas», numeradas por orden de '
            'aparición.',
            'Los diagnósticos de cada apartado y las páginas de presentación no se recogen como propuestas.',
        ],
        'presentacion': {'titulo': 'Programa de lucha', 'texto': presentacion(doc)},
        'cifras': cifras, 'plazos': plazos,
        'ordenPlazos': [p for p in ORDEN_PLAZOS if any(x['plazo'] == p for x in plazos)], 'verbos': [],
        'bloques': bloques, 'secciones': secciones, 'medidas': medidas,
    }


def presentacion(doc):
    piezas = [f['texto'] for f in lineas(doc, 3) if not f['titulo']]
    return unir(piezas)


def main():
    args = sys.argv[1:]
    programa = construir(args[0])
    with open(args[1], 'w', encoding='utf-8', newline='\n') as salida:
        json.dump(programa, salida, ensure_ascii=False, indent=1)
        salida.write('\n')
    if '--depurar' in args:
        with open(args[args.index('--depurar') + 1], 'w', encoding='utf-8') as volcado:
            volcado.write(f"PRESENTACIÓN\n{programa['presentacion']['texto']}\n")
            for b in programa['bloques']:
                volcado.write(f"\n######## BLOQUE {b['id']} {b['titulo']}\n")
                for m in (m for m in programa['medidas'] if m['bloque'] == b['id']):
                    volcado.write(f"#{m['n']} p{m['pagina']} [{m['categoria']}] {m['titulo']}\n{m['texto']}\n")
    print(f"{len(programa['medidas'])} medidas, {len(programa['bloques'])} bloques")


if __name__ == '__main__':
    main()
