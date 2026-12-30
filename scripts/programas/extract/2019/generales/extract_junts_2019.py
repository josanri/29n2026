"""Extrae el programa de Junts per Catalunya para las generales del 28 de abril de 2019.

El PDF (106 páginas, InDesign, en catalán) es el oficial de juntspercatalunya.cat, guardado por Internet Archive:
- Cabecera «PÀG.» y número en todas las páginas; portadillas con rótulos de 106 pt.
- Bloques: Druk-Heavy 18 pt rojo (en «Una administració», también). Apartados: Druk-Bold 16 pt rojo.
  Subapartados: Druk-Bold 14 pt negro y Roboto-MediumItalic 11 pt.
- Propuestas: puntos «••» (Roboto-Light 14 pt rojo) en x ≈ 87, con su texto seguido en x ≈ 96. Los puntos «ȦȦ»
  en x ≈ 126 son detalles de la propuesta; si cuelgan de un rótulo corto cada uno es una propuesta.
- El análisis va en prosa al margen (x ≈ 57) y queda en las introducciones.
- Las páginas 9-18 (memorial de agravios) no tienen propuestas.

Uso: python scripts/extract_junts_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fitz  # noqa: E402

from extract_junts import (  # noqa: E402
    COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias, frase, frase_con, limpiar, titulo_y_texto, unir,
)
from junts_2019_datos import (  # noqa: E402
    CATEGORIA_SECCION, CIFRAS, DEROGA, EXCEPCIONES, ORDEN_PLAZOS, PLAZOS,
)

PAGINAS = 106
FUENTE = ('https://web.archive.org/web/20191021185847/'
          'https://juntspercatalunya.cat/wp-content/uploads/2019/04/ProgramaJxCat.pdf')
PDF_PUBLICO = '/programas/jxcat-programa-28a-2019.pdf'
PRIMERA, ULTIMA = 20, 105
TOTAL_BLOQUES = 3

# Puntos que no proponen nada (balance, datos o entradilla de una lista): van como texto del apartado.
NO_PROPUESTAS = (
    'Addicionalment, hi ha diverses mesures fiscals', 'Recordar que no és el primer cop',
    'Amb l’aplicació del art.155CE', '1.800 M€', '130 M€', '234 treballadors', '15,5 M€', '1.057 entitats',
    '250 M€ destinats', '46 iniciatives', 'Fa 6 anys que', 'Des de molt abans', 'L’Administració General de l’Estat',
    'L’Administració de l’Estat, també', 'L’Estatut de Catalunya no té la legitimitat',
)


def filas(doc, numero):
    """Las líneas de una página: piezas a la misma altura, ordenadas por su x, sin la cabecera."""
    piezas = [s for b in doc[numero - 1].get_text('dict')['blocks'] for linea in b.get('lines', [])
              for s in linea['spans'] if s['text'].strip() and s['size'] < 50
              and not (s['bbox'][1] > 770 and s['bbox'][0] < 130)]
    grupos = []
    for s in sorted(piezas, key=lambda s: s['origin'][1]):
        if grupos and s['origin'][1] - grupos[-1][0] < 4:
            grupos[-1][1].append(s)
        else:
            grupos.append((s['origin'][1], [s]))
    for _, spans in grupos:
        spans.sort(key=lambda s: s['bbox'][0])
        texto, anterior = '', None
        for s in spans:
            if anterior and s['bbox'][0] - anterior['bbox'][2] > 1 and not texto.endswith(' ') \
                    and not s['text'].startswith(' '):
                texto += ' '
            texto += s['text']
            anterior = s
        principal = max(spans, key=lambda s: len(s['text'].strip()))
        texto = limpiar(texto)
        # En algunas líneas los dos «•» de la viñeta están separados y el segundo queda al final.
        if texto.startswith('•') and not texto.startswith('•• '):
            texto = '•• ' + texto.strip('• ')
        if texto.startswith('Ȧ') and not texto.startswith('ȦȦ '):
            texto = 'ȦȦ ' + texto.replace(' Ȧ ', ' ').strip('Ȧ ')
        yield {'pagina': numero, 'x': spans[0]['bbox'][0], 'y': spans[0]['bbox'][1], 'texto': texto,
               'fuente': principal['font'].split('+')[-1], 'tam': round(principal['size']),
               'color': principal['color']}


class Parrafos:
    def __init__(self):
        self.grupos: list[list[str]] = []
        self.ultimo = None

    def linea(self, fila, texto=None, nuevo=False):
        texto = fila['texto'] if texto is None else texto
        salto = self.ultimo is not None and self.ultimo[0] == fila['pagina'] and fila['y'] - self.ultimo[1] > 22
        if not self.grupos or nuevo or salto:
            self.grupos.append([])
        self.grupos[-1].append(texto)
        self.ultimo = (fila['pagina'], fila['y'])

    def texto(self):
        return '\n\n'.join(p for p in (unir(g) for g in self.grupos) if p and p != '–')


def frase_titulo(texto):
    """Un título en mayúsculas pasa a frase, con los nombres propios."""
    if texto != texto.upper():
        return texto
    salida = texto.capitalize()
    for propio in ('Catalunya', 'Estat', 'Administració de Justícia', 'LGTBI'):
        salida = re.sub(rf'\b{propio}\b', propio, salida, flags=re.I)
    return re.sub(r'([.:] )(\w)', lambda m: m[1] + m[2].upper(), salida)


def presentacion_de(doc):
    texto = Parrafos()
    for numero in (4, 6, 7):
        for fila in filas(doc, numero):
            marca = re.match(r'^(••|ȦȦ)\s*', fila['texto'])
            titulo = fila['fuente'].startswith('Druk')
            if marca:
                texto.linea(fila, '– ' + fila['texto'][marca.end():], nuevo=True)
            else:
                texto.linea(fila, nuevo=titulo)
                if titulo:
                    texto.ultimo = (numero, -100)
    return texto.texto()


def extraer(doc):
    bloques, secciones, puntos = [], [], []
    punto, texto_en, titulo_abierto = None, None, None

    for numero in range(PRIMERA, ULTIMA + 1):
        for fila in filas(doc, numero):
            texto, x, fuente, tam, color = (fila[k] for k in ('texto', 'x', 'fuente', 'tam', 'color'))
            marca = re.match(r'^(••|ȦȦ)\s*', texto)
            clase = None
            if not marca and x < 80:
                if fuente == 'Druk-Heavy' and tam == 18:
                    clase = 'bloque'
                elif fuente == 'Druk-Bold' and tam == 16 and color != 0x1D1D1B:
                    clase = 'seccion'
                elif fuente == 'Druk-Bold' and tam == 14:
                    clase = 'sub'
                elif fuente == 'Roboto-MediumItalic':
                    clase = 'sub'
            if clase:
                # Un título de dos líneas llega en dos filas seguidas de la misma clase.
                if titulo_abierto and titulo_abierto[0] == clase and numero == titulo_abierto[2] \
                        and fila['y'] - titulo_abierto[3] < 20:
                    titulo_abierto[1]['titulo'] = unir([titulo_abierto[1]['titulo'], texto])
                    titulo_abierto[3] = fila['y']
                    continue
                punto = None
                if clase == 'bloque':
                    nuevo = {'titulo': texto, 'pagina': numero, 'intro': Parrafos()}
                    bloques.append(nuevo)
                elif clase == 'seccion':
                    nuevo = {'titulo': texto, 'pagina': numero, 'intro': Parrafos(), 'bloque': len(bloques),
                             'subapartados': []}
                    secciones.append(nuevo)
                else:
                    nuevo = {'titulo': texto, 'pagina': numero, 'intro': Parrafos(), 'orden': (numero, fila['y'])}
                    if secciones and secciones[-1]['bloque'] == len(bloques):
                        secciones[-1]['subapartados'].append(nuevo)
                    else:
                        # Un rótulo de la introducción de un bloque, antes de su primer apartado.
                        bloques[-1]['intro'].linea(fila, nuevo=True)
                        bloques[-1]['intro'].ultimo = (numero, -100)
                        texto_en = bloques[-1]['intro']
                        titulo_abierto = None
                        continue
                texto_en = nuevo['intro']
                titulo_abierto = [clase, nuevo, numero, fila['y']]
                continue
            titulo_abierto = None
            if not bloques:
                continue  # el final del bloque anterior de la primera página no existe

            if marca:
                cuerpo = texto[marca.end():]
                if marca[1] == '••' or punto is None:
                    assert secciones and secciones[-1]['bloque'] == len(bloques), \
                        f'Página {numero}: punto sin apartado: {texto}'
                    punto = {'seccion': len(secciones) - 1, 'sub': len(secciones[-1]['subapartados']) - 1,
                             'pagina': numero, 'orden': (numero, fila['y']), 'cuerpo': Parrafos(), 'hijos': []}
                    puntos.append(punto)
                    punto['cuerpo'].linea(fila, cuerpo)
                else:
                    hijo = {'pagina': numero, 'cuerpo': Parrafos()}
                    hijo['cuerpo'].linea(fila, '– ' + cuerpo, nuevo=True)
                    punto['hijos'].append(hijo)
                continue
            if punto is not None and x >= 85:
                (punto['hijos'][-1]['cuerpo'] if punto['hijos'] else punto['cuerpo']).linea(fila)
                continue
            punto = None
            texto_en.linea(fila)
    return bloques, secciones, puntos


def propuestas(secciones, puntos):
    """Un punto que acaba en «:» y es corto es un rótulo: sus detalles, o los puntos que siguen, son propuestas."""
    salida = []
    for punto in puntos:
        seccion = secciones[punto['seccion']]
        propio = punto['cuerpo'].texto()
        hijos = [h['cuerpo'].texto() for h in punto['hijos']]
        rotulo = propio.endswith(':') and len(propio) < 140
        destino = seccion['subapartados'][punto['sub']]['intro'] if punto['sub'] >= 0 else seccion['intro']
        if propio.startswith(NO_PROPUESTAS):
            destino.grupos.append(['– ' + t.removeprefix('– ') for t in [propio]])
            for texto in hijos:
                destino.grupos.append([texto])
        elif rotulo and hijos:
            seccion['subapartados'].append({'titulo': propio.rstrip(' :'), 'intro': Parrafos(),
                                            'orden': punto['orden']})
            for hijo, texto in zip(punto['hijos'], hijos):
                salida.append({**punto, 'sub': len(seccion['subapartados']) - 1, 'pagina': hijo['pagina'],
                               'texto': texto[2:]})
        elif rotulo:
            destino.grupos.append([propio])
        else:
            salida.append({**punto, 'texto': '\n\n'.join([propio, *hijos])})
    return salida


def estructura(doc):
    bloques, secciones, puntos = extraer(doc)
    puntos = propuestas(secciones, puntos)
    assert len(bloques) == TOTAL_BLOQUES, [b['titulo'] for b in bloques]
    for i, s in enumerate(secciones):
        propios = [p for p in puntos if p['seccion'] == i]
        usados = [(n, a) for n, a in enumerate(s['subapartados'])
                  if a['intro'].grupos or any(p['sub'] == n for p in propios)]
        usados.sort(key=lambda par: par[1]['orden'])
        nuevo = {n: k for k, (n, _) in enumerate(usados)}
        for p in propios:
            p['sub'] = nuevo.get(p['sub'], -1)
        s['subapartados'] = [a for _, a in usados]
    return bloques, secciones, puntos


def construir(pdf):
    doc = fitz.open(pdf)
    assert len(doc) == PAGINAS, f'Esperadas {PAGINAS} páginas, hay {len(doc)}'
    bloques_raw, secciones_raw, puntos = estructura(doc)

    orden = Counter()
    secciones = []
    for s in secciones_raw:
        orden[s['bloque']] += 1
        titulo = frase_titulo(s['titulo'])
        secciones.append({
            'id': f"{s['bloque']}.{orden[s['bloque']]}", 'bloque': s['bloque'], 'titulo': titulo,
            'tituloFrase': frase(titulo), 'intro': s['intro'].texto(), 'pagina': s['pagina'],
            'subapartados': [{'titulo': frase_titulo(a['titulo']).rstrip(' :.'), 'intro': a['intro'].texto()}
                             for a in s['subapartados']],
        })
    assert len(CATEGORIA_SECCION) == len(secciones), \
        f"{len(secciones)} apartados: {[(s['id'], s['titulo']) for s in secciones]}"

    excepciones = {n: categoria for categoria, lista in EXCEPCIONES.items() for item in lista
                   for n in (range(item[0], item[1] + 1) if isinstance(item, tuple) else [item])}
    medidas = []
    for n, p in enumerate(puntos, 1):
        completo = p['texto']
        primero, *resto = completo.split('\n\n')
        titulo, sigue = titulo_y_texto(primero)
        if len(titulo) < 15 and sigue:  # «Primer.» no es un título
            segunda, sigue = titulo_y_texto(sigue)
            titulo = f'{titulo} {segunda}'
        texto = '\n\n'.join(([sigue] if sigue else []) + resto)
        seccion = secciones[p['seccion']]
        medidas.append({
            'n': n, 'bloque': seccion['bloque'], 'seccion': seccion['id'], 'pagina': p['pagina'],
            'subapartado': p['sub'] if p['sub'] >= 0 else None, 'titulo': titulo, 'tituloFrase': frase(titulo),
            'texto': texto, 'oculta': False,
            'categoria': excepciones.get(n, CATEGORIA_SECCION[seccion['id']]),
            'colectivos': coincidencias(completo, COLECTIVOS), 'palancas': coincidencias(completo, PALANCAS),
            'territorios': coincidencias(completo, TERRITORIOS), 'cifras': [], 'plazo': None, 'deroga': None,
        })

    def cuerpo(m):
        return f"{m['titulo']} {m['texto']}"

    def buscar(prueba):
        halladas = [m for m in medidas if prueba in cuerpo(m)]
        assert len(halladas) == 1, f'«{prueba}» está en {len(halladas)} propuestas'
        return halladas[0]

    cifras, plazos = [], []
    for cifra in CIFRAS:
        m = buscar(cifra['contexto'])
        cita = frase_con(cuerpo(m), cifra['contexto'])
        if cita not in m['cifras']:
            m['cifras'].append(cita)
        cifras.append({**cifra, 'medida': m['n']})
    for plazo in PLAZOS:
        m = buscar(plazo['prueba'])
        m['plazo'] = plazo['plazo']
        plazos.append({'plazo': plazo['plazo'], 'texto': plazo['texto'], 'medida': m['n']})
    for prueba, ley in DEROGA.items():
        m = buscar(prueba)
        assert re.search('derog', cuerpo(m), re.I), f"La propuesta {m['n']} no dice «derog»"
        m['deroga'] = ley

    return {
        'id': 'jxcat', 'partido': 'Junts per Catalunya', 'siglas': 'JxCat', 'comunidad': 'Cataluña',
        'color': '#00a99d', 'colorClaro': '#bfeae6', 'vacio': False,
        'programa': 'Programa electoral 28A',
        'subtitulo': 'Programa de Junts per Catalunya per a les eleccions al Congrés i al Senat de 2019',
        'elecciones': 'Elecciones generales · 28 de abril de 2019',
        'pdf': PDF_PUBLICO, 'fuentePdf': FUENTE, 'paginas': PAGINAS,
        'fechaPdf': '2019-04-15', 'unidadMedida': 'propuesta', 'unidadMedidas': 'propuestas',
        'observaciones': [
            'El PDF es el que publicó juntspercatalunya.cat. Esa dirección ya no lo sirve: se toma de la copia de '
            'Internet Archive del 21 de octubre de 2019.',
            'Hay una versión anterior, del 5 de abril, en la web de SOS Racisme. La del 15 de abril, que es la de '
            'esta página, quita una propuesta agraria de la página 70 y cambia el texto sobre asilo de la página 99.',
            'El programa está en catalán y no numera sus propuestas: aquí cada punto de lista es una propuesta, '
            'numerada por su orden. Los puntos secundarios son parte de la propuesta de la que cuelgan; si cuelgan '
            'de un rótulo, cada uno es una propuesta.',
            'El análisis en prosa va en las introducciones. «La veu de la independència» (páginas 8-18: derechos '
            'fundamentales, ahogo financiero y memorial de agravios) no se recoge como propuestas: se lee en el PDF.',
            'La taxonomía común no tiene una categoría de protección animal ni de deporte. Los animales van a la '
            'categoría más cercana y el deporte a Lengua, cultura y memoria.',
        ],
        'presentacion': {'titulo': 'De nou, Junts per Catalunya', 'texto': presentacion_de(doc)},
        'cifras': cifras, 'plazos': plazos,
        'ordenPlazos': [p for p in ORDEN_PLAZOS if any(x['plazo'] == p for x in plazos)], 'verbos': [],
        'bloques': [{'id': i, 'titulo': frase_titulo(b['titulo']), 'lema': '', 'cita': '',
                     'intro': b['intro'].texto(), 'pagina': b['pagina']} for i, b in enumerate(bloques_raw, 1)],
        'secciones': secciones, 'medidas': medidas,
    }


def main():
    args = sys.argv[1:]
    if '--listar' in args:
        _, secciones, puntos = estructura(fitz.open(args[0]))
        anterior = None
        for n, p in enumerate(puntos, 1):
            if p['seccion'] != anterior:
                anterior = p['seccion']
                s = secciones[anterior]
                print(f"==== {anterior + 1} b{s['bloque']} p{s['pagina']} {s['titulo']}")
            print(f"{n} {p['texto'][:105]}".replace('\n', ' '))
        return
    programa = construir(args[0])
    with open(args[1], 'w', encoding='utf-8', newline='\n') as salida:
        json.dump(programa, salida, ensure_ascii=False, indent=1)
        salida.write('\n')
    print(f"{len(programa['medidas'])} propuestas, {len(programa['bloques'])} bloques, "
          f"{len(programa['secciones'])} apartados")


if __name__ == '__main__':
    main()
