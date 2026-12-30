"""Extrae el programa del PCPE para las elecciones al Parlamento Europeo de 2009 (10 páginas).

Maquetación del PDF:
- Páginas 1–4: «PRESENTACIÓN» (crítica a la UE del capital y la guerra).
- Página 5: portada interior («Rompe las cadenas»).
- Páginas 6–10: «Programa Político» articulado en 6 ejes («Democracia», «Trabajo», «Justicia social»,
  «Solidaridad», «Internacionalismo», «Soberanía nacional») y 8 compromisos finales bajo «Vota PCPE».

Uso: python scripts/programas/extract_pcpe_eu_2009.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

EJES = [
    ('Democracia', 'Luchamos por la democracia frente a la dictadura del capital'),
    ('Trabajo', 'Defendemos el trabajo frente al capital'),
    ('Justicia social', 'Luchamos por la justicia social frente a las elites y los privilegios'),
    ('Solidaridad', 'Practicamos la solidaridad frente a la Europa de los muros'),
    ('Internacionalismo', 'Defendemos el internacionalismo proletario frente a guerra imperialista'),
    ('Soberanía nacional', 'Defendemos la soberanía nacional frente a imperialismo'),
]
TITULOS_EJES = {t for t, _ in EJES}
LEMAS_EJES = {l for _, l in EJES}


def presentacion(doc):
    piezas = []
    en_pres = False
    for numero in range(1, 5):
        for raw in doc[numero - 1].get_text('text').splitlines():
            t = limpiar(raw)
            if not t:
                continue
            if t == 'PRESENTACIÓN':
                en_pres = True
                continue
            if en_pres:
                piezas.append(t)
    return unir(piezas)


def parse(doc):
    apartados = []
    puntos = []
    eje_idx = 0
    en_vota = False
    parrafos_eje = []
    bullet_actual = None
    piezas_eje = []

    def cerrar_eje():
        nonlocal piezas_eje
        if piezas_eje and eje_idx > 0:
            puntos.append({
                'apartado': eje_idx,
                'pagina': apartados[eje_idx - 1]['pagina'],
                'titulo': EJES[eje_idx - 1][1],
                'texto': unir(piezas_eje),
            })
            piezas_eje = []

    for numero in range(6, len(doc) + 1):
        for raw in doc[numero - 1].get_text('text').splitlines():
            t = limpiar(raw)
            if not t or t in ('Programa Político', 'Rompe las cadenas', 'Frente a la Europa del Capital y la Guerra', 'Vota PCPE'):
                continue
            if t.startswith('Ante las elecciones europeas del 7 de junio'):
                continue
            if t in TITULOS_EJES:
                cerrar_eje()
                eje_idx += 1
                apartados.append({'titulo': t, 'pagina': numero, 'lema': EJES[eje_idx - 1][1]})
                continue
            if t in LEMAS_EJES:
                continue
            if 'estarás votando por:' in t:
                cerrar_eje()
                apartados.append({'titulo': 'Por qué votar PCPE', 'pagina': numero, 'lema': 'Rompe las cadenas'})
                en_vota = True
                continue
            if en_vota:
                if t.startswith('-') or t.startswith('\xad') or raw.strip().startswith('\xad') or raw.strip().startswith('-'):
                    txt_b = re.sub(r'^[-\xad]\s*', '', raw.strip().replace('\xa0', ' '))
                    txt_b = txt_b.replace('\xad', '-')
                    bullet_actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [txt_b]}
                    puntos.append(bullet_actual)
                elif bullet_actual is not None:
                    bullet_actual['piezas'].append(raw.strip().replace('\xa0', ' ').replace('\xad', '-'))
            elif eje_idx > 0:
                if 'estarás votando por:' in t:
                    continue
                if t.startswith('Trabajador, trabajadora,'):
                    continue
                piezas_eje.append(t)

    cerrar_eje()
    return apartados, puntos


CFG = {
    'id': 'pcpe',
    'partido': 'Partido Comunista de los Pueblos de España',
    'siglas': 'PCPE',
    'color': '#dc2626',
    'claro': '#fee2e2',
    'programa': 'Rompe las cadenas. Frente a la Europa del Capital y la Guerra',
    'subtitulo': 'Programa político del PCPE para las elecciones al Parlamento Europeo del 7 de junio de 2009',
    'elecciones': 'Elecciones al Parlamento Europeo · 7 de junio de 2009',
    'pdf': '/programas/pcpe-europeas-2009.pdf',
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/parlamento_europeo/2009/pcpe_europeas2009.pdf',
    'fuenteNoOficial': True,
    'paginas': 10,
    'fecha': '2009-06-01',
    'total': 14,
    'unidad': 'propuesta',
    'presentacion': presentacion,
    'presentacion_titulo': 'Presentación',
    'observaciones': [
        'Copia conservada en el archivo electoral de la Generalitat Valenciana (Argos).',
        'Recoge los seis ejes del Programa Político (páginas 6 a 9) y los 8 compromisos electorales finales bajo «Vota PCPE» (páginas 9 y 10).',
        'En el original del PDF, la última línea de la página 6 queda cortada en «organizaciones populares, a».',
    ],
    'notaMetodo': (
        'El texto se extrae de la copia conservada en el archivo electoral de la Generalitat Valenciana (Argos, {pdf}): '
        'los 6 ejes temáticos del programa político y los 8 puntos programáticos finales ({n} propuestas en total). '
        'La categoría principal es una asignación editorial.'
    ),
    'categorias': {
        1: 'democracia',
        2: 'empleo',
        3: 'social',
        4: 'inmigracion',
        5: 'exterior',
        6: 'territorio',
        7: 'exterior',
    },
    'excepciones': {
        'empleo': [7],
        'administracion': [8],
        'sanidad': [9],
        'inmigracion': [10],
        'rural': [11],
        'territorio': [12],
        'defensa': [13],
        'exterior': [14],
    },
    'cifras': [
        {
            'valor': '35 horas',
            'unidad': 'semanales de jornada máxima laboral',
            'texto': 'Jornada laboral máxima frente a las 65 horas semanales',
            'contexto': '35 horas semanales de jornada máxima',
        },
    ],
    'plazos': [],
    'orden_plazos': [],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
