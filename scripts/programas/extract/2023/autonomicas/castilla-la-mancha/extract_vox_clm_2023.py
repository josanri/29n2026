"""Extrae el programa electoral desarrollado de VOX para las elecciones a las Cortes de Castilla-La Mancha del 28 de mayo de 2023 (21 páginas).

Maquetación del PDF (Microsoft Word, Calibri 12 pt, 21 páginas):
- Páginas 3-7: «12 Medidas para Castilla-La Mancha (resumidas)» (no se extrae para evitar duplicados).
- Páginas 8-21: «12 Medidas para Castilla-La Mancha (desarrolladas)», con 12 bloques numerados (`1.` a `12.` en `Calibri-Bold` 12 pt en x = 85).
- Dentro de cada bloque: viñetas principales «•» (`SymbolMT`, x = 121) y subviñetas «o» (`CourierNewPSMT`, x = 157) que se integran en su propuesta padre.

Uso: python scripts/programas/extract_vox_clm_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

PRIMERA = 8


def parse(doc):
    bloques = []
    actual = None
    ultimo_tit = None

    for pno in range(PRIMERA, len(doc) + 1):
        page = doc[pno - 1]
        raw = []
        for b in page.get_text('dict')['blocks']:
            if b['type'] != 0:
                continue
            for l in b['lines']:
                spans = [s for s in l['spans'] if s['text'].strip()]
                if not spans:
                    continue
                x0, y0, x1, y1 = l['bbox']
                if y0 > 770:
                    continue
                texto = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').replace('\t', ' ').strip()
                if not texto:
                    continue
                fonts = {s['font'] for s in spans}
                raw.append({
                    'x': x0, 'y': y0, 'texto': texto,
                    'sz': max(round(s['size'], 1) for s in spans),
                    'all_bold': all('Bold' in s['font'] for s in spans),
                    'has_symbol': any('Symbol' in f for f in fonts),
                    'has_courier': any('Courier' in f for f in fonts),
                })

        # Fusionar fragmentos en la misma línea (misma y con tolerancia de 4 pt)
        raw.sort(key=lambda it: (round(it['y'], 1), it['x']))
        lineas = []
        for it in raw:
            if lineas and abs(lineas[-1]['y'] - it['y']) < 4.0:
                lineas[-1]['texto'] += ' ' + it['texto']
                lineas[-1]['all_bold'] = lineas[-1]['all_bold'] and it['all_bold']
            else:
                lineas.append(dict(it))

        for it in lineas:
            t = it['texto']
            if it['sz'] >= 13.5 and '12 Medidas' in t:
                continue

            # Nuevo bloque numerado «1. ...» en x ~ 85
            m_blq = re.match(r'^(\d{1,2})\.\s*(.+)$', t)
            if m_blq and it['all_bold'] and it['x'] < 95:
                actual = {'titulo': m_blq.group(2).strip(), 'pagina': pno, 'vinetas': []}
                bloques.append(actual)
                ultimo_tit = (pno, it['y'])
                continue

            # Continuación del título de bloque en la línea siguiente
            if (
                actual is not None
                and ultimo_tit is not None
                and ultimo_tit[0] == pno
                and it['y'] - ultimo_tit[1] < 22
                and it['all_bold']
                and not it['has_symbol']
                and not it['has_courier']
                and it['x'] < 125
            ):
                actual['titulo'] += ' ' + t
                ultimo_tit = (pno, it['y'])
                continue
            ultimo_tit = None

            if actual is None:
                continue

            if it['has_symbol'] or t.startswith('•'):
                cuerpo = t.lstrip('• ').strip()
                actual['vinetas'].append({'pagina': pno, 'piezas': [cuerpo] if cuerpo else []})
            elif it['has_courier'] and re.match(r'^o\s+', t):
                cuerpo = re.sub(r'^o\s+', '', t).strip()
                if actual['vinetas']:
                    actual['vinetas'][-1]['piezas'].append('— ' + cuerpo)
                else:
                    actual['vinetas'].append({'pagina': pno, 'piezas': [cuerpo]})
            elif actual['vinetas']:
                actual['vinetas'][-1]['piezas'].append(t)

    apartados, puntos = [], []
    for b in bloques:
        elementos = [v for v in b['vinetas'] if unir(v['piezas'])]
        if not elementos:
            continue
        apartados.append({'titulo': re.sub(r'\s+', ' ', b['titulo']).strip(), 'pagina': b['pagina']})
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
    'id': 'vox',
    'partido': 'VOX Castilla-La Mancha',
    'siglas': 'VOX',
    'comunidad': 'Castilla-La Mancha',
    'color': '#63be21',
    'claro': '#d5efc0',
    'programa': '12 Medidas para Castilla-La Mancha (Programa desarrollado)',
    'subtitulo': 'Programa electoral desarrollado de VOX para las elecciones a las Cortes de Castilla-La Mancha del 28 de mayo de 2023',
    'elecciones': 'Elecciones a las Cortes de Castilla-La Mancha · 28 de mayo de 2023',
    'pdf': '/programas/vox-programa-castilla-la-mancha-2023.pdf',
    'paginas': 21,
    'fecha': '2023-05-10',
    'fuente': 'https://www.voxespana.es/wp-content/uploads/2023/05/Castilla-La-Mancha-Programa-Desarrollado.pdf',
    'unidad': 'propuesta',
    'presentacion': '',
    'presentacion_titulo': 'Presentación',
    'observaciones': [
        'Las páginas 3 a 7 resumen las 12 medidas; se extrae únicamente la parte desarrollada (páginas 8 a 21) para evitar duplicados.',
        'Cada una de las 12 medidas es un bloque y cada viñeta principal («•») cuenta como una propuesta, integrando sus subviñetas («o») dentro de la misma propuesta.',
    ],
    'categorias': {
        1: 'rural',             # Defensa del mundo rural
        2: 'empleo',            # Reindustrialización y apoyo a trabajadores
        3: 'rural',             # Sector primario, producto nacional y caza
        4: 'seguridad',         # Seguridad, inmigración ilegal y ocupación
        5: 'familia',           # Despoblación y protección de la familia
        6: 'infraestructuras',  # Mejoras en infraestructuras
        7: 'fiscalidad',        # Rebaja fiscal y reducción del gasto político
        8: 'social',            # Futuro de los jóvenes y retorno
        9: 'sanidad',           # Sanidad y educación
        10: 'infraestructuras', # Cuidado y gestión del agua
        11: 'identidad',        # Riqueza y diversidad de nuestras provincias
        12: 'territorio',       # Revertir el abandono del Estado Autonómico
    },
    'retoques_titulos': {},
    'excepciones': {},
    'cifras': [
        {'valor': '24 horas', 'unidad': 'desalojo de ocupaciones',
         'texto': 'modificaciones legales para recuperar bienes inmuebles ocupados ilegalmente en un plazo máximo de 24 horas',
         'contexto': 'puedan ser recuperados en el plazo máximo de 24 horas'},
    ],
    'plazos': [
        {'prueba': 'puedan ser recuperados en el plazo máximo de 24 horas',
         'plazo': '24 horas', 'texto': 'Plazo máximo para recuperar viviendas ocupadas ilegalmente'},
    ],
    'orden_plazos': ['24 horas'],
    'deroga': {
        'Derogaremos las leyes climáticas': 'Leyes climáticas',
        'Derogaremos todas las leyes ideológicas que busquen adoctrinar': 'Leyes educativas consideradas ideológicas',
    },
}

NOTA = (
    'El texto se extrae del PDF del programa electoral desarrollado de VOX en Castilla-La Mancha ({pdf}). '
    'Cada una de las 12 medidas desarrolladas (páginas 8 a 21) es un bloque y cada viñeta principal («•») es una propuesta ({n} en total), '
    'incluyendo sus subviñetas («o»); el título es su primera frase. El resumen inicial (páginas 3 a 7) no se cuenta para evitar duplicados. '
    'La categoría es la del bloque. Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. '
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
