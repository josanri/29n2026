"""Extrae el programa electoral del PSC para las elecciones al Parlament de Catalunya del 21 de diciembre de 2017 (148 páginas, en catalán).

Maquetación del PDF (Word, Montserrat 10 pt, A4):
- Páginas 1 a 3: portada e índice. Páginas 4 a 6: introducción («Acord i canvi»; pasa a `presentacion`). Página 144 en adelante: guía de contenidos (no cuenta).
- Cinco capítulos (`Montserrat-Bold 20 pt`, rojo). Los cuatro primeros se dividen en apartados `N.M TÍTULO` (`Montserrat-Medium 14 pt`; el título
  va a veces en blanco sobre una barra, en una segunda línea). Dentro, objetivos `O3. TÍTULO` (`Bold`, solo encabezado) con un párrafo en cursiva
  de contexto y propuestas numeradas `P4. …` (`Bold` al empezar, x = 85). Algunas propuestas se desglosan en puntos `4.1 …` (x ~ 99, con continuación
  en x ~ 120): entonces cada punto es una medida y la frase de la propuesta que los presenta no cuenta.
- Capítulo 5 («Catalunya i Espanya: la solució és federal»): sin propuestas numeradas; cada objetivo `O1.` a `O4.` con su texto es una medida.
- Las palabras de una línea justificada llegan como piezas sueltas a la misma altura: se unen y se ordenan por x.
- Cabecera vacía (y < 60) y pie «N - PROGRAMA ELECTORAL PSC» (y > 780).

Uso: python scripts/programas/extract_psc_cataluna_2017.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

FIN = 'GUIA DE CONTINGUTS'


def lineas(pagina):
    piezas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                t = s['text'].replace('\xa0', ' ')
                y = l['bbox'][1]
                if t.strip() and 60 < y < 780:
                    piezas.append({'x': s['bbox'][0], 'x1': s['bbox'][2], 'y': y, 'texto': t, 'tam': round(s['size']),
                                   'fuente': s['font'], 'color': s['color']})
    piezas.sort(key=lambda p: (p['y'], p['x']))
    filas = []
    for p in piezas:
        if filas and abs(filas[-1]['y'] - p['y']) < 3:
            f = filas[-1]
            sep = '' if f['texto'].endswith(' ') or p['texto'].startswith(' ') or p['x'] - f['x1'] < 1.2 else ' '
            f['texto'] += sep + p['texto']
            f['x1'] = p['x1']
        else:
            filas.append({'x': p['x'], 'x1': p['x1'], 'y': p['y'], 'texto': p['texto'], 'tam': p['tam'], 'fuente': p['fuente'], 'color': p['color']})
    for f in filas:
        f['texto'] = re.sub(r'\s+', ' ', f['texto']).strip()
    return filas


RE_APARTADO = re.compile(r'^(\d)\.(\d)\s+(.*)$')
RE_P = re.compile(r'^P(\d+)\s*\.\s*(.*)$')
RE_O = re.compile(r'^O(\d+)\s*\.\s*(.*)$')
RE_SUB = re.compile(r'^(\d+)\.(\d+)\s+(.*)$')


def parse(doc):
    apartados, puntos = [], []
    st = {'cur': 0, 'item': None, 'intro': None, 'cap5': False, 'ult': None, 'pag': None, 'sub': False}

    def cerrar():
        it = st['item']
        st['item'] = None
        if not it:
            return
        if it['tipo'] == 'sub':
            puntos.append({'apartado': st['cur'], 'pagina': it['pagina'], 'piezas': it['piezas']})
        elif it['tipo'] == 'O5':
            parrafos = [unir(p) for p in it['parrafos'] if p]
            if parrafos:
                puntos.append({'apartado': st['cur'], 'pagina': it['pagina'], 'titulo': it['titulo'], 'texto': '\n\n'.join(parrafos)})

    pendiente_p = None  # propuesta P sin cerrar a la espera de saber si tiene puntos

    def volcar_p():
        nonlocal pendiente_p
        if pendiente_p is not None:
            if not pendiente_p['con_sub']:
                puntos.append({'apartado': pendiente_p['apartado'], 'pagina': pendiente_p['pagina'], 'piezas': pendiente_p['piezas']})
            pendiente_p = None

    for pno in range(4, len(doc) + 1):
        filas = lineas(doc[pno - 1])
        if any(f['texto'].startswith(FIN) and f['tam'] >= 14 for f in filas):
            break
        nueva_pagina = True
        for f in filas:
            t, x = f['texto'], f['x']
            if re.match(r'^\d+ - PROGRAMA ELECTORAL', t):
                continue
            pie = nueva_pagina
            nueva_pagina = False
            cont_pag = pie and st['ult'] is not None and st['ult'] > 700 and f['y'] < 80
            if f['tam'] == 20 and f['color'] == 0xff0000:
                volcar_p(); cerrar()
                st['ult'] = None
                if t.startswith('5.'):
                    apartados.append({'titulo': 'Catalunya i Espanya: la solució és federal', 'pagina': pno})
                    st['cur'] = len(apartados); st['cap5'] = True
                else:
                    st['cap5'] = False; st['cur'] = 0
                continue
            if f['tam'] in (13, 14) and 'Medium' in f['fuente']:
                m = RE_APARTADO.match(t)
                volcar_p(); cerrar()
                if m:
                    apartados.append({'titulo': m.group(3).strip(), 'pagina': pno})
                    st['cur'] = len(apartados)
                    st['_ya'] = True
                elif apartados and f['y'] > 0 and st.get('_ya'):
                    apartados[-1]['titulo'] = (apartados[-1]['titulo'] + ' ' + t).strip()
                st['ult'] = f['y']
                continue
            st['_ya'] = False
            if not st['cur']:
                st['ult'] = f['y']
                continue
            if st['cap5']:
                mo = RE_O.match(t)
                if mo and 'Bold' in f['fuente']:
                    cerrar()
                    st['item'] = {'tipo': 'O5', 'pagina': pno, 'titulo': mo.group(2).strip().capitalize() if mo.group(2).isupper() else mo.group(2).strip(), 'parrafos': [[]], 'y': f['y']}
                elif st['item'] is not None:
                    it = st['item']
                    if f['y'] - it['y'] > 18 and not cont_pag and it['parrafos'][-1]:
                        it['parrafos'].append([])
                    it['parrafos'][-1].append(t)
                    it['y'] = f['y']
                st['ult'] = f['y']
                continue
            mp = RE_P.match(t)
            mo = RE_O.match(t)
            ms = RE_SUB.match(t)
            if mo and 'Bold' in f['fuente']:
                volcar_p(); cerrar()
            elif mp and 'Bold' in f['fuente'] and x < 90:
                volcar_p(); cerrar()
                pendiente_p = {'apartado': st['cur'], 'pagina': pno, 'piezas': [mp.group(2)], 'con_sub': False, 'y': f['y']}
                st['item'] = None
            elif ms and 96 <= x <= 105 and 'Regular' in f['fuente']:
                if pendiente_p is not None:
                    pendiente_p['con_sub'] = True
                cerrar()
                st['item'] = {'tipo': 'sub', 'pagina': pno, 'piezas': [ms.group(3)], 'y': f['y']}
            elif st['item'] is not None and x >= 100 and f['tam'] == 10 and (f['y'] - st['item']['y'] < 18 or cont_pag):
                st['item']['piezas'].append(t); st['item']['y'] = f['y']
            elif pendiente_p is not None and 'Italic' not in f['fuente'] and x < 125 and (f['y'] - pendiente_p['y'] < 18 or cont_pag) and not st['item']:
                pendiente_p['piezas'].append(t); pendiente_p['y'] = f['y']
            else:
                cerrar()
            st['ult'] = f['y']
    volcar_p(); cerrar()
    return apartados, puntos


def presentacion(doc):
    parrafos, previo = [], None
    for pno in (3, 4, 5):
        for f in lineas(doc[pno]):
            if f['tam'] != 10 or re.match(r'^\d+ - PROGRAMA', f['texto']) or f['y'] < 62:
                continue
            if previo is None or f['y'] - previo > 18 or f['y'] < previo:
                parrafos.append([])
            parrafos[-1].append(f['texto'])
            previo = f['y']
    return '\n\n'.join(unir(p) for p in parrafos)


CFG = {
    'id': 'psc', 'partido': 'PSC', 'siglas': 'PSC', 'comunidad': 'Cataluña',
    'color': '#e30613', 'claro': '#f6b3b7',
    'programa': 'Acord i canvi',
    'subtitulo': 'Programa electoral del PSC para las elecciones al Parlament de Catalunya del 21 de diciembre de 2017',
    'elecciones': 'Elecciones al Parlament de Catalunya · 21 de diciembre de 2017',
    'pdf': '/2017/autonomicas/cataluna/programas/psc-programa-cataluna-2017.pdf', 'paginas': 148,
    'fuente': 'https://www.socialistes.cat/wp-content/uploads/2022/03/Programa_Electoral.pdf',
    'fecha': '2017-11-20', 'unidad': 'propuesta', 'presentacion': presentacion, 'presentacion_titulo': 'Introducció',
    'observaciones': [
        'El documento está en catalán y se analiza en su idioma original; no hay traducción al castellano.',
        'Cada propuesta numerada «P1.», «P2.»… es una propuesta; si se desglosa en puntos «4.1», «4.2»…, cada punto es una propuesta y la frase que los presenta no cuenta. En el capítulo 5 (federalismo), que no tiene propuestas numeradas, cada objetivo «O1.» a «O4.» es una propuesta. Los párrafos de contexto, la introducción y la guía de contenidos no se cuentan.',
        'El PDF procede de la web del PSC (copia publicada en 2022); la fecha es la de creación del archivo.',
    ],
    'categorias': {1: 'empleo', 2: 'fiscalidad', 3: 'energia', 4: 'innovacion', 5: 'rural', 6: 'identidad', 7: 'identidad', 8: 'educacion',
                   9: 'educacion', 10: 'social', 11: 'identidad', 12: 'sanidad', 13: 'social', 14: 'social', 15: 'social', 16: 'vivienda',
                   17: 'social', 18: 'social', 19: 'democracia', 20: 'democracia', 21: 'justicia', 22: 'seguridad', 23: 'administracion',
                   24: 'exterior', 25: 'territorio'},
    'retoques_titulos': {'vid a': 'vida'},
    'excepciones': {},
    'cifras': [
        {'valor': '6 % del PIB', 'unidad': 'gasto en educación', 'texto': 'Destinar el 6 % del PIB a Educación', 'contexto': 'Destinarem el 6% del PIB a Educació'},
        {'valor': '60 %', 'unidad': 'salario mínimo sobre el salario medio', 'texto': 'Un salario mínimo del 60 % del salario medio en tres años',
         'contexto': 'salari mínim que estigui al 60% del salari mitjà'},
        {'valor': '30 %', 'unidad': 'rebaja de matrículas universitarias', 'texto': 'Reducir el 30 % del coste de las matrículas en el primer año',
         'contexto': 'el 30% del cost de les matrícules'},
        {'valor': '1,5 %', 'unidad': 'presupuesto de Cultura', 'texto': 'Cultura al 1,5 % del presupuesto público, el doble del actual',
         'contexto': 'pressupost públic sigui l’1,5% del'},
        {'valor': '2,2 % del PIB', 'unidad': 'protección social de la infancia', 'texto': 'Subir la protección social de la infancia del 0,9 % al 2,2 % del PIB',
         'contexto': 'per passar del 0,9 % al 2,2%'},
        {'valor': '95 %', 'unidad': 'subvenciones en concurrencia competitiva', 'texto': 'Que el 95 % de las subvenciones se concedan en concurrencia competitiva',
         'contexto': 'el 95% de les subvencions'},
        {'valor': '5 %', 'unidad': 'ingresos de la Generalitat a los ayuntamientos', 'texto': 'Transferencias a los ayuntamientos hasta el 5 % de los ingresos corrientes de la Generalitat en 2019',
         'contexto': 'fins a arribar al 5% dels ingressos corrents de la Generalitat'},
    ],
    'plazos': [
        {'plazo': 'Primeros 6 meses', 'texto': 'Aprobar la Agenda pel Treball i les Noves Oportunitats en los primeros seis meses de Gobierno',
         'prueba': 'Aprovarem en els primers sis mesos de Govern'},
        {'plazo': 'Primer año', 'texto': 'Rebajar un 30 % las matrículas universitarias de forma inmediata en el primer año',
         'prueba': 'Reduirem de forma immediata en el primer any'},
        {'plazo': '2019', 'texto': 'Transferencias a los ayuntamientos hasta el 5 % de los ingresos corrientes en 2019',
         'prueba': 'fins a arribar al 5% dels ingressos corrents de la Generalitat'},
        {'plazo': '2027', 'texto': 'Cierre del último reactor nuclear en 2027', 'prueba': 'haurà d’estar tancat el 2027'},
    ],
    'orden_plazos': ['Primeros 6 meses', 'Primer año', '2019', '2027'],
    'deroga': {
        'derogació del Pla hidrològic': 'Plan hidrológico de la cuenca del Ebro',
        'derogació de la Llei de Racionalització': 'Ley de racionalización y sostenibilidad de la administración local (LRSAL)',
    },
}

NOTA = ('El texto se extrae del PDF del programa electoral del PSC para las elecciones al Parlament del 21D de 2017 ({pdf}), en catalán. '
        'Cada apartado numerado de los cuatro primeros capítulos es un bloque. Cada propuesta «P1.», «P2.»… es una propuesta ({n} en total, '
        'contando los puntos «4.1», «4.2»… de las que se desglosan, que sustituyen a la frase que las presenta); en el capítulo 5 cada objetivo '
        '«O1.» a «O4.» es una propuesta. El título es la primera frase. Los párrafos de contexto en cursiva y la introducción no se cuentan. '
        'La categoría es la del apartado. Los colectivos, las palancas y los territorios se detectan con palabras clave en castellano, por eso '
        'son una aproximación que en un texto catalán deja huecos. El número de página es el del PDF.')

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA.replace('{pdf}', CFG['pdf']).replace('{n}', str(len(datos['medidas'])))
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')

