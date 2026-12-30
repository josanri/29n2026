"""Extrae el programa de FE de las JONS para las generales del 23 de julio de 2023.

El PDF (21 páginas, Word) no numera sus propuestas:
- Páginas 1 y 2: portada. Página 3: introducción. Desde la página 4: apartados y viñetas.
- Cabecera de 8,1 puntos y número de página de 11,1 puntos: fuera.
- Apartado: Calibri-Bold de 12 puntos en rojo (0xc00000) y en mayúsculas. «PEDIMOS Y QUEREMOS.» es un rótulo de
  la página 4, no un apartado: fuera.
- Viñeta: «●» en MS-PGothic. Cada viñeta es una medida; sus líneas de continuación van sangradas. Una viñeta sin
  punto final que continúa tras un salto de página se une con la siguiente línea de la página nueva.
- Un párrafo suelto sin viñeta (página 8, «Plan de seguridad ciudadana…») sigue a la viñeta anterior.
- El PDF parte algunas líneas pieza a pieza (justificado): se ordenan por su `x` y se unen con espacio.

Cada viñeta es una «medida». El partido no les pone título: el título es la primera frase o un recorte.

Uso: python scripts/programas/extract_fe_jons_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fitz  # noqa: E402

from extract_junts import limpiar, titulo_y_texto  # noqa: E402
from extract_pacma import COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias, frase_con  # noqa: E402

PARTIDO = 'Falange Española de las J.O.N.S.'
SIGLAS = 'FE de las JONS'
COLOR = '#DA141C'
CLARO = '#EE9599'
PAGINAS = 21
DESDE = 4
FUENTE = ('https://lafalange.org/wp-content/uploads/2023/07/'
          'Programa-electoral-FE-de-las-JONS.-ELECCIONES-GENERALES-23-JULIO-2023.pdf')
PDF_PUBLICO = '/programas/fe-jons-programa-23j-2023.pdf'
ROTULOS_FUERA = {'PEDIMOS Y QUEREMOS.'}

# Categoría base de cada apartado (número de apartado) y excepciones por propuesta. El partido no tiene
# categorías propias: turismo y consumo no están en la taxonomía y van a la más cercana.
CATEGORIAS = {1: 'territorio', 2: 'democracia', 3: 'democracia', 4: 'exterior', 5: 'exterior', 6: 'inmigracion',
              7: 'familia', 8: 'fiscalidad', 9: 'sanidad', 10: 'educacion', 11: 'vivienda', 12: 'innovacion',
              13: 'rural', 14: 'energia', 15: 'empleo', 16: 'administracion', 17: 'identidad', 18: 'rural',
              19: 'justicia', 20: 'social', 21: 'defensa', 22: 'infraestructuras', 23: 'seguridad', 24: 'energia'}
EXCEPCIONES = {
    'administracion': [15, 41, 42, 43],
    'identidad': [16, 64, 134],
    'defensa': [19],
    'seguridad': [34],
    'sanidad': [40],
    'exterior': [57],
    'social': [113],
    'familia': [117],
    'democracia': [139, 140],
    'fiscalidad': [146],
    'empleo': [144],
    'energia': [160],
    'emergencias': [172, 173],
}
CIFRAS = [
    {'valor': '2 %', 'unidad': 'del PIB', 'texto': 'de inversión directa en investigación, desarrollo e innovación',
     'contexto': 'un 2% del PIB'},
    {'valor': '60', 'unidad': 'días por año', 'texto': 'de indemnización por despido, con aprobación del tribunal',
     'contexto': 'Indemnización de 60 días naturales por año trabajado'},
    {'valor': '18 a 21', 'unidad': 'años', 'texto': 'de edad del servicio militar obligatorio, para hombres y mujeres',
     'contexto': 'entre los 18 y los 21 años'},
    {'valor': '45', 'unidad': 'años', 'texto': 'de edad hasta la que dura la reserva activa tras el servicio militar',
     'contexto': 'hasta los 45 años'},
    {'valor': '35', 'unidad': 'años', 'texto': 'de nacionalidades concedidas que se revisarían y se revocarían',
     'contexto': 'desde hace treinta y cinco hasta la fecha'},
    {'valor': '3', 'unidad': 'generaciones', 'texto': 'de ius sanguinis para obtener la nacionalidad',
     'contexto': 'ius sanguinis de, al menos, tres generaciones'},
]
CIFRAS_MEDIDA: list[str] = []
PLAZOS = [
    {'plazo': 'Inmediato', 'texto': 'Abandonar la OTAN, el FMI, la UE y la ONU', 'prueba': 'el abandono inmediato de las organizaciones'},
    {'plazo': 'Inmediato', 'texto': 'Salir de la moneda común', 'prueba': 'salida inmediata de España de la moneda común'},
    {'plazo': 'Inmediato', 'texto': 'Expulsar a los menores extranjeros no acompañados', 'prueba': 'Expulsión inmediata a sus países'},
    {'plazo': 'Inmediato', 'texto': 'Derogar las reformas laborales', 'prueba': 'Derogación inmediata y total'},
    {'plazo': 'Inmediato', 'texto': 'Cesar las subvenciones a colectivos LGTB y a la memoria histórica', 'prueba': 'Cese inmediato de cualquier tipo de subvención'},
    {'plazo': 'Inmediato', 'texto': 'Derogar las leyes de memoria', 'prueba': 'Derogación inmediata de las mal llamadas Leyes'},
    {'plazo': 'Urgente', 'texto': 'Plan de reindustrialización nacional', 'prueba': 'estableciendo urgentemente un plan'},
    {'plazo': 'A corto plazo', 'texto': 'Retirar todas las competencias a las autonomías', 'prueba': 'en el corto plazo, la retirada'},
    {'plazo': 'A largo plazo', 'texto': 'Refundar la Unión Europea en torno a la soberanía de las naciones', 'prueba': 'una refundación a largo plazo'},
]
ORDEN_PLAZOS = ['Inmediato', 'Urgente', 'A corto plazo', 'A largo plazo']
DEROGA = {
    'Derogaremos todas las Leyes que reconozcan': 'Leyes LGTBI y de género, incluida la Ley de Violencia de Género',
    'Derogación inmediata y total de las distintas Reformas Laborales': 'Reformas laborales del PP, el PSOE y Podemos',
    'Derogación inmediata de las mal llamadas Leyes': 'Leyes de Memoria',
    'Derogación del Real Decreto, alumbrado desde Bruselas': 'Real Decreto de zonas de bajas emisiones',
}


def unir(piezas):
    resultado = ''
    for pieza in piezas:
        pieza = pieza.strip()
        if re.search(r'[a-záéíóúñ]-$', resultado) and re.match(r'[a-záéíóúñ]', pieza):
            resultado = resultado[:-1] + pieza
        else:
            resultado = f'{resultado} {pieza}'.strip()
    return limpiar(resultado)


def filas(doc, numero):
    spans = [s for b in doc[numero - 1].get_text('dict')['blocks'] for linea in b.get('lines', [])
             for s in linea['spans'] if s['text'].strip()]
    spans = [s for s in spans if abs(s['size'] - 12.0) < 0.2]
    grupos = []
    for s in sorted(spans, key=lambda s: s['origin'][1]):
        if grupos and abs(s['origin'][1] - grupos[-1][0]) < 3:
            grupos[-1][1].append(s)
        else:
            grupos.append((s['origin'][1], [s]))
    for y, grupo in grupos:
        grupo.sort(key=lambda s: s['bbox'][0])
        texto, anterior = '', None
        for s in grupo:
            if anterior and s['bbox'][0] - anterior['bbox'][2] > 1 and not texto.endswith(' ') \
                    and not s['text'].startswith(' '):
                texto += ' '
            texto += s['text']
            anterior = s
        texto = limpiar(texto)
        if not texto:
            continue
        yield {'pagina': numero, 'y': y, 'texto': texto,
               'apartado': grupo[0]['font'] == 'Calibri-Bold' and grupo[0]['color'] == 0xC00000,
               'vineta': texto.startswith('●')}


def extraer(doc):
    apartados, puntos = [], []
    for numero in range(DESDE, PAGINAS + 1):
        for fila in filas(doc, numero):
            texto = fila['texto']
            if fila['apartado']:
                if texto in ROTULOS_FUERA:
                    continue
                apartados.append({'titulo': texto.rstrip('.'), 'pagina': numero})
                continue
            if fila['vineta']:
                puntos.append({'apartado': len(apartados), 'pagina': numero, 'piezas': [texto.lstrip('● ')]})
            elif puntos:
                puntos[-1]['piezas'].append(texto)
    return apartados, puntos


def frase_titulo(texto):
    texto = texto.strip().rstrip('.').strip()
    texto = texto[:1].upper() + texto[1:].lower() if texto.isupper() else texto[:1].upper() + texto[1:]
    for mal, bien in (('I+d+i', 'I+D+i'), ('Unión europea', 'Unión Europea'), ('del estado', 'del Estado')):
        texto = texto.replace(mal, bien)
    return texto


def construir(pdf):
    doc = fitz.open(pdf)
    assert len(doc) == PAGINAS, f'Esperadas {PAGINAS} páginas, hay {len(doc)}'
    apartados, puntos = extraer(doc)
    assert apartados and puntos
    bloques = [{'id': i, 'titulo': frase_titulo(a['titulo']), 'lema': '', 'cita': '', 'intro': '',
                'pagina': a['pagina']} for i, a in enumerate(apartados, 1)]
    secciones = [{'id': f'{i}.1', 'bloque': i, 'titulo': b['titulo'], 'tituloFrase': b['titulo'], 'intro': '',
                  'pagina': b['pagina'], 'subapartados': []} for i, b in enumerate(bloques, 1)]
    excepciones = {n: c for c, lista in EXCEPCIONES.items() for n in lista}
    medidas = []
    for n, p in enumerate(puntos, 1):
        completo = unir(p['piezas'])
        titulo, sigue = titulo_y_texto(completo)
        titulo = titulo.rstrip(' .:')
        if len(titulo) > 125:
            titulo = titulo[:122].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
            texto = completo
        else:
            texto = sigue
        i = p['apartado']
        categoria = excepciones.get(n) or CATEGORIAS[i]
        medidas.append({
            'n': n, 'bloque': i, 'seccion': f'{i}.1', 'subapartado': None, 'pagina': p['pagina'],
            'titulo': titulo, 'tituloFrase': titulo, 'texto': texto, 'oculta': False, 'categoria': categoria,
            'colectivos': coincidencias(completo, COLECTIVOS), 'palancas': coincidencias(completo, PALANCAS),
            'territorios': coincidencias(completo, TERRITORIOS), 'cifras': [], 'plazo': None, 'deroga': None,
            '_completo': completo,
        })

    def buscar(prueba):
        halladas = [m for m in medidas if prueba in m['_completo']]
        assert len(halladas) == 1, f'«{prueba}» está en {len(halladas)} medidas'
        return halladas[0]

    cifras, plazos = [], []
    for cifra in CIFRAS:
        m = buscar(cifra['contexto'])
        c = frase_con(m['_completo'], cifra['contexto'])
        if c not in m['cifras']:
            m['cifras'].append(c)
        cifras.append({**cifra, 'medida': m['n']})
    for prueba in CIFRAS_MEDIDA:
        m = buscar(prueba)
        c = frase_con(m['_completo'], prueba)
        if c not in m['cifras']:
            m['cifras'].append(c)
    for plazo in PLAZOS:
        m = buscar(plazo['prueba'])
        assert not m['plazo'], f"La medida {m['n']} tiene dos plazos"
        m['plazo'] = plazo['plazo']
        plazos.append({'plazo': plazo['plazo'], 'texto': plazo['texto'], 'medida': m['n']})
    for prueba, ley in DEROGA.items():
        m = buscar(prueba)
        assert 'derog' in m['_completo'].lower(), f"La medida {m['n']} no dice «derog»"
        m['deroga'] = ley
    for m in medidas:
        del m['_completo']

    return {
        'id': 'fe-jons', 'partido': PARTIDO, 'siglas': SIGLAS, 'color': COLOR, 'colorClaro': CLARO,
        'vacio': False, 'programa': 'Programa electoral general',
        'subtitulo': 'Programa de FE de las JONS para las elecciones generales de 2023',
        'elecciones': 'Elecciones generales · 23 de julio de 2023',
        'pdf': PDF_PUBLICO, 'fuentePdf': FUENTE, 'paginas': PAGINAS, 'fechaPdf': '2023-07-10',
        'unidadMedida': 'propuesta', 'unidadMedidas': 'propuestas',
        'observaciones': [
            'El PDF no numera ni titula sus propuestas: cada viñeta es una propuesta, numerada por orden de '
            'aparición, y su título es la primera frase.',
        ],
        'presentacion': {'titulo': 'Introducción', 'texto': presentacion(doc)},
        'cifras': cifras, 'plazos': plazos,
        'ordenPlazos': [p for p in ORDEN_PLAZOS if any(x['plazo'] == p for x in plazos)], 'verbos': [],
        'bloques': bloques, 'secciones': secciones, 'medidas': medidas,
    }


def presentacion(doc):
    piezas = [fila['texto'] for fila in filas(doc, 3)]
    piezas = [t for t in piezas if t not in ('PROGRAMA ELECCIONES 23J', 'INTRODUCCIÓN:')]
    return unir(piezas)


def main():
    args = sys.argv[1:]
    programa = construir(args[0])
    with open(args[1], 'w', encoding='utf-8', newline='\n') as salida:
        json.dump(programa, salida, ensure_ascii=False, indent=1)
        salida.write('\n')
    if '--depurar' in args:
        with open(args[args.index('--depurar') + 1], 'w', encoding='utf-8') as volcado:
            volcado.write(f"PRESENTACIÓN\n{programa['presentacion']['texto']}\n")
            for b in programa['bloques']:
                volcado.write(f"\n######## BLOQUE {b['id']} {b['titulo']}\n")
                for m in (m for m in programa['medidas'] if m['bloque'] == b['id']):
                    volcado.write(f"#{m['n']} p{m['pagina']} [{m['categoria']}] {m['titulo']}\n{m['texto']}\n")
    print(f"{len(programa['medidas'])} medidas, {len(programa['bloques'])} bloques")


if __name__ == '__main__':
    main()
