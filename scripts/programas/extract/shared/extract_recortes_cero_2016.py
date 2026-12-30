"""Extrae «Redistribuir la Riqueza, al Parlamento», el programa de Recortes Cero-Grupo Verde (26J 2016, 12 páginas).

Estructura del PDF (dos columnas en x ≈ 42.5 y x ≈ 287.7):
- Páginas 1 a 3 (inicio): introducción («El FMI, la Comisión Europea...») -> `presentacion`.
- Páginas 3 a 9: Partes I y II con 10 apartados numerados («1 Redistribución salarial.» .. «10 Unidad de todo el pueblo»),
  donde las propuestas van en cursiva (MyriadPro-It) con viñeta «•».
  Nota: InDesign duplicó algunos encabezados Gobold y viñetas con mínimas diferencias de posición; se deduplican
  líneas próximas en la misma columna e igual texto.
- Páginas 10 a 12 (y < 135): Parte III «III LA CULTURA ES RIQUEZA», con 6 medidas numeradas («1»..«6» en MyriadPro-Bold 33.3 pt).
- Página 12 (y >= 135): Parte IV «IV DECÁLOGO VERDE», con 10 propuestas numeradas («1»..«10» en MyriadPro-Regular 55.5 pt).

Uso: python scripts/programas/extract_recortes_cero_2016.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
from prog_lib import columnas, ejecutar, unir

CORTES = [0, 260]

CORTES_FIN_LISTA = (
    'Esta redistribución salarial',
    'La pensión media en España',
    'Una reforma fiscal de este tipo',
    'Una Gran “Bankia Pública”',
    'Los recortes en Sanidad',
    'Sólo con este ahorro',
    '¿Cómo se financia este plan solidario?',
    'Por eso defendemos:',
)


def limpiar_ligaduras(texto):
    texto = re.sub(r'ﬁ\s*', 'fi', re.sub(r'ﬂ\s*', 'fl', texto))
    return texto.strip()


def lineas_col(doc):
    filas = []
    for pno, pagina in enumerate(doc, 1):
        p_filas = []
        for f in columnas(pagina, CORTES):
            t = limpiar_ligaduras(f['bruto'])
            if not t:
                continue
            if f['y'] > 715 and t.isdigit():
                continue
            if any(
                v['col'] == f['col'] and abs(v['y'] - f['y']) < 3.0 and abs(v['x'] - f['x']) < 3.0
                and v['texto'].replace('\xad', '') == t.replace('\xad', '')
                for v in p_filas
            ):
                continue
            f['texto'] = t
            f['pagina'] = pno
            p_filas.append(f)
        # En la página 12, la parte superior (y < 135) de ambas columnas cierra Cultura #6 antes de IV DECÁLOGO VERDE.
        if pno == 12:
            p_filas.sort(key=lambda r: (0 if r['y'] < 135 else 1, r['col'], r['y']))
        filas.extend(p_filas)
    return filas


def presentacion(doc):
    piezas = []
    for f in lineas_col(doc):
        if f['pagina'] == 3 and 'Gobold' in f['fuente'] and f['texto'].startswith('I REDISTRIBUIR'):
            break
        if f['fuente'] == 'MyriadPro-Regular' and f['tamano'] == 11.0:
            piezas.append(f['texto'])
        elif f['fuente'] == 'Gobold' and f['pagina'] == 1 and f['tamano'] < 20:
            piezas.append(f['texto'])
    return unir(piezas)


def parse(doc):
    apartados, puntos, actual = [], [], None
    modo = None  # None, 'vinetas', 'cultura', 'decalogo'
    en_cuerpo = False
    titulo_piezas = []

    def cerrar_titulo():
        nonlocal titulo_piezas
        if titulo_piezas and apartados:
            apartados[-1]['titulo'] = unir(titulo_piezas).rstrip('.')
            titulo_piezas = []

    for f in lineas_col(doc):
        t = f['texto']
        pno = f['pagina']

        if not en_cuerpo:
            if pno == 3 and 'Gobold' in f['fuente'] and t.startswith('I REDISTRIBUIR'):
                en_cuerpo = True
                modo = 'vinetas'
            continue

        if 'Gobold' in f['fuente'] and f['tamano'] >= 25.0:
            cerrar_titulo()
            if t.startswith('III LA CULTURA'):
                apartados.append({'titulo': 'La cultura es riqueza', 'pagina': pno})
                modo, actual = 'cultura', None
            elif t.startswith('IV DECÁLOGO VERDE'):
                apartados.append({'titulo': 'Decálogo verde', 'pagina': pno})
                modo, actual = 'decalogo', None
            continue

        if modo == 'vinetas':
            if 'Gobold' in f['fuente'] and 13.0 <= f['tamano'] <= 15.0:
                m_ap = re.match(r'^(\d{1,2})\s+(.+)$', t)
                if m_ap and not titulo_piezas:
                    apartados.append({'titulo': m_ap.group(2), 'pagina': pno})
                    titulo_piezas = [m_ap.group(2)]
                    actual = None
                elif titulo_piezas:
                    titulo_piezas.append(t)
                continue
            cerrar_titulo()

            if not apartados:
                continue

            if any(t.startswith(c) for c in CORTES_FIN_LISTA):
                actual = None
                continue

            if f['fuente'] == 'MyriadPro-It':
                if t == '•':
                    actual = {'apartado': len(apartados), 'pagina': pno, 'piezas': []}
                    puntos.append(actual)
                elif t.startswith('•'):
                    actual = {'apartado': len(apartados), 'pagina': pno, 'piezas': [t.lstrip('•').strip()]}
                    puntos.append(actual)
                elif actual is not None:
                    actual['piezas'].append(t)
            else:
                actual = None

        elif modo == 'cultura':
            if f['fuente'] == 'MyriadPro-Bold' and f['tamano'] >= 30.0 and t.isdigit():
                actual = {'apartado': len(apartados), 'pagina': pno, 'piezas': []}
                puntos.append(actual)
            elif actual is not None and f['fuente'].startswith('MyriadPro'):
                actual['piezas'].append(t)

        elif modo == 'decalogo':
            if f['fuente'] == 'MyriadPro-Regular' and f['tamano'] >= 45.0 and t.isdigit():
                actual = {'apartado': len(apartados), 'pagina': pno, 'piezas': []}
                puntos.append(actual)
            elif actual is not None and f['fuente'] == 'MyriadPro-Regular' and f['tamano'] == 11.0:
                actual['piezas'].append(t)

    cerrar_titulo()
    puntos = [p for p in puntos if p['piezas']]
    return apartados, puntos


CFG = {
    'id': 'recortes-cero',
    'partido': 'Recortes Cero',
    'siglas': 'Recortes Cero',
    'color': '#00843d',
    'claro': '#bfe0ce',
    'programa': 'Redistribuir la Riqueza, al Parlamento',
    'subtitulo': 'Programa electoral de Recortes Cero - Grupo Verde para las elecciones generales del 26 de junio de 2016',
    'elecciones': 'Elecciones generales · 26 de junio de 2016',
    'pdf': '/programas/recortes-cero-programa-26j-2016.pdf',
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/cortes_generales/2016/recortescero_generales2016.pdf',
    'paginas': 12,
    'fecha': '2016-06-14',
    'total': 57,
    'unidad': 'medida',
    'presentacion': presentacion,
    'presentacion_titulo': 'Introducción',
    'observaciones': [
        'Se recogen las propuestas concretas de los apartados 1 a 10, las seis medidas de «La cultura es riqueza» y los diez puntos del «Decálogo verde».',
    ],
    'categorias': {
        1: 'empleo',
        2: 'social',
        3: 'fiscalidad',
        4: 'innovacion',
        5: 'administracion',
        6: 'social',
        7: 'energia',
        8: 'exterior',
        9: 'democracia',
        10: 'territorio',
        11: 'identidad',
        12: 'energia',
    },
    'excepciones': {
        'administracion': [3],
        'vivienda': [21, 22],
        'democracia': [27, 31, 32, 34, 35, 36, 37],
        'seguridad': [33],
        'identidad': [39],
        'rural': [49, 50],
        'infraestructuras': [51, 54, 55],
    },
    'cifras': [
        {'valor': '1.000 €', 'unidad': 'al mes', 'texto': 'salario mínimo y pensión mínima por ley',
         'contexto': 'para que nadie cobre menos de 1.000'},
        {'valor': '10.000 €', 'unidad': 'tope salarial', 'texto': 'salario máximo en el sector privado',
         'contexto': 'Aplicar un salario máximo de 10.000 euros'},
        {'valor': '50 %', 'unidad': 'Sociedades', 'texto': 'tipo del Impuesto de Sociedades para bancos, monopolios, multinacionales y SICAV',
         'contexto': 'Impuesto de Sociedades a bancos, monopolios, multinacionales y SICAV al 50%'},
        {'valor': '75 %', 'unidad': 'tipo máximo IRPF', 'texto': 'escala progresiva del IRPF del 0 % al 75 %',
         'contexto': 'escala impositiva del 0% al 75%'},
        {'valor': '100.000 M€', 'unidad': 'fondo de empleo', 'texto': 'Fondo Especial de Fomento del Empleo con Bankia Pública y la banca rescatada',
         'contexto': '100.000 millones de euros'},
        {'valor': '665 €', 'unidad': 'renta básica', 'texto': 'renta básica mensual para personas sin cobertura (+200 € con menores)',
         'contexto': '665 euros'},
    ],
    'plazos': [
        {'plazo': 'Inmediato', 'texto': 'Aplicar la redistribución salarial en el empleo público y empresas participadas',
         'prueba': 'Aplicar de forma inmediata la redistribución salarial'},
        {'plazo': 'Inmediato', 'texto': 'Reducir el IVA cultural a los niveles anteriores a la crisis',
         'prueba': 'Reducción inmediata del IVA cultural'},
    ],
    'orden_plazos': ['Inmediato'],
    'deroga': {
        'deroguen todas las leyes que limitan o recortan': 'Reforma Energética e «impuesto al sol»',
        'Derogación de los acuerdos que permiten a EEUU': 'Acuerdos militares con EE. UU. (Rota y Morón)',
        'derogación de las “leyes mordaza”': 'Leyes Mordaza y reformas penales restrictivas de libertades',
        'Derogación de la actual Ley de Comunicación Audiovisual': 'Ley de Comunicación Audiovisual',
        'Derogación de las leyes que limitan o recortan': 'Leyes que limitan las renovables y el autoconsumo',
    },
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
