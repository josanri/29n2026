"""Extrae «40 medidas por un mundo más justo» de Por Un Mundo Más Justo (PUM+J) para las generales de 2019 (28A y 10N).

El PDF (20 páginas, Canva, fechado el 23 de abril de 2019) fue publicado para el 28A y enlazado como programa oficial
en el Dossier de Prensa de PUM+J para las elecciones del 10N de 2019:
- Página 1: portada («40 medidas por un mundo más justo»).
- Página 2: enlace al vídeo resumen en rap.
- Páginas 3 a 15: 13 temas (título en LeagueSpartan-Bold de 32 a 50 pt en blanco en la banda superior), con las
  medidas en Unnamed-T3 de 14,3 pt dispuestas en una o dos columnas (x < 290 y x >= 290). Aunque la portada habla
  de 40 medidas, las trece páginas temáticas contienen 44 medidas.
- Páginas 16 a 20: cita del candidato y letra del rap del programa. Fuera.

Uso: python scripts/programas/extract_pumj_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import sys
from prog_lib import columnas, ejecutar

TOTAL = 44


def parse(doc):
    apartados, puntos = [], []
    for numero in range(3, 16):
        pagina = doc[numero - 1]
        # Título del tema en la banda superior (LeagueSpartan-Bold >= 30 pt).
        titulos = []
        for b in pagina.get_text('dict')['blocks']:
            for l in b.get('lines', []):
                spans = sorted(l['spans'], key=lambda s: s['bbox'][0])
                txt = ''.join(s['text'] for s in spans).strip()
                if txt and spans[0]['font'] == 'LeagueSpartan-Bold' and spans[0]['size'] >= 30:
                    titulos.append((l['bbox'][1], txt))
        titulos.sort()
        titulo = ' '.join(t for _, t in titulos).rstrip(':').strip()
        apartados.append({'titulo': titulo, 'pagina': numero})

        # Medidas en 1 o 2 columnas (Unnamed-T3 14.3 pt): un salto vertical > 28 pt abre nueva medida.
        actual, ultimo_col, ultimo_y = None, None, None
        for f in columnas(pagina, [0, 290]):
            if f['fuente'] != 'Unnamed-T3' or abs(f['tamano'] - 14.3) > 0.3:
                continue
            if actual is None or f['col'] != ultimo_col or (ultimo_y is not None and f['y'] - ultimo_y > 28):
                actual = {'apartado': len(apartados), 'pagina': numero, 'piezas': [f['texto']]}
                puntos.append(actual)
            else:
                actual['piezas'].append(f['texto'])
            ultimo_col, ultimo_y = f['col'], f['y']

    # Corregir palabra duplicada de origen («de de atención») solo si no altera el sentido: conservar texto literal.
    return apartados, puntos


def configurar(es_10n):
    obs = [
        'Aunque la portada titula el documento «40 medidas por un mundo más justo», las trece páginas temáticas '
        '(páginas 3 a 15) contienen 44 medidas.',
        'No se recogen la portada, la página del vídeo resumen, la cita del candidato (página 16) ni la letra del '
        'rap del programa (páginas 17 a 20).',
    ]
    if es_10n:
        obs.insert(
            0,
            'Para las elecciones del 10 de noviembre de 2019, el dossier de prensa oficial de PUM+J enlazó directamente '
            'este mismo PDF publicado el 23 de abril de 2019 como programa electoral vigente.',
        )
    return {
        'id': 'pum-j', 'partido': 'Por Un Mundo Más Justo', 'siglas': 'PUM+J',
        'color': '#F6C293', 'claro': '#fdf0e4',
        'programa': '40 medidas por un mundo más justo',
        'subtitulo': 'Programa electoral de Por Un Mundo Más Justo para las elecciones generales de '
                     + ('noviembre de 2019' if es_10n else 'abril de 2019'),
        'elecciones': 'Elecciones generales · ' + ('10 de noviembre de 2019' if es_10n else '28 de abril de 2019'),
        'pdf': '/programas/pum-j-programa-2019.pdf', 'paginas': 20, 'fecha': '2019-04-23',
        'fuente': 'https://www.porunmundomasjusto.es/wp-content/uploads/2019/04/'
                  'PROGRAMA-ELECTORAL-POR-UN-MUNDO-MAS-JUSTO-ELECCIONES-2019.pdf',
        'total': TOTAL, 'unidad': 'medida',
        'presentacion': '«El fin de la pobreza en el mundo es una decisión política». Desde el año 2004 trabajamos con '
                        'pasión por la construcción de un mundo más justo.',
        'presentacion_titulo': 'Por un mundo más justo',
        'retoques_titulos': {'estado de bienestar': 'Estado de bienestar'},
        'observaciones': obs,
        'categorias': {
            1: 'democracia', 2: 'inmigracion', 3: 'exterior', 4: 'fiscalidad', 5: 'empleo',
            6: 'social', 7: 'educacion', 8: 'vivienda', 9: 'exterior', 10: 'sanidad',
            11: 'energia', 12: 'educacion', 13: 'seguridad',
        },
        'excepciones': {
            'fiscalidad': [2, 29, 30, 38],
            'justicia': [17],
            'familia': [20, 21],
            'innovacion': [22],
            'vivienda': [26],
            'defensa': [34],
            'territorio': [40],
        },
        'cifras': [
            {'valor': '50 €', 'unidad': 'billete máximo', 'texto': 'retirar billetes superiores a 50 euros para frenar el mercado negro',
             'contexto': 'billetes superiores a 50€'},
            {'valor': '6 meses', 'unidad': 'de estancia', 'texto': 'tiempo mínimo para pedir permiso de residencia por trabajo (frente a 3 años)',
             'contexto': 'Reducir de 3 años a seis meses'},
            {'valor': '0,7 %', 'unidad': 'del PIB anual', 'texto': 'para Ayuda Oficial al Desarrollo',
             'contexto': '0.7% del PIB anual'},
            {'valor': '20', 'unidad': 'jueces / 100.000 hab.', 'texto': 'duplicar la plantilla judicial hasta el nivel de Portugal',
             'contexto': '20 jueces por cada cien mil habitantes'},
            {'valor': '30', 'unidad': 'horas semanales', 'texto': 'jornada laboral máxima hacia la que avanzar de forma progresiva',
             'contexto': 'jornada hasta 30 horas semanales'},
            {'valor': '300 €', 'unidad': 'al mes', 'texto': 'ayuda al alquiler y transporte público gratuito para estudiantes universitarios y de FP',
             'contexto': 'ayuda mensual al alquiler de 300 €'},
            {'valor': '300 %', 'unidad': 'del IBI', 'texto': 'Impuesto a la Vivienda Desocupada desde la cuarta propiedad (y 100 % de desgravación al alquilar)',
             'contexto': 'equivalente al 300% del valor del IBI'},
        ],
        'plazos': [
            {'plazo': 'Septiembre de 2019', 'texto': 'Presentar plan de acción de la Agenda 2030 en el Foro Político de Alto Nivel',
             'prueba': 'septiembre de 2019'},
        ],
        'orden_plazos': ['Septiembre de 2019'],
        'deroga': {},
    }


if __name__ == '__main__':
    es_10n = len(sys.argv) > 2 and 'repeticiones' in sys.argv[2].replace('\\', '/')
    ejecutar(configurar(es_10n), parse)
