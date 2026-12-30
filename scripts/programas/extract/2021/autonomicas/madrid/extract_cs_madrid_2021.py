"""Extrae el programa electoral en Lectura Fácil de Ciudadanos para las elecciones a la Asamblea de Madrid del 4 de mayo de 2021 (15 páginas).

Maquetación del PDF (Adapta Plena Inclusión Madrid, 15 páginas):
- Páginas 5-14: 9 bloques temáticos con titular naranja de 16 pt (`#ff6600`).
- Cada propuesta comienza con el marcador naranja «>» (`Arial,Bold` 12 pt `#ff6600`, x = 103) y continúa en x = 121.
- Las preguntas introductorias en negrita (x = 85) y los pies de página (y > 750) se omiten.

Uso: python scripts/programas/extract_cs_madrid_2021.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

PRIMERA = 5
ULTIMA = 14


def limpiar_titulo(t):
    t = re.sub(r'^Nuestras propuestas\s+(sobre|para|de|contra)\s+', '', t, flags=re.I).strip()
    return t[0].upper() + t[1:] if t else t


def parse(doc):
    bloques = []
    actual = None
    ultimo_tit = None

    for pno in range(PRIMERA, min(ULTIMA, len(doc)) + 1):
        page = doc[pno - 1]
        for b in page.get_text('dict')['blocks']:
            if b['type'] != 0:
                continue
            for l in b['lines']:
                spans = [s for s in l['spans'] if s['text'].strip()]
                if not spans:
                    continue
                x0, y0, x1, y1 = l['bbox']
                if y0 > 750:
                    continue
                texto = ''.join(s['text'] for s in l['spans']).replace('\xa0', ' ').strip()
                if not texto:
                    continue
                sz = max(round(s['size'], 1) for s in spans)
                first = spans[0]

                if sz >= 15.5 and first['color'] == 0xff6600:
                    if ultimo_tit and ultimo_tit[0] == pno and y0 - ultimo_tit[1] < 35:
                        actual['titulo'] += ' ' + texto
                        ultimo_tit = (pno, y0)
                    else:
                        actual = {'titulo': texto, 'pagina': pno, 'propuestas': []}
                        bloques.append(actual)
                        ultimo_tit = (pno, y0)
                    continue
                ultimo_tit = None

                if actual is None:
                    continue

                if texto.startswith('>'):
                    cuerpo = texto.lstrip('> ').strip()
                    actual['propuestas'].append({'pagina': pno, 'piezas': [cuerpo] if cuerpo else []})
                elif x0 >= 115 and actual['propuestas']:
                    actual['propuestas'][-1]['piezas'].append(texto)

    apartados, puntos = [], []
    for b in bloques:
        elementos = [p for p in b['propuestas'] if unir(p['piezas'])]
        if not elementos:
            continue
        apartados.append({'titulo': limpiar_titulo(re.sub(r'\s+', ' ', b['titulo'])), 'pagina': b['pagina']})
        for p in elementos:
            completo = unir(p['piezas'])
            completo = re.sub(r'\s+([.,;:])', r'\1', completo)
            titulo = frase_titulo(completo)
            puntos.append({
                'apartado': len(apartados),
                'pagina': p['pagina'],
                'titulo': titulo,
                'texto': completo,
            })
    return apartados, puntos


CFG = {
    'id': 'cs',
    'partido': 'Ciudadanos (Comunidad de Madrid)',
    'siglas': 'Cs',
    'comunidad': 'Comunidad de Madrid',
    'color': '#eb6109',
    'claro': '#fad3b8',
    'programa': 'Programa electoral 4M (Lectura fácil)',
    'subtitulo': 'Programa electoral en lectura fácil de Ciudadanos para las elecciones a la Asamblea de Madrid del 4 de mayo de 2021',
    'elecciones': 'Elecciones a la Asamblea de Madrid · 4 de mayo de 2021',
    'pdf': '/programas/cs-lectura-facil-madrid-2021.pdf',
    'paginas': 15,
    'fecha': '2021-04-21',
    'fuente': 'https://www.ciudadanos-cs.org/var/public/sections/page-programa-electoral-2021-madrid-4m/programa-electoral-lectura-facil.pdf?_v=2',
    'unidad': 'propuesta',
    'presentacion': '',
    'presentacion_titulo': 'Presentación',
    'observaciones': [
        'Versión en lectura fácil adaptada por Adapta Plena Inclusión Madrid (15 páginas), no es el programa completo.',
        'Recoge 9 bloques temáticos (páginas 5 a 14); cada elemento con marcador «>» cuenta como una propuesta.',
    ],
    'categorias': {
        1: 'sanidad',     # Salvar vidas
        2: 'sanidad',     # Sanidad
        3: 'fiscalidad',  # Impuestos
        4: 'familia',     # Apoyo a familias
        5: 'educacion',   # Educación
        6: 'social',      # Igualdad, libertades y derechos sociales
        7: 'energia',     # Cambio climático
        8: 'social',      # Personas mayores
        9: 'identidad',   # Deporte
    },
    'retoques_titulos': {},
    'excepciones': {},
    'cifras': [
        {'valor': '24 h / 7 d', 'unidad': 'vacunación continua',
         'texto': 'vacunar 24 horas al día los 7 días de la semana para acelerar la vacunación',
         'contexto': 'Vacunaremos 24 horas al día, los 7 días de la semana'},
        {'valor': '1 millón', 'unidad': 'de árboles',
         'texto': 'plantar 1 millón de árboles en las zonas más dañadas de Madrid',
         'contexto': 'Plantaremos 1 millón de árboles'},
        {'valor': '30 €/mes', 'unidad': 'abono transporte 26-30 años',
         'texto': 'abono de transporte mensual de 30 euros para personas de entre 26 y 30 años',
         'contexto': 'abono de transporte mensual de 30 euros para las personas entre 26 y 30 años'},
    ],
    'plazos': [
        {'prueba': 'tasas universitarias de su grado el curso 2021-2022',
         'plazo': 'Curso 2021-2022', 'texto': 'Cheque para tasas universitarias en universidades públicas madrileñas'},
    ],
    'orden_plazos': ['Curso 2021-2022'],
    'deroga': {},
}

NOTA = (
    'El texto se extrae del PDF en lectura fácil de Ciudadanos para el 4M de 2021 ({pdf}). '
    'Cada uno de los 9 apartados (páginas 5 a 14) es un bloque y cada ítem con marcador «>» cuenta como una propuesta ({n} en total); '
    'el título es su primera frase. La introducción y las preguntas de encabezado no se cuentan. '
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
