"""Extrae el programa de Junts per Catalunya para las elecciones al Parlamento Europeo (26M 2019, 12 páginas, en catalán).

Maquetación del PDF:
- Página 1: portada. Página 2: carta de presentación y candidatos.
- Páginas 3 a 11: 6 bloques (`Druk-Heavy` 18 pt, color `0xc3a5d`) con prosa introductoria y propuestas en
  viñetas `•` (`Roboto-Regular` 11 pt). Página 12: contraportada.

Uso: python scripts/programas/extract_junts_eu_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
from clasificacion import completar
from prog_lib import ejecutar, unir

BLOQUES_NOMBRES = [
    'Drets humans, civils i dels pobles',
    'Economia, pimes, comerç, finances i agricultura',
    'Transport i infraestructures',
    'Energia, medi ambient i canvi climàtic',
    'Educació, treball i polítiques socials',
    'Una visió per a Europa',
]


def limpiar_ca(texto):
    # El PDF usa «•» como punto volado en «col•lectius», «instal•lacions», «intel•ligència».
    return re.sub(r'(?<=\w)•(?=\w)', '·', texto)


def presentacion(doc):
    piezas = []
    for raw in doc[1].get_text('text').splitlines():
        t = raw.strip()
        if not t or t in ('2', 'PÀG.'):
            continue
        if t.startswith('Carles Puigdemont'):
            break
        piezas.append(t)
    return unir(piezas)


def parse(doc):
    apartados = []
    puntos = []
    actual = None
    en_intro = False
    intro_piezas = []

    def cerrar_intro():
        nonlocal en_intro, intro_piezas
        if en_intro and apartados and intro_piezas:
            apartados[-1]['intro'] = limpiar_ca(unir(intro_piezas))
        en_intro = False
        intro_piezas = []

    for pno in range(3, 12):
        page = doc[pno - 1]
        filas = []
        for b in page.get_text('dict')['blocks']:
            for l in b.get('lines', []):
                sp = sorted(l['spans'], key=lambda s: s['bbox'][0])
                txt = ''.join(s['text'] for s in sp).strip()
                if not txt or l['bbox'][1] > 760:
                    continue
                filas.append((l['bbox'][1], round(sp[0]['size'], 1), sp[0]['font'], txt))
        filas.sort()
        for y, sz, fn, t in filas:
            if 'Druk-Heavy' in fn and sz >= 17.0:
                cerrar_intro()
                idx = len(apartados)
                titulo = BLOQUES_NOMBRES[idx] if idx < len(BLOQUES_NOMBRES) else t
                apartados.append({'titulo': titulo, 'pagina': pno, 'intro': ''})
                en_intro = True
                actual = None
                continue
            if not apartados:
                continue
            if t.startswith('•'):
                cerrar_intro()
                resto = limpiar_ca(t[1:].strip())
                actual = {'apartado': len(apartados), 'pagina': pno, 'piezas': [resto] if resto else []}
                puntos.append(actual)
            elif en_intro:
                if t == 'Així doncs:':
                    cerrar_intro()
                else:
                    intro_piezas.append(t)
            elif actual is not None:
                actual['piezas'].append(limpiar_ca(t))

    cerrar_intro()
    return apartados, puntos


CFG = {
    'id': 'junts',
    'partido': 'Junts per Catalunya',
    'siglas': 'JxCat',
    'color': '#00c3b2',
    'claro': '#c1f2ed',
    'programa': 'Programa electoral 2019. Eleccions al Parlament Europeu',
    'subtitulo': 'Programa electoral de Junts per Catalunya per a les eleccions al Parlament Europeu del 26 de maig de 2019',
    'elecciones': 'Elecciones al Parlamento Europeo · 26 de mayo de 2019',
    'pdf': '/programas/junts-europeas-2019.pdf',
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/parlamento_europeo/2019/junts.pdf',
    'fuenteNoOficial': True,
    'paginas': 12,
    'fecha': '2019-05-09',
    'total': None,
    'unidad': 'propuesta',
    'presentacion': presentacion,
    'presentacion_titulo': 'Carta de presentació',
    'observaciones': [
        'Copia conservada en el archivo electoral de la Generalitat Valenciana (Argos).',
        'Recoge las propuestas en viñetas de los 6 bloques del programa oficial de Junts per Catalunya en catalán (original) para las elecciones europeas del 26M de 2019.',
    ],
    'categorias': {
        1: 'identidad',
        2: 'innovacion',
        3: 'infraestructuras',
        4: 'energia',
        5: 'social',
        6: 'democracia',
    },
    'excepciones': {
        'territorio': [1, 78, 90],
        'democracia': [2, 3, 4, 6, 7],
        'justicia': [5],
        'identidad': [8, 15, 16, 17, 18],
        'empleo': [9, 66, 70],
        'seguridad': [10, 11],
        'sanidad': [12, 72],
        'social': [13],
        'innovacion': [14, 49],
        'exterior': [24, 25, 48, 86, 94, 96],
        'fiscalidad': [27],
        'rural': [34, 35, 36, 37, 38, 39, 40],
        'infraestructuras': [65],
        'educacion': [67, 68, 69],
        'inmigracion': [74, 75, 95],
        'administracion': [88],
        'defensa': [93],
    },
    'cifras': [
        {
            'valor': '2 °C',
            'unidad': 'límite máximo de calentamiento global respecto a niveles preindustriales',
            'texto': 'Hoja de ruta de descarbonización para limitar el calentamiento a menos de 2 °C',
            'contexto': 'menys de 2 °C per sobre dels nivells preindustrials',
        },
        {
            'valor': '500.000',
            'unidad': 'firmas de cuatro Estados para Iniciativas Ciudadanas Europeas',
            'texto': 'Rebajar el umbral actual de 1 millón de firmas de siete Estados a 500.000 de cuatro Estados',
            'contexto': '500.000 signatures de quatre estats',
        },
    ],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    import sys, json, fitz
    ejecutar(CFG, parse)
    ruta = sys.argv[2]
    data = json.loads(open(ruta, encoding='utf-8').read())
    for m in data['medidas']:
        completar(m)
    open(ruta, 'w', encoding='utf-8', newline='\n').write(json.dumps(data, ensure_ascii=False, indent=1) + '\n')
