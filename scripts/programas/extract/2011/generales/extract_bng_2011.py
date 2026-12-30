"""Extrae «A alternativa que te defende», el programa del BNG para las generales del 20N de 2011 (33 páginas, en gallego).

Maquetación en Adobe InDesign CS4 (GillSans):
- Páginas 1 y 2: portada (imagen) y guarda.
- Página 3: índice.
- Páginas 4 y 5: fotografías de apertura.
- Página 6: «I LIMIAR» (pasa a `presentacion`).
- Páginas 6 a 11: «II O CONTEXTO DA CRISE ECONÓMICA» y «III O TRABALLO DO BNG NAS CORTES XERAIS» (diagnóstico y
  balance de la legislatura 2008–2011; no se recogen como medidas).
- Páginas 11 a 31: «IV A ALTERNATIVA DO BNG EN DEFENSA DAS MAIORÍAS SOCIAIS E DOS SECTORES PRODUTIVOS DE GALIZA»,
  con 9 grandes bloques (GillSans-Bold 20 pt y 12 pt en azul `0x93d0`). Cada propuesta es una viñeta «-» o «•»
  (excluidos los 6 encabezados terminados en «:» que introducen sublistas); el apartado 1.3 («Un modelo de
  financiamento alternativo para Galiza») está redactado en prosa y se recoge su párrafo de propuesta.
- Páginas 32 y 33: guarda y contraportada.

Uso: python scripts/programas/extract_bng_2011.py <pdf> <salida.json> [--depurar <volcado.txt>]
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


def lineas_pag(pagina):
    filas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = sorted(l['spans'], key=lambda s: s['bbox'][0])
            txt = ''.join(s['text'] for s in spans).strip()
            if not txt:
                continue
            s0 = spans[0]
            if s0['size'] < 9 or l['bbox'][1] < 80 or l['bbox'][1] > 780:
                continue
            filas.append({
                'x': l['bbox'][0], 'y': l['bbox'][1],
                'fuente': s0['font'], 'tamano': round(s0['size'], 1),
                'color': s0['color'], 'texto': txt,
            })
    filas.sort(key=lambda f: (round(f['y'] / 3), f['x']))
    return filas


def presentacion(doc):
    parrafos, actual, prev_y = [], [], None
    en_limiar = False
    for f in lineas_pag(doc[5]):
        if f['color'] == 0xc60651:
            if 'LIMIAR' in f['texto']:
                en_limiar = True
                continue
            if en_limiar:
                break
        if not en_limiar or f['tamano'] != 10.0:
            continue
        if actual and prev_y is not None and f['y'] - prev_y > 15.5:
            parrafos.append(unir(actual))
            actual = []
        actual.append(f['texto'])
        prev_y = f['y']
    if actual:
        parrafos.append(unir(actual))
    return '\n\n'.join(parrafos)


def parse(doc):
    apartados, puntos = [], []
    actual = None
    en_parte_iv = False
    pendiente_titulo = None
    sub_actual = None

    for numero in range(11, 32):
        filas = lineas_pag(doc[numero - 1])
        prev_y = None
        for f in filas:
            t = f['texto']
            if f['color'] == 0xc60651:
                if t.startswith('IV'):
                    en_parte_iv = True
                continue
            if not en_parte_iv:
                continue

            if f['tamano'] == 20.0 and f['color'] == 0x93d0:
                m = re.match(r'^(\d+)\.\s*(.+)$', t)
                tit = m.group(2) if m else t
                apartados.append({'titulo': tit, 'pagina': numero})
                pendiente_titulo = apartados[-1]
                actual, sub_actual, prev_y = None, None, f['y']
                continue
            if f['tamano'] == 12.0 and f['color'] == 0x93d0 and pendiente_titulo is not None:
                pendiente_titulo['titulo'] = f"{pendiente_titulo['titulo']} {t}".strip()
                prev_y = f['y']
                continue
            pendiente_titulo = None

            if 'Bold' in f['fuente'] and f['tamano'] == 10.0:
                sub_actual, actual, prev_y = t, None, f['y']
                continue

            if f['tamano'] != 10.0:
                continue

            # Apartado 1.3 (prosa sin viñetas): segundo párrafo es la propuesta de soberanía fiscal.
            if sub_actual and sub_actual.startswith('1.3') and t.startswith('O BNG defenderá no Congreso'):
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [t]}
                puntos.append(actual)
                prev_y = f['y']
                continue

            if re.match(r'^[-–•]\s+', t) or re.match(r'^-[A-ZÁÉÍÓÚÑa-záéíóúñ]', t):
                resto = re.sub(r'^[-–•]\s*', '', t)
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [resto]}
                puntos.append(actual)
            elif actual is not None:
                if prev_y is None:
                    prev_txt = actual['piezas'][-1] if actual['piezas'] else ''
                    if re.search(r'[.!?]$', prev_txt):
                        actual = None
                    else:
                        actual['piezas'].append(t)
                elif f['y'] - prev_y < 15.5:
                    # Conservar el guion en compuesto «histórico-artístico» partido al final de línea.
                    if actual['piezas'][-1].endswith('histórico-') and t.startswith('artístico'):
                        actual['piezas'][-1] = actual['piezas'][-1] + t
                    else:
                        actual['piezas'].append(t)
                else:
                    actual = None
            prev_y = f['y']

    # Descartar los 6 encabezados con viñeta terminados en «:» que solo introducen sublistas.
    puntos = [p for p in puntos if p['piezas'] and not unir(p['piezas']).rstrip().endswith(':')]
    return apartados, puntos


CFG = {
    'id': 'bng', 'partido': 'Bloque Nacionalista Galego', 'siglas': 'BNG', 'comunidad': 'Galicia',
    'resultados': ['bng'],
    'color': '#5bb5e6', 'claro': '#d6ecf9',
    'programa': 'A alternativa que te defende',
    'subtitulo': 'Programa electoral do BNG para as eleccións xerais do 20 de novembro de 2011',
    'elecciones': 'Elecciones generales · 20 de noviembre de 2011',
    'pdf': '/programas/bng-programa-20n-2011.pdf', 'paginas': 33, 'fecha': '2011-10-17',
    'fuente': 'https://www.bng.gal/media//bnggaliza/files/2012/05/10//Programa-Electoral-Xerais2011.pdf',
    'total': 203, 'unidad': 'medida', 'presentacion': presentacion, 'presentacion_titulo': 'Limiar',
    'retoques_titulos': {'galiza': 'Galiza'},
    'observaciones': [
        'El programa está publicado originalmente en gallego; las medidas conservan el texto original del PDF.',
        'La parte I («Limiar») se recoge en la presentación. Las partes II («O contexto da crise económica») y III '
        '(«O traballo do BNG nas Cortes Xerais») son diagnóstico económico y balance de la legislatura 2008–2011 y '
        'no se incluyen como medidas.',
        'En la parte IV (9 bloques), el PDF no numera sus propuestas: cada viñeta («-» o «•», excluidos los 6 '
        'encabezados terminados en dos puntos que introducen sublistas) se recoge como una medida numerada del 1 al '
        '203, junto con el párrafo propositivo del apartado 1.3 («Un modelo de financiamento alternativo para Galiza»), '
        'redactado en prosa sin viñetas.',
    ],
    'categorias': {
        1: 'fiscalidad', 2: 'empleo', 3: 'social', 4: 'innovacion', 5: 'energia',
        6: 'identidad', 7: 'democracia', 8: 'territorio', 9: 'exterior',
    },
    'excepciones': {
        'administracion': [14, 15, 16, 17, 20, 21],
        'exterior': [18],
        'seguridad': [19],
        'territorio': [23, 24, 25, 124],
        'familia': [36],
        'sanidad': [43, 46, 47, 48, 49, 62],
        'vivienda': [51, 54, 58],
        'empleo': [55, 56, 57, 67],
        'educacion': [59, 65, 152, 153, 154, 155, 156, 157, 158, 159, 160],
        'justicia': [61, 195],
        'rural': [70, 92, 93, 94, 95, 96, 97, 98, 99, 100, 101, 102, 103, 104, 134, 135, 140],
        'fiscalidad': [74, 136, 165],
        'energia': [82, 83, 84, 85, 86, 87, 88],
        'infraestructuras': [113, 114, 115, 116, 117, 118, 119, 120, 121, 122, 123, 128, 132, 133],
        'emergencias': [138],
        'social': [181, 182],
        'identidad': [187],
    },
    'cifras': [
        {'valor': '50 %', 'unidad': 'tipo marginal IRPF', 'texto': 'nuevo tramo para bases liquidables superiores a 100.000 euros anuales',
         'contexto': 'superiores a 100.000 euros anuais, que serán gravadas a un tipo marxinal do 50%'},
        {'valor': '35 %', 'unidad': 'Impuesto de Sociedades', 'texto': 'para bases imponibles que superen los 100 millones de euros',
         'contexto': 'tipo do 35% para as bases impoñíbeis que superen os 100 millóns de euros'},
        {'valor': '16 % / 7 %', 'unidad': 'tipos de IVA', 'texto': 'rebaja del IVA general y reducido al nivel previo a la subida del Gobierno',
         'contexto': 'Rebaixa dos tipos impositivos xeral e reducido, ao 16% e 7%'},
        {'valor': '45', 'unidad': 'días por año', 'texto': 'indemnización por despido improcedente a restablecer en el Estatuto de los Trabajadores',
         'contexto': 'indemnización de 45 días por ano de servizo'},
        {'valor': '65', 'unidad': 'años de jubilación', 'texto': 'recuperación de la edad de jubilación y del cómputo de 15 años para la pensión',
         'contexto': 'idade de xubilación aos 65 anos e do cómputo para o cálculo da contía da pensión de xubilación aos 15 anos'},
        {'valor': '150 M€', 'unidad': 'Fondo Lácteo', 'texto': 'cuantía mínima para reducir el endeudamiento de las explotaciones ganaderas',
         'contexto': 'Fondo Lácteo cunha contía mínima de 150 millóns de euros'},
        {'valor': '1,5 %', 'unidad': 'del PIB', 'texto': 'referencia de financiación para las universidades públicas',
         'contexto': 'tomando como referencia o 1.5 por 100 do PIB'},
    ],
    'plazos': [
        {'plazo': '4 años', 'texto': 'Equiparar el gasto global en protección social con la media de la Unión Europea',
         'prueba': 'nun período de catro anos o gasto medio en protección social'},
        {'plazo': '5 años', 'texto': 'Alcanzar el gasto medio por estudiante de la Unión Europea en educación',
         'prueba': 'nun prazo máximo de cinco anos'},
        {'plazo': '2018', 'texto': 'Mantener la caducidad de la concesión de ENCE-ELNOSA en la ría de Pontevedra',
         'prueba': 'caducidade no 2018'},
        {'plazo': 'Inmediato', 'texto': 'Cerrar el centro de detención de Guantánamo',
         'prueba': 'feche inmediato de Guantánamo'},
    ],
    'orden_plazos': ['Inmediato', '4 años', '5 años', '2018'],
    'deroga': {
        'sobre o feche gobernativo de webs (coñecida como “Lei sinde”)': 'Ley Sinde (cierre gubernativo de webs)',
    },
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
