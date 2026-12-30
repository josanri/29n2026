"""Extrae el programa del PCPE para las elecciones al Parlamento Europeo de 2014 (19 páginas).

Maquetación del PDF:
- Página 1: portada. Página 2: índice. Página 19: contraportada.
- Páginas 3–18: 3 bloques («1. Caracterización general de la UE», «2. Consecuencias para la clase obrera,
  europea y española», «3. La propuesta comunista. Poder obrero y socialismo») y 27 apartados numerados
  («1.1.» a «3.7.»), con cuerpo en `HelveticaLTStd-Roman`/`Bold` 11 pt y títulos en `HelveticaLTStd-BlkObl` 15.7 pt.

Uso: python scripts/programas/extract_pcpe_eu_2014.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
from prog_lib import ejecutar, limpiar, unir

TOTAL = 27
BLOQUES = [
    (3, 'Caracterización general de la UE'),
    (7, 'Consecuencias para la clase obrera, europea y española'),
    (15, 'La propuesta comunista. Poder obrero y socialismo'),
]
SEC_RE = re.compile(r'^(\d)\.(\d{1,2})\.?\s*(?:-\s*)?(.*)$')


def filas_cuerpo(doc):
    for numero in range(3, 19):
        page = doc[numero - 1]
        for b in page.get_text('dict')['blocks']:
            for l in b.get('lines', []):
                sp = sorted(l['spans'], key=lambda s: s['bbox'][0])
                txt = limpiar(''.join(s['text'] for s in sp))
                if not txt:
                    continue
                fn = sp[0]['font']
                sz = round(sp[0]['size'], 1)
                col = sp[0]['color']
                y = l['bbox'][1]
                # Ignorar cabeceras/números de página, letras decorativas verticales y recuadros laterales
                if y < 38 and re.fullmatch(r'\d{1,2}', txt):
                    continue
                if sz >= 17.0:
                    continue
                if fn == 'HelveticaLTStd-Obl' and sz == 11.0 and col == 0xd2232a:
                    continue
                # Recuadros laterales rojos/grises (ej. «30 MILLONES de parados/as en la UE», «100 MIL empresas...»)
                if sz != 11.0 and sz != 15.7:
                    continue
                if sz == 15.7 and col not in (0x939598, 0xd2232a):
                    continue
                yield numero, y, sz, fn, col, txt


def parse(doc):
    apartados = [{'titulo': tit, 'pagina': pag} for pag, tit in BLOQUES]
    puntos = []
    actual = None
    en_tit = False

    for numero, y, sz, fn, col, txt in filas_cuerpo(doc):
        if sz == 15.7 and 'BlkObl' in fn:
            m = SEC_RE.match(txt)
            if m:
                blk = int(m.group(1))
                tit = m.group(3).strip()
                actual = {
                    'apartado': blk,
                    'pagina': numero,
                    'titulo_piezas': [tit] if tit else [],
                    'piezas': [],
                }
                puntos.append(actual)
                en_tit = True
                continue
            if en_tit and actual is not None:
                t_clean = re.sub(r'^-\s*', '', txt)
                if t_clean:
                    actual['titulo_piezas'].append(t_clean)
                continue

        en_tit = False
        if actual is None:
            continue

        # Ignorar cifras destacadas en recuadros («MILLONES», «de parados/as en la UE» si col/fuente distinta)
        if sz == 11.0 and fn in ('HelveticaLTStd-Roman', 'HelveticaLTStd-Bold', 'HelveticaLTStd-Obl'):
            # Arreglar palabra partida decorativamente como «su- c e - sivas»
            txt = txt.replace('su- c e - sivas', 'sucesivas')
            actual['piezas'].append(txt)

    limpios = []
    for p in puntos:
        titulo = unir(p['titulo_piezas']).rstrip('.')
        # Limpiar guion inicial si el span gris «1.1.» y el rojo «- Título» venían separados
        titulo = re.sub(r'^-\s*', '', titulo)
        texto = unir(p['piezas'])
        limpios.append({
            'apartado': p['apartado'],
            'pagina': p['pagina'],
            'titulo': titulo,
            'texto': texto,
        })

    return apartados, limpios


CFG = {
    'id': 'pcpe',
    'partido': 'Partido Comunista de los Pueblos de España',
    'siglas': 'PCPE',
    'color': '#dc2626',
    'claro': '#fee2e2',
    'programa': 'Programa electoral del PCPE para las elecciones al Parlamento Europeo de 25 de mayo de 2014',
    'subtitulo': 'Caracterización de la UE, consecuencias para la clase obrera y propuesta comunista',
    'elecciones': 'Elecciones al Parlamento Europeo · 25 de mayo de 2014',
    'pdf': '/programas/pcpe-europeas-2014.pdf',
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/parlamento_europeo/2014/pcpe_europeas2014.pdf',
    'fuenteNoOficial': True,
    'paginas': 19,
    'fecha': '2014-05-01',
    'total': TOTAL,
    'unidad': 'apartado',
    'presentacion': 'Programa electoral del Partido Comunista de los Pueblos de España para las elecciones al Parlamento Europeo del 25 de mayo de 2014, estructurado en tres bloques: caracterización general de la Unión Europea, consecuencias para la clase obrera europea y española, y la propuesta comunista de salida del euro, la UE y la OTAN hacia el poder obrero y el socialismo.',
    'presentacion_titulo': 'Presentación',
    'observaciones': [
        'Copia conservada en el archivo electoral de la Generalitat Valenciana (Argos).',
        'Recoge los 27 apartados numerados (1.1 a 3.7) incluidos en el índice de los 3 bloques del programa (páginas 3 a 18 del PDF).',
    ],
    'notaMetodo': (
        'El texto se extrae de la copia conservada en el archivo electoral de la Generalitat Valenciana (Argos, {pdf}): '
        '{n} apartados numerados en los 3 bloques del índice (páginas 3 a 18). La categoría principal es una asignación editorial.'
    ),
    'categorias': {
        1: 'democracia',
        2: 'empleo',
        3: 'exterior',
    },
    'excepciones': {
        'administracion': [2],
        'empleo': [3, 8, 9, 15],
        'seguridad': [4],
        'exterior': [5, 22, 23, 24],
        'defensa': [6, 13],
        'sanidad': [10],
        'social': [11],
        'rural': [12],
        'identidad': [14],
        'energia': [16],
        'democracia': [17, 18, 21, 25, 26, 27],
        'educacion': [20],
    },
    'cifras': [
        {
            'valor': '26,03 %',
            'unidad': 'tasa de paro en España (5,8 millones según EPA 2013)',
            'texto': 'Cifras de desempleo y exclusión citadas en el diagnóstico laboral',
            'contexto': '5,8 millones de personas en paro en España (26,03%)',
        },
        {
            'valor': '70 años',
            'unidad': 'pretensión atribuida de elevar la edad de jubilación',
            'texto': 'Crítica al retraso de la edad de jubilación y reformas de pensiones',
            'contexto': 'edad de jubilación a los setenta años',
        },
    ],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
