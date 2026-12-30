# -*- coding: utf-8 -*-
"""Extrae el programa de UPyD de las generales de 2016 (26J).

No se encontró una copia oficial. La única fuente es una copia de un tercero en SlideShare, que publica las 53 páginas
como imagen y su texto («#26J Nuestro pacto es contigo»). El programa repite las 483 propuestas del 20D con cambios de
redacción en unas pocas. El script parte del programa del 20D (que tiene los espacios y los párrafos bien), aplica esos
cambios y comprueba, letra por letra, que cada propuesta es la del texto del 26J. De ese texto salen las páginas.

Uso: python scripts/extract_upyd_2016.py <página de SlideShare .html> <upyd.json del 20D> <salida.json>
     [--pdf <carpeta con p1.jpg … p53.jpg> <salida.pdf>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import copy
import json
import re
import sys
import unicodedata
from pathlib import Path

import fitz

sys.path.insert(0, str(Path(__file__).resolve().parent))

from extract_pacma import COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias, frase_con  # noqa: E402
from extract_upyd_2015 import titulo_de  # noqa: E402

PAGINAS = 53
FUENTE = 'https://www.slideshare.net/slideshow/programa-electoral-26j-upyd/63321548'

# Propuestas con otra redacción en el 26J: (texto del 20D, texto del 26J).
CAMBIOS = {
    107: [('redes integrales e intermodales', 'redes integrales intermodales')],
    177: [('o parlamentario autonómico', 'o para amentario autonómico')],
    197: [('Agencia Estatal de Administración Pública', 'Agencia Estatal de Admón. Pública')],
    223: [('para su adecuado rendimiento escolar', 'para un buen rendimiento escolar')],
    227: [('de las mejores prácticas', 'de los mejores prácticas')],
    336: [('con las comunidades autónomas, un, igualándolos', 'con las CCAA, igualándolos')],
    363: [('y las actividades de promoción', 'y actividades de promoción'), ('entre la población', 'entre población')],
    412: [('con ánimo de lucro, proveedoras de', 'con ánimo de lucro.')],
    438: [('parajes singulares del territorio español', 'parajes singulares en España')],
    442: [('una gestión más eficaz', 'una gestión eficaz')],
}
# El PDF del 20D repite una línea al final de la 371; el del 26J no.
FIN_371 = 'VIH/SIDA.'


def letras(texto):
    return ''.join(c for c in unicodedata.normalize('NFKC', texto).lower() if c.isalnum())


def paginas_de(html):
    datos = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', html, re.S).group(1)

    def buscar(nodo):
        if isinstance(nodo, dict):
            if isinstance(nodo.get('transcript'), list):
                return nodo['transcript']
            nodo = list(nodo.values())
        if isinstance(nodo, list):
            for hijo in nodo:
                hallado = buscar(hijo)
                if hallado:
                    return hallado
        return None

    paginas = buscar(json.loads(datos))
    if len(paginas) != PAGINAS:
        raise ValueError(f'Se esperaban {PAGINAS} páginas; hay {len(paginas)}')
    return paginas


def propuestas(paginas):
    """{número: (página, letras del texto que sigue hasta la propuesta siguiente)}."""
    hallazgos = {}
    actual = 0
    for pagina, texto in enumerate(paginas, 1):
        for linea in texto.split('\n'):
            linea = linea.strip()
            if not linea or linea.startswith(('#26J', 'UPYD - Uni')) or re.match(r'^\d+ de ?\d+$', linea):
                continue
            inicio = re.match(r'^(\d{1,3})\.(?!\d)\s*(.*)', linea)
            if inicio and int(inicio.group(1)) == actual + 1:
                actual += 1
                hallazgos[actual] = [pagina, '']
                linea = inicio.group(2)
            if actual:
                # Los subpuntos van numerados («9.1.», «453.4.»); en el 20D llevan letra y aquí un guion.
                linea = re.sub(rf'^{actual}\.\d\.?\s*', '', linea)
                hallazgos[actual][1] += letras(linea)
    return hallazgos


def crear_pdf(carpeta, salida):
    """Texto gris y rosa sobre blanco: cada página va como imagen de cuatro colores, que se lee bien y pesa poco."""
    documento = fitz.open()
    from PIL import Image
    colores = [(255, 255, 255), (55, 60, 65), (236, 0, 140), (160, 160, 165)]
    muestra = Image.new('P', (1, 1))
    muestra.putpalette([v for color in colores for v in color] + list(colores[0]) * 252)
    for numero in range(1, PAGINAS + 1):
        imagen = Image.open(Path(carpeta) / f'p{numero}.jpg').convert('RGB')
        imagen = imagen.resize((1200, round(imagen.height * 1200 / imagen.width)), Image.LANCZOS)
        reducida = imagen.quantize(palette=muestra, dither=Image.NONE).point(lambda v: v if v < 4 else 0)
        paleta = bytes(v for color in colores for v in color).hex()
        xref = documento.get_new_xref()
        documento.update_object(xref, f'<</Type/XObject/Subtype/Image/Width {reducida.width}/Height {reducida.height}'
                                      f'/BitsPerComponent 2/ColorSpace[/Indexed/DeviceRGB 3<{paleta}>]>>')
        documento.update_stream(xref, reducida.tobytes('raw', 'P;2'), new=True, compress=True)
        pagina = documento.new_page(width=595, height=595 * imagen.height / imagen.width)
        pagina.insert_image(pagina.rect, xref=xref)
    documento.save(salida, garbage=3, deflate=True)


def main():
    html, base, salida = sys.argv[1:4]
    hallazgos = propuestas(paginas_de(Path(html).read_text(encoding='utf-8')))
    anterior = json.loads(Path(base).read_text(encoding='utf-8'))
    if sorted(hallazgos) != [m['n'] for m in anterior['medidas']]:
        raise ValueError('La numeración del 26J no es la del 20D')
    actual = json.loads(Path(salida).read_text(encoding='utf-8'))

    medidas = copy.deepcopy(anterior['medidas'])
    for m in medidas:
        n = m['n']
        for antes, despues in CAMBIOS.get(n, []):
            if antes not in m['texto']:
                raise ValueError(f'La propuesta {n} del 20D no dice «{antes}»')
            m['texto'] = m['texto'].replace(antes, despues)
        if n == 371:
            m['texto'] = m['texto'].split(FIN_371)[0] + FIN_371
        pagina, leido = hallazgos[n]
        propio = letras(m['texto'])
        # Detrás de la propuesta solo puede venir el rótulo del apartado siguiente (o su introducción).
        resto = leido[len(propio):]
        if not leido.startswith(propio) or len(resto) > (400 if n == 201 else 120):
            raise ValueError(f'La propuesta {n} no coincide con el texto del 26J: …{leido[-80:]} / …{propio[-80:]}')
        m['pagina'] = pagina
        m['titulo'] = m['tituloFrase'] = titulo_de(m['texto'])
        m['colectivos'] = coincidencias(m['texto'], COLECTIVOS)
        m['palancas'] = coincidencias(m['texto'], PALANCAS)
        m['territorios'] = coincidencias(m['texto'], TERRITORIOS)
        m['cifras'] = []
    por_n = {m['n']: m for m in medidas}
    for cifra in anterior['cifras']:
        medida = por_n[cifra['medida']]
        entera = frase_con(medida['texto'], cifra['contexto'])
        if cifra['contexto'] not in medida['texto']:
            raise ValueError(f"La cifra «{cifra['valor']}» no aparece en la propuesta {cifra['medida']}")
        if entera not in medida['cifras']:
            medida['cifras'].append(entera)

    def pagina_inicial(filtro):
        return next(m['pagina'] for m in medidas if filtro(m))

    programa = {clave: actual[clave] for clave in ('id', 'partido', 'siglas', 'color', 'colorClaro', 'resultados')
                if clave in actual}
    programa.update({
        'vacio': False, 'programa': 'Nuestro pacto es contigo', 'subtitulo': 'Programa electoral para el 26J',
        'elecciones': 'Elecciones generales · 26 de junio de 2016',
        'observaciones': [
            'El archivo no es una copia del partido: se compone con las imágenes de las 53 páginas de una copia que un '
            'usuario publicó en SlideShare el 22 de junio de 2016. No se encontró una copia oficial. '
            'Las 483 propuestas son las del 20D de 2015, con cambios de redacción en unas pocas.',
        ],
        'pdf': '/programas/upyd-nuestro-pacto-es-contigo-26j-2016.pdf', 'fuentePdf': FUENTE, 'fuenteNoOficial': True,
        'paginas': PAGINAS,
        'fechaPdf': '2016-06-22', 'unidadMedida': 'propuesta', 'unidadMedidas': 'propuestas',
        'presentacion': {'titulo': '', 'texto': ''},
        'cifras': anterior['cifras'], 'plazos': anterior['plazos'], 'ordenPlazos': anterior['ordenPlazos'], 'verbos': [],
        'bloques': [{**b, 'pagina': pagina_inicial(lambda m: m['bloque'] == b['id'])} for b in anterior['bloques']],
        'secciones': [{**s, 'pagina': pagina_inicial(lambda m: m['seccion'] == s['id'])} for s in anterior['secciones']],
        'medidas': medidas,
    })
    Path(salida).write_text(json.dumps(programa, ensure_ascii=False, indent=1), encoding='utf-8')
    if '--pdf' in sys.argv:
        i = sys.argv.index('--pdf')
        crear_pdf(sys.argv[i + 1], sys.argv[i + 2])
    print('propuestas', len(medidas), 'secciones', len(programa['secciones']))


if __name__ == '__main__':
    main()
