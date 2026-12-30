"""Extrae «14 Retos para Madrid», el programa completo del PP de la Comunidad de Madrid para el 28M de 2023 (72 pliegos).

Maquetación del PDF (Adobe InDesign 18.2, fuente Sohne, pliegos de 2 páginas, w = 935,4 pt):
- Pliego 1 portada, pliego 2 portadilla («14 Retos para Madrid»), pliegos 3–4 presentación de Isabel Díaz Ayuso,
  pliego 5 índice (14 retos).
- Pliegos 6 a 72: 14 retos (bloques). Cada reto abre con un pliego de portada de color con el número y título en
  `Sohne-Halbfett` 18 pt blanco (`0xffffff`) e introducción en `Sohne-Kraftig` 11 pt blanco.
- Cada medida va numerada como `<reto>.<num>.` (`1.1.`, `1.2.`… `14.N.`) en `Sohne-Halbfett` 11 pt (x < 115 en página
  izquierda, 560 < x < 612 en página derecha).
- Las viñetas «•» dentro de una medida pasan a párrafos «– ».
- Pies de página (`y > 610`): fuera.

Uso: python scripts/programas/extract_pp_madrid_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
from prog_lib import ejecutar, unir, frase_titulo

APARTADOS_TOTAL = 14


def lineas_mitades(pagina):
    """Devuelve las líneas del pliego ordenadas por mitad (izquierda x < 468, derecha x >= 468) y por y."""
    items = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = sorted(l['spans'], key=lambda s: s['bbox'][0])
            texto = ''.join(s['text'] for s in spans).replace('\xa0', ' ').replace('\t', ' ').strip()
            if not texto:
                continue
            sp = spans[0]
            x, y = l['bbox'][0], l['bbox'][1]
            if y > 610:
                continue
            mitad = 0 if x < 468 else 1
            items.append({
                'mitad': mitad, 'x': x, 'y': y, 'texto': texto,
                'fuente': sp['font'], 'tam': round(sp['size'], 1), 'color': sp['color'],
            })
    items.sort(key=lambda r: (r['mitad'], round(r['y'], 1), r['x']))
    return items


def extraer_presentacion(doc):
    parrafos, actual = [], []
    last_m, last_y = None, None
    for pno in (3, 4):
        for l in lineas_mitades(doc[pno - 1]):
            if l['tam'] != 11.0 or l['color'] == 0xffffff:
                continue
            if last_m == l['mitad'] and last_y is not None and l['y'] - last_y > 20:
                if actual:
                    parrafos.append(unir(actual))
                    actual = []
            actual.append(l['texto'])
            last_m, last_y = l['mitad'], l['y']
        if actual:
            parrafos.append(unir(actual))
            actual = []
        last_m, last_y = None, None
    return '\n\n'.join(parrafos)


def parse(doc):
    apartados = []
    puntos = []
    actual = None  # {'apartado', 'pagina', 'partes': [[lineas]]}

    def cerrar():
        nonlocal actual
        if actual and any(actual['partes']):
            parrafos = []
            for p in actual['partes']:
                if p and p[0] == '–':
                    parrafos.append('– ' + unir(p[1:]))
                else:
                    parrafos.append(unir(p))
            parrafos = [x for x in parrafos if x and x != '–']
            if parrafos:
                primera = parrafos[0]
                m_tit = re.match(r'^([^.!?]+[.!?])\s+(.+)$', primera)
                if m_tit and len(m_tit.group(1)) <= 125:
                    titulo = m_tit.group(1).rstrip(' .:')
                    resto = [m_tit.group(2)] + parrafos[1:]
                else:
                    if len(primera) > 125:
                        titulo = primera[:122].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
                        resto = parrafos
                    else:
                        titulo = primera.rstrip(' .:')
                        resto = parrafos[1:]
                puntos.append({
                    'apartado': actual['apartado'],
                    'pagina': actual['pagina'],
                    'titulo': titulo,
                    'texto': '\n\n'.join(resto),
                })
        actual = None

    for numero in range(6, len(doc) + 1):
        ls = lineas_mitades(doc[numero - 1])
        # Detectar portada de reto (18 pt blanco en mitad izquierda)
        tit_blanco = [l['texto'] for l in ls if l['tam'] == 18.0 and l['color'] == 0xffffff and l['mitad'] == 0]
        if tit_blanco:
            raw = unir(tit_blanco)
            m = re.match(r'^(\d{1,2})\.\s*(.+)$', raw)
            if m:
                cerrar()
                apartados.append({'titulo': frase_titulo(m.group(2)), 'pagina': numero})
                continue

        # Procesar medidas en el pliego
        ys_bolo = {(l['mitad'], round(l['y'])) for l in ls if l['texto'] == '•'}
        for l in ls:
            t, x, y, m, tam, color = l['texto'], l['x'], l['y'], l['mitad'], l['tam'], l['color']
            if color == 0xffffff or t == '•':
                continue
            if tam >= 12.0:
                cerrar()  # subtítulo de sección o recuadro de área
                continue
            if tam != 11.0:
                continue
            x_rel = x if m == 0 else x - 496.0
            m_num = re.match(r'^(\d{1,2})\.(\d{1,3})\.\s*(.+)$', t)
            if m_num and x_rel < 116:
                cerrar()
                actual = {'apartado': len(apartados), 'pagina': numero, 'partes': [[m_num.group(3).strip()]]}
                continue
            if actual is None:
                continue
            if x_rel > 125 and any(abs(round(y) - yb) <= 2 for (mb, yb) in ys_bolo if mb == m):
                actual['partes'].append(['–', t])
            elif x_rel > 125 and actual['partes'] and actual['partes'][-1][0] == '–':
                actual['partes'][-1].append(t)
            else:
                if actual['partes'] and actual['partes'][-1][0] == '–':
                    actual['partes'].append([t])
                else:
                    actual['partes'][-1].append(t)
    cerrar()
    assert len(apartados) == APARTADOS_TOTAL, f'Esperados {APARTADOS_TOTAL} apartados, hay {len(apartados)}'
    return apartados, puntos


CFG = {
    'id': 'pp', 'partido': 'Partido Popular de la Comunidad de Madrid', 'siglas': 'PP',
    'comunidad': 'Comunidad de Madrid', 'color': '#1d84ce', 'claro': '#c5e2f6',
    'programa': '14 Retos para Madrid',
    'subtitulo': 'Programa electoral completo del Partido Popular de la Comunidad de Madrid para el 28M de 2023',
    'elecciones': 'Elecciones autonómicas de la Comunidad de Madrid · 28 de mayo de 2023',
    'pdf': '/programas/pp-madrid-programa-2023.pdf', 'paginas': 72, 'fecha': '2023-05-24',
    'fuente': 'https://www.yoconayuso.es/assets/front/download/PE_2023_completo.pdf',
    'total': 459, 'unidad': 'medida',
    'retoques_titulos': {
        'Un madrid': 'Un Madrid',
        'de españa': 'de España',
        'centro. combatir': 'centro. Combatir',
    },
    'presentacion': '', 'presentacion_titulo': 'Presentación',
    'observaciones': [
        'Programa completo «14 Retos para Madrid» del PP de la Comunidad de Madrid para las elecciones del 28 de mayo de 2023 (72 pliegos dobles).',
        'Cada reto numera sus medidas como <reto>.<n> (1.1, 1.2…); aquí se numeran correlativamente por orden de aparición.',
    ],
    'categorias': {
        1: 'empleo',            # 1. Lograr el pleno empleo gracias a la digitalización y la excelencia de los servicios públicos
        2: 'innovacion',        # 2. Impulsar decisivamente la ciencia y la innovación tecnológica
        3: 'educacion',         # 3. Por una educación libre, plural y de calidad
        4: 'social',            # 4. Por una juventud libre y en igualdad de oportunidades
        5: 'familia',           # 5. Proteger la familia y la cultura de la vida
        6: 'social',            # 6. Ponemos la persona en el centro. Combatir la soledad
        7: 'sanidad',           # 7. Por la mejor salud, calidad de vida y prevención
        8: 'energia',           # 8. Un compromiso con el medioambiente
        9: 'fiscalidad',        # 9. Un Madrid eficaz y amable con empresas y ciudadanos
        10: 'vivienda',         # 10. Vivienda accesible y de calidad
        11: 'infraestructuras', # 11. Por un transporte puntero
        12: 'identidad',        # 12. Madrid, potencia cultural, turística y deportiva
        13: 'administracion',   # 13. Por una administración más eficaz y orientada al ciudadano
        14: 'territorio',       # 14. Madrid, región al servicio de España
    },
    'excepciones': {
        'vivienda': [115],
        'infraestructuras': [129, 130, 286, 428],
        'fiscalidad': [150, 151, 157, 159, 160, 161, 164, 165],
    },
    'cifras': [
        {'valor': '+15 %', 'unidad': 'gastos de concertados',
         'texto': 'incremento del 15 % en gastos de funcionamiento y personal no docente en colegios concertados',
         'contexto': 'incrementado un 15% sus gastos de funcionamiento'},
        {'valor': '1,5 €', 'unidad': 'billete sencillo de Metro',
         'texto': 'tarifa única de 1,5 euros para el billete sencillo de Metro sin importar el número de estaciones',
         'contexto': 'La tarifa del billete sencillo de Metro será de 1,5 euros con independencia'},
        {'valor': '1.800 €', 'unidad': 'por hijo en partos múltiples',
         'texto': 'pago único de 1.800 euros por hijo en partos o adopciones múltiples',
         'contexto': 'pago único de 1.800 euros por hijo'},
        {'valor': '-30 %', 'unidad': 'coste de comedor escolar',
         'texto': 'reducción del 30 % en el coste del comedor escolar en infantil, primaria y secundaria',
         'contexto': 'Reduciremos un 30% el coste del comedor escolar'},
        {'valor': '+50 %', 'unidad': 'deducciones IRPF educativas',
         'texto': 'aumento del 50 % en las deducciones del IRPF para gastos educativos',
         'contexto': 'incrementarán un 50% las deducciones en el IRPF para gastos educativos'},
        {'valor': '15 %', 'unidad': 'deducción IRPF libros de texto',
         'texto': 'nueva deducción en el IRPF del 15 % para libros de texto en primaria y ESO',
         'contexto': 'Nueva deducción en el IRPF de un 15% para gastos de libros de texto'},
        {'valor': '50 %', 'unidad': 'bonificación Sucesiones y Donaciones',
         'texto': 'aumento hasta el 50 % de la bonificación en Sucesiones y Donaciones para hermanos, tíos y sobrinos',
         'contexto': 'bonificación en el Impuesto de Sucesiones y Donaciones a los hermanos, tíos y sobrinos se incrementa hasta un 50%'},
        {'valor': '100 %', 'unidad': 'bonificación donaciones < 1.000 €',
         'texto': 'bonificación del 100 % en donaciones inferiores a 1.000 euros sin obligación de declararlas',
         'contexto': 'Bonificaremos al 100% la cuota de las donaciones inferiores a 1.000 €'},
        {'valor': '86 %', 'unidad': 'personal sanitario fijo',
         'texto': 'alcanzar el 86 % de personal sanitario fijo antes del 31 de diciembre de 2024',
         'contexto': 'El 86% del personal será fijo antes del 31 de diciembre de 2024'},
        {'valor': '+1.000', 'unidad': 'viviendas sociales AVS',
         'texto': 'ampliar el parque de vivienda social de la AVS con más de 1.000 viviendas adicionales',
         'contexto': 'parque de vivienda social de la AVS, con más de 1.000 viviendas adicionales'},
        {'valor': '8 %', 'unidad': 'temporalidad empleo público',
         'texto': 'reducir la temporalidad en el empleo público al 8 % a finales de 2024',
         'contexto': 'temporalidad en el empleo público hasta situarla en el 8% a finales de 2024'},
    ],
    'plazos': [
        {'prueba': 'área intermodal de Valdebebas: primer trimestre del año 2024',
         'plazo': '1.er trimestre 2024', 'texto': 'Puesta en servicio del área intermodal de Valdebebas'},
        {'prueba': 'El 86% del personal será fijo antes del 31 de diciembre de 2024',
         'plazo': '31 de diciembre de 2024', 'texto': 'Alcanzar el 86 % de personal sanitario fijo'},
        {'prueba': 'temporalidad en el empleo público hasta situarla en el 8% a finales de 2024',
         'plazo': 'Finales de 2024', 'texto': 'Reducir la temporalidad en el empleo público al 8 %'},
        {'prueba': 'intercambiador de Conde de Casal: segundo trimestre del año 2026',
         'plazo': '2.º trimestre 2026', 'texto': 'Entrada en servicio del intercambiador de Conde de Casal'},
        {'prueba': 'intercambiador de Chamartín: tercer trimestre del año 2026',
         'plazo': '3.er trimestre 2026', 'texto': 'Inicio de obras del intercambiador de Chamartín'},
    ],
    'orden_plazos': ['1.er trimestre 2024', '31 de diciembre de 2024', 'Finales de 2024', '2.º trimestre 2026', '3.er trimestre 2026'],
    'deroga': {},
}

NOTA = (
    'El texto se extrae del PDF del programa completo «14 Retos para Madrid» del PP de la Comunidad de Madrid ({pdf}; '
    'la fecha es la de creación del archivo). El documento está maquetado en 72 pliegos dobles y numera cada medida '
    'dentro de su reto (1.1, 1.2…); aquí se numeran correlativamente ({n} en total). Los bloques son los 14 retos del '
    'índice y la categoría es la de cada medida. Los colectivos, las palancas y los territorios se detectan con palabras '
    'clave, por eso son una aproximación. El número de página es el del pliego del PDF.'
)

if __name__ == '__main__':
    import fitz
    doc = fitz.open(sys.argv[1])
    CFG['presentacion'] = extraer_presentacion(doc)
    doc.close()
    ejecutar(CFG, parse)
    salida = sys.argv[2]
    with open(salida, encoding='utf-8') as f:
        datos = json.load(f)
    datos['notaMetodo'] = NOTA
    with open(salida, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write('\n')
