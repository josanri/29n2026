"""Extrae el Programa Electoral 100 Medidas del PSOE para las europeas (25M 2014, 36 páginas).

Maquetación del PDF (Gotham / Dosis):
- Página 1: portada («Programa Electoral 100 Medidas»).
- Página 2: índice.
- Páginas 3 a 5: «INTRODUCCIÓN» (`GothamLight` 10 pt).
- Páginas 5 a 35: 11 capítulos (`GothamMedium` 18 pt rojo `0xed1c2e`), cada uno con texto introductorio y
  medidas numeradas correlativamente de `1.` a `100.` (`GothamBold` 10 pt rojo `0xed1c2e` para número y
  título en mayúsculas, seguido de desarrollo en `GothamLight` 10 pt gris `0x6d6e71`).
- Página 35 (pie): párrafo final de cierre tras la medida 100 (separado por salto vertical grande).

Uso: python scripts/programas/extract_psoe_eu_2014.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
from prog_lib import ejecutar, frase_titulo, unir

TOTAL = 100

SIGLAS_TITULO = (
    'PYMES', 'BCE', 'EEUU', 'UE', 'I+D+I', 'MERCOSUR', 'FMI', 'IVA', 'IRPF', 'OIT', 'ONU', 'OMC',
)


def filas_pag(pagina):
    filas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = sorted(l['spans'], key=lambda x: x['bbox'][0])
            txt = ''.join(x['text'] for x in s).strip()
            if not txt or l['bbox'][1] > 790:
                continue
            filas.append({
                'y': l['bbox'][1],
                'x': l['bbox'][0],
                'tamano': round(s[0]['size'], 1),
                'color': s[0]['color'],
                'fuente': s[0]['font'],
                'texto': txt,
                'spans': s,
            })
    filas.sort(key=lambda r: (r['y'], r['x']))
    return filas


def presentacion(doc):
    piezas = []
    for numero in (3, 4, 5):
        for f in filas_pag(doc[numero - 1]):
            if numero == 5 and f['y'] > 280:
                break
            if f['tamano'] == 10.0 and f['color'] == 0x6d6e71:
                piezas.append(f['texto'])
    return unir(piezas)


def unir_psoe(piezas):
    """Une líneas corrigiendo guiones de fin de línea tanto en minúsculas como en mayúsculas."""
    resultado = ''
    for pieza in piezas:
        pieza = pieza.strip()
        if not pieza:
            continue
        if re.search(r'[A-Za-zÁÉÍÓÚÑáéíóúñ]-$', resultado) and re.match(r'^[A-Za-zÁÉÍÓÚÑáéíóúñ]', pieza):
            resultado = resultado[:-1] + pieza
        else:
            resultado = f'{resultado} {pieza}'.strip()
    return unir([resultado])


def normalizar_titulo(t):
    res = frase_titulo(re.sub(r'\bPYME,s\b', 'PYMES', t))
    for sig in SIGLAS_TITULO:
        res = re.sub(rf'\b{re.escape(sig.lower())}\b', sig, res, flags=re.I)
    res = re.sub(r'\bEurobonos\b', 'eurobonos', res)
    res = re.sub(r'\bplan marshall\b', 'Plan Marshall', res, flags=re.I)
    res = re.sub(r'\bfondo social europeo\b', 'Fondo Social Europeo', res, flags=re.I)
    res = re.sub(r'\bbanco central europeo\b', 'Banco Central Europeo', res, flags=re.I)
    res = re.sub(r'\bparlamento europeo\b', 'Parlamento Europeo', res, flags=re.I)
    res = re.sub(r'\bunión bancaria\b', 'Unión Bancaria', res, flags=re.I)
    res = re.sub(r'\bunión económica y monetaria\b', 'Unión Económica y Monetaria', res, flags=re.I)
    res = re.sub(r'\bgarantía de empleo juvenil\b', 'Garantía de Empleo Juvenil', res, flags=re.I)
    res = re.sub(r'\bEuropa\b', 'Europa', res, flags=re.I)
    res = re.sub(r'\bEspaña\b', 'España', res, flags=re.I)
    res = re.sub(r'\bCortes Generales\b', 'Cortes Generales', res, flags=re.I)
    res = re.sub(r'\bMediterráneo\b', 'Mediterráneo', res, flags=re.I)
    res = re.sub(r'\bTroika\b', 'Troika', res, flags=re.I)
    return res[0].upper() + res[1:]


def separar_titulo_cuerpo(tit_bruto, cuerpo_bruto):
    """Separa el título en mayúsculas iniciales del cuerpo de la medida usando las fuentes del PDF."""
    tit = unir_psoe(tit_bruto)
    cuerpo = unir_psoe(cuerpo_bruto)
    # Si el título en negrita incluye el inicio del párrafo (ej. medidas 34 y 96), cortamos antes de la primera frase normal.
    m = re.match(r'^(.+?)(?:\.\s+|\s+)(?=[A-ZÁÉÍÓÚÑ][a-záéíóúñ])(.*)$', tit)
    if m and m.group(1).isupper() or (m and not re.search(r'[a-záéíóúñ]', re.sub(r'PYME,s', '', m.group(1)))):
        cuerpo = (m.group(2).strip() + ' ' + cuerpo).strip()
        tit = m.group(1).strip()
    return normalizar_titulo(tit), cuerpo


def parse(doc):
    apartados, puntos, actual = [], [], None
    en_titulo_bloque = False
    prev_y = None

    for numero in range(5, len(doc) + 1):
        prev_y = None
        for f in filas_pag(doc[numero - 1]):
            t = f['texto']
            if f['tamano'] == 18.0 and f['color'] == 0xed1c2e:
                if not en_titulo_bloque:
                    apartados.append({'titulo': t, 'pagina': numero})
                    en_titulo_bloque = True
                else:
                    apartados[-1]['titulo'] += ' ' + t
                actual = None
                prev_y = f['y']
                continue
            en_titulo_bloque = False

            if not apartados:
                prev_y = f['y']
                continue

            # Inicio de medida numerada en rojo negrita
            if f['color'] == 0xed1c2e and 'Bold' in f['fuente']:
                m = re.match(r'^(\d+)\.\s*(.*)', t)
                if m:
                    num = int(m.group(1))
                    assert num == len(puntos) + 1, f'Esperada medida {len(puntos) + 1}, hallada {num} en p.{numero}'
                    tit_spans = ''.join(sp['text'] for sp in f['spans'] if 'Bold' in sp['font'])
                    tit_spans = re.sub(r'^\d+\.\s*', '', tit_spans).strip()
                    body_spans = ''.join(sp['text'] for sp in f['spans'] if 'Bold' not in sp['font']).strip()
                    actual = {
                        'apartado': len(apartados),
                        'pagina': numero,
                        'tit_piezas': [tit_spans] if tit_spans else [],
                        'piezas': [body_spans] if body_spans else [],
                    }
                    puntos.append(actual)
                    prev_y = f['y']
                    continue

            if actual is not None and f['tamano'] == 10.0:
                if numero == 35 and len(puntos) == 100 and prev_y is not None and (f['y'] - prev_y) > 30:
                    # Párrafo final de cierre tras la medida 100
                    actual = None
                    continue
                if not actual['piezas'] and all('Bold' in sp['font'] for sp in f['spans'] if sp['text'].strip()):
                    actual['tit_piezas'].append(t)
                elif not actual['piezas'] and any('Bold' in sp['font'] for sp in f['spans']):
                    tit_spans = ''.join(sp['text'] for sp in f['spans'] if 'Bold' in sp['font']).strip()
                    body_spans = ''.join(sp['text'] for sp in f['spans'] if 'Bold' not in sp['font']).strip()
                    if tit_spans:
                        actual['tit_piezas'].append(tit_spans)
                    if body_spans:
                        actual['piezas'].append(body_spans)
                else:
                    actual['piezas'].append(t)
                prev_y = f['y']

    for a in apartados:
        a['titulo'] = normalizar_titulo(a['titulo'])

    limpios = []
    for p in puntos:
        titulo, texto = separar_titulo_cuerpo(p['tit_piezas'], p['piezas'])
        limpios.append({
            'apartado': p['apartado'],
            'pagina': p['pagina'],
            'titulo': titulo,
            'texto': texto,
        })
    return apartados, limpios


CFG = {
    'id': 'psoe', 'partido': 'Partido Socialista Obrero Español', 'siglas': 'PSOE',
    'color': '#e30613', 'claro': '#f7b4b8',
    'programa': 'Programa Electoral 100 Medidas',
    'subtitulo': 'Programa electoral del PSOE para las elecciones al Parlamento Europeo del 25 de mayo de 2014',
    'elecciones': 'Elecciones al Parlamento Europeo · 25 de mayo de 2014',
    'pdf': '/programas/psoe-europeas-2014.pdf', 'paginas': 36, 'fecha': '2014-05-01',
    'fuente': 'http://www.psoealora.es/ckfinder/userfiles/files/100medidas_programa.pdf',
    'total': TOTAL, 'unidad': 'medida', 'presentacion': presentacion,
    'presentacion_titulo': 'Introducción',
    'retoques_titulos': {},
    'observaciones': [
        'Recoge las 100 medidas numeradas en los 11 capítulos del programa electoral del PSOE para las elecciones europeas del 25M de 2014.',
    ],
    'categorias': {
        1: 'empleo',
        2: 'administracion',
        3: 'innovacion',
        4: 'administracion',
        5: 'fiscalidad',
        6: 'social',
        7: 'justicia',
        8: 'energia',
        9: 'innovacion',
        10: 'democracia',
        11: 'exterior',
    },
    'excepciones': {
        'empleo': [31, 53, 59],
        'innovacion': [3],
        'vivienda': [51],
        'educacion': [52, 60, 61],
        'familia': [57],
        'sanidad': [62],
        'seguridad': [63, 65, 68, 69],
        'inmigracion': [64, 67],
        'democracia': [24, 70],
        'rural': [75, 76, 77, 78],
        'fiscalidad': [81],
        'identidad': [85, 86, 87],
    },
    'cifras': [
        {
            'valor': '75 %',
            'unidad': 'de empleo global y 65 % de empleo femenino en 2020',
            'texto': 'Objetivos del Pacto Europeo por el Empleo',
            'contexto': '75% de empleo global',
        },
        {
            'valor': '10.000 M€',
            'unidad': 'de recapitalización del Banco Europeo de Inversiones',
            'texto': 'Aumento de financiación para PYMES y autoempleo juvenil',
            'contexto': 'recapitalización de 10.000 millones de euros',
        },
        {
            'valor': '1 %',
            'unidad': 'del PIB de la UE para un Plan Marshall de inversiones',
            'texto': 'Plan de inversiones en infraestructuras, renovables e innovación',
            'contexto': 'equivalente al 1% del PIB de la Unión',
        },
        {
            'valor': '20 %',
            'unidad': 'del PIB europeo en peso de la industria (desde el 15 %)',
            'texto': 'Nueva política industrial europea',
            'contexto': 'elevar del 15% al 20%',
        },
        {
            'valor': '20.000 M€',
            'unidad': 'para la Garantía Juvenil Europea (desde 6.000 M€)',
            'texto': 'Multiplicar por tres los fondos europeos de empleo juvenil',
            'contexto': 'hasta los 20.000 millones',
        },
        {
            'valor': '85.000 M€',
            'unidad': 'de ahorro anual en la zona euro con consolidación flexible',
            'texto': 'Límite de reducción anual del déficit del 0,5 % del PIB nominal',
            'contexto': '85.000 millones de euros anuales',
        },
        {
            'valor': '60 %',
            'unidad': 'del PIB como techo al que rebajar la deuda con fondo común',
            'texto': 'Fondo europeo de amortización de deuda',
            'contexto': 'hasta el 60% del PIB',
        },
        {
            'valor': '25 %',
            'unidad': 'de los fondos de cohesión nacionales en el Fondo Social Europeo',
            'texto': 'Financiación contra el desempleo y la pobreza',
            'contexto': 'al menos el 25 % de los fondos de cohesión',
        },
        {
            'valor': '50 %',
            'unidad': 'de reducción de la evasión fiscal para 2020',
            'texto': 'Lucha contra el fraude y lista negra europea de paraísos fiscales',
            'contexto': 'reducirla a la mitad en 2020',
        },
        {
            'valor': '18 semanas',
            'unidad': 'de permiso de maternidad (desde 14) y permiso de paternidad',
            'texto': 'Desbloqueo de la directiva europea de permisos parentales',
            'contexto': 'ampliarlo a 18 semanas',
        },
        {
            'valor': '64 M€',
            'unidad': 'de presupuesto español para Erasmus (frente a 15 M€)',
            'texto': 'Reposición de las becas Erasmus y objetivo del 20 % de movilidad',
            'contexto': '64 millones de euros en 2011',
        },
        {
            'valor': '50',
            'unidad': 'eurodiputados en una circunscripción electoral común',
            'texto': 'Circunscripción europea plurinacional',
            'contexto': 'al menos, 50 eurodiputados',
        },
        {
            'valor': '60 %',
            'unidad': 'de la ayuda mundial al desarrollo aportada por la UE',
            'texto': 'Liderazgo europeo en cooperación internacional',
            'contexto': 'un 60% de toda la ayuda mundial',
        },
    ],
    'plazos': [
        {
            'plazo': '2020',
            'texto': 'Alcanzar un 75 % de empleo global y un 65 % de empleo femenino en 2020',
            'prueba': 'empleo femenino en 2020',
        },
        {
            'plazo': '2026',
            'texto': 'Aumentar gradualmente el presupuesto comunitario al final del Marco Financiero 2020-2026',
            'prueba': 'Marco Financiero 2020-2026',
        },
        {
            'plazo': '2030',
            'texto': 'Objetivos vinculantes de ahorro y eficiencia energética en el paquete de clima y energía 2030',
            'prueba': 'paquete de clima y energía 2030',
        },
    ],
    'orden_plazos': ['2020', '2026', '2030'],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
