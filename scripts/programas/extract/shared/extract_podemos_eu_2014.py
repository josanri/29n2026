"""Extrae el Documento final del Programa Colaborativo de Podemos para las europeas (25M 2014, 40 páginas).

Maquetación del PDF:
- Página 1: portada, nota introductoria en cursiva (`Helvetica-Oblique` 15 pt) e índice.
- Páginas 2 a 40: 6 bloques (`GothamBook` 18 pt: `1. Recuperar la economía...` a `6. Recuperar la tierra...`)
  que agrupan 56 puntos numerados (`1.1 - ...` a `6.7 - ...` en `Helvetica-Bold` 14 pt, salvo `3.2` en 13 pt),
  con desarrollo en `Helvetica` 12 pt y sublistas con viñeta `●` (`Verdana` 11 pt) en el punto `5.6`.

Uso: python scripts/programas/extract_podemos_eu_2014.py <pdf> <salida.json> [--depurar <volcado.txt>]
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


def filas_pag(pagina):
    filas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = sorted(l['spans'], key=lambda x: x['bbox'][0])
            txt = ''.join(x['text'] for x in s).strip()
            if not txt:
                continue
            y0, x0 = l['bbox'][1], l['bbox'][0]
            sz = round(s[0]['size'], 1)
            fn = s[0]['font']
            if re.fullmatch(r'\d+/40', txt) and y0 > 690:
                continue
            filas.append((y0, x0, sz, fn, txt))
    # La viñeta ● (Verdana) tiene distinta altura de caja que la línea Helvetica a su derecha:
    # ordenamos con tolerancia de 4 pt en `y` para que ● preceda siempre al inicio de su línea.
    filas.sort(key=lambda r: r[0])
    ordenadas, grupo = [], []
    for f in filas:
        if grupo and abs(f[0] - grupo[0][0]) > 4.0:
            ordenadas.extend(sorted(grupo, key=lambda r: r[1]))
            grupo = []
        grupo.append(f)
    ordenadas.extend(sorted(grupo, key=lambda r: r[1]))
    return ordenadas


def presentacion(doc):
    piezas = []
    for _, _, sz, fn, t in filas_pag(doc[0]):
        if sz == 15.0 and 'Oblique' in fn:
            piezas.append(t)
    return unir(piezas)


def parse(doc):
    apartados, puntos, actual = [], [], None
    en_titulo_bloque = False
    en_titulo_punto = False
    en_bullet = False

    for numero in range(2, len(doc) + 1):
        for y, x, sz, fn, t in filas_pag(doc[numero - 1]):
            if sz == 18.0 and 'GothamBook' in fn:
                m = re.match(r'^(\d+)\.\s*(.*)', t)
                if m:
                    apartados.append({'titulo': m.group(2), 'pagina': numero})
                    en_titulo_bloque = True
                elif en_titulo_bloque and apartados:
                    apartados[-1]['titulo'] += ' ' + t
                en_titulo_punto = False
                en_bullet = False
                actual = None
                continue
            en_titulo_bloque = False

            if sz in (13.0, 14.0) and 'Bold' in fn:
                m = re.match(r'^(\d+)\.\s*(\d+)\s*-\s*(.*)', t)
                if m:
                    actual = {
                        'apartado': len(apartados),
                        'pagina': numero,
                        'titulo_piezas': [m.group(3)],
                        'piezas': [],
                    }
                    puntos.append(actual)
                    en_titulo_punto = True
                    en_bullet = False
                    continue
                if en_titulo_punto and actual is not None:
                    actual['titulo_piezas'].append(t)
                    continue
            en_titulo_punto = False

            if actual is None:
                continue

            if fn == 'Verdana' and t == '●':
                en_bullet = True
                continue

            if sz == 12.0:
                if en_bullet:
                    actual['piezas'].append('— ' + t)
                    en_bullet = False
                else:
                    actual['piezas'].append(t)

    limpios = []
    for p in puntos:
        titulo = unir(p['titulo_piezas']).rstrip('.')
        texto = unir(p['piezas'])
        limpios.append({
            'apartado': p['apartado'],
            'pagina': p['pagina'],
            'titulo': titulo,
            'texto': texto,
        })
    return apartados, limpios


CFG = {
    'id': 'podemos', 'partido': 'Podemos', 'siglas': 'Podemos',
    'color': '#672f6c', 'claro': '#d5b9d8',
    'programa': 'Documento final del Programa Colaborativo',
    'subtitulo': 'Programa electoral de Podemos para las elecciones al Parlamento Europeo del 25 de mayo de 2014',
    'elecciones': 'Elecciones al Parlamento Europeo · 25 de mayo de 2014',
    'pdf': '/programas/podemos-europeas-2014.pdf', 'paginas': 40, 'fecha': '2014-05-01',
    'fuente': 'https://www.nuevatribuna.es/media/nuevatribuna/files/2014/05/19/programa-podemos-def-2.pdf',
    'total': TOTAL, 'unidad': 'medida', 'presentacion': presentacion,
    'presentacion_titulo': 'Documento final del Programa Colaborativo',
    'retoques_titulos': {},
    'observaciones': [
        'Recoge los 56 puntos numerados (1.1 a 6.7) en los 6 bloques del Documento final del Programa Colaborativo de Podemos para el 25M de 2014.',
    ],
    'categorias': {
        1: 'empleo',
        2: 'democracia',
        3: 'social',
        4: 'exterior',
        5: 'democracia',
        6: 'energia',
    },
    'excepciones': {
        'administracion': [2, 3, 4, 5, 6, 15],
        'fiscalidad': [7, 8, 9, 10],
        'innovacion': [11, 34],
        'social': [12, 23, 24, 25, 26, 32],
        'identidad': [18, 33],
        'democracia': [13, 14, 16, 17, 19, 20, 21, 22, 36, 43, 45, 46, 47, 48, 49],
        'sanidad': [27, 31],
        'educacion': [28, 29],
        'vivienda': [30],
        'infraestructuras': [35, 51],
        'inmigracion': [38],
        'defensa': [41],
        'territorio': [42],
        'rural': [52, 55, 56],
    },
    'cifras': [
        {
            'valor': '35 horas',
            'unidad': 'semanales de jornada laboral y jubilación a los 60 años',
            'texto': 'Reducción de jornada y edad de jubilación para repartir el trabajo',
            'contexto': '35 horas semanales',
        },
        {
            'valor': '50.000 €',
            'unidad': 'de cuota defraudada para tipificar delito fiscal',
            'texto': 'Endurecimiento de las sanciones por delito fiscal',
            'contexto': '50.000 euros de cuota defraudada',
        },
        {
            'valor': '50 %',
            'unidad': 'tipo impositivo sobre capitales de paraísos fiscales',
            'texto': 'Gravamen a transacciones procedentes de paraísos fiscales',
            'contexto': 'del 50% en sus transacciones',
        },
        {
            'valor': '30-35 %',
            'unidad': 'de IVA agravado para bienes de lujo',
            'texto': 'Modificación de la Directiva del IVA para bienes de lujo',
            'contexto': 'entre un 30-35 %',
        },
        {
            'valor': '5 años',
            'unidad': 'de incompatibilidad tras dejar un cargo público',
            'texto': 'Fin de las puertas giratorias en sectores regulados',
            'contexto': 'plazo mínimo de cinco años',
        },
        {
            'valor': '15 %',
            'unidad': 'cuota máxima de propiedad en un ámbito comunicacional',
            'texto': 'Límite antimonopolio en prensa, radio, TV, internet y editorial',
            'contexto': 'más del 15% del total',
        },
        {
            'valor': '2 %',
            'unidad': 'del PIB en financiación mínima para la universidad pública',
            'texto': 'Horquilla europea de inversión universitaria',
            'contexto': 'al menos un 2%',
        },
        {
            'valor': '200 %',
            'unidad': 'más de financiación pública para investigación en 10 años',
            'texto': 'Incremento de la inversión pública en I+D',
            'contexto': 'Elevar un 200% en 10 años',
        },
        {
            'valor': '30 %',
            'unidad': 'tope de ingresos familiares en letras hipotecarias',
            'texto': 'Reestructuración de la deuda hipotecaria sobre primera vivienda',
            'contexto': '30% de los ingresos familiares',
        },
        {
            'valor': '4 %',
            'unidad': 'de IVA cultural reducido desde el 21 %',
            'texto': 'Reducción del IVA cultural',
            'contexto': 'IVA cultural del 21 al 4%',
        },
        {
            'valor': '0,7 %',
            'unidad': 'mínimo del presupuesto de la UE para educación y desarrollo',
            'texto': 'Presupuestos sociales en la Unión Europea',
            'contexto': 'a partir del 0,7%',
        },
        {
            'valor': '2 legislaturas',
            'unidad': 'límite máximo de mandato en cargos públicos',
            'texto': 'Limitación temporal de ejercicio del cargo público',
            'contexto': 'no superior a dos legislaturas',
        },
        {
            'valor': '55 %',
            'unidad': 'menos de gases de efecto invernadero en 2030 (95 % en 2050)',
            'texto': 'Plan vinculante contra el cambio climático',
            'contexto': 'en un 55% para 2030',
        },
        {
            'valor': '45 %',
            'unidad': 'de energías renovables sobre la energía primaria en 2030',
            'texto': 'Cambio de modelo energético hacia renovables',
            'contexto': '45% de la energía primaria en 2030',
        },
        {
            'valor': '80 %',
            'unidad': 'de las multas ambientales destinadas a protección ambiental',
            'texto': 'Destino finalista de las sanciones ecológicas',
            'contexto': 'al menos un 80%',
        },
    ],
    'plazos': [
        {
            'plazo': '2015',
            'texto': 'Cumplir los Objetivos de Desarrollo del Milenio de la ONU en 2015',
            'prueba': 'deberán lograrse en el 2015',
        },
        {
            'plazo': 'En 10 años',
            'texto': 'Elevar un 200 % la financiación pública para la investigación en 10 años',
            'prueba': 'Elevar un 200% en 10 años',
        },
        {
            'plazo': '2030',
            'texto': 'Reducir las emisiones un 55 % y alcanzar un 45 % de renovables en 2030 (95 % menos en 2050)',
            'prueba': 'en un 55% para 2030',
        },
    ],
    'orden_plazos': ['2015', 'En 10 años', '2030'],
    'deroga': {
        'derogación del artículo 135': 'Artículo 135 de la Constitución española',
        'Derogación del secreto bancario': 'Secreto bancario en la Unión Europea',
        'RDL 16/2012': 'Real Decreto-ley 16/2012 de reforma sanitaria',
        'Derogación del Plan Bolonia': 'Plan Bolonia',
        'Derogación del Tratado de Lisboa': 'Tratado de Lisboa',
    },
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
