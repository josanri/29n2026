"""Extrae el «Programa político» de Frente Obrero (FO), usado para las generales del 23 de julio de 2023.

El PDF (67 páginas, InDesign, pasado por iLovePDF) es el programa político general del movimiento, no un programa
electoral (lo dice la página 6). Sin fecha en los metadatos de creación:
- Cada capítulo (01 a 20) abre con una página de portada (número de 191 puntos y título de 66 puntos, en blanco) y
  sigue con una cabecera de 31 puntos. El capítulo 01 («La España que debemos ser») es una introducción sin medidas.
- Dentro de cada capítulo: un diagnóstico en Avenir-Book de 13 puntos y, tras «Medidas:», una lista numerada. El
  número («1.», «2.»…) va en Avenir-Heavy rojo (0x7f1623), seguido de un tabulador. La numeración reinicia en cada
  capítulo. Cada elemento de la lista es una medida.
- Una medida sigue en la línea siguiente si la separación es menor de 20 puntos (o, al cambiar de página, si la
  anterior termina cerca del pie y la nueva empieza arriba). El pie «-N-» está en y > 795.

Uso: python scripts/programas/extract_fo_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

PARTIDO = 'Frente Obrero'
SIGLAS = 'FO'
COLOR = '#b01c24'
CLARO = '#e8787e'
PAGINAS = 67
FUENTE = 'https://frenteobrero.es/documentos/programa-frente-obrero.pdf'
PDF_PUBLICO = '/programas/fo-programa-politico-2023.pdf'
ROJO = 0x7F1623

# Categoría base de cada capítulo (sin la introducción) y excepciones por medida.
CATEGORIAS = {1: 'empleo', 2: 'exterior', 3: 'innovacion', 4: 'energia', 5: 'fiscalidad', 6: 'educacion',
              7: 'identidad', 8: 'social', 9: 'familia', 10: 'familia', 11: 'rural', 12: 'democracia',
              13: 'sanidad', 14: 'vivienda', 15: 'social', 16: 'inmigracion', 17: 'administracion',
              18: 'justicia', 19: 'seguridad'}
EXCEPCIONES = {
    'inmigracion': [3, 102, 105, 108, 112],
    'defensa': [12, 13],
    'territorio': [15, 116, 117, 119, 128],
    'rural': [19],
    'administracion': [27, 59],
    'innovacion': [39],
    'identidad': [41, 42, 104],
    'empleo': [52, 100],
    'vivienda': [53],
    'seguridad': [55, 61, 95, 110, 120],
    'sanidad': [56],
    'democracia': [57],
    'infraestructuras': [74, 75],
    'energia': [76],
    'social': [91],
}
CIFRAS = [
    {'valor': '10', 'unidad': 'trabajadores', 'texto': 'desde los que sería obligatoria la representación de los trabajadores en la empresa',
     'contexto': 'con diez trabajadores'},
    {'valor': 'más de 2', 'unidad': 'hijos por mujer', 'texto': 'de media, como objetivo de los planes de natalidad',
     'contexto': 'por mujer a más de dos'},
    {'valor': '20', 'unidad': 'años', 'texto': 'de nacionalidades concedidas que se revisarían, con el cese de nuevas entregas',
     'contexto': 'en los últimos veinte años'},
]
CIFRAS_MEDIDA: list[str] = []
PLAZOS = [
    {'plazo': 'Inmediato', 'texto': 'Derogar el Real Decreto 17/1977 sobre relaciones de trabajo',
     'prueba': 'Derogación inmediata del Real Decreto 17/1977'},
    {'plazo': 'Inmediato', 'texto': 'Salir de la OTAN', 'prueba': 'Salida inmediata de la OTAN'},
    {'plazo': 'Inmediato', 'texto': 'Regular la factura de la luz y de los combustibles',
     'prueba': 'La regulación inmediata de la factura de la luz'},
    {'plazo': 'Inmediato', 'texto': 'Paralizar los desahucios de familias vulnerables',
     'prueba': 'Paralizar inmediatamente todos los procesos de desahucio'},
    {'plazo': 'Inmediato', 'texto': 'Expulsar a los inmigrantes que delincan reiteradamente o estén en situación irregular',
     'prueba': 'Expulsión inmediata de todos aquellos inmigrantes'},
]
ORDEN_PLAZOS = ['Inmediato']
DEROGA = {
    'Derogación de las leyes que permiten la contratación colectiva': 'Leyes que permiten la contratación colectiva en sectores precarizados',
    'Derogación de las sucesivas reformas laborales': 'Reformas laborales',
    'Derogación inmediata del Real Decreto 17/1977': 'Real Decreto 17/1977 sobre relaciones de trabajo',
    'Derogación parcial o total de todas las leyes basadas en la discriminación positiva': 'Leyes de discriminación positiva',
    'Derogación de la Ley Trans': 'Ley Trans',
    'derogación de las leyes que contribuyan a la desaparición del campo español': 'Leyes que contribuyan a la desaparición del campo',
    'Derogación de toda normativa que ataque nuestras libertades': 'Normativa que ataque las libertades',
}

SOFT = '­'


def unir(piezas):
    resultado = ''
    for pieza in piezas:
        pieza = pieza.strip()
        if re.search(r'[a-záéíóúñ]-$', resultado) and re.match(r'[a-záéíóúñ]', pieza):
            resultado = resultado[:-1] + pieza
        elif resultado.endswith(SOFT):
            resultado = resultado[:-1] + pieza
        else:
            resultado = f'{resultado} {pieza}'.strip()
    return limpiar(resultado.replace(SOFT, ''))


def capitulos(doc):
    """Título de cada capítulo a partir de su portada (66 puntos, y > 300)."""
    resultado = []
    for numero in range(1, len(doc) + 1):
        spans = [s for b in doc[numero - 1].get_text('dict')['blocks'] for l in b.get('lines', [])
                 for s in l['spans'] if s['text'].strip()]
        grande = [s for s in spans if s['size'] > 150]
        if not grande:
            continue
        titulo = limpiar(' '.join(s['text'] for s in sorted(spans, key=lambda s: s['bbox'][1])
                                  if 60 < s['size'] < 70))
        resultado.append({'numero': int(grande[0]['text']), 'titulo': titulo, 'pagina': numero})
    return resultado


def lineas(doc, numero):
    resultado = []
    for b in doc[numero - 1].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = sorted(l['spans'], key=lambda s: s['bbox'][0])
            texto = ''.join(s['text'] for s in spans)
            if not texto.strip() or l['bbox'][1] > 795:
                continue
            rojo = spans[0]['color'] == ROJO and bool(re.match(r'^\d{1,2}\.', texto.strip()))
            # En algunos capítulos el número va uno o dos puntos más abajo que su primera línea: se sube
            # para que se lea antes que ella.
            resultado.append({'pagina': numero, 'y': l['bbox'][1] - (3 if rojo else 0), 'x': l['bbox'][0],
                              'texto': texto.strip(), 'tamano': max(s['size'] for s in spans), 'rojo': rojo})
    return sorted(resultado, key=lambda f: f['y'])


def extraer(doc):
    caps = capitulos(doc)
    por_pagina = {c['pagina']: c for c in caps}
    apartados, medidas = [], []
    actual, ultimo_y, ultima_pagina, ultimo_fin = None, None, None, 0
    en_medidas = False
    for numero in range(1, PAGINAS + 1):
        if numero in por_pagina:
            c = por_pagina[numero]
            if c['numero'] > 1:
                apartados.append({'titulo': c['titulo'], 'pagina': numero})
            actual, en_medidas = None, False
            continue
        for f in lineas(doc, numero):
            if f['tamano'] > 20:
                continue
            texto = f['texto']
            if re.match(r'^Medidas:?$', texto):
                actual = None
                continue
            if not apartados:
                continue
            m = re.match(r'^(\d{1,2})\.\s*(.*)$', texto) if f['rojo'] else None
            if m:
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [m[2]] if m[2] else []}
                medidas.append(actual)
            elif actual is not None:
                mismo = ultima_pagina == numero
                cerca = mismo and f['y'] - ultimo_y < 20
                salto = (not mismo) and ultimo_fin > 690 and f['y'] < 70
                if cerca or salto:
                    actual['piezas'].append(texto)
                else:
                    actual = None
            ultimo_y, ultima_pagina = f['y'], numero
            ultimo_fin = f['y']
    return apartados, medidas


def frase_titulo(texto):
    texto = texto.strip().rstrip('.').strip()
    texto = texto[:1].upper() + texto[1:].lower() if texto.isupper() else texto
    return texto.replace('seguridad del estado', 'seguridad del Estado')


def construir(pdf):
    doc = fitz.open(pdf)
    assert len(doc) == PAGINAS, f'Esperadas {PAGINAS} páginas, hay {len(doc)}'
    apartados, puntos = extraer(doc)
    bloques = [{'id': i, 'titulo': frase_titulo(limpiar(a['titulo'])), 'lema': '', 'cita': '', 'intro': '',
                'pagina': a['pagina']} for i, a in enumerate(apartados, 1)]
    for b in bloques:
        for mal, bien in (('Españo', 'Españo'),):
            b['titulo'] = b['titulo'].replace(mal, bien)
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
    usados = {m['bloque'] for m in medidas}
    assert usados == set(range(1, len(bloques) + 1)), f'Capítulos sin medidas: {set(range(1, len(bloques) + 1)) - usados}'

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
        'id': 'fo', 'partido': PARTIDO, 'siglas': SIGLAS, 'color': COLOR, 'colorClaro': CLARO,
        'vacio': False, 'programa': 'Un programa para recuperar España',
        'subtitulo': 'Programa político de Frente Obrero, usado en las elecciones generales de 2023',
        'elecciones': 'Elecciones generales · 23 de julio de 2023',
        'pdf': PDF_PUBLICO, 'fuentePdf': FUENTE, 'paginas': PAGINAS,
        'unidadMedida': 'medida', 'unidadMedidas': 'medidas',
        'observaciones': [
            'Es el programa político general del movimiento, no un programa electoral: el propio documento dice que '
            '«no pretende ser un programa electoral» y que se ha retocado desde su último congreso. No dice '
            'que sea el de las generales del 23J y la fuente oficial no lo fecha.',
            'Cada capítulo reinicia su numeración. Aquí las medidas llevan un número correlativo en todo el '
            'programa. El capítulo 01 («La España que debemos ser») es una introducción sin medidas.',
        ],
        'presentacion': {'titulo': 'La España que debemos ser', 'texto': presentacion(doc)},
        'cifras': cifras, 'plazos': plazos,
        'ordenPlazos': [p for p in ORDEN_PLAZOS if any(x['plazo'] == p for x in plazos)], 'verbos': [],
        'bloques': bloques, 'secciones': secciones, 'medidas': medidas,
    }


def presentacion(doc):
    # La capitular de la primera línea («E» de «El Frente Obrero…», 57 puntos) es una línea aparte.
    capitular = next(s['text'] for b in doc[4].get_text('dict')['blocks'] for l in b.get('lines', [])
                     for s in l['spans'] if s['size'] > 50 and s['size'] < 60)
    piezas = [capitular + '\u00ad']
    for numero in (5, 6):
        for f in lineas(doc, numero):
            if f['tamano'] < 20 and f['y'] > 100 or numero == 6:
                piezas.append(f['texto'])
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
