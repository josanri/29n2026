"""Extrae el programa municipal de Compromís per Alacant para el 28M de 2023 («+ Alacant», 26 páginas).

Maquetación del PDF (Illustrator, tipografía Roobert; cada página es un pliego de 1190 x 842 pt):
- Página 2: carta de presentación, `Roobert-Medium` 14 pt `0x231f20`. El pliego guarda varias capas con el mismo texto
  (dos maquetaciones); se lee la primera capa, la que acaba cuando una línea inicial se repite.
- Páginas 3 a 25: cada propuesta es un bloque de texto en `Roobert-Medium` 13 pt (o `Roobert-Heavy` 14 pt cuando está
  destacada) de color `0x2e3849`, con su código «#NNN» en `Roobert-Heavy` 12 pt blanco justo debajo. Los códigos son
  correlativos en todo el documento, pero saltan o se repiten (#047, #158, #159, #166 a #168 no existen; #052, #061 y
  #012 aparecen con una etiqueta suelta sin texto): una propuesta es un bloque de texto con su etiqueta.
- Cada página lleva un título de apartado de 70 a 75 pt (blanco u ocre, el mismo texto en las dos páginas del pliego);
  un apartado puede ocupar varias páginas (Servicios sociales inclusivos, Movilidad, Economía, Patrimonio y cultura).
- Las propuestas de una página se ordenan por el código de su etiqueta.

Uso: python scripts/programas/extract_compromis_alacant_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

TOTAL = 163
COLORES_TEXTO = (0x2e3849, 0x2e3749)
ETIQUETA = re.compile(r'#\d{3}')


def lineas_unicas(ls):
    """El PDF repite algunas líneas encima de sí mismas (el Plan general estructural): se conserva una sola."""
    vistas, resultado = set(), []
    for l in ls:
        clave = (round(l['bbox'][1]), ''.join(x['text'] for x in l['spans']).strip())
        if clave not in vistas:
            vistas.add(clave)
            resultado.append(l)
    return resultado


def bloques_pag(pagina):
    textos, etiquetas = [], []
    for b in pagina.get_text('dict')['blocks']:
        ls = b.get('lines', [])
        if not ls:
            continue
        s0 = ls[0]['spans'][0]
        ls = lineas_unicas(ls)
        t = ' '.join(''.join(x['text'] for x in sorted(l['spans'], key=lambda x: x['bbox'][0])).strip() for l in ls)
        t = t.replace('\xad', '')
        if ETIQUETA.fullmatch(t.strip()):
            etiquetas.append({'codigo': int(t.strip()[1:]), 'bbox': b['bbox']})
        elif s0['color'] in COLORES_TEXTO and s0['size'] < 15:
            textos.append({'texto': t, 'lineas': [''.join(x['text'] for x in l['spans']).strip() for l in ls],
                           'bbox': b['bbox']})
    return textos, etiquetas


def titulo_pag(pagina):
    piezas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = l['spans'][0]
            if s['size'] >= 69:
                piezas.append((l['bbox'][1], ''.join(x['text'] for x in l['spans']).strip()))
    piezas.sort()
    vistos, titulo = set(), []
    for _, t in piezas:
        if t not in vistos:
            vistos.add(t)
            titulo.append(t)
    return ' '.join(titulo)


def presentacion(doc):
    lineas = []
    for b in doc[1].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = l['spans'][0]
            if s['size'] == 14.0 and s['color'] == 0x231f20 and l['bbox'][1] < 700:
                lineas.append(''.join(x['text'] for x in l['spans']).strip())
    inicio = 'Nuestro pacto por Alicante marca la estrategia'
    vistos = [i for i, t in enumerate(lineas) if t.startswith(inicio)]
    assert len(vistos) == 2, vistos
    capa = lineas[:vistos[1]]
    # Párrafos: cada línea que termina en punto y va seguida de una línea corta cierra un párrafo.
    texto = unir(capa)
    return texto


def parse(doc):
    apartados, puntos = [], []
    for numero in range(3, 26):
        pagina = doc[numero - 1]
        titulo = titulo_pag(pagina)
        assert titulo, numero
        if not apartados or apartados[-1]['titulo'] != titulo:
            apartados.append({'titulo': titulo, 'pagina': numero})
        textos, etiquetas = bloques_pag(pagina)
        costes = []
        for i, t in enumerate(textos):
            x0, y1, x1 = t['bbox'][0], t['bbox'][3], t['bbox'][2]
            for j, e in enumerate(etiquetas):
                eb = e['bbox']
                d = eb[1] - y1
                fuera = max(x0 - eb[0], eb[2] - x1, 0)
                if -14 <= d < 70 and fuera < 80:
                    costes.append((abs(d) + fuera, i, j))
        costes.sort()
        usados_t, usadas, asignadas = set(), set(), {}
        for _, i, j in costes:
            if i in usados_t or j in usadas:
                continue
            usados_t.add(i)
            usadas.add(j)
            asignadas[i] = etiquetas[j]['codigo']
        sin_codigo = [i for i in range(len(textos)) if i not in asignadas]
        if sin_codigo:
            # Una etiqueta que falta en el PDF (#047): la propuesta ocupa el hueco de la numeración de su página.
            codigos = {e['codigo'] for e in etiquetas}
            huecos = [c for c in range(min(codigos), max(codigos) + 1) if c not in codigos]
            huecos += sorted(codigos - set(asignadas.values()))
            assert len(huecos) >= len(sin_codigo), (numero, huecos, sin_codigo)
            for i, c in zip(sin_codigo, huecos):
                asignadas[i] = c
                print(f'Página {numero}: propuesta sin etiqueta, colocada en el hueco #{c:03d}')
        emparejados = [(asignadas[i], t) for i, t in enumerate(textos)]
        for codigo, t in sorted(emparejados, key=lambda x: x[0]):
            puntos.append({'apartado': len(apartados), 'pagina': numero, 'piezas': t['lineas']})
    return apartados, puntos


CFG = {
    'id': 'compromis-alacant', 'partido': 'Compromís per Alacant', 'siglas': 'Compromís Alacant',
    'comunidad': 'Comunidad Valenciana', 'color': '#f0861e', 'claro': '#fbe1c7',
    'programa': '+ Alacant',
    'subtitulo': 'Programa de gobierno de Compromís per Alacant para las elecciones municipales de Alicante del 28 de mayo de 2023',
    'elecciones': 'Elecciones municipales · 28 de mayo de 2023',
    'pdf': '/programas/compromis-alacant-programa-municipal-2023.pdf', 'paginas': 26, 'fecha': '2023-05-16',
    'fuente': 'https://alacant-cas.compromis.net/files/2023/05/Programa-Electoral-Alicante-2023-CAST-1.pdf',
    'total': TOTAL, 'unidad': 'propuesta', 'presentacion': presentacion, 'presentacion_titulo': 'Presentación',
    'observaciones': [
        'Programa de gobierno de la candidatura de Compromís al Ayuntamiento de Alicante (versión en castellano).',
        'Cada propuesta lleva en el PDF un código «#NNN», correlativo en todo el documento. Los códigos saltan (#047, #158, #159, #166 a #168) o aparecen con una etiqueta repetida sin texto (#012, #052, #061): aquí cada propuesta lleva un número correlativo propio.',
        'Los apartados del PDF son los de cada página; los que ocupan varias páginas se reúnen en un solo bloque.',
    ],
    'retoques_titulos': {'Lgtbiq+': 'LGTBIQ+'},
    'categorias': {1: 'administracion', 2: 'social', 3: 'vivienda', 4: 'educacion', 5: 'sanidad', 6: 'social',
                   7: 'identidad', 8: 'social', 9: 'social', 10: 'infraestructuras', 11: 'vivienda', 12: 'energia',
                   13: 'energia', 14: 'rural', 15: 'empleo', 16: 'innovacion', 17: 'identidad'},
    'excepciones': {
        'democracia': [5, 6, 7, 8, 9, 76],
        'innovacion': [10, 11, 12, 82, 136],
        'infraestructuras': [14, 59, 104],
        'fiscalidad': [20, 39, 143],
        'inmigracion': [25],
        'exterior': [27],
        'seguridad': [73, 74, 75, 79, 80],
        'empleo': [78, 144],
        'educacion': [62, 77],
        'sanidad': [63],
        'administracion': [23, 83, 106],
        'identidad': [60],
        'energia': [98, 109, 110, 119, 122, 123],
        'familia': [107],
    },
    'cifras': [
        {'valor': '10 %', 'unidad': 'presupuestos participativos',
         'texto': 'hasta el 10 % de las inversiones, a decidir por las juntas de distrito',
         'contexto': 'hasta el 10% de las inversiones'},
        {'valor': '0,7 %', 'unidad': 'cooperación al desarrollo',
         'texto': 'llegar o aproximarse al 0,7 % en cooperación al desarrollo',
         'contexto': 'llegar o aproximarse al 0,7%'},
    ],
    'plazos': [
        {'prueba': 'plan estratégico de turismo 2023-2027', 'plazo': '2023-2027',
         'texto': 'Plan estratégico de turismo'},
        {'prueba': 'plan de dinamización comercial 2023-2027', 'plazo': '2023-2027',
         'texto': 'Plan de dinamización comercial'},
    ],
    'orden_plazos': ['2023-2027'],
    'deroga': {'Derogaremos la ordenanza de la vergüenza': 'Ordenanza de la vergüenza (ordenanza municipal)'},
}

NOTA = ('El texto se extrae del PDF del programa de gobierno de Compromís per Alacant para Alicante ({pdf}; la fecha es la de '
        'creación del archivo), en su versión en castellano. Cada propuesta es el bloque de texto con su código «#NNN»; el documento '
        'repite o se salta algunos códigos, así que aquí las {n} propuestas se numeran por su orden. El título es su primera frase. '
        'Los bloques son los apartados del PDF y la categoría es la de cada propuesta, leída una a una. Los colectivos, las palancas y '
        'los territorios se detectan con palabras clave, por eso son una aproximación. El número de página es el del PDF.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
