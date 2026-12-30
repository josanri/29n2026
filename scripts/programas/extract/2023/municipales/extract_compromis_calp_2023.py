"""Extrae el programa municipal de Compromís Calp para el 28M de 2023 («Per tot el que importa», 6 páginas, en valenciano).

Maquetación del PDF (Illustrator, tipografía Roobert; el mismo diseño que el programa de Compromís per Alacant):
- Página 1: portada. Página 6: candidatura y contacto. Las propuestas están en las páginas 2 a 5.
- Apartado: título de 60 pt (`Roobert-Heavy` blanco), a veces en dos líneas («Economia, / Ocupació i Comerç»). Una página
  tiene varios apartados, uno debajo de otro, y cada propuesta pertenece al apartado que tiene encima.
- Propuesta: tarjeta de texto en `Roobert-Medium`/`Roobert-Heavy` de 13 a 14 pt, color `0x2e3849`, dos columnas (x 47 y
  x 328), con su código «#NNN» en `Roobert-Heavy` 11 pt blanco a su derecha, justo debajo.
- El PDF conserva capas viejas del diseño: tarjetas repetidas de otras páginas con un código de otra propuesta (#003,
  #004) y códigos sueltos sin tarjeta. Los códigos válidos van de #001 a #048, cada uno una vez; cuando un código
  aparece en varias tarjetas se queda la que no está repetida en el resto del documento.

Uso: python scripts/programas/extract_compromis_calp_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
from collections import Counter
from prog_lib import ejecutar
from extract_compromis_alacant_2023 import bloques_pag as bloques_alacant

ETIQUETA = re.compile(r'#\d{3}')


def bloques_pag(pagina):
    """Tarjetas y etiquetas de una página. Los bloques del PDF mezclan tarjetas (las capas viejas se solapan con las
    nuevas), así que las tarjetas se arman por líneas: misma columna, mismo cuerpo de letra y sin hueco vertical."""
    _, etiquetas = bloques_alacant(pagina)
    lineas, vistas = [], set()
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s0 = l['spans'][0]
            if s0['color'] not in (0x2e3849, 0x2e3749) or s0['size'] >= 15:
                continue
            texto = ''.join(x['text'] for x in sorted(l['spans'], key=lambda x: x['bbox'][0])).strip()
            clave = (round(l['bbox'][1]), round(l['bbox'][0]), texto)
            if not texto or ETIQUETA.fullmatch(texto) or clave in vistas:
                continue
            vistas.add(clave)
            lineas.append({'x': l['bbox'][0], 'y': l['bbox'][1], 'y1': l['bbox'][3], 'x1': l['bbox'][2],
                           'tam': round(s0['size'], 1), 'texto': texto})
    grupos = {}
    for l in lineas:
        grupos.setdefault((0 if l['x'] < 300 else 1, l['tam']), []).append(l)
    tarjetas = []
    for _, ls in grupos.items():
        ls.sort(key=lambda l: l['y'])
        capas = []
        for l in ls:
            mejor, dist = None, 1e9
            for c in capas:
                d = l['y'] - c[-1]['y']
                if 12 <= d <= 22 and abs(d - 16.5) < dist:
                    mejor, dist = c, abs(d - 16.5)
            if mejor is None:
                capas.append([l])
            else:
                mejor.append(l)
        tarjetas.extend(capas)
    textos = [{'texto': ' '.join(l['texto'] for l in t), 'lineas': [l['texto'] for l in t],
               'bbox': (min(l['x'] for l in t), t[0]['y'], max(l['x1'] for l in t), t[-1]['y1'])} for t in tarjetas]
    return textos, etiquetas

TOTAL = 48


def normal(texto):
    return re.sub(r'[\s\u00ad\-]+', '', texto).lower()


def encabezados(pagina):
    """Títulos de apartado de la página: (y, texto), con las líneas contiguas unidas."""
    lineas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = l['spans'][0]
            if s['size'] >= 40:
                lineas.append((l['bbox'][1], ''.join(x['text'] for x in l['spans']).strip()))
    lineas.sort()
    resultado = []
    for y, t in lineas:
        if resultado and y - resultado[-1][2] < 75 and t != resultado[-1][1]:
            resultado[-1][1] = resultado[-1][1].rstrip() + ' ' + t
            resultado[-1][2] = y
        elif not resultado or t != resultado[-1][1]:
            resultado.append([y, t, y])
    return [(y, t) for y, t, _ in resultado]


def unir_guiones(lineas):
    """Une «muse-» + «ïtzació»: la ï no está en la lista de letras con que prog_lib.unir une una palabra cortada."""
    resultado = []
    for t in lineas:
        if resultado and re.search(r'[a-zà-ú]-$', resultado[-1]) and t[:1] in 'ïü':
            resultado[-1] = resultado[-1][:-1] + t
        else:
            resultado.append(t)
    return resultado


def parse(doc):
    pares = []   # (código, página, y, líneas)
    titulos = {}
    for numero in range(2, 6):
        pagina = doc[numero - 1]
        titulos[numero] = encabezados(pagina)
        textos, etiquetas = bloques_pag(pagina)
        costes = []
        for i, t in enumerate(textos):
            x0, y1, x1 = t['bbox'][0], t['bbox'][3], t['bbox'][2]
            for j, e in enumerate(etiquetas):
                eb = e['bbox']
                d = eb[1] - y1
                fuera = max(x0 - eb[0], eb[2] - x1, 0)
                if -14 <= d < 60 and fuera < 80:
                    costes.append((abs(d) + fuera, i, j))
        costes.sort()
        usados_t, usadas = set(), set()
        for _, i, j in costes:
            if i in usados_t or j in usadas:
                continue
            usados_t.add(i)
            usadas.add(j)
            pares.append((etiquetas[j]['codigo'], numero, textos[i]['bbox'][1], unir_guiones(textos[i]['lineas'])))
    repetidos = Counter(normal(' '.join(p[3])) for p in pares)
    elegidos = {}
    for codigo, pagina, y, lineas in pares:
        clave = normal(' '.join(lineas))
        valor = (repetidos[clave] > 1, pagina, y)   # lo no repetido gana
        if codigo not in elegidos or valor < elegidos[codigo][0]:
            elegidos[codigo] = (valor, pagina, y, lineas)
    faltan = sorted(set(range(1, TOTAL + 1)) - set(elegidos))
    assert not faltan, f'Faltan los códigos {faltan}'
    assert set(elegidos) == set(range(1, TOTAL + 1)), sorted(set(elegidos) - set(range(1, TOTAL + 1)))
    # Apartado de cada propuesta: el último título que tiene encima, en páginas ordenadas.
    orden = []
    for numero in range(2, 6):
        for y, t in titulos[numero]:
            orden.append((numero, y, t))
    apartados, puntos = [], []
    for codigo in range(1, TOTAL + 1):
        _, pagina, y, lineas = elegidos[codigo]
        previos = [o for o in orden if (o[0], o[1]) <= (pagina, y)]
        assert previos, codigo
        _, _, titulo = previos[-1]
        puntos.append({'codigo': codigo, 'titulo_apartado': titulo, 'pagina': pagina, 'piezas': lineas})
    # Los apartados salen en el orden del documento (página y altura), no por código.
    vistos = []
    for _, _, t in orden:
        if t not in vistos and any(p['titulo_apartado'] == t for p in puntos):
            vistos.append(t)
    for t in vistos:
        pag = next(o[0] for o in orden if o[2] == t)
        apartados.append({'titulo': t, 'pagina': pag})
    for p in puntos:
        p['apartado'] = vistos.index(p['titulo_apartado']) + 1
    puntos.sort(key=lambda p: (p['apartado'], p['codigo']))
    return apartados, puntos


CFG = {
    'id': 'compromis-calp', 'partido': 'Compromís Calp', 'siglas': 'Compromís Calp',
    'comunidad': 'Comunidad Valenciana', 'color': '#f0861e', 'claro': '#fbe1c7',
    'programa': 'Per tot el que importa',
    'subtitulo': 'Programa municipal 2023-2027 de Compromís per Calp para las elecciones municipales del 28 de mayo de 2023',
    'elecciones': 'Elecciones municipales · 28 de mayo de 2023',
    'pdf': '/programas/compromis-calp-programa-municipal-2023.pdf', 'paginas': 6, 'fecha': '2023-05-08',
    'fuente': 'https://calp.compromis.net/files/2023/05/Programa-municipal-Compromis-Valencia.pdf',
    'total': TOTAL, 'unidad': 'propuesta', 'presentacion': '', 'presentacion_titulo': 'Per tot el que importa',
    'observaciones': [
        'Programa municipal 2023-2027 de la candidatura de Compromís a Calp (Alicante), encabezada por Ximo Perles. Está escrito en valenciano.',
        'Cada propuesta lleva en el PDF un código «#001» a «#048»; el PDF conserva además tarjetas y códigos repetidos de versiones anteriores del diseño, que no se cuentan.',
        'El PDF no tiene texto de presentación: solo la portada, las propuestas y la lista de candidatos.',
    ],
    'categorias': {1: 'sanidad', 2: 'educacion', 3: 'fiscalidad', 4: 'vivienda', 5: 'social', 6: 'innovacion',
                   7: 'infraestructuras', 8: 'identidad', 9: 'identidad', 10: 'social', 11: 'innovacion'},
    'excepciones': {
        'vivienda': [9],
        'infraestructuras': [10, 15, 46, 48],
        'energia': [17, 18, 27, 32],
        'educacion': [42],
        'identidad': [39, 43],
        'rural': [45],
        'seguridad': [47],
    },
    'cifras': [], 'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF del programa municipal de Compromís Calp ({pdf}; la fecha es la de creación del archivo), '
        'en valenciano, sin traducir. Cada propuesta es una tarjeta con su código «#001» a «#048»; el PDF conserva tarjetas y '
        'códigos repetidos de versiones anteriores del diseño, que aquí no se cuentan, hasta llegar a las {n} propuestas. '
        'Cada propuesta es una sola frase, que es también su título. Los bloques son los apartados del PDF y la categoría es la de '
        'cada propuesta, leída una a una. Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son '
        'una aproximación. El número de página es el del PDF.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
