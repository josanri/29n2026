"""Extrae los programas del Partido Humanista para las elecciones generales de 20D 2015 (22 pp.) y 26J 2016 (26 pp.).

Ambos documentos comparten estructura:
- Capítulos 1 a 3: introducción filosófica («Un sistema violento...», «La no violencia activa», «La elección humanista») -> `presentacion`.
- Capítulos 4 a 6 y 8 a 13: exposición programática en prosa sin lista de medidas.
- Capítulo 7 («Desarme proporcional y progresivo»): incluye la lista «Propuestas del Partido Humanista» (7 viñetas `-`).
- Capítulo 14 («Propuestas concretas de mayor urgencia en algunas áreas»): agrupa las propuestas en 8 bloques temáticos
  con viñetas `-` (y subviñetas numeradas `1.`..`3.` o `` que se conservan dentro de su propuesta).

Uso:
  python scripts/programas/extract_ph_2015_2016.py <2015|2016> <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fitz  # noqa: E402
from prog_lib import COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias, construir, unir  # noqa: E402

AREAS_CH14 = [
    ('Cumplimiento de las promesas electorales', 'Participación y responsabilidad política', 'democracia'),
    ('Creación de empleo y algunas propuestas económicas', 'Empleo, economía y finanzas', 'empleo'),
    ('La vivienda es un derecho humano', 'Vivienda', 'vivienda'),
    ('Derecho de todas las personas a cubrir sus necesidades', 'Renta básica universal', 'social'),
    ('La educación, la salud y las pensiones', 'Educación, sanidad y pensiones', 'educacion'),
    ('Ecología y medio ambiente', 'Ecología y medio ambiente', 'energia'),
    ('Justicia', 'Justicia y derechos humanos', 'justicia'),
    ('Relaciones exteriores', 'Relaciones exteriores y paz', 'exterior'),
]

SUBTITULOS_IGN = {
    'Fomento del empleo:', 'Finanzas y Comercio Internacional:',
    'Educación:', 'Salud:', 'Jubilación y pensiones:',
}


def lineas_doc(doc):
    filas = []
    for pno, page in enumerate(doc, 1):
        p_filas = []
        for b in page.get_text('dict')['blocks']:
            for l in b.get('lines', []):
                spans = sorted(l['spans'], key=lambda s: s['bbox'][0])
                txt = ''.join(s['text'] for s in spans).strip()
                if not txt:
                    continue
                s0 = spans[0]
                if l['bbox'][1] > 760 and txt.isdigit():
                    continue
                if l['bbox'][1] < 45 and txt.isdigit():
                    continue
                if any(u in txt for u in ('www.partidohumanista.es', 'youtube.com/', 'facebook.com/', '@phumanista_esp')):
                    continue
                p_filas.append({
                    'pagina': pno, 'x': l['bbox'][0], 'y': l['bbox'][1],
                    'fuente': s0['font'], 'tamano': round(s0['size'], 1), 'texto': txt,
                })
        p_filas.sort(key=lambda r: (r['y'], r['x']))
        bandas = []
        for r in p_filas:
            if bandas and abs(r['y'] - bandas[-1][0]['y']) < 4.0:
                bandas[-1].append(r)
            else:
                bandas.append([r])
        for b_filas in bandas:
            b_filas.sort(key=lambda r: r['x'])
            filas.extend(b_filas)
    return filas


def presentacion(doc):
    piezas = []
    dentro = False
    for f in lineas_doc(doc):
        t = f['texto']
        if f['pagina'] < 3:
            continue
        if re.match(r'^1\s+(Un sistema|Aumenta la violencia)', t):
            dentro = True
            continue
        if re.match(r'^4\s+Economía', t):
            break
        if dentro:
            if re.match(r'^[23]\s+', t) and f['tamano'] >= 13.0:
                continue
            piezas.append(t)
    return unir(piezas)


def parse(doc):
    apartados = [{'titulo': 'Desarme proporcional y progresivo', 'pagina': None}]
    puntos = []
    actual = None
    en_ch7 = False
    en_ch14 = False
    sub_actual = ''

    for f in lineas_doc(doc):
        t = f['texto']
        pno = f['pagina']

        if not en_ch7 and not en_ch14:
            if t == 'Propuestas del Partido Humanista':
                en_ch7 = True
                apartados[0]['pagina'] = pno
            elif re.match(r'^14\s+Propuestas concretas', t):
                en_ch14 = True
            continue

        if en_ch7:
            if re.match(r'^8\s+Modelo de estado', t):
                en_ch7 = False
                actual = None
                continue
            if t == '-':
                actual = {'apartado': 1, 'pagina': pno, 'piezas': []}
                puntos.append(actual)
            elif t.startswith('-') and f['x'] < 65:
                actual = {'apartado': 1, 'pagina': pno, 'piezas': [t.lstrip('-').strip()]}
                puntos.append(actual)
            elif actual is not None and f['x'] >= 70:
                actual['piezas'].append(t)
            continue

        if en_ch14:
            if t.startswith('no violencia,') or t.startswith('la fuerza que'):
                break
            # Cambio de bloque temático dentro del capítulo 14
            matched_area = next((titulo for pref, titulo, _ in AREAS_CH14 if t.startswith(pref)), None)
            if matched_area and f['x'] < 65:
                apartados.append({'titulo': matched_area, 'pagina': pno})
                actual = None
                sub_actual = ''
                continue
            if t in SUBTITULOS_IGN and f['x'] < 65:
                sub_actual = t.rstrip(':')
                actual = None
                continue

            if t == '-' and f['x'] < 65:
                actual = {'apartado': len(apartados), 'pagina': pno, 'piezas': [], '_sub': sub_actual}
                puntos.append(actual)
            elif t.startswith('-') and f['x'] < 65:
                actual = {'apartado': len(apartados), 'pagina': pno, 'piezas': [t.lstrip('-').strip()], '_sub': sub_actual}
                puntos.append(actual)
            elif t == '' or t.startswith(''):
                resto = t.lstrip('').strip()
                if actual is not None:
                    actual['piezas'].append('– ' + resto if resto else '–')
            elif re.match(r'^[1-3]\.\s+\S', t) and actual is not None and f['x'] >= 70:
                actual['piezas'].append(t)
            elif actual is not None and f['x'] >= 70:
                # Si la línea anterior era '–' suelta, pegar a ella
                if actual['piezas'] and actual['piezas'][-1] == '–':
                    actual['piezas'][-1] = '– ' + t
                else:
                    actual['piezas'].append(t)

    puntos = [p for p in puntos if p['piezas']]
    return apartados, puntos


def build_cfg(anio):
    if anio == '2015':
        meta = {
            'elecciones': 'Elecciones generales · 20 de diciembre de 2015',
            'subtitulo': 'Programa electoral del Partido Humanista para las elecciones generales del 20 de diciembre de 2015',
            'pdf': '/programas/ph-programa-20d-2015.pdf',
            'fuente': 'https://www.partidohumanista.es/Documentos/Programas/Programa%20Generales%202015.pdf',
            'paginas': 22,
            'fecha': '2015-12-03',
            'resultados': ['x-ph'],
        }
    else:
        meta = {
            'elecciones': 'Elecciones generales · 26 de junio de 2016',
            'subtitulo': 'Programa electoral del Partido Humanista para las elecciones generales del 26 de junio de 2016',
            'pdf': '/programas/ph-programa-26j-2016.pdf',
            'fuente': 'https://www.partidohumanista.es/Documentos/Programas/Programa%20Generales%202016.pdf',
            'paginas': 26,
            'fecha': '2016-06-15',
        }

    return {
        'id': 'ph',
        'partido': 'Partido Humanista',
        'siglas': 'PH',
        'color': '#ea5b1f',
        'claro': '#fad6c7',
        'programa': 'No violencia, la fuerza que transformará el mundo',
        **meta,
        'unidad': 'propuesta',
        'presentacion_titulo': 'Principios y sentido de la propuesta',
        'observaciones': [
            'Los capítulos 1 a 3 constituyen la introducción ideológica y los capítulos 4 a 6 y 8 a 13 desarrollan el marco teórico en prosa. Las medidas concretas recogidas corresponden a las listas de propuestas del capítulo 7 (Desarme) y del capítulo 14 (Propuestas concretas de mayor urgencia).',
        ],
        'categorias': {
            1: 'defensa',
            2: 'democracia',
            3: 'empleo',
            4: 'vivienda',
            5: 'social',
            6: 'educacion',
            7: 'energia',
            8: 'justicia',
            9: 'exterior',
        },
        'excepciones': {},
        'cifras': [
            {'valor': '645,33 €', 'unidad': 'al mes', 'texto': 'cuantía propuesta para la Renta Básica Universal',
             'contexto': '645,33 € al mes'},
            {'valor': '3 millones', 'unidad': 'de viviendas vacías', 'texto': 'stock de viviendas vacías de entidades financieras para alquiler social',
             'contexto': 'tres millones de viviendas vacías'},
            {'valor': '60', 'unidad': 'años', 'texto': 'edad mínima de jubilación flexible y optativa',
             'contexto': 'jubilación a los 60 años'},
        ],
        'plazos': [
            {'plazo': 'Inmediato', 'texto': 'Aprobar una Ley de Renta Básica Universal',
             'prueba': 'Legislación inmediata de Ley de Renta Básica Universal'},
            {'plazo': 'Inmediato', 'texto': 'Derogar los recortes de ayudas a personas dependientes',
             'prueba': 'Derogación, con carácter inmediato, de los recortes de ayudas'},
            {'plazo': 'Inmediato', 'texto': 'Derogar la Ley Mordaza',
             'prueba': 'Derogación inmediata de la Ley Mordaza'},
        ],
        'orden_plazos': ['Inmediato'],
        'deroga': {
            'Derogación, con carácter inmediato, de los recortes de ayudas': 'Recortes de ayudas a personas dependientes',
            'Derogación de la actual ley de educación (LOMCE)': 'LOMCE',
            'Derogación inmediata de la Ley Mordaza': 'Ley de Seguridad Ciudadana (Ley Mordaza)',
        },
    }


def main():
    anio, pdf_path, out_path = sys.argv[1], sys.argv[2], sys.argv[3]
    doc = fitz.open(pdf_path)
    cfg = build_cfg(anio)
    assert len(doc) == cfg['paginas'], f"Esperadas {cfg['paginas']} páginas, hay {len(doc)}"
    apartados, puntos = parse(doc)
    cfg['presentacion'] = presentacion(doc)

    # Ajustar excepciones por subapartado interno y contenido
    excepciones = {'sanidad': [], 'social': [], 'fiscalidad': [], 'administracion': [], 'exterior': [], 'inmigracion': [], 'defensa': []}
    for idx, p in enumerate(puntos, 1):
        sub = p.pop('_sub', '')
        txt = ' '.join(p['piezas'])
        if sub == 'Salud':
            excepciones['sanidad'].append(idx)
        elif sub == 'Jubilación y pensiones':
            excepciones['social'].append(idx)
        elif 'Proporcionalidad en la Recaudación Fiscal' in txt or 'Combate al fraude fiscal' in txt:
            excepciones['fiscalidad'].append(idx)
        elif sub == 'Finanzas y Comercio Internacional':
            if 'Reforma del Sector Financiero' in txt:
                excepciones['administracion'].append(idx)
            elif 'TTIP' in txt:
                excepciones['exterior'].append(idx)
            else:
                excepciones['fiscalidad'].append(idx)
        elif 'Refuerzo en política migratoria' in txt:
            excepciones['inmigracion'].append(idx)
        elif 'fuerzas armadas' in txt.lower() or 'escudo antimisiles' in txt.lower():
            excepciones['defensa'].append(idx)
    cfg['excepciones'] = {k: v for k, v in excepciones.items() if v}

    programa = construir(cfg, apartados, puntos)
    with open(out_path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(programa, f, ensure_ascii=False, indent=1)
        f.write('\n')
    if '--depurar' in sys.argv:
        dbg = sys.argv[sys.argv.index('--depurar') + 1]
        with open(dbg, 'w', encoding='utf-8') as v:
            v.write(f"PRESENTACIÓN\n{programa['presentacion']['texto']}\n")
            for b in programa['bloques']:
                v.write(f"\n######## BLOQUE {b['id']} {b['titulo']}\n")
                for m in (m for m in programa['medidas'] if m['bloque'] == b['id']):
                    v.write(f"#{m['n']} p{m['pagina']} [{m['categoria']}] {m['titulo']}\n{m['texto']}\n")
    print(f"{anio}: {len(programa['medidas'])} medidas, {len(programa['bloques'])} bloques")


if __name__ == '__main__':
    import json
    main()
