"""Extrae la síntesis del programa de Izquierda Unida para las elecciones generales del 10 de noviembre de 2019
(22 páginas).

Es un resumen en viñetas del programa «para un país que lucha» que IU presentó el 28A (ver `extract_iu_2019.py`).
En esta repetición electoral es el único documento programático de IU, por eso se instala como su programa.

Maquetación del PDF (IBM Plex Sans 11 pt):
- Página 1: portada. Páginas 2-22: cuerpo.
- Partes («Un país que lucha por…»): `IzquierdaBeta-Regular` o `Izquierda-Semibold` 20 pt, a veces en dos líneas.
  Una parte puede empezar a mitad de página.
- Secciones: `IBMPlexSans-Bold` 11 pt, «N. TÍTULO EN MAYÚSCULAS».
- Rótulos de grupo: `IBMPlexSans-TextIt` 11 pt («Medidas relativas a…»); no se cuentan.
- Propuestas: cada línea que empieza por «— », por una letra («a. ») o por un número («1. ») (x = 104); las líneas
  de continuación van sangradas (x = 115). Las partes sin apartados numerados tienen una sección con el nombre de la parte.

Estructura → esquema: parte → bloque; sección numerada → sección; viñeta → propuesta (numeradas de forma correlativa).

Uso: python scripts/programas/extract_iu_10n_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

from extract_iu_2019 import CATEGORIA_PARTE, RETOQUES, categoria, titulo_parte
from prog_lib import construir, fitz, frase_titulo, limpiar, titulo_y_texto, unir

PAGINAS = 22

CFG = {
    'id': 'iu', 'partido': 'Izquierda Unida', 'siglas': 'IU',
    'color': '#a91e22', 'claro': '#e8c4c5',
    'programa': 'Síntesis del programa para un país que lucha',
    'subtitulo': 'Resumen del programa de Izquierda Unida para las elecciones generales del 10 de noviembre de 2019',
    'elecciones': 'Elecciones generales · 10 de noviembre de 2019',
    'pdf': '/repeticiones/2019/generales/programas/iu-sintesis-programa-10n-2019.pdf', 'paginas': PAGINAS,
    'fecha': '2019-04-13', 'resultados': ['unidas-podemos'],
    'fuente': 'https://izquierdaunida.org/wp-content/uploads/2019/10/Programa-IU-10N-Sintesis.pdf',
    'unidad': 'propuesta',
    'observaciones': [
        'Es una síntesis en viñetas del programa de Izquierda Unida para el 28 de abril de 2019 (ficha «IU» de las '
        'elecciones de abril), reutilizada para el 10N. No es un programa nuevo: es el único documento programático '
        'de IU en esta repetición electoral.',
        'Izquierda Unida concurrió el 10N dentro de la coalición Unidas Podemos, cuyo programa conjunto es otro documento.',
        'La metadata del PDF lleva fecha de abril de 2019, la del documento original que resume.',
        'Cada punto (raya, letra o número) cuenta como una propuesta.',
    ],
    'presentacion_titulo': 'Síntesis del programa',
    'presentacion': 'Resumen del programa de Izquierda Unida a las Elecciones Generales 10N 2019.',
}

def c(valor, unidad, texto, contexto):
    return {'valor': valor, 'unidad': unidad, 'texto': texto, 'contexto': contexto}


CIFRAS = [
    c('16 años', 'edad de voto', 'derecho de sufragio a partir de los 16 años, también para inmigrantes con 2 años de residencia', 'a partir de los 16 años e incluyendo'),
    c('30 años', 'inhabilitación', 'inhabilitación de 30 años para ocupar cargos públicos', 'Inhabilitación de 30 años'),
    c('24 %', 'tipo', 'tributación en España de los fondos con origen o destino en un paraíso fiscal', 'tributará en España al 24%'),
    c('35 horas', 'semanales', 'jornada de 35 horas', 'jornada de 35 horas'),
    c('60 %', 'del salario medio', 'salario mínimo interprofesional', 'Elevación del SMI hasta el 60% del salario medio'),
    c('45 días', 'por año', 'indemnización por despido improcedente', 'despido improcedente hasta 45 días'),
    c('1.000.000', 'puestos de trabajo', 'creación directa de puestos de trabajo digno', 'creación directa de un millón de puestos de trabajo digno'),
    c('3 % del PIB', 'I+D', 'inversión en I+D', 'Alcanzar una inversión del 3% del PIB en I+D'),
    c('7 % del PIB', 'educación', 'inversión pública educativa, igual a la media de la UE', 'Igualar con la UE, el 7% del PIB'),
    c('2 % del PIB', 'universidades', 'financiación pública de las universidades públicas', 'Garantizar el 2% del PIB a la financiación pública de las universidades'),
    c('7,5 % del PIB', 'sanidad', 'financiación sanitaria', 'Financiación hasta el 7,5% del PIB'),
    c('25 %', 'presupuesto sanitario', 'destino a la atención primaria', '25% de los presupuestos sanitarios deben destinarse'),
    c('7 % del PIB', 'gasto social', 'aumento del gasto público social', 'Aumento del gasto público social hasta el 7% del PIB'),
    c('70 %', 'renovables', 'objetivo de renovables en 2035 y del 100 % en 2040', 'alcanzando el objetivo de un 70% en 2035'),
    c('1 %', 'del presupuesto', 'destino a políticas de juventud', 'al menos un 1% del presupuesto'),
    c('5 %', 'del presupuesto', 'gestión del Ministerio de Igualdad de Género', 'un porcentaje no inferior al 5% del presupuesto'),
]
PLAZOS = [
    {'prueba': 'Reconocimiento inmediato de los estados palestino y saharaui', 'plazo': 'Inmediata',
     'texto': 'Reconocimiento de los estados palestino y saharaui'},
    {'prueba': 'alcanzando el objetivo de un 70% en 2035', 'plazo': 'Para 2035', 'texto': '70 % de renovables, y 100 % en 2040'},
    {'prueba': 'alcanzando un ahorro del 50% en 2050', 'plazo': 'Para 2050', 'texto': 'Ahorro energético del 50 %'},
]
ORDEN_PLAZOS = ['Inmediata', 'Para 2035', 'Para 2050']
DEROGA = {
    'Derogar la ley que regula el factor de sostenibilidad': 'Ley del factor de sostenibilidad y el índice de revalorización de las pensiones',
    'Derogación de la LOMCE': 'LOMCE',
    'Derogación de la Ley de Seguridad Ciudadana': 'Ley de Seguridad Ciudadana',
    'Derogación de la Ley de Propiedad Intelectual': 'Ley de Propiedad Intelectual',
    'Derogación del voto rogado': 'Voto rogado',
    'Derogación de los que ya han sido aprobados como el CETA o el JEFTA': 'Tratados de libre comercio ya aprobados (CETA, JEFTA)',
}


def lineas(pagina):
    filas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = sorted(l['spans'], key=lambda x: x['bbox'][0])
            txt = ''.join(x['text'] for x in s)
            if not txt.strip() or l['bbox'][1] > 760:
                continue
            filas.append({'x': l['bbox'][0], 'y': l['bbox'][1], 'fuente': s[0]['font'], 'tamano': round(s[0]['size'], 1),
                          'texto': limpiar(txt.replace('ﬁ', 'fi').replace('ﬂ', 'fl'))})
    filas.sort(key=lambda f: (round(f['y'] / 2), f['x']))
    return filas


def parse(doc):
    partes, secciones, puntos = [], [], []
    actual = None
    for numero in range(2, len(doc) + 1):
        previa = None
        for f in lineas(doc[numero - 1]):
            t = f['texto']
            if f['tamano'] == 20.0 and f['fuente'].startswith('Izquierda'):
                if previa == 'parte':
                    partes[-1]['titulo'] += ' ' + t
                else:
                    partes.append({'titulo': t, 'pagina': numero})
                    # Sección implícita con el título de la parte (propuestas sin apartado numerado); se descarta si queda vacía
                    secciones.append({'titulo': t, 'parte': len(partes), 'pagina': numero, 'implicita': True})
                previa = 'parte'
                actual = None
                continue
            previa_anterior, previa = previa, None
            if f['fuente'] == 'IBMPlexSans-Bold':
                if re.match(r'\d+\.\s', t):
                    secciones.append({'titulo': re.sub(r'^\d+\.\s*', '', t), 'parte': len(partes), 'pagina': numero})
                    previa = 'seccion'
                elif previa_anterior == 'seccion':
                    secciones[-1]['titulo'] += ' ' + t
                    previa = 'seccion'
                actual = None
                continue
            if f['fuente'] == 'IBMPlexSans-TextIt':
                actual = None
                continue
            if f['x'] < 110 and secciones and re.match(r'(—|[a-z]\.|\d+\.)\s', t):
                actual = {'seccion': len(secciones), 'pagina': numero, 'piezas': [re.sub(r'^(—|[a-z]\.|\d+\.)\s*', '', t)]}
                puntos.append(actual)
            elif actual is not None and f['x'] >= 110:
                actual['piezas'].append(t)
    return partes, secciones, puntos


def main(args):
    doc = fitz.open(args[0])
    assert len(doc) == PAGINAS, len(doc)
    partes, secciones, puntos = parse(doc)
    assert len(partes) == 17, len(partes)
    con = {p['seccion'] for p in puntos}
    secciones_ok = [(i, s) for i, s in enumerate(secciones, 1) if i in con]
    nuevo = {i: k for k, (i, _) in enumerate(secciones_ok, 1)}
    parte_nueva = {p: k for k, p in enumerate(sorted({s['parte'] for _, s in secciones_ok}), 1)}
    for _, s in secciones_ok:
        s['titulo'] = frase_titulo(re.sub(r'\s+', ' ', s['titulo']))
    apartados = [{'titulo': s['titulo'], 'pagina': s['pagina']} for _, s in secciones_ok]
    items = []
    for p in puntos:
        completo = unir(p['piezas'])
        titulo, resto = titulo_y_texto(completo)
        titulo = titulo.rstrip(' .:')
        if len(titulo) > 125:
            titulo = titulo[:122].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
            texto = completo
        else:
            texto = resto
        items.append({'apartado': nuevo[p['seccion']], 'pagina': p['pagina'], 'titulo': titulo, 'texto': texto})
    cats = {nuevo[i]: categoria(s['parte'], s['titulo']) for i, s in secciones_ok}
    cfg = {**CFG, 'categorias': cats, 'cifras': CIFRAS, 'cifras_medida': [], 'plazos': PLAZOS, 'orden_plazos': ORDEN_PLAZOS,
           'deroga': DEROGA, 'excepciones': {}}
    programa = construir(cfg, apartados, items)
    bloques = [{'id': k, 'titulo': titulo_parte(partes[p - 1]['titulo']), 'lema': '', 'cita': '', 'intro': '',
                'pagina': partes[p - 1]['pagina']} for p, k in parte_nueva.items()]
    secs, orden = [], Counter()
    for i, s in secciones_ok:
        b = parte_nueva[s['parte']]
        orden[b] += 1
        secs.append({'id': f"{b}.{orden[b]}", 'bloque': b, 'titulo': s['titulo'], 'tituloFrase': s['titulo'], 'intro': '',
                     'pagina': s['pagina'], 'subapartados': [], '_i': nuevo[i]})
    por_sec = {s['_i']: s for s in secs}
    for m in programa['medidas']:
        s = por_sec[m['bloque']]
        m['bloque'], m['seccion'] = s['bloque'], s['id']
    for s in secs:
        del s['_i']
    for x in bloques + secs:
        for mal, bien in RETOQUES.items():
            x['titulo'] = x['titulo'].replace(mal, bien)
            if 'tituloFrase' in x:
                x['tituloFrase'] = x['titulo']
    programa['bloques'], programa['secciones'] = bloques, secs
    assert all(any(m['seccion'] == s['id'] for m in programa['medidas']) for s in secs)
    assert all(any(m['bloque'] == b['id'] for m in programa['medidas']) for b in bloques)
    with open(args[1], 'w', encoding='utf-8', newline='\n') as salida:
        json.dump(programa, salida, ensure_ascii=False, indent=1)
        salida.write('\n')
    if '--depurar' in args:
        with open(args[args.index('--depurar') + 1], 'w', encoding='utf-8') as v:
            for b in bloques:
                v.write(f"\n######## BLOQUE {b['id']} {b['titulo']}\n")
                for s in (s for s in secs if s['bloque'] == b['id']):
                    v.write(f"\n---- {s['id']} {s['titulo']}\n")
                    for m in (m for m in programa['medidas'] if m['seccion'] == s['id']):
                        v.write(f"#{m['n']} p{m['pagina']} [{m['categoria']}] {m['titulo']}\n{m['texto']}\n")
    print(f"{len(programa['medidas'])} propuestas, {len(bloques)} bloques, {len(secs)} secciones")


if __name__ == '__main__':
    main(sys.argv[1:])
