"""Extrae el programa autonómico del PP de La Rioja para las elecciones del 28 de mayo de 2023 (172 páginas).

Maquetación del PDF (Sohne-Leicht 11 pt a dos columnas, 172 páginas):
- Páginas 13-19: resumen «12 buenas medidas para una tierra de oportunidades» (no se extrae para evitar duplicados).
- Páginas 21-171: 14 capítulos temáticos, cada uno abierto por un titular blanco de 48 pt (`Sohne-Halbfett`).
- Dentro de cada capítulo: texto introductorio en azul de 18 pt, epígrafes en `AkzidenzGroteskBQ-Cnd` 15 pt y propuestas con viñeta «•» en `Sohne-Leicht` 11 pt (algunas con subviñetas «-»).
- Páginas con citas destacadas en blanco de 24 pt y números de página en el margen exterior (x < 45 o x > 505) se omiten.

Uso: python scripts/programas/extract_pp_larioja_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

PRIMERA = 21
ULTIMA = 171


def limpiar_titulo_capitulo(texto):
    texto = re.sub(r'^\d+\s+', '', texto).strip()
    texto = re.sub(r'\s+', ' ', texto)
    texto = texto.replace('ciencia-tecnologia- innovación', 'ciencia-tecnología-innovación')
    texto = texto.replace('ciencia-tecnologia-innovación', 'ciencia-tecnología-innovación')
    texto = texto.replace('sociales, y cuidado', 'sociales y cuidado')
    return texto


def extraer_lineas_columna(page):
    """Devuelve líneas agrupadas por columna (0 izq, 1 der) y fusionadas si comparten la misma y."""
    col_lines = {0: [], 1: []}
    for b in page.get_text('dict')['blocks']:
        if b['type'] != 0:
            continue
        for l in b['lines']:
            spans = [s for s in l['spans'] if s['text'].strip()]
            if not spans:
                continue
            texto = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').replace('\t', ' ').strip()
            if not texto:
                continue
            x0, y0, x1, y1 = l['bbox']
            max_sz = max(s['size'] for s in spans)
            colors = {s['color'] for s in spans}
            fonts = {s['font'] for s in spans}
            # Omitir texto decorativo gigante y citas en blanco
            if max_sz >= 100:
                continue
            if 0xffffff in colors and max_sz < 40:
                continue
            # Omitir números de página en márgenes exteriores
            if (x0 < 45 or x0 > 505) and texto.isdigit():
                continue
            col = 0 if x0 < 270 else 1
            col_lines[col].append({
                'x': x0, 'y': y0, 'texto': texto, 'max_sz': max_sz,
                'es_akz': any('Akzidenz' in f for f in fonts),
                'es_blanco': 0xffffff in colors,
            })

    # Fusionar líneas en la misma columna con la misma y (p.ej. guion «-» y su texto)
    resultado = []
    for col in (0, 1):
        items = sorted(col_lines[col], key=lambda it: (round(it['y'], 1), it['x']))
        merged = []
        for it in items:
            if merged and abs(merged[-1]['y'] - it['y']) < 3.0 and not it['es_akz'] and not merged[-1]['es_akz']:
                merged[-1]['texto'] = merged[-1]['texto'] + ' ' + it['texto']
                merged[-1]['x'] = min(merged[-1]['x'], it['x'])
            else:
                merged.append(dict(it, col=col))
        resultado.extend(merged)
    return resultado


def parse(doc):
    bloques = []
    actual = None
    en_vineta = False

    for pno in range(PRIMERA, min(ULTIMA, len(doc)) + 1):
        page = doc[pno - 1]
        # Detectar portada de capítulo (48 pt blanco)
        titulo_48 = []
        for b in page.get_text('dict')['blocks']:
            if b['type'] != 0:
                continue
            for l in b['lines']:
                spans = [s for s in l['spans'] if s['text'].strip()]
                if not spans:
                    continue
                max_sz = max(s['size'] for s in spans)
                colors = {s['color'] for s in spans}
                if 40 <= max_sz < 100 and 0xffffff in colors:
                    t = ''.join(s['text'] for s in l['spans']).strip()
                    if t:
                        titulo_48.append((l['bbox'][1], t))
        if titulo_48:
            titulo_48.sort()
            titulo = limpiar_titulo_capitulo(' '.join(t for _, t in titulo_48))
            actual = {'titulo': titulo, 'pagina': pno, 'vinetas': []}
            bloques.append(actual)
            en_vineta = False
            continue

        if actual is None:
            continue

        # Márgenes de columna según paridad de página (pares tienen margen izq 70.9 / der 301.9; impares 56.7 / 287.7)
        margen = {0: 70.9 if pno % 2 == 0 else 56.7, 1: 301.9 if pno % 2 == 0 else 287.7}

        for it in extraer_lineas_columna(page):
            if it['es_blanco']:
                continue
            texto = it['texto']
            # Intro de capítulo (18 pt azul) o epígrafes (Akzidenz 15 pt)
            if it['max_sz'] >= 16.5 or it['es_akz']:
                en_vineta = False
                continue

            if texto.startswith('•'):
                cuerpo = texto.lstrip('•').strip()
                # Si es una viñeta errata que continúa en minúscula la frase anterior sin punto final
                if (
                    cuerpo
                    and cuerpo[0].islower()
                    and actual['vinetas']
                    and actual['vinetas'][-1]['piezas']
                    and not actual['vinetas'][-1]['piezas'][-1].rstrip().endswith(('.', ':', ';', '!', '?'))
                ):
                    actual['vinetas'][-1]['piezas'].append(cuerpo)
                else:
                    actual['vinetas'].append({'pagina': pno, 'piezas': [cuerpo] if cuerpo else []})
                en_vineta = True
                continue

            if not en_vineta or not actual['vinetas']:
                continue

            # Continuación de viñeta o subviñeta «-»: debe estar sangrada respecto al margen de columna
            if it['x'] >= margen[it['col']] + 5.0 or texto.startswith('- '):
                if texto.startswith('- '):
                    actual['vinetas'][-1]['piezas'].append('— ' + texto[2:].strip())
                else:
                    actual['vinetas'][-1]['piezas'].append(texto)
            else:
                en_vineta = False

    apartados, puntos = [], []
    for b in bloques:
        elementos = [v for v in b['vinetas'] if unir(v['piezas'])]
        if not elementos:
            continue
        apartados.append({'titulo': b['titulo'], 'pagina': b['pagina']})
        for v in elementos:
            completo = unir(v['piezas'])
            completo = re.sub(r'\s+([.,;:])', r'\1', completo)
            titulo = frase_titulo(completo)
            puntos.append({
                'apartado': len(apartados),
                'pagina': v['pagina'],
                'titulo': titulo,
                'texto': completo,
            })
    return apartados, puntos


CFG = {
    'id': 'pp',
    'partido': 'Partido Popular de La Rioja',
    'siglas': 'PP',
    'comunidad': 'La Rioja',
    'color': '#1d84ce',
    'claro': '#c5e2f6',
    'programa': 'Un buen Gobierno para La Rioja',
    'subtitulo': 'Programa electoral autonómico del Partido Popular de La Rioja para las elecciones al Parlamento de La Rioja del 28 de mayo de 2023',
    'elecciones': 'Elecciones al Parlamento de La Rioja · 28 de mayo de 2023',
    'pdf': '/programas/pp-programa-la-rioja-2023.pdf',
    'paginas': 172,
    'fecha': '2023-05-11',
    'fuente': 'https://www.gonzalocapellan.es/wp-content/uploads/2023/05/ProgramaPP2023.pdf',
    'unidad': 'propuesta',
    'presentacion': '',
    'presentacion_titulo': 'Presentación',
    'observaciones': [
        'El programa abre con un resumen («12 buenas medidas para una tierra de oportunidades», páginas 13 a 19) que no se extrae aparte para evitar duplicados.',
        'Los 14 capítulos temáticos (páginas 21 a 171) se recogen como bloques; cada viñeta («•») cuenta como una propuesta, incluyendo sus subviñetas («-») dentro de la misma propuesta.',
        'Las introducciones de capítulo, las citas destacadas a página completa y los párrafos de contexto sin viñeta no se cuentan como propuestas.',
    ],
    'categorias': {
        1: 'democracia',
        2: 'empleo',
        3: 'justicia',
        4: 'energia',
        5: 'rural',
        6: 'infraestructuras',
        7: 'sanidad',
        8: 'vivienda',
        9: 'social',
        10: 'educacion',
        11: 'identidad',
        12: 'social',
        13: 'identidad',
        14: 'exterior',
    },
    'retoques_titulos': {},
    'excepciones': {},
    'cifras': [
        {'valor': '32 millones €', 'unidad': 'en 2 años al sector del vino',
         'texto': 'inversión de 32 millones de euros en dos años de apoyo al sector vitivinícola',
         'contexto': 'inversión de 32 millones de euros en 2 años en el sector vitivinícol'},
        {'valor': '8 millones €', 'unidad': 'complemento al ISV',
         'texto': 'complementar con fondos propios la reducción de 8 millones de euros del presupuesto del ISV',
         'contexto': 'reducción en 8 millones de euros del presupuesto del ISV'},
        {'valor': '20 %', 'unidad': 'gasto en Atención Primaria',
         'texto': 'aumentar el peso de la Atención Primaria hasta el 20 % del gasto al final de la legislatura',
         'contexto': 'peso de la Atención Primaria hasta alcanzar el 20% del gasto'},
        {'valor': '> 7,5 % PIB', 'unidad': 'gasto sanitario regional',
         'texto': 'mantener un gasto sanitario anual superior al 7,5 % del PIB regional',
         'contexto': 'manteniendo un gasto anual superior al 7, 5% del PIB regional'},
        {'valor': '2 %', 'unidad': 'presupuesto sanitario a I+D',
         'texto': 'destinar al menos un 2 % del presupuesto sanitario a la investigación biomédica',
         'contexto': 'como mínimo, un 2% del presupuesto sanitario a la Investigación Biomédica'},
        {'valor': '30.000 €', 'unidad': 'ayuda vivienda rural jóvenes',
         'texto': 'ayuda de hasta 30.000 euros para jóvenes de hasta 45 años en municipios rurales',
         'contexto': 'Ayuda de hasta 30.000 euros (suma ayuda autonómica más estatal)'},
        {'valor': '20 €/mes', 'unidad': 'Bono Rioja Tarifa Plana',
         'texto': 'tarifa plana mensual de 20 euros para viajes ilimitados en transporte público',
         'contexto': 'tarifa plana mensual de 20 €, que permitirá viajes mensuales ilimitados'},
        {'valor': '1 millón €', 'unidad': 'agrupaciones municipales',
         'texto': 'incrementar de 668.000 euros a 1 millón de euros las subvenciones a 40 agrupaciones de 117 municipios',
         'contexto': 'Incremento de 668.000€ a 1 millón de euros la orden de subvenciones a las 40 agrupaciones'},
        {'valor': '30 / 28', 'unidad': 'alumnos por aula',
         'texto': 'reducir la ratio máxima a 30 alumnos en Bachillerato y a 28 en la ESO para el curso 2024-2025',
         'contexto': 'número de alumnos en Bachillerato de 35 a 30 alumnos para el curso 2024-2025'},
        {'valor': '< 8 %', 'unidad': 'interinidad docente',
         'texto': 'reducir la tasa de interinidad del profesorado por debajo del 8 %',
         'contexto': 'reducción de tasa de interinidad por debajo del 8%'},
        {'valor': '50 %', 'unidad': 'cotización primer empleado',
         'texto': 'asumir el 50 % de la cotización durante dos años por la contratación del primer trabajador de un autónomo',
         'contexto': 'asumiendo el 50% de la cotización durante los dos primeros años'},
    ],
    'plazos': [
        {'prueba': 'número de alumnos en Bachillerato de 35 a 30 alumnos para el curso 2024-2025',
         'plazo': 'Curso 2024-2025', 'texto': 'Reducción de ratios a 30 alumnos en Bachillerato y 28 en la ESO'},
        {'prueba': 'Reclamaremos la liberación de la A68, cuya concesión acaba en 2026',
         'plazo': '2026', 'texto': 'Liberación de la AP-68 al concluir la concesión'},
        {'prueba': 'Aprobaremos un Plan Integral de Empleo 2023-2027',
         'plazo': '2023-2027', 'texto': 'Plan Integral de Empleo de La Rioja'},
        {'prueba': 'Plan plurianual de financiación de la Universidad 2024-2027',
         'plazo': '2024-2027', 'texto': 'Plan plurianual de financiación de la Universidad de La Rioja'},
        {'prueba': 'reducir la tasa de personal docente temporal por debajo del 8% en 2030',
         'plazo': '2030', 'texto': 'Tasa de personal docente universitario temporal por debajo del 8 %'},
        {'prueba': 'flota de vehículos de las administraciones públicas a través de vehículos eléctricos',
         'plazo': '10 años', 'texto': 'Renovación progresiva de la flota pública con vehículos limpios'},
    ],
    'orden_plazos': ['Curso 2024-2025', '2026', '2023-2027', '2024-2027', '2030', '10 años'],
    'deroga': {
        'Derogaremos la mal llamada Ley 6/2018': 'Ley 6/2018 de protección de los animales de La Rioja',
        'Derogaremos inmediatamente el actual Decreto de Convivencia': 'Decreto de Convivencia escolar de La Rioja',
    },
}

NOTA = (
    'El texto se extrae del PDF del programa autonómico del Partido Popular de La Rioja ({pdf}). '
    'Cada uno de los 14 capítulos temáticos es un bloque y cada viñeta («•») es una propuesta ({n} en total); '
    'el título es su primera frase. El resumen inicial («12 buenas medidas»), las introducciones y la prosa sin viñeta no se cuentan. '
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
