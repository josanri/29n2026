"""Extrae el programa completo de Más Madrid para las elecciones a la Asamblea de Madrid del 28 de mayo de 2023 (365 páginas).

Maquetación del PDF (WorkSans y GT Super Display):
- Páginas 2-3: índice. Páginas 4-5: introducción. Las propuestas ocupan las páginas 6-351 (impresas 3-348).
- Memoria económica (páginas 352-365): tablas y texto sin medidas numeradas; no se cuenta.
- Capítulo: línea de `GTSuperDisplay` 36 pt (a veces en varias líneas). Hay 41 capítulos y cada uno es un bloque.
- Medida: número con guion («12.-», «259-») en x = 70 o 71; el título, si lo hay, va a su derecha en `WorkSans-Medium` 14 pt
  y puede seguir en la línea siguiente. El cuerpo va en x = 128 (`WorkSans-Regular` 12 pt).
- Los apartados sin título propio (parte de Sanidad) empiezan con el número solo y el cuerpo debajo.
- Subtítulos (18 pt o 14 pt Medium en x = 71) cierran la medida anterior; el texto de 12 pt en x = 71 detrás de un número es cuerpo (sin sangría en unas pocas medidas).
- Las subpropuestas empiezan con una flecha ↗ en el PDF; aquí se escriben como «•» para no poner una flecha en el texto de la interfaz.
- Cabecera (y < 60 o x < 60) y pie (y > 780) se omiten.

Uso: python scripts/programas/extract_mm_madrid_completo_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

from prog_lib import ejecutar, titulo_y_texto, unir

ULTIMA = 351

CAPITULOS = [
    ('Hacer de la sanidad pública algo grande de nuevo', 'sanidad'),
    ('Cuidar la salud mental para vivir mejor', 'sanidad'),
    ('Unas políticas de salud para vivir mejor', 'sanidad'),
    ('Una sanidad que innova, investiga y lidera', 'sanidad'),
    ('Feminismos', 'social'),
    ('LGTBI+', 'social'),
    ('Transición energética', 'energia'),
    ('Biodiversidad y espacios naturales', 'energia'),
    ('Ordenación del territorio y urbanismo', 'vivienda'),
    ('Economía circular', 'energia'),
    ('Agua y contaminación', 'energia'),
    ('Agricultura, alimentación y medio rural', 'rural'),
    ('Movilidad', 'infraestructuras'),
    ('Protección animal', 'energia'),
    ('Industria y servicios', 'empleo'),
    ('Autónomas, autónomos y emprendimiento', 'empleo'),
    ('Economía social', 'empleo'),
    ('Formación y empleo', 'empleo'),
    ('Consumo, comercio y turismo', 'empleo'),
    ('Ciencia e innovación', 'innovacion'),
    ('Una Comunidad que tiene la educación como motor', 'educacion'),
    ('Vivienda', 'vivienda'),
    ('Cultura', 'identidad'),
    ('Deporte y vida saludable', 'sanidad'),
    ('Infancia y familia', 'social'),
    ('Juventud', 'social'),
    ('Mayores', 'social'),
    ('Convivencia intercultural, lucha contra el racismo y la xenofobia', 'social'),
    ('Servicios sociales', 'social'),
    ('Discapacidad y diversidad funcional', 'social'),
    ('Tercer sector', 'social'),
    ('Solidaridad internacional y cooperación al desarrollo', 'exterior'),
    ('Instituciones transparentes, democráticas y participativas', 'democracia'),
    ('Digitalización', 'innovacion'),
    ('Memoria democrática', 'democracia'),
    ('Telemadrid', 'democracia'),
    ('Justicia', 'democracia'),
    ('Estatuto de Autonomía', 'democracia'),
    ('Administración Pública', 'administracion'),
    ('Administración local', 'administracion'),
    ('Seguridad y emergencias', 'administracion'),
]

NUMERO = re.compile(r'^(\d{1,4})\s*\.?\s*-\s*(.*)$')


def lineas_de(pagina):
    """Líneas útiles de la página: (y, x, texto, tamaño, fuente_medium_sola)."""
    resultado = []
    for b in pagina.get_text('dict')['blocks']:
        if b['type'] != 0:
            continue
        for linea in b['lines']:
            spans = [s for s in linea['spans'] if s['text'].strip()]
            if not spans:
                continue
            x, y, _, _ = linea['bbox']
            if y < 60 or y > 780 or x < 60:
                continue
            texto = ''.join(s['text'] for s in linea['spans']).replace('\xa0', ' ').replace('\t', ' ').replace('↗', '•').strip()
            if not texto:
                continue
            resultado.append({
                'y': y, 'x': x, 'texto': texto, 'tam': round(spans[0]['size']),
                'medium': all('Medium' in s['font'] and round(s['size']) == 14 for s in spans),
                'spans': spans,
            })
    resultado.sort(key=lambda v: (round(v['y']), v['x']))
    return resultado


def parse(doc):
    apartados = []
    puntos = []
    actual = None  # medida abierta
    cuerpo_iniciado = False
    capitulo = 0
    siguiente = 0
    for pno in range(6, ULTIMA + 1):
        lineas = lineas_de(doc[pno - 1])
        # Capítulos que empiezan en esta página: líneas de 36 pt consecutivas.
        titulos = []
        for v in lineas:
            if v['tam'] == 36 and 'GTSuper' in v['spans'][0]['font']:
                if titulos and v['y'] - titulos[-1]['ultima'] < 45:
                    titulos[-1]['texto'] += ' ' + v['texto']
                    titulos[-1]['ultima'] = v['y']
                else:
                    titulos.append({'y': v['y'], 'ultima': v['y'], 'texto': v['texto']})
        for v in lineas:
            if titulos and v['y'] >= titulos[0]['y']:
                t = titulos.pop(0)
                assert siguiente < len(CAPITULOS), f'Capítulo de más en la página {pno}: {t["texto"]}'
                capitulo = siguiente + 1
                siguiente += 1
                apartados.append({'titulo': CAPITULOS[siguiente - 1][0], 'pagina': pno})
                actual = None
            if v['tam'] == 36 and 'GTSuper' in v['spans'][0]['font']:
                continue
            m = NUMERO.match(v['texto'])
            if m and v['x'] < 100 and capitulo:
                actual = {'apartado': capitulo, 'pagina': pno, 'titulo': [], 'cuerpo': []}
                puntos.append(actual)
                cuerpo_iniciado = False
                if m.group(2):
                    actual['titulo'].append(m.group(2))
                continue
            if actual is None:
                continue
            if v['x'] < 100 and v['tam'] != 12:
                actual = None  # subtítulo
                continue
            if v['medium'] and not cuerpo_iniciado:
                actual['titulo'].append(v['texto'])
            else:
                cuerpo_iniciado = True
                actual['cuerpo'].append(v['texto'])
    assert siguiente == len(CAPITULOS), f'Se esperaban {len(CAPITULOS)} capítulos, hay {siguiente}'
    resultado = []
    for p in puntos:
        cuerpo = unir(p['cuerpo'])
        titulo = unir(p['titulo'])
        if not cuerpo:
            if titulo:  # medida de una sola línea: el número va seguido de todo el texto
                resultado.append({'apartado': p['apartado'], 'pagina': p['pagina'], 'piezas': p['titulo']})
            continue
        if titulo:
            resultado.append({'apartado': p['apartado'], 'pagina': p['pagina'], 'titulo': titulo, 'texto': cuerpo})
        else:
            # Sin título propio: el título es la primera frase anterior a la primera subpropuesta (viñeta).
            marcas = [i for i, linea in enumerate(p['cuerpo']) if linea.startswith('•')]
            if marcas and marcas[0] > 0:
                titulo, resto = titulo_y_texto(unir(p['cuerpo'][:marcas[0]]))
                texto = f'{resto} {unir(p["cuerpo"][marcas[0]:])}'.strip()
                resultado.append({'apartado': p['apartado'], 'pagina': p['pagina'], 'titulo': titulo.rstrip(' .:'), 'texto': texto})
            else:
                resultado.append({'apartado': p['apartado'], 'pagina': p['pagina'], 'piezas': p['cuerpo']})
    return apartados, resultado


CFG = {
    'id': 'mas-madrid',
    'partido': 'Más Madrid',
    'siglas': 'Más Madrid',
    'comunidad': 'Comunidad de Madrid',
    'color': '#0cb27d',
    'claro': '#c2ebdd',
    'programa': 'Programa electoral 2023 – Para vivir mejor',
    'subtitulo': 'Programa completo de Más Madrid para las elecciones a la Asamblea de Madrid del 28 de mayo de 2023',
    'elecciones': 'Elecciones a la Asamblea de Madrid · 28 de mayo de 2023',
    'pdf': '/programas/mas-madrid-programa-madrid-2023.pdf',
    'paginas': 365,
    'fuente': 'https://programa.masmadrid.org/pdf/Comunidad%20de%20Madrid/Programa%20M%C3%A1s%20Madrid%20-%20CM%202023.pdf',
    'unidad': 'medida',
    'presentacion': '',
    'presentacion_titulo': 'Introducción',
    'observaciones': [
        'Programa completo de Más Madrid para el 28M de 2023 (365 páginas, 41 capítulos). Sustituye en la ficha al resumen en lectura fácil.',
        'Cada capítulo es un bloque y cada punto numerado cuenta como una medida. Las introducciones, los subtítulos y la memoria económica (páginas 352-365) no se cuentan.',
    ],
    'categorias': {i: categoria for i, (_, categoria) in enumerate(CAPITULOS, 1)},
    'excepciones': {},
    'cifras': [
        {'valor': '6.100 millones €', 'unidad': 'plan sanitario en cuatro años',
         'texto': 'plan de recuperación de la sanidad dotado con 6.100 millones de euros en cuatro años',
         'contexto': '6.100 millones de euros en cuatro años'},
        {'valor': '20 %', 'unidad': 'del presupuesto sanitario',
         'texto': 'destinar al menos un 20 % del presupuesto sanitario a la Atención Primaria',
         'contexto': 'un 20% del presupuesto sanitario a Atención Primaria'},
        {'valor': '100 millones €', 'unidad': 'bolsa de retorno de profesionales',
         'texto': 'bolsa de retorno de profesionales sanitarios dotada con 100 millones de euros',
         'contexto': 'dotada con 100 millones de euros'},
        {'valor': '10.000', 'unidad': 'viviendas compradas',
         'texto': 'comprar 10.000 viviendas para aumentar el parque público de vivienda',
         'contexto': 'realizará la compra de 10.000 viviendas'},
        {'valor': '40.000', 'unidad': 'nuevas plazas públicas en cuatro cursos',
         'texto': 'crear 40.000 nuevas plazas públicas en cuatro cursos escolares',
         'contexto': '40.000 nuevas plazas en cuatro cursos escolares'},
        {'valor': '18.000 €', 'unidad': 'renta máxima para reembolsar copagos',
         'texto': 'reembolsar los copagos farmacéuticos y no farmacéuticos a rentas inferiores a 18.000 euros brutos anuales',
         'contexto': 'inferiores a 18.000 euros brutos anuales'},
        {'valor': '80', 'unidad': 'trenes nuevos para Metro de Madrid',
         'texto': 'compra inmediata de ochenta trenes para Metro de Madrid',
         'contexto': 'compra inmediata de ochenta trenes'},
    ],
    'plazos': [
        {'prueba': 'Reduciremos las listas de espera un 40% antes de que acabe 2023',
         'plazo': '2023', 'texto': 'Reducir un 40 % las listas de espera'},
        {'prueba': 'se elaborará durante el primer año de legislatura',
         'plazo': 'Primer año', 'texto': 'Indicador compuesto para dimensionar los cupos de Atención Primaria'},
        {'prueba': 'iniciativa legislativa específica en el primer año de legislatura',
         'plazo': 'Primer año', 'texto': 'Iniciativa legislativa de salud mental en el primer año'},
        {'prueba': 'eliminarla por completo en 2027',
         'plazo': '2027', 'texto': 'Eliminar por completo la incineración de residuos'},
        {'prueba': 'en 2027 todas las masas de agua cumplan los objetivos de buen estado',
         'plazo': '2027', 'texto': 'Buen estado de todas las masas de agua de la región'},
        {'prueba': 'reducción de emisiones del 55% para 2030 comparado con 1990',
         'plazo': '2030', 'texto': 'Reducir un 55 % las emisiones respecto a 1990'},
    ],
    'orden_plazos': ['2023', 'Primer año', '2027', '2030'],
    'deroga': {},
}

NOTA = (
    'El texto se extrae del PDF del programa completo de Más Madrid para el 28M de 2023 ({pdf}). '
    'Cada uno de los 41 capítulos es un bloque y cada punto numerado cuenta como una medida ({n} en total); '
    'el título es el del propio punto o, si no lo tiene, su primera frase. La introducción, los subtítulos y la memoria económica no se cuentan. '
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
