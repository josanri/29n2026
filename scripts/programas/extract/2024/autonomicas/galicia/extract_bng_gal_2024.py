"""BNG, Parliament of Galicia, 18 February 2024.

    python scripts/extract_bng_gal_2024.py PDF .../programas/bng.json [--depurar FILE]

Prose in Galician with lists. «Eixo N» opens a block and a short title in Gill Sans Bold a section. A proposal is a
point of a list («•», «-», «—»); «◦» opens a sub-point of the point before. A gap between lines ends the point.
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re

from regional_generic import main

TERRITORIES = {'Galicia': r'\bGalicia\b|\bgaleg|\bGaliza\b', 'España': r'\bEspa[ñn]a\b|\bEstado\b',
               'Unión Europea': r'\bUnión Europea\b|\bUE\b|\bEuropa\b'}
# (title, category) of each «Eixo»
AXES = {
    1: ('Un país dono de si', 'territorio'), 2: ('Un país con lingua de seu', 'identidad'),
    3: ('Un país cunha administración pública moderna, aberta e eficaz', 'administracion'),
    4: ('Un país con benestar social', 'social'), 5: ('Un país produtivo e dinámico', 'empleo'),
    6: ('Un país asentado na ciencia, no coñecemento e na tecnoloxía', 'innovacion'),
    7: ('Un país con traballo digno na nosa terra', 'empleo'),
    8: ('Un país que coida o territorio e os recursos naturais', 'energia'),
    9: ('Un país con identidade, con cultura e con historia de seu', 'identidad'),
    10: ('Un país aberto ao mundo', 'exterior'), 11: ('Un país con xustiza, con dereitos e liberdades', 'justicia'),
}
KEYWORDS = [
    (r'ensino|universi|formación profesional|ensinanzas', 'educacion'),
    (r'saúde|sanidade|sanitari|atención primaria|ambulancias|listas de espera', 'sanidad'),
    (r'vivenda', 'vivienda'), (r'vellez|dependencia|coidad|benestar social|servizos sociais|discapacidade', 'social'),
    (r'infancia|mocidade|familia|natalidade', 'familia'), (r'lume|incendi|emerxencia(?! ambiental)', 'emergencias'),
    (r'agrari|lácteo|vitivin|gandeir|rural|monte|pesca|marisqueo|hortofrut|pataca|pastoreo', 'rural'),
    (r'comercio|turismo|industri|emprego|cooperativ|autónom|artesan', 'empleo'),
    (r'enerx|eólic|clima|biodiversidade|animais|residuos|ambiental', 'energia'),
    (r'mobilidade|transporte|ferro|estrada|auga|portos|infraestrutur|dixital', 'infraestructuras'),
    (r'territorio|axenda urbana', 'territorio'), (r'cultura|deporte|patrimonio|lingua', 'identidad'),
    (r'facenda|fiscal|financiamento', 'fiscalidad'), (r'memoria|democr|participación', 'democracia'),
    (r'igualdade|muller|feminis|lgbt', 'social'), (r'inmigra|migrant|emigra', 'inmigracion'),
    (r'xustiza', 'justicia'), (r'seguridade', 'seguridad'),
]
state = {'y': 0, 'page': 0}
POINT = re.compile(r'^[•●▪—-]\s+(.*)')


def heading(row):
    text, size = row['text'], row['size']
    if row['y'] > 790 or row['size'] <= 7:
        return 'ignore', text
    axis = re.match(r'^E[Ii][Xx][Oo] ?(\d{1,2})\s?[:.]', text)
    if axis:
        return 'block', AXES[int(axis.group(1))][0]
    title = (size >= 13 or 'Bold' in row['font']) and row['x'] < 165 and text[:1].isupper() and len(text) < 75
    # Lines in bold that are the start of a paragraph, not a title.
    false = re.match(r'^(Investimentos Estr|Consorcio|Rede galega|Asemade|Emigración total|Emprego da vivenda)', text)
    if title and not false and not POINT.match(text) and not text.endswith(('.', ':', ',')) and not re.match(r'^(\d|[a-z]\))', text):
        return 'section', text
    return None


def mark(row):
    found = POINT.match(row['text'])
    if not found:
        return None
    state.update(y=row['y'], page=row['page'])
    return found.group(1)


def follows(row, first):
    same = row['page'] == state['page']
    near = same and 0 < row['y'] - state['y'] < 20
    sub = row['text'].startswith('◦') and (not same or 0 < row['y'] - state['y'] < 40)
    # The first line of a new page continues the point when it starts in lowercase.
    turned = not same and row['text'][:1].islower()
    if near or sub or turned:
        state.update(y=row['y'], page=row['page'])
        return True
    return False


FIGURES = [
    ('25 %', 'del gasto sanitario', 'Atención Primaria en la legislatura', 'chegar ao 25% do destinado a sanidade'),
    ('7 %', 'del PIB', 'Objetivo de inversión en educación', 'progresivamente, o 7% do PIB'),
    ('1,5 %', 'del PIB', 'Referencia para el sistema universitario', 'como referencia o 1,5% do PIB'),
    ('20', 'euros por hora', 'Financiación de la ayuda en el hogar', 'até alcanzar os 20 euros/hora'),
    ('6 %', 'del presupuesto de la CRTVG', 'Apoyo a la creación audiovisual', 'Investimento do 6% do orzamento anual'),
]

CONFIG = {
    'figures': FIGURES,
    'pages': (5, 198), 'top': 30, 'heading': heading, 'mark': mark, 'follows': follows, 'territories': TERRITORIES,
    'keywords': [(re.escape(t), c) for t, c in AXES.values()] + KEYWORDS,
    'category': lambda section: (next((c for k, c in KEYWORDS if re.search(k, section['title'], re.I)), None)
                                 or AXES[max(n for n, p in PAGES.items() if p <= section['page'])][1]),
    'presentation': (3,), 'presentation_title': 'Introdución',
    'head': {
        'id': 'bng', 'partido': 'Bloque Nacionalista Galego', 'siglas': 'BNG', 'comunidad': 'Galicia',
        'color': '#76b6de', 'colorClaro': '#cde5f4', 'programa': 'Programa de goberno',
        'subtitulo': 'Programa do BNG para as eleccións ao Parlamento de Galicia do 18 de febreiro de 2024',
        'elecciones': 'Elecciones al Parlamento de Galicia · 18 de febrero de 2024',
        'pdf': '/programas/bng-programa-de-goberno-2024.pdf',
        'fuentePdf': 'https://estaticos-cdn.prensaiberica.es/epi/public/content/file/original/2024/0207/17/bng-programa-goberno-pdf.pdf',
        'fechaPdf': '2024-02-06',
        'notaMetodo': 'El PDF no se ha obtenido de la web del partido, sino de la copia que publicó Prensa Ibérica ({pdf}). El programa está en gallego y aquí se reproduce sin traducir. No numera medidas: cada punto de sus listas es aquí una propuesta ({n} en total) y la prosa entre listas queda fuera. La categoría sale del título del apartado. Los colectivos, las palancas y los territorios se detectan con palabras clave. El número de página es el del PDF.',
        'observaciones': ['La fuente es una copia publicada por Prensa Ibérica, no la web del partido.'],
        'unidadMedida': 'propuesta', 'unidadMedidas': 'propuestas',
    },
}
# First page of each «Eixo».
PAGES = {1: 5, 2: 17, 3: 22, 4: 27, 5: 75, 6: 124, 7: 133, 8: 143, 9: 172, 10: 187, 11: 193}

if __name__ == '__main__':
    main(CONFIG)
