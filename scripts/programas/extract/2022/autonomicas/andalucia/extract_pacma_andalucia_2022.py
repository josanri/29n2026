"""Extrae el programa electoral de PACMA para las elecciones al Parlamento de Andalucía del 19 de junio de 2022 (73 páginas).

Maquetación del PDF (AcuminVariableConcept 11 pt, 73 páginas):
- Páginas 3-6: índice; página 7: presentación.
- Páginas 10-72: 3 grandes bloques («Nuestro compromiso con los Animales», «con el Medio Ambiente» y «con las Personas»).
- Dentro de cada bloque, las áreas llevan titular verde de 14 pt (`#22d65d`) y, cuando se subdividen, sus propuestas llevan número verde de 12 pt (`#22d65d`). Las áreas de 14 pt sin subapartados de 12 pt cuentan como una propuesta cada una.

Uso: python scripts/programas/extract_pacma_andalucia_2022.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

BLOQUES = [
    (10, 'Nuestro compromiso con los Animales'),
    (28, 'Nuestro compromiso con el Medio Ambiente'),
    (46, 'Nuestro compromiso con las Personas'),
]


def parse(doc):
    bloques = []
    por_pagina = {p: tit for p, tit in BLOQUES}
    actual_blq = None
    secciones = []  # lista de dicts {blq_idx, pagina, titulo_14, texto_14, subitems: [{pagina, titulo, texto}]}
    cur_sec = None
    cur_sub = None
    ultimo_tit14 = None
    ultimo_tit12 = None

    for pno in range(10, len(doc) + 1):
        if pno in por_pagina:
            actual_blq = {'titulo': por_pagina[pno], 'pagina': pno, 'secciones': []}
            bloques.append(actual_blq)
            cur_sec = None
            cur_sub = None
            ultimo_tit14 = None
            ultimo_tit12 = None

        if actual_blq is None:
            continue

        page = doc[pno - 1]
        for b in page.get_text('dict')['blocks']:
            if b['type'] != 0:
                continue
            for l in b['lines']:
                spans = [s for s in l['spans'] if s['text'].strip()]
                if not spans:
                    continue
                x0, y0, x1, y1 = l['bbox']
                if y0 > 805:
                    continue
                texto = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').replace('\t', ' ').strip()
                if not texto:
                    continue
                first = spans[0]
                fsz = round(first['size'], 1)
                fcol = first['color']

                # Titular de área de 14 pt verde
                if fcol == 0x22d65d and fsz >= 13.5:
                    if ultimo_tit14 and ultimo_tit14[0] == pno and y0 - ultimo_tit14[1] < 24:
                        cur_sec['titulo'].append(texto)
                        ultimo_tit14 = (pno, y0)
                    else:
                        tit_limpio = re.sub(r'^\d{1,2}\.\s*', '', texto).strip()
                        cur_sec = {'pagina': pno, 'titulo': [tit_limpio], 'cuerpo': [], 'subitems': []}
                        actual_blq['secciones'].append(cur_sec)
                        cur_sub = None
                        ultimo_tit14 = (pno, y0)
                        ultimo_tit12 = None
                    continue
                ultimo_tit14 = None

                if cur_sec is None:
                    continue

                # Subpropuesta numerada de 12 pt verde
                if fcol == 0x22d65d and 11.5 <= fsz <= 12.5 and re.match(r'^\d{1,2}\.?$', first['text'].strip()):
                    resto = ''.join(s['text'] for s in spans[1:]).replace('\xa0', ' ').strip()
                    cur_sub = {'pagina': pno, 'titulo': [resto] if resto else [], 'cuerpo': []}
                    cur_sec['subitems'].append(cur_sub)
                    ultimo_tit12 = (pno, y0)
                    continue

                # Continuación de título de 12 pt gris en línea siguiente
                if ultimo_tit12 and ultimo_tit12[0] == pno and y0 - ultimo_tit12[1] < 20 and 11.5 <= fsz <= 12.5 and fcol == 0x3c3c3b:
                    cur_sub['titulo'].append(texto)
                    ultimo_tit12 = (pno, y0)
                    continue
                ultimo_tit12 = None

                if cur_sub is not None:
                    cur_sub['cuerpo'].append(texto)
                else:
                    cur_sec['cuerpo'].append(texto)

    apartados, puntos = [], []
    for b in bloques:
        items_blq = []
        for sec in b['secciones']:
            if sec['subitems']:
                for sub in sec['subitems']:
                    tit = unir(sub['titulo']).rstrip('.:;')
                    cuerpo = unir(sub['cuerpo'])
                    completo = f"{tit}. {cuerpo}".strip() if tit and cuerpo else (tit or cuerpo)
                    if completo:
                        items_blq.append((sub['pagina'], tit or frase_titulo(completo), completo))
            else:
                tit = unir(sec['titulo']).rstrip('.:;')
                cuerpo = unir(sec['cuerpo'])
                completo = f"{tit}. {cuerpo}".strip() if tit and cuerpo else (tit or cuerpo)
                if completo:
                    items_blq.append((sec['pagina'], tit or frase_titulo(completo), completo))
        if not items_blq:
            continue
        apartados.append({'titulo': b['titulo'], 'pagina': b['pagina']})
        for pag, tit, completo in items_blq:
            completo = re.sub(r'\s+([.,;:])', r'\1', completo)
            if len(tit) > 120:
                tit = frase_titulo(tit)
            puntos.append({
                'apartado': len(apartados),
                'pagina': pag,
                'titulo': tit,
                'texto': completo,
            })
    return apartados, puntos


CFG = {
    'id': 'pacma',
    'partido': 'Partido Animalista PACMA',
    'siglas': 'PACMA',
    'comunidad': 'Andalucía',
    'color': '#a3c614',
    'claro': '#e6f0ba',
    'programa': 'Programa electoral PACMA Andalucía 2022',
    'subtitulo': 'Programa electoral del Partido Animalista PACMA para las elecciones al Parlamento de Andalucía del 19 de junio de 2022',
    'elecciones': 'Elecciones al Parlamento de Andalucía · 19 de junio de 2022',
    'pdf': '/programas/pacma-programa-andalucia-2022.pdf',
    'paginas': 73,
    'fecha': '2022-06-01',
    'fuente': 'https://pacma.es/wp-content/uploads/2023/03/2022-06-Elecciones-Andalucia.pdf',
    'unidad': 'propuesta',
    'presentacion': '',
    'presentacion_titulo': 'Presentación',
    'observaciones': [
        'Programa de PACMA para las elecciones al Parlamento de Andalucía del 19J de 2022 (73 páginas, 3 bloques).',
        'Cada uno de los tres grandes compromisos (Animales, Medio Ambiente y Personas) es un bloque; cada epígrafe numerado de propuesta (o área sin subepígrafes) cuenta como una propuesta.',
    ],
    'categorias': {
        1: 'rural',    # Animales
        2: 'energia',  # Medio Ambiente
        3: 'social',   # Personas
    },
    'retoques_titulos': {},
    'excepciones': {},
    'cifras': [],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

NOTA = (
    'El texto se extrae del PDF del programa electoral de PACMA para las elecciones al Parlamento de Andalucía de 2022 ({pdf}). '
    'Los tres compromisos (Animales, Medio Ambiente y Personas) son los bloques y cada epígrafe de propuesta cuenta como una propuesta ({n} en total). '
    'El índice y la presentación no se cuentan. La categoría es la del bloque. '
    'Los colectivos, las palancas y los territorios se detectan con palabras clave, por eso son una aproximación. El número de página es el del PDF.'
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
