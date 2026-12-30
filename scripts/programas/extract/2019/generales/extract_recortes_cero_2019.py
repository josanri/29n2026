"""Extrae el programa «Redistribuir la Riqueza al Parlamento» de Recortes Cero-Grupo Verde (28A 2019).

El PDF (9 páginas, captura de la web de Recortes Cero archivada por la Biblioteca de la Generalitat Valenciana el
8 de abril de 2019) se divide en una introducción (páginas 1 y 2) y cuatro partes:
- Parte I (páginas 2 a 6): apartados numerados 1 a 7 (SegoeUI-Bold 12 pt en x=96,5). Cada apartado incluye
  diagnóstico y una lista de propuestas en cursiva (SegoeUI-Italic 12 pt en x=119,1) introducidas por guion «-».
- Parte II (páginas 6 y 7): apartados numerados 8 a 10, con el mismo formato.
- Parte III «La cultura es riqueza» (páginas 7 y 8): 6 propuestas numeradas («1.» a «6.» en SegoeUI-BoldItalic 12 pt),
  con cuerpo en SegoeUI-Italic (y la parte final del punto 6 en SegoeUI 12 pt en x=96,5).
- Parte IV «Decálogo verde» (páginas 8 y 9): 10 propuestas numeradas («1º.-» a «10º.-» en SegoeUI-Bold 12 pt).
- Fuera: la cabecera de navegación, los párrafos de diagnóstico, el encabezado intermedio «Y UN PLAN DE URGENCIA…»
  y el aviso de cookies del pie de la página 9.

Uso: python scripts/programas/extract_recortes_cero_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
from prog_lib import ejecutar, unir

TOTAL = 56
CONTROL = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]')


def lineas(doc):
    """Devuelve las líneas del documento con página, x, y, fuente, tamaño y texto limpio de controles."""
    resultado = []
    for numero, pagina in enumerate(doc, 1):
        filas = []
        for b in pagina.get_text('dict')['blocks']:
            for l in b.get('lines', []):
                spans = sorted(l['spans'], key=lambda s: s['bbox'][0])
                bruto = CONTROL.sub('', ''.join(s['text'] for s in spans)).strip()
                if not bruto:
                    continue
                s0 = spans[0]
                filas.append({
                    'pagina': numero, 'x': l['bbox'][0], 'y': l['bbox'][1],
                    'fuente': s0['font'], 'tamano': round(s0['size'], 1), 'texto': bruto,
                })
        filas.sort(key=lambda f: (f['y'], f['x']))
        resultado.extend(filas)
    return resultado


def presentacion(doc):
    piezas = []
    for f in lineas(doc):
        if f['pagina'] == 2 and f['texto'].startswith('I REDISTRIBUIR'):
            break
        if f['tamano'] != 12.0 or f['x'] < 90:
            continue
        piezas.append(f['texto'])
    return unir(piezas)


def parse(doc):
    apartados, puntos, actual = [], [], None
    modo = None  # 'viñetas', 'cultura', 'decalogo'

    for f in lineas(doc):
        t = f['texto']
        if t.startswith('POLÍTICA DE COOKIES') or t == 'ACEPTAR':
            actual = None
            continue
        if f['pagina'] == 1 or (f['pagina'] == 2 and f['y'] < 170):
            continue
        if f['tamano'] == 22.5:
            if t.startswith('III LA CULTURA'):
                apartados.append({'titulo': 'La cultura es riqueza', 'pagina': f['pagina']})
                modo, actual = 'cultura', None
            elif t.startswith('IV DECÁLOGO VERDE'):
                apartados.append({'titulo': 'Decálogo verde', 'pagina': f['pagina']})
                modo, actual = 'decalogo', None
            elif t.startswith('I REDISTRIBUIR') or t == 'II':
                modo, actual = 'viñetas', None
            continue

        if modo == 'viñetas':
            if f['fuente'] == 'SegoeUI-Bold' and f['x'] < 105 and re.match(r'^(\d+)\s+\S', t):
                titulo = re.sub(r'^\d+\s+', '', t)
                apartados.append({'titulo': titulo, 'pagina': f['pagina']})
                actual = None
            elif f['fuente'] == 'SegoeUI-Bold' and f['x'] < 105 and apartados and actual is None and t.startswith('de euros'):
                apartados[-1]['titulo'] += ' ' + t
            elif f['fuente'] == 'SegoeUI-Italic' and f['x'] > 110:
                if t.startswith('Y UN PLAN DE URGENCIA'):
                    actual = None
                    continue
                if t.startswith('-'):
                    actual = {'apartado': len(apartados), 'pagina': f['pagina'], 'piezas': [t[1:].lstrip()]}
                    puntos.append(actual)
                elif actual is not None:
                    actual['piezas'].append(t)
            else:
                actual = None

        elif modo == 'cultura':
            if f['fuente'] == 'SegoeUI-BoldItalic' and re.match(r'^\d+\.\s+', t):
                resto = re.sub(r'^\d+\.\s+', '', t)
                actual = {'apartado': len(apartados), 'pagina': f['pagina'], 'piezas': [resto]}
                puntos.append(actual)
            elif actual is not None and (f['fuente'] in ('SegoeUI-BoldItalic', 'SegoeUI-Italic') or f['x'] < 105):
                if t == 'Reforma fi' or t.endswith('Reforma fi'):
                    t = t[:-2] + 'fi-'
                actual['piezas'].append(t)

        elif modo == 'decalogo':
            if f['fuente'] == 'SegoeUI-Bold' and re.match(r'^\d+º\.-', t):
                resto = re.sub(r'^\d+º\.-\s*', '', t)
                actual = {'apartado': len(apartados), 'pagina': f['pagina'], 'piezas': [resto]}
                puntos.append(actual)
            elif actual is not None and f['x'] > 110:
                actual['piezas'].append(t)

    # Corregir el salto de línea roto «fi scal» en el punto 2 de Cultura.
    for p in puntos:
        p['piezas'] = [z.replace('Reforma fi-', 'Reforma fi') for z in p['piezas']]
        for i in range(len(p['piezas']) - 1):
            if p['piezas'][i].endswith('Reforma fi') and p['piezas'][i + 1].startswith('scal'):
                p['piezas'][i] = p['piezas'][i] + '-'

    return apartados, puntos


CFG = {
    'id': 'recortes-cero', 'partido': 'Recortes Cero', 'siglas': 'Recortes Cero',
    'color': '#00843d', 'claro': '#bfe0ce',
    'programa': 'Redistribuir la Riqueza al Parlamento',
    'subtitulo': 'Programa de Recortes Cero-Grupo Verde para las elecciones generales de abril de 2019',
    'elecciones': 'Elecciones generales · 28 de abril de 2019',
    'pdf': '/programas/recortes-cero-programa-28a-2019.pdf', 'paginas': 9, 'fecha': '2019-04-08',
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/cortes_generales/2019/Recortes_Cero.pdf',
    'total': TOTAL, 'unidad': 'medida', 'presentacion': presentacion,
    'presentacion_titulo': 'Redistribuir la Riqueza al Parlamento',
    'observaciones': [
        'El PDF procede del archivo de programas electorales de la Biblioteca de la Generalitat Valenciana, capturado '
        'de la web de Recortes Cero el 8 de abril de 2019. El texto conserva referencias a las elecciones del 26-J de '
        '2016 porque la coalición mantuvo publicado el mismo programa general.',
        'En los diez primeros apartados se recogen las propuestas introducidas por guion en cursiva; en Cultura y '
        'Decálogo Verde se recogen sus puntos numerados. No se incluyen los párrafos de diagnóstico ni el aviso de '
        'cookies del pie de la última página.',
    ],
    'categorias': {
        1: 'empleo', 2: 'social', 3: 'fiscalidad', 4: 'innovacion', 5: 'fiscalidad',
        6: 'social', 7: 'energia', 8: 'exterior', 9: 'democracia', 10: 'territorio',
        11: 'identidad', 12: 'energia',
    },
    'excepciones': {
        'administracion': [2, 3, 17],
        'empleo': [14],
        'energia': [19, 20],
        'vivienda': [21, 22],
        'democracia': [27, 40],
        'defensa': [29, 30],
        'seguridad': [33],
        'justicia': [34, 37],
        'identidad': [39],
        'rural': [49, 53],
        'infraestructuras': [50, 54],
    },
    'cifras': [
        {'valor': '1.000 €', 'unidad': 'al mes', 'texto': 'salario mínimo y pensión mínima que exige',
         'contexto': 'para que nadie cobre menos de 1.000'},
        {'valor': '10.000 €', 'unidad': 'al mes', 'texto': 'salario máximo general (5.000 € para altos cargos públicos)',
         'contexto': 'salario máximo de 10.000 euros'},
        {'valor': '50 %', 'unidad': 'en Sociedades', 'texto': 'tipo del Impuesto de Sociedades para bancos, monopolios, multinacionales y SICAV',
         'contexto': 'SICAV al 50% sobre sus multimillonarios beneficios'},
        {'valor': '75 %', 'unidad': 'tipo máximo IRPF', 'texto': 'para rentas superiores a 500.000 euros anuales',
         'contexto': 'subir impuestos al 75%'},
        {'valor': '100.000 M€', 'unidad': 'para empleo', 'texto': 'Fondo Especial de Fomento del Empleo financiado al 50 % por Bankia Pública y la banca',
         'contexto': 'Fomento del Empleo de 100.000 millones de euros'},
        {'valor': '665 €', 'unidad': 'al mes', 'texto': 'renta básica para familias sin ingresos (+200 € con menores en riesgo de pobreza)',
         'contexto': 'salario mínimo de 665 euros'},
    ],
    'plazos': [
        {'plazo': 'Inmediato', 'texto': 'Redistribución salarial en el empleo público y empresas del Estado',
         'prueba': 'Aplicar de forma inmediata la redistribución salarial'},
        {'plazo': 'Inmediato', 'texto': 'Rebaja del IVA cultural a niveles previos a la crisis',
         'prueba': 'Reducción inmediata del IVA cultural'},
    ],
    'orden_plazos': ['Inmediato'],
    'deroga': {
        'Que se deroguen todas las leyes que limitan': 'Reforma Energética de Rajoy y el «impuesto al sol»',
        'Derogación de las leyes que limitan o recortan': 'Leyes contra las renovables y el autoconsumo eléctrico',
        'Derogación de los acuerdos que permiten a EEUU': 'Acuerdos de Rota y Morón con EEUU',
        'La derogación de las “leyes mordaza”': 'Leyes mordaza y reformas del Código Penal',
        'Derogación de la actual Ley de Comunicación Audiovisual': 'Ley de Comunicación Audiovisual',
    },
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
