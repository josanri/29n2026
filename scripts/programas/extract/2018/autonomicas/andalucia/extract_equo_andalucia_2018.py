"""Extrae el programa electoral de Equo Verdes - Iniciativa Andalucía para las elecciones al Parlamento de Andalucía del 2 de diciembre de 2018 (178 páginas).

Maquetación del PDF (Microsoft Word, Calibri 12 pt, 178 páginas):
- Páginas 3-4: índice; páginas 5-9: visión estratégica y doce grandes líneas de acción.
- Páginas 10-174: cinco bloques temáticos divididos en 34 capítulos (`1.1.` a `5.7.`, titulares en `Calibri-Bold` 14 pt verde `#70ad47`).
- Cada capítulo tiene tres secciones: `A) LA SITUACIÓN`, `B) LÍNEAS DE ACTUACIÓN` y `C) MEDIDAS`.
- Solo se extraen las medidas numeradas (`1.`, `2.`, …) de los apartados `C) MEDIDAS`. El anexo final («La escuela que queremos», páginas 175-178) no se cuenta aparte.

Uso: python scripts/programas/extract_equo_andalucia_2018.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
from prog_lib import ejecutar, frase_titulo, unir

PRIMERA = 11
ULTIMA = 174
VERDES = {0x70ad47, 0x669933}


def normalizar_titulo_cap(texto):
    texto = re.sub(r'^\d+\.\d+\.?\s+', '', texto).strip()
    texto = re.sub(r'\s+', ' ', texto)
    if texto.isupper():
        texto = texto[0] + texto[1:].lower()
    texto = re.sub(r'(\.\s+)([a-záéíóúñ])', lambda m: m.group(1) + m.group(2).upper(), texto)
    reemplazos = [
        ('andalucía', 'Andalucía'),
        ('r.t.v.a.', 'RTVA'),
        ('cc.aa.', 'CC. AA.'),
        ('ccaa.', 'CC. AA.'),
        ('del 151', 'del artículo 151'),
    ]
    for a, b in reemplazos:
        texto = re.sub(re.escape(a), b, texto, flags=re.I)
    return texto.rstrip('.')


def parse(doc):
    bloques = []
    actual = None
    en_medidas = False
    ultimo_tit = None

    for pno in range(PRIMERA, min(ULTIMA, len(doc)) + 1):
        page = doc[pno - 1]
        lineas = []
        for b in page.get_text('dict')['blocks']:
            if b['type'] != 0:
                continue
            for l in b['lines']:
                spans = [s for s in l['spans'] if s['text'].strip()]
                if not spans:
                    continue
                x0, y0, x1, y1 = l['bbox']
                if y0 > 765:
                    continue
                texto = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').replace('\t', ' ').strip()
                if not texto:
                    continue
                sz = max(round(s['size'], 1) for s in spans)
                cols = {s['color'] for s in spans}
                fonts = {s['font'] for s in spans}
                lineas.append({
                    'x': x0, 'y': y0, 'texto': texto, 'sz': sz,
                    'es_bold': all('Bold' in s['font'] for s in spans),
                    'es_verde': bool(cols & VERDES),
                    'es_symbol': any('Symbol' in f for f in fonts),
                })

        lineas.sort(key=lambda it: (round(it['y'], 1), it['x']))

        for it in lineas:
            t = it['texto']
            # Portadilla de bloque temático (12 pt o 14 pt verde sin subcapítulo, p.ej. «2. ECOFEMINISMO»)
            if it['es_verde'] and re.match(r'^\d+\.\s+[A-ZÁÉÍÓÚÑ]', t):
                en_medidas = False
                ultimo_tit = None
                continue

            # Nuevo capítulo (14 pt verde «1.1. ...»)
            if it['sz'] >= 13.5 and it['es_verde'] and re.match(r'^\d+\.\d+\.?\s', t):
                actual = {'titulo': t, 'pagina': pno, 'medidas': []}
                bloques.append(actual)
                en_medidas = False
                ultimo_tit = (pno, it['y'])
                continue

            # Continuación de título de capítulo en la línea siguiente
            if (
                actual is not None
                and ultimo_tit is not None
                and ultimo_tit[0] == pno
                and it['y'] - ultimo_tit[1] < 25
                and it['sz'] >= 13.5
                and it['es_verde']
            ):
                actual['titulo'] += ' ' + t
                ultimo_tit = (pno, it['y'])
                continue
            ultimo_tit = None

            if actual is None:
                continue

            # Fin del programa (Anexo)
            if t.upper() == 'ANEXO':
                en_medidas = False
                continue

            # Cambio de sección A) / B) / C)
            if it['es_bold'] and (re.match(r'^C[\)\.]\s*MEDIDA', t, re.I) or re.match(r'^MEDIDAS\b', t, re.I)):
                en_medidas = True
                continue
            if it['es_bold'] and re.match(r'^[AB][\)\.]\s', t):
                en_medidas = False
                continue

            if not en_medidas:
                continue

            # Subtítulos temáticos en negrita dentro de C) MEDIDAS (sin numeración)
            if it['es_bold'] and not re.match(r'^\d{1,3}[\.\)]\s', t):
                continue

            # Medida numerada «1. ...»
            m_num = re.match(r'^(\d{1,3})[\.\)]\s*(.+)$', t)
            if m_num and it['x'] < 130:
                cuerpo = m_num.group(2).strip()
                actual['medidas'].append({'pagina': pno, 'piezas': [cuerpo]})
                continue

            # Continuación de la medida activa
            if actual['medidas']:
                if it['es_symbol'] or t.startswith(('•', '')):
                    limpio = t.lstrip('• \t').strip()
                    if limpio:
                        actual['medidas'][-1]['piezas'].append('— ' + limpio)
                else:
                    actual['medidas'][-1]['piezas'].append(t)

    apartados, puntos = [], []
    for b in bloques:
        elementos = [m for m in b['medidas'] if unir(m['piezas'])]
        if not elementos:
            continue
        apartados.append({'titulo': normalizar_titulo_cap(b['titulo']), 'pagina': b['pagina']})
        for m in elementos:
            completo = unir(m['piezas'])
            completo = re.sub(r'\s+([.,;:])', r'\1', completo)
            titulo = frase_titulo(completo)
            puntos.append({
                'apartado': len(apartados),
                'pagina': m['pagina'],
                'titulo': titulo,
                'texto': completo,
            })
    return apartados, puntos


CFG = {
    'id': 'equo-iniciativa',
    'partido': 'Equo Verdes - Iniciativa Andalucía',
    'siglas': 'Equo-Iniciativa',
    'comunidad': 'Andalucía',
    'color': '#669933',
    'claro': '#d4e8be',
    'programa': 'Programa electoral Equo Verdes - Iniciativa Andalucía 2018',
    'subtitulo': 'Programa electoral de la coalición Equo Verdes - Iniciativa Andalucía para las elecciones al Parlamento de Andalucía del 2 de diciembre de 2018',
    'elecciones': 'Elecciones al Parlamento de Andalucía · 2 de diciembre de 2018',
    'pdf': '/programas/equo-verdes-iniciativa-programa-andalucia-2018.pdf',
    'paginas': 178,
    'fecha': '2018-10-26',
    'fuente': 'https://andalucia.verdesequo.es/wp-content/uploads/programa-completo-web.pdf',
    'unidad': 'medida',
    'presentacion': '',
    'presentacion_titulo': 'Visión estratégica',
    'observaciones': [
        'El programa se estructura en cinco bloques temáticos con 34 capítulos; cada capítulo contiene «A) La situación», «B) Líneas de actuación» y «C) Medidas».',
        'Cada capítulo es un bloque y cada punto numerado dentro de «C) Medidas» cuenta como una medida. El diagnóstico, las líneas de actuación, las doce líneas iniciales y el anexo final no se cuentan como medidas.',
    ],
    'categorias': {
        1: 'empleo',            # 1.1 Trabajo para todas y todos
        2: 'innovacion',        # 1.2 Nuevo modelo económico
        3: 'energia',           # 1.3 Energía renovable 100%
        4: 'innovacion',        # 1.4 Investigación y desarrollo
        5: 'administracion',    # 1.5 Por banca pública andaluza
        6: 'fiscalidad',        # 1.6 Justicia fiscal y fiscalidad verde
        7: 'vivienda',          # 1.7 Modelo de ciudad y municipio: urbanismo
        8: 'infraestructuras',  # 1.8 Nueva cultura del agua
        9: 'energia',           # 1.9 Defensa del patrimonio natural y la biodiversidad
        10: 'infraestructuras', # 1.10 Infraestructura y movilidad
        11: 'social',           # 2.1 Economía feminista
        12: 'seguridad',        # 2.2 Prevención integral de la violencia de género
        13: 'social',           # 2.3 Esclavitud sexual, prostitución y vientres de alquiler
        14: 'educacion',        # 3.1 Educación
        15: 'sanidad',          # 3.2 Salud pública
        16: 'social',           # 3.3 Pensiones. Dependencia. Personas mayores
        17: 'vivienda',         # 3.4 Derecho a la vivienda
        18: 'social',           # 3.5 Derecho a la Renta Básica Universal
        19: 'social',           # 3.6 Derechos para la justicia social y la igualdad de oportunidades
        20: 'inmigracion',      # 3.7 Derechos sin fronteras ni barreras
        21: 'rural',            # 3.8 Derechos de los animales
        22: 'social',           # 4.1 Juventud
        23: 'identidad',        # 4.2 Cultura y patrimonio cultural
        24: 'innovacion',       # 4.3 Sociedad de la información y el conocimiento
        25: 'democracia',       # 4.4 Una RTVA de calidad
        26: 'identidad',        # 4.5 Deporte para todas y para todos
        27: 'exterior',         # 4.6 Paz, solidaridad internacional y cooperación al desarrollo
        28: 'democracia',       # 5.1 Una democracia de abajo a arriba
        29: 'administracion',   # 5.2 Transparencia y limpieza en la administración
        30: 'justicia',         # 5.3 Justicia
        31: 'democracia',       # 5.4 Laicidad y recuperación de los bienes públicos
        32: 'territorio',       # 5.5 Andalucía como la que más: mismo nivel competencial
        33: 'territorio',       # 5.6 Nueva financiación autonómica y local
        34: 'territorio',       # 5.7 Por un modelo federal
    },
    'retoques_titulos': {},
    'excepciones': {},
    'cifras': [
        {'valor': '1.000 €', 'unidad': 'Salario Mínimo Interprofesional',
         'texto': 'subir el Salario Mínimo Interprofesional hasta los 1.000 euros para aproximarlo al 60 % del salario medio neto',
         'contexto': 'Subida del Salario Mínimo Interprofesional (SMI) hasta los 1.000 euros'},
        {'valor': '70 %', 'unidad': 'electricidad renovable en 2030',
         'texto': 'alcanzar el 70 % de consumo de energía eléctrica de origen renovable en 2030',
         'contexto': 'en 2030 el 70% del consumo de energía el'},
        {'valor': '58 %', 'unidad': 'depuración de aguas pendiente',
         'texto': 'ejecutar el 58 % de actuaciones autonómicas pendientes de depuración de aguas residuales antes de 2020',
         'contexto': 'el 58% de actuaciones autonómicas pendientes vinculadas a la depuración'},
        {'valor': '10 %', 'unidad': 'superficie marina protegida',
         'texto': 'completar la Red Natura 2000 marina hasta al menos el 10 % de la superficie marina antes de 2020',
         'contexto': 'alcanzar al menos el 10% de la superficie de nuestros mares antes de 2020'},
        {'valor': '7,5 % PIB', 'unidad': 'financiación sanitaria',
         'texto': 'financiación básica del Servicio Sanitario Público Andaluz del 7 % del PIB y objetivo del 7,5 %',
         'contexto': 'Servicio Sanitario Público Andaluz (SSPA) con el 7% del PIB. Se propone alcanzar una inversión del 7,5%'},
        {'valor': '65 años', 'unidad': 'jubilación ordinaria',
         'texto': 'restablecer la edad de jubilación ordinaria a los 65 años',
         'contexto': 'Restablecer la Jubilación Ordinaria a los 65 años'},
        {'valor': '+500 millones €', 'unidad': 'Ley de Dependencia',
         'texto': 'incrementar en 500 millones de euros la financiación de la Ley de Dependencia',
         'contexto': 'Financiación de la ley de Dependencia 500 millones más'},
        {'valor': '16 años', 'unidad': 'edad de voto',
         'texto': 'reconocer el derecho al voto a los 16 años',
         'contexto': 'Derecho al voto a los 16 años'},
        {'valor': '0,7 %', 'unidad': 'cooperación internacional',
         'texto': 'destinar el 0,7 % del presupuesto de la Junta a cooperación internacional al desarrollo de 2019 a 2022',
         'contexto': 'destinar el 0,7% del presupuesto de la Junta de Andalucía a la cooperación internacional'},
        {'valor': '21,6 jueces', 'unidad': 'por 100.000 habitantes',
         'texto': 'acercar el sistema judicial a la media europea de 21,6 jueces por cada 100.000 habitantes',
         'contexto': '21,6 jueces por 100.000 habitantes'},
    ],
    'plazos': [
        {'prueba': 'el 58% de actuaciones autonómicas pendientes vinculadas a la depuración',
         'plazo': '2020', 'texto': 'Ejecutar el 58 % de actuaciones pendientes de depuración de aguas'},
        {'prueba': 'alcanzar al menos el 10% de la superficie de nuestros mares antes de 2020',
         'plazo': 'Antes de 2020', 'texto': 'Completar la Red Natura 2000 marina hasta al menos el 10 %'},
        {'prueba': 'Sistema de Depósito, Devolución y Retorno (SDDR) para envases de bebidas antes de 2021',
         'plazo': 'Antes de 2021', 'texto': 'Implantación del sistema SDDR para envases de bebidas'},
        {'prueba': 'destinar el 0,7% del presupuesto de la Junta de Andalucía a la cooperación internacional',
         'plazo': '2019-2022', 'texto': 'Alcanzar progresivamente el 0,7 % del presupuesto en cooperación internacional'},
        {'prueba': 'en 2030 el 70% del consumo de energía el',
         'plazo': '2030', 'texto': 'Alcanzar el 70 % de consumo eléctrico de origen renovable'},
    ],
    'orden_plazos': ['2020', 'Antes de 2020', 'Antes de 2021', '2019-2022', '2030'],
    'deroga': {
        'Derogación de las reformas laborales de 2010 y 2012': 'Reformas laborales de 2010 y 2012',
        'Derogación de la Ley de Unidad de Mercado': 'Ley de Unidad de Mercado',
        'Derogación de la ley de reforma local': 'Ley de reforma local',
    },
}

NOTA = (
    'El texto se extrae del PDF del programa electoral de Equo Verdes - Iniciativa Andalucía ({pdf}). '
    'Cada uno de los 34 capítulos temáticos es un bloque y cada medida numerada dentro de «C) Medidas» cuenta como una medida ({n} en total); '
    'el título es su primera frase. Los apartados de diagnóstico («A) La situación»), líneas de actuación («B)»), la introducción y el anexo final no se cuentan. '
    'La categoría es la del capítulo. Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. '
    'El número de página es el del PDF.'
)

if __name__ == '__main__':
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA.replace('{pdf}', CFG['pdf']).replace('{n}', str(len(datos['medidas'])))
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
