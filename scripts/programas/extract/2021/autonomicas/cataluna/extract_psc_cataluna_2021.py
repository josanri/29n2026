"""Extrae el Pla de Govern 2021-2023 del PSC (Govern Alternatiu de Catalunya), septiembre de 2021 (51 páginas, en catalán).

Maquetación del PDF (InDesign, A4, Calibri):
- Páginas 1 a 4: portada, introducción (página 3, pasa a `presentacion`) e índice.
- Cuatro ejes (`Calibri 24 pt`, «EIX 1 …» a «EIX 4 …») divididos en 23 ámbitos (`Calibri 16 pt`; «FEDERALISME», primer ámbito del eix 4,
  va en 12 pt). Cada ámbito tiene una introducción en prosa, unos «Objectius» con viñeta y una lista «ACTUACIONS I MESURES A DESENVOLUPAR».
- Cada medida empieza con un número rojo (`0xee3635`, `Calibri 12 pt`, «1.\\t») que reinicia en cada ámbito y sigue con sangría (x +14) y el texto en negro. Las páginas pares y las impares tienen el margen desplazado (x ~ 48 o x ~ 62). Eso son las 198 medidas («gairebé 200» según la introducción). Los objetivos con viñeta no cuentan.
- Al final de cada eix hay un calendario («CALENDARI D'ACTUACIONS…», tablas en 11 pt) y el anexo 1 (iniciativas legislativas): no cuentan,
  repiten las mismas medidas en forma de tabla.
- Cabecera (y < 60) y pie (y > 780).

Uso: python scripts/programas/extract_psc_cataluna_2021.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

AMBITOS = [
    'ECONOMIA, PRESSUPOSTOS I FISCALITAT', 'UNIVERSITATS, RECERCA I INNOVACIÓ', 'EMPRESA I INDÚSTRIA', 'TREBALL', 'COMERÇ I TURISME',
    'AGENDA DIGITAL', 'AFERS SOCIALS I INFÀNCIA', 'IGUALTAT', 'EDUCACIÓ', 'SALUT', 'SEGURETAT I CONVIVÈNCIA', 'CULTURA', 'JOVENTUT',
    'ESPORTS', 'INFRAESTRUCTURES I TERRITORI', 'HABITATGE', 'TRANSICIÓ ECOLÒGICA', 'MÓN AGRARI, PESCA, ALIMENTACIÓ I REPTE DEMOGRÀFIC',
    'FEDERALISME', 'PLURALITAT: MITJANS AUDIOVISUALS I LLEI ELECTORAL', 'BON GOVERN: TRANSPARÈNCIA, GOVERN OBERT I FUNCIÓ PÚBLICA',
    'MÓN LOCAL', 'JUSTÍCIA I MEMÒRIA DEMOCRÀTICA',
]
ROJO = 0xee3635
TOTAL = 198
PRIMERA = 5
ARTICULO = re.compile(r'^(\d+)\.\s+(.*)$')


def lineas(pagina):
    res = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            sp = [s for s in l['spans'] if s['text'].strip()]
            if not sp:
                continue
            y = l['bbox'][1]
            if y < 60 or y > 780:
                continue
            t = re.sub(r'\s+', ' ', ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').replace('\t', ' ')).strip()
            res.append({'x': l['bbox'][0], 'y': y, 'tam': round(sp[0]['size']), 'fuente': sp[0]['font'], 'color': sp[0]['color'], 'texto': t})
    return sorted(res, key=lambda r: r['y'])


def parse(doc):
    apartados, puntos = [], []
    item = None
    saltar = False
    cur = 0

    def cerrar():
        nonlocal item
        if item and cur:
            puntos.append({'apartado': cur, 'pagina': item['pagina'], 'piezas': item['piezas']})
        item = None

    for pno in range(PRIMERA, len(doc) + 1):
        ls = lineas(doc[pno - 1])
        if any(r['tam'] == 24 and r['texto'].startswith('EIX') for r in ls):
            saltar = False
        if saltar:
            continue
        corte = [r['y'] for r in ls if (r['tam'] == 16 and r['texto'].startswith('CALENDARI')) or r['texto'].startswith('ANNEX 1')]
        if corte:
            ls = [r for r in ls if r['y'] < corte[0]]
            saltar = True
        for r in ls:
            t = r['texto']
            nombre = t.upper().rstrip()
            if nombre in AMBITOS and r['tam'] in (12, 16) and ('Bold' not in r['fuente']) and (r['tam'] == 16 or r['y'] < 170):
                cerrar()
                apartados.append({'titulo': AMBITOS[AMBITOS.index(nombre)], 'pagina': pno})
                cur = len(apartados)
                continue
            if r['tam'] != 12:
                continue
            m = ARTICULO.match(t)
            if m and r['color'] == ROJO and cur:
                cerrar()
                item = {'pagina': pno, 'piezas': [m.group(2)], 'x': r['x']}
            elif item is not None and r['x'] >= item['x'] + 8:
                item['piezas'].append(t)
            else:
                cerrar()
        if corte:
            cerrar()
    cerrar()
    assert len(apartados) == len(AMBITOS), f'Esperados {len(AMBITOS)} ámbitos, hay {len(apartados)}: {[a["titulo"] for a in apartados]}'
    assert len(puntos) == TOTAL, f'Esperadas {TOTAL} medidas, hay {len(puntos)}'
    return apartados, puntos


def presentacion(doc):
    parrafos, previo = [], None
    for r in lineas(doc[2]):
        if r['tam'] != 12 or r['x'] > 60:
            continue
        if previo is None or r['y'] - previo > 20:
            parrafos.append([])
        parrafos[-1].append(r['texto'])
        previo = r['y']
    return '\n\n'.join(unir(p) for p in parrafos)


CFG = {
    'id': 'psc', 'partido': 'PSC', 'siglas': 'PSC', 'comunidad': 'Cataluña',
    'color': '#e30613', 'claro': '#f6b3b7',
    'programa': 'Pla de Govern 2021-2023',
    'subtitulo': 'Plan de gobierno del Govern Alternatiu de Catalunya del PSC tras las elecciones al Parlament del 14 de febrero de 2021',
    'elecciones': 'Elecciones al Parlament de Catalunya · 14 de febrero de 2021',
    'pdf': '/2021/autonomicas/cataluna/programas/psc-pla-de-govern-2021.pdf', 'paginas': 51,
    'fuente': 'https://www.socialistes.cat/wp-content/uploads/2022/04/210903-PLA-DE-GOVERN_Govern-Alternatiu_CAT.pdf',
    'fecha': '2021-10-25', 'unidad': 'medida', 'presentacion': presentacion, 'presentacion_titulo': 'Introducció',
    'observaciones': [
        'No es el programa electoral del 14F: es el «Pla de Govern 2021-2023» del Govern Alternatiu de Catalunya (PSC en la oposición), publicado en septiembre de 2021. Según su introducción, se elabora a partir del programa electoral del PSC y de compromisos posteriores.',
        'El documento está en catalán y se analiza en su idioma original; no hay traducción al castellano.',
        'Se cuentan las 198 «actuacions i mesures a desenvolupar» numeradas de cada ámbito (la introducción dice «gairebé 200»). Las introducciones, los objetivos con viñeta, los calendarios y el anexo de iniciativas legislativas no se cuentan.',
    ],
    'categorias': {1: 'fiscalidad', 2: 'innovacion', 3: 'innovacion', 4: 'empleo', 5: 'innovacion', 6: 'innovacion', 7: 'social', 8: 'social',
                   9: 'educacion', 10: 'sanidad', 11: 'seguridad', 12: 'identidad', 13: 'familia', 14: 'identidad', 15: 'infraestructuras',
                   16: 'vivienda', 17: 'energia', 18: 'rural', 19: 'territorio', 20: 'democracia', 21: 'administracion', 22: 'administracion',
                   23: 'justicia'},
    'retoques_titulos': {},
    'total': TOTAL,
    'excepciones': {},
    'cifras': [
        {'valor': '2,3 % del PIB', 'unidad': 'inversión en I+D', 'texto': 'Llegar al 2,3 % del PIB en I+D (0,9 % público y 1,4 % privado)',
         'contexto': 'arribar al 2,3% del PIB'},
        {'valor': '70 %', 'unidad': 'presupuesto industrial recuperado', 'texto': 'Recuperar el 70 % del presupuesto perdido en política industrial en diez años',
         'contexto': 'recuperar el 70% del pressupost perdut'},
        {'valor': '25 %', 'unidad': 'presupuesto de Salud a Atención Primaria', 'texto': 'Que el 25 % del presupuesto de Salud vaya a Atención Primaria',
         'contexto': 'el 25% del pressupost de Salut va a Atenció Primària'},
        {'valor': '2 %', 'unidad': 'presupuesto de Cultura', 'texto': 'Que Cultura llegue al 2 % del presupuesto de la Generalitat',
         'contexto': 'arribi al 2% del total de la Generalitat'},
        {'valor': '200 M€', 'unidad': 'Fons de Cooperació Local', 'texto': 'Ampliar el Fondo de Cooperación Local hasta 200 millones de euros',
         'contexto': 'fins a 200 milions d’euros'},
    ],
    'plazos': [
        {'plazo': 'Esta legislatura', 'texto': 'Cultura al 2 % del presupuesto en esta legislatura', 'prueba': 'Assolir en aquesta legislatura'},
    ],
    'orden_plazos': ['Esta legislatura'], 'deroga': {},
}

NOTA = ('El texto se extrae del PDF del «Pla de Govern 2021-2023» del Govern Alternatiu de Catalunya (PSC), septiembre de 2021 ({pdf}), en catalán. '
        'Cada ámbito de actuación (23) es un bloque y cada «actuació o mesura a desenvolupar» numerada es una medida ({n} en total); el título es su '
        'primera frase. No se cuentan las introducciones, los objetivos con viñeta, los calendarios ni el anexo de iniciativas legislativas. '
        'La categoría es la del ámbito. Los colectivos, las palancas y los territorios se detectan con palabras clave en castellano, por eso '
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
