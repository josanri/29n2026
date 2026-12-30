"""Extrae el programa de Guanyem Palma para las elecciones municipales del 24 de mayo de 2015 (41 páginas).

Maquetación del PDF (Word, Calibri 12 pt):
- Páginas 1 a 3 portada e índice. Cuerpo: páginas 4 a 41. La «Introducción» solo dice que falta («Falta una introducción…»).
- Eje: `Calibri-Bold` 14 pt «Nº EJE: …» (el del empleo ocupa dos líneas). Son los ocho bloques.
- Apartado: `Calibri-Bold` 12 pt «3.1.4. TÍTULO» (no es una medida). Las frases en negrita de 12 pt que no son apartado
  son la introducción del eje o del apartado y tampoco son medidas.
- Medida: en los ejes 1 y 2, un párrafo «N.- …» (sus viñetas «•» son párrafos de la medida); en los demás,
  cada viñeta «•» o «-», o un párrafo sin viñeta pegado al margen de una lista (x = 90).
- Las líneas de un párrafo distan unos 15 pt; un hueco mayor separa los párrafos.

Uso: python scripts/programas/extract_guanyem_palma_2015.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
from prog_lib import ejecutar, unir, titulo_y_texto

SECCIONES = {'3.1': 'social', '3.2': 'vivienda', '3.3': 'sanidad', '3.4': 'educacion', '4': 'empleo', '5.1': 'infraestructuras',
             '5.2': 'infraestructuras', '5.3': 'territorio', '5.4': 'territorio', '5.5': 'energia', '5.6': 'territorio',
             '6.1': 'social', '6.2': 'inmigracion', '6.3': 'social', '6.4': 'social', '7.1': 'identidad', '7.2': 'identidad',
             '7.3': 'social', '7.4': 'territorio', '8.1': 'social', '8.2': 'fiscalidad', '8.3': 'fiscalidad',
             '8.4': 'administracion', '8.5': 'administracion', '8.6': 'fiscalidad', '8.7': 'administracion'}
EJE = re.compile(r'^\d+(?:er|r|º|\.º)?\.?\s*EJE\b', re.I)
APARTADO = re.compile(r'^\d\.\d(?:\.\d)?\.?-?\s')
NUMERADA = re.compile(r'^\d+\s*\.\s*-\s*')
VINETA = re.compile(r'^[•\-–]\s*')


def lineas(doc):
    resultado = []
    for numero in range(4, len(doc) + 1):
        previa = None
        for b in doc[numero - 1].get_text('dict')['blocks']:
            pass
        filas = []
        for b in doc[numero - 1].get_text('dict')['blocks']:
            for l in b.get('lines', []):
                spans = [s for s in l['spans'] if s['text'].strip()]
                texto = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
                if not spans or not texto or l['bbox'][1] > 775:
                    continue
                filas.append({'p': numero, 'x': l['bbox'][0], 'y': l['bbox'][1], 'texto': texto,
                              'negrita': 'Bold' in spans[0]['font'], 'tam': round(spans[0]['size'])})
        filas.sort(key=lambda f: f['y'])
        for f in filas:
            f['hueco'] = previa is None or f['y'] - previa > 22
            previa = f['y']
            resultado.append(f)
    return resultado


def parse(doc, descartes=None):
    apartados, puntos = [], []
    cur = None
    previa = None
    seccion = ''

    def cerrar():
        nonlocal cur
        cur = None

    for f in lineas(doc):
        t, x = f['texto'], f['x']
        if f['tam'] == 14 and f['negrita']:
            cerrar()
            if EJE.match(t):
                titulo = re.sub(r'^\d+\s*(?:er|r|º|\.º)?\.?\s*EJE:?\s*', '', t, flags=re.I)
                apartados.append({'titulo': titulo, 'pagina': f['p'], 'abierto': True})
            elif apartados and apartados[-1].get('abierto'):
                apartados[-1]['titulo'] += ' ' + t
            continue
        if apartados and f['tam'] != 14:
            apartados[-1]['abierto'] = False
        if not apartados:
            continue
        if f['negrita'] and APARTADO.match(t):
            cerrar()
            seccion = re.match(r'^\d(?:\.\d){1,2}', t).group(0)
            previa = None
            continue
        if f['negrita']:
            cerrar()
            if descartes is not None:
                descartes.append(('prosa', f['p'], t))
            continue
        num = NUMERADA.match(t)
        if not num and len(apartados) <= 2 and x < 60:
            num = re.match(r'^\d+\s+(?=[A-ZÁÉÍÓÚ])', t)  # «3 Texto»: la numeración automática sin «.-»
        vin = VINETA.match(t)
        if num:
            cur = {'apartado': len(apartados), 'pagina': f['p'], 'kind': 'num', 'partes': [[t[num.end():]]], 'sec': seccion}
            puntos.append(cur)
        elif vin:
            if cur and cur['kind'] == 'num' and t[0] == '•' and x >= 85:
                cur['partes'].append([t[vin.end():]])
            else:
                cur = {'apartado': len(apartados), 'pagina': f['p'], 'kind': 'vin', 'partes': [[t[vin.end():]]], 'sec': seccion}
                puntos.append(cur)
        elif cur is None:
            if descartes is not None:
                descartes.append(('suelto', f['p'], t))
        else:
            fin = cur['partes'][-1][-1].rstrip().endswith(('.', ':'))
            if t[:1].islower() or t[:1] == '(':
                cur['partes'][-1].append(t)
            elif f['hueco'] or (f['p'] != previa and fin):
                if x >= 85 and fin and cur['kind'] == 'vin':
                    cur = {'apartado': len(apartados), 'pagina': f['p'], 'kind': 'vin', 'partes': [[t]], 'sec': seccion}
                    puntos.append(cur)
                else:
                    if descartes is not None:
                        descartes.append(('corte', f['p'], t))
                    cerrar()
            else:
                cur['partes'][-1].append(t)
        previa = f['p']
    final = []
    CFG['excepciones'] = {}
    for n, p in enumerate(puntos, 1):
        categoria = next((SECCIONES[k] for k in sorted(SECCIONES, key=len, reverse=True) if p['sec'].startswith(k)), None)
        if categoria:
            CFG['excepciones'].setdefault(categoria, []).append(n)
    for p in puntos:
        partes = [unir(x) for x in p['partes']]
        if len(partes) > 1:
            partes = [partes[0]] + ['– ' + x for x in partes[1:]]
        completo = '\n\n'.join(partes)
        titulo, sigue = titulo_y_texto(completo)
        titulo = titulo.rstrip(' .:')
        if len(titulo) > 125:
            titulo = titulo[:122].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
            sigue = completo
        final.append({'apartado': p['apartado'], 'pagina': p['pagina'], 'titulo': titulo, 'texto': sigue})
    for a in apartados:
        a.pop('abierto', None)
        a['titulo'] = re.sub(r'\s+', ' ', a['titulo']).strip()
    return apartados, final


CFG = {
    'id': 'guanyem-palma', 'partido': 'Guanyem Palma', 'siglas': 'Guanyem Palma',
    'comunidad': 'Illes Balears', 'color': '#7a1f5c', 'claro': '#efd9e7',
    'programa': 'Programa electoral 2015',
    'subtitulo': 'Programa de Guanyem Palma para las elecciones municipales de Palma del 24 de mayo de 2015',
    'elecciones': 'Elecciones municipales · 24 de mayo de 2015',
    'pdf': '/programas/guanyem-palma-programa-municipal-2015.pdf', 'paginas': 41,
    'fuente': 'https://static.ecestaticos.com/file/c58/4ee/73f/c584ee73fb07369f81ffc391ab9a5da6.pdf',
    'unidad': 'propuesta', 'presentacion': '', 'presentacion_titulo': 'Programa electoral',
    'observaciones': [
        'Programa de la candidatura Guanyem Palma al Ayuntamiento de Palma. El PDF procede de un servidor de El Confidencial, no de una web del partido: no se ha encontrado una fuente oficial.',
        'La introducción del documento no está escrita («Falta una introducción de “Guanyem Palma”»). Los ejes 1 y 2 numeran sus propuestas; los demás las enumeran con viñetas, y aquí cada viñeta es una propuesta.',
    ],
    'retoques_titulos': {'creacion generacio de': 'generación de'},
    'categorias': {1: 'democracia', 2: 'administracion', 3: 'social', 4: 'empleo', 5: 'territorio', 6: 'social',
                   7: 'identidad', 8: 'administracion'},
    'excepciones': {},
    'cifras': [], 'plazos': [], 'orden_plazos': [], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF del programa de Guanyem Palma ({pdf}). El programa no numera todas sus propuestas: en los ejes 1 y 2 '
        'cada medida numerada es una propuesta y sus viñetas forman parte de ella; en los demás ejes cada viñeta es una propuesta. '
        'Se numeran por su orden ({n} en total). El título es su primera frase. Los bloques son los ocho ejes y la categoría es la de '
        'cada propuesta. Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. '
        'El número de página es el del PDF.')

if __name__ == '__main__':
    if '--descartes' in sys.argv:
        import fitz
        d = []
        parse(fitz.open(sys.argv[1]), d)
        for tipo, p, t in d:
            print(tipo, p, t[:110])
        sys.exit()
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
