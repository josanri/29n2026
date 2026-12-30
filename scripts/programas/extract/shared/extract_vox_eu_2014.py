"""Extrae el programa de VOX para las elecciones al Parlamento Europeo de 2014 (18 páginas).

Maquetación del PDF:
- Páginas 1–5: «Preámbulo», «NUESTRA VISIÓN DE LA UE» e «IMPORTANCIA DE LAS ELECCIONES EUROPEAS».
- Páginas 5–18: 6 bloques principales en `Arial-ItalicMT` 14 pt mayúsculas («CREAR UNA VERDADERA UNIÓN
  ECONÓMICA Y MONETARIA» a «TRABAJAR POR UNA UNIÓN EUROPEA MÁS EFICIENTE, DEMOCRÁTICA Y FUERTE») con
  23 apartados temáticos en `TimesNewRomanPS-BoldMT` 12 pt o encabezados acabados en dos puntos.

Uso: python scripts/programas/extract_vox_eu_2014.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
from prog_lib import ejecutar, limpiar, unir

TOTAL = 23

SUBAPARTADOS_BLOQUE = {
    'Lucha contra la criminalidad dentro del marco del Estado de Derecho:',
    'Gestión responsable de los flujos inmigratorios y de la política de asilo:',
    'Fortalecimiento de los vínculos políticos y económicos con los países vecinos de la UE:',
    'Refuerzo de las asociaciones políticas con terceros países y regiones:',
    'Apoyo del proceso de paz de Oriente Próximo y de la estabilidad de la región:',
    'Una política de cooperación al desarrollo coherente:',
    'Una política de seguridad y defensa creíble:',
    'Continuar los esfuerzos para un presupuesto de la Unión más flexible:',
    'Apoyar el trabajo del Grupo de alto nivel sobre los recursos propios de la UE:',
    'Garantizar que los Estados Miembros cumplen con sus obligaciones financieras hacia la Unión:',
    'Una UE más eficiente:',
    'Una UE más democrática:',
    'Una UE más fuerte:',
}


def lineas_pdf(doc):
    for numero, page in enumerate(doc, 1):
        for b in page.get_text('dict')['blocks']:
            for l in b.get('lines', []):
                sp = sorted(l['spans'], key=lambda s: s['bbox'][0])
                t = limpiar(''.join(s['text'] for s in sp))
                if not t:
                    continue
                yield numero, sp[0]['font'], round(sp[0]['size'], 1), t


def presentacion(doc):
    piezas = []
    for numero, fn, sz, t in lineas_pdf(doc):
        if t == 'NUESTROS OBJETIVOS Y PRIORIDADES':
            break
        if fn == 'Arial-BoldMT' or t in ('Preámbulo', 'NUESTRA VISIÓN DE LA UE', 'IMPORTANCIA DE LAS ELECCIONES EUROPEAS'):
            continue
        piezas.append(t)
    return unir(piezas)


def parse(doc):
    apartados = []
    puntos = []
    en_cuerpo = False
    en_bloque_tit = False
    en_sub_tit = False
    actual = None
    intro_bloque = []

    def cerrar_actual():
        nonlocal actual
        if actual is not None and actual['piezas']:
            puntos.append({
                'apartado': actual['apartado'],
                'pagina': actual['pagina'],
                'titulo': actual['titulo'],
                'texto': unir(actual['piezas']),
            })
        actual = None

    # Pre-juntar líneas que se parten en dos en los encabezados
    filas = list(lineas_pdf(doc))
    i = 0
    while i < len(filas):
        numero, fn, sz, t = filas[i]
        if t == 'NUESTROS OBJETIVOS Y PRIORIDADES':
            en_cuerpo = True
            i += 1
            continue
        if not en_cuerpo:
            i += 1
            continue

        if fn == 'Arial-ItalicMT' and sz == 14.0:
            cerrar_actual()
            tit_partes = [t]
            j = i + 1
            while j < len(filas) and filas[j][1] == 'Arial-ItalicMT' and filas[j][2] == 14.0:
                tit_partes.append(filas[j][3])
                j += 1
            titulo_b = unir(tit_partes)
            apartados.append({'titulo': titulo_b, 'pagina': numero, 'intro': ''})
            intro_bloque = []
            # Bloque 1 («CREAR UNA VERDADERA UNIÓN ECONÓMICA Y MONETARIA») es un único apartado continuo
            if titulo_b.startswith('CREAR UNA VERDADERA'):
                actual = {'apartado': len(apartados), 'pagina': numero, 'titulo': 'Unión económica, bancaria y lucha contra el fraude fiscal', 'piezas': []}
            i = j
            continue

        # Detectar subapartados de 1 o 2 líneas (ej. «Garantizar que los Estados...»)
        candidato = t
        j = i + 1
        if j < len(filas) and filas[j][1] == fn and filas[j][2] == sz and f'{t} {filas[j][3]}' in SUBAPARTADOS_BLOQUE:
            candidato = f'{t} {filas[j][3]}'
            step = 2
        else:
            step = 1

        is_num_sub = fn == 'TimesNewRomanPS-BoldMT' and sz == 12.0 and re.match(r'^\d+\.\s+.+', candidato)
        is_named_sub = candidato in SUBAPARTADOS_BLOQUE

        if is_num_sub or is_named_sub:
            cerrar_actual()
            if intro_bloque and not apartados[-1]['intro']:
                apartados[-1]['intro'] = unir(intro_bloque)
                intro_bloque = []
            tit_limpio = re.sub(r'^\d+\.\s*', '', candidato).rstrip(':')
            actual = {'apartado': len(apartados), 'pagina': numero, 'titulo': tit_limpio, 'piezas': []}
            i += step
            continue

        if actual is not None:
            actual['piezas'].append(t)
        else:
            intro_bloque.append(t)
        i += 1

    cerrar_actual()
    return apartados, puntos


CFG = {
    'id': 'vox',
    'partido': 'VOX',
    'siglas': 'VOX',
    'color': '#63be21',
    'claro': '#d2efbe',
    'programa': 'Programa Electoral para las Elecciones Europeas',
    'subtitulo': 'Programa electoral de VOX para las elecciones al Parlamento Europeo del 25 de mayo de 2014',
    'elecciones': 'Elecciones al Parlamento Europeo · 25 de mayo de 2014',
    'pdf': '/programas/vox-europeas-2014.pdf',
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/parlamento_europeo/2014/vox_europeas2014.pdf',
    'fuenteNoOficial': True,
    'paginas': 18,
    'fecha': '2014-05-01',
    'total': TOTAL,
    'unidad': 'apartado',
    'presentacion': presentacion,
    'presentacion_titulo': 'Preámbulo',
    'observaciones': [
        'Copia conservada en el archivo electoral de la Generalitat Valenciana (Argos).',
        'Recoge los 23 apartados temáticos agrupados en los 6 bloques de objetivos y prioridades (páginas 5 a 18 del PDF).',
    ],
    'notaMetodo': (
        'El texto se extrae de la copia conservada en el archivo electoral de la Generalitat Valenciana (Argos, {pdf}): '
        '{n} apartados temáticos en los 6 bloques programáticos. La categoría principal es una asignación editorial. '
        'Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación.'
    ),
    'categorias': {
        1: 'fiscalidad',
        2: 'innovacion',
        3: 'justicia',
        4: 'exterior',
        5: 'administracion',
        6: 'democracia',
    },
    'excepciones': {
        'empleo': [6],
        'administracion': [7],
        'energia': [8],
        'rural': [9],
        'territorio': [10],
        'inmigracion': [12],
        'defensa': [17],
    },
    'cifras': [
        {
            'valor': '3 %',
            'unidad': 'del PIB en I+D como objetivo para los Estados miembros',
            'texto': 'Inversión en I+D y gestión de Horizonte 2020 (70.200 M€) y Conectar Europa (50.000 M€)',
            'contexto': 'invertir un minimo el 3 % del PIB',
        },
        {
            'valor': '20 %',
            'unidad': 'peso mínimo del sector manufacturero en el PIB de la UE',
            'texto': 'Objetivo de política industrial y creación de empresas en tres días',
            'contexto': 'represente al menos el 20 % del PIB',
        },
        {
            'valor': '20 %',
            'unidad': 'de ahorro en costes administrativos mediante Administración electrónica',
            'texto': 'Digitalización del sector público y control del gasto',
            'contexto': 'recortar costes administrativos en un 20 %',
        },
        {
            'valor': '0,7 %',
            'unidad': 'del PIB hacia el que debe tender la ayuda al desarrollo',
            'texto': 'Cooperación al desarrollo sujeta a buen gobierno y derechos humanos',
            'contexto': 'hasta el 0,7 % de su PIB',
        },
    ],
    'plazos': [
        {
            'plazo': '3 días',
            'texto': 'Objetivo de creación de una nueva empresa en tres días (Small Business Act)',
            'prueba': 'creación de una nueva empresa en tres días',
        },
    ],
    'orden_plazos': ['3 días'],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
