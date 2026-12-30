"""Extrae «+ de 155 propostes pels drets socials, per la República i per l’Assemblea Constituent!» de la CUP-CC (21D de 2017, 73 páginas, catalán).

Copia de la Biblioteca del Parlament de Catalunya en Memòria Digital de Catalunya (id 23562).
El PDF (2017-12-04) tiene:
- Portada y sumario (págs. 1-4), contexto y marco político (A-B, págs. 5-18).
- Parte C «Drets socials i polítics, República i Assemblea Constituent» (págs. 19-73) con 30 apartados numerados
  repartidos en VIII (12 sobiranies), IX (13 eixos de Model de República) y X (5 apartados de Poder popular).
- Las propuestas están en listas con viñeta «•» dentro de cada apartado.

Uso: python scripts/programas/extract_cup_cat_2017.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
from prog_lib import ejecutar  # noqa: E402

BLOQUES = [
    (1, 20, 'Sobirania econòmica', 'fiscalidad'),
    (2, 23, 'Sobirania energètica i béns comuns naturals', 'energia'),
    (3, 25, 'Sobirania alimentària i sector primari', 'rural'),
    (4, 27, 'Sobirania sobre les infraestructures bàsiques', 'infraestructuras'),
    (5, 30, 'Sobirania mediàtica', 'identidad'),
    (6, 31, 'Cap a la sobirania sanitària', 'sanidad'),
    (7, 32, 'Sobirania educativa', 'educacion'),
    (8, 38, 'Sobirania en les cures i pensions públiques', 'social'),
    (9, 39, 'Sobirania residencial', 'vivienda'),
    (10, 41, 'Sobirania cultural', 'identidad'),
    (11, 43, 'Sobirania tecnològica', 'innovacion'),
    (12, 44, 'Sobirania i poder judicial', 'justicia'),
    (13, 46, 'Per una república feminista', 'social'),
    (14, 48, 'Per una República amb corrupció zero', 'justicia'),
    (15, 49, 'Per una República amb pobresa zero', 'social'),
    (16, 50, 'Per una república desmilitaritzada', 'defensa'),
    (17, 51, 'Per una República ecologista', 'energia'),
    (18, 57, 'Per una república lliure de LGTBI-fòbia', 'social'),
    (19, 57, 'Per una república no depredada pel turisme', 'innovacion'),
    (20, 61, 'Per una república antiracista', 'inmigracion'),
    (21, 62, 'Per una República amb drets laborals', 'empleo'),
    (22, 64, 'Per una República amb drets i llibertats', 'democracia'),
    (23, 65, 'Drets de les catalanes a l’exterior', 'exterior'),
    (24, 66, 'Per una república inclusiva', 'social'),
    (25, 67, 'Per una república que defensi els drets dels animals', 'rural'),
    (26, 68, 'El poder popular', 'democracia'),
    (27, 68, 'El procés constituent i l’Assemblea Constituent', 'democracia'),
    (28, 69, 'Noves institucions per a la nova República', 'democracia'),
    (29, 70, 'Cap a una República dels Països Catalans', 'territorio'),
    (30, 71, 'Per una Europa i una Mediterrània de la pau', 'exterior'),
]

# Section heading prefixes to detect exact transitions on pages 20..73
HEAD_KEYS = [
    (1, 'Sobirania econòmica'),
    (2, 'Sobirania energètica'),
    (3, 'Sobirania alimentària'),
    (4, 'Sobirania sobre totes les infraestructures'),
    (5, 'Sobirania mediàtica'),
    (6, 'Cap a la sobirania sanitària'),
    (7, 'Sobirania educativa'),
    (8, 'Sobirania en les cures'),
    (9, 'Sobirania residencial'),
    (10, 'Sobirania cultural'),
    (11, 'Sobirania tecnològica'),
    (12, 'Sobirania i poder judicial'),
    (13, 'Per una república feminista'),
    (14, 'Per una República amb corrupció zero'),
    (15, 'Per una República amb pobresa zero'),
    (16, 'Per una república desmilitaritzada'),
    (17, 'Per una República ecologista'),
    (18, 'Per una república lliure de LGTBI'),
    (19, 'Per una república no dep'),
    (20, 'Per una república antiracista'),
    (21, 'Per una República amb drets laborals'),
    (22, 'Per una República amb drets i llibertats'),
    (23, 'Per una República que defensi els drets de les catalanes'),
    (24, 'Per una república inclusiva'),
    (25, 'Per una república que defensi els drets dels animals'),
    (26, 'El poder popular'),
    (27, 'El procés constituent i l’Assemblea Constituent'),
    (28, 'Noves institucions per a la nova República'),
    (29, 'Cap a una República dels Països Catalans'),
    (30, 'Per una Europa i una Mediterrània'),
]


def limpia_cat(txt):
    txt = txt.replace('ﬁ', 'fi').replace('ﬂ', 'fl').replace('\xa0', ' ').replace('\t', ' ')
    txt = re.sub(r'([A-Za-zÀ-ÿ])•([A-Za-zÀ-ÿ])', r'\1·\2', txt)
    return re.sub(r'\s+', ' ', txt).strip()


def parse(doc):
    apartados = [{'titulo': tit, 'pagina': pag} for _, pag, tit, _ in BLOQUES]
    puntos = []
    bloque = 0
    actual = None
    next_idx = 0

    for pno in range(20, len(doc) + 1):
        page = doc[pno - 1]
        lines = []
        for b in page.get_text('dict')['blocks']:
            if b.get('type') != 0:
                continue
            for l in b['lines']:
                spans = sorted((s for s in l['spans'] if s['text'].strip()), key=lambda s: s['bbox'][0])
                if not spans:
                    continue
                y0 = min(s['bbox'][1] for s in spans)
                x0 = min(s['bbox'][0] for s in spans)
                if y0 > 790:
                    continue
                sz = max(s['size'] for s in spans)
                bold = any('Bold' in s['font'] for s in spans)
                txt = limpia_cat(''.join(s['text'] for s in spans))
                if not txt or re.fullmatch(r'\d{1,3}', txt):
                    continue
                lines.append((y0, x0, sz, bold, txt))
        lines.sort(key=lambda r: (round(r[0], 1), r[1]))

        for y0, x0, sz, bold, txt in lines:
            # Check section heading match
            matched_head = False
            for idx in range(next_idx, min(next_idx + 3, len(HEAD_KEYS))):
                bid, key = HEAD_KEYS[idx]
                if key.lower() in txt.lower() and (bold or sz >= 11.5):
                    if actual:
                        puntos.append(actual)
                        actual = None
                    bloque = bid
                    apartados[bid - 1]['pagina'] = pno
                    next_idx = idx + 1
                    matched_head = True
                    break
            if matched_head or bloque == 0:
                continue

            # New numbered narrative paragraph closes any open bullet
            if re.match(r'^\d{2,3}\.\s+', txt):
                if actual:
                    puntos.append(actual)
                    actual = None
                continue

            if txt.startswith(('•', '▪', '– ', '- ')):
                if actual:
                    puntos.append(actual)
                body = re.sub(r'^[•▪–-]\s*', '', txt).strip()
                if body:
                    actual = {'apartado': bloque, 'pagina': pno, 'piezas': [body]}
                else:
                    actual = None
            elif actual is not None:
                actual['piezas'].append(txt)

    if actual:
        puntos.append(actual)

    # Prune any empty blocks and renumber
    used = sorted({p['apartado'] for p in puntos})
    remap = {old: new for new, old in enumerate(used, 1)}
    new_apartados = [apartados[old - 1] for old in used]
    new_puntos = [{**p, 'apartado': remap[p['apartado']]} for p in puntos]
    CFG['categorias'] = {remap[old]: BLOQUES[old - 1][3] for old in used}
    return new_apartados, new_puntos


CFG = {
    'id': 'cup',
    'partido': 'Candidatura d’Unitat Popular - Crida Constituent',
    'siglas': 'CUP',
    'resultados': ['CUP'],
    'color': '#ffed00',
    'claro': '#fff7a3',
    'programa': '+ de 155 propostes',
    'subtitulo': 'Programa polític de la CUP-CC per a les eleccions del 21 de desembre de 2017: pels drets socials, per la República i per l’Assemblea Constituent',
    'elecciones': 'Elecciones al Parlament de Catalunya · 21 de diciembre de 2017',
    'pdf': '/programas/cup-mes-de-155-propostes-2017.pdf',
    'fuente': 'https://mdc.csuc.cat/digital/api/collection/eleccionsprog/id/23562/download',
    'paginas': 73,
    'fecha': '2017-12-04',
    'unidad': 'propuesta',
    'observaciones': [
        'Copia de la Biblioteca del Parlament de Catalunya en Memòria Digital de Catalunya (id 23562). En catalán, sin traducción al castellano. Recoge las propuestas con viñeta de la parte C (secciones VIII, IX y X).',
    ],
    'presentacion': (
        'Programa polític de la CUP - Crida Constituent per a les eleccions del 21 de desembre de 2017, articulat '
        'al voltant de la construcció de les sobiranies, els drets socials i polítics, el model de República '
        'feminista, ecologista i antiracista, i la convocatòria d’una Assemblea Constituent.'
    ),
    'categorias': {bid: cat for bid, _, _, cat in BLOQUES},
    'excepciones': {},
    'cifras': [
        {
            'valor': '100 %',
            'unidad': 'titularidad, provisión y gestión pública de la sanidad',
            'texto': 'Sistema sanitario único 100 % público',
            'contexto': 'Un únic sistema sanitari públic de titularitat, provisió i gestió 100% pública',
        },
        {
            'valor': '20 %',
            'unidad': 'reserva de vivienda en nuevas construcciones privadas',
            'texto': 'Reserva obligatoria en obra nueva',
            'contexto': 'establir un percentatge de reserva del 20%',
        },
        {
            'valor': '55 %',
            'unidad': 'impuesto sobre el juego',
            'texto': 'Reinstauración del impuesto al juego',
            'contexto': 'Reinstaurar els impostos al joc al 55%',
        },
        {
            'valor': '45 días',
            'unidad': 'de indemnización por despido por año trabajado (tope 42 mensualidades)',
            'texto': 'Indemnización por despido',
            'contexto': 'Indemnització de 45 dies per any amb un topall de 42 mesades',
        },
        {
            'valor': '6 meses',
            'unidad': 'de permiso obligatorio de maternidad y de paternidad',
            'texto': 'Permisos parentales iguales de 6 meses',
            'contexto': 'suspensió obligatòria de 6 mesos per a la mare i de 6 mesos per al pare',
        },
        {
            'valor': '30 h',
            'unidad': 'jornada laboral semanal objetivo (transición inmediata a 35 h)',
            'texto': 'Reducción de la jornada laboral',
            'contexto': 'fita les 30 hores setmanals',
        },
        {
            'valor': '1.200 €',
            'unidad': 'salario mínimo interprofesional',
            'texto': 'Salario mínimo de 1.200 €',
            'contexto': 'salari mínim interporfessional de 1.200 €',
        },
    ],
    'plazos': [
        {
            'plazo': 'Inmediato',
            'texto': 'Suspender el pago de la deuda',
            'prueba': 'Suspendre immediatament el pagament del deute',
        },
        {
            'plazo': 'Inmediato',
            'texto': 'Prohibir todos los desahucios de alquiler e hipoteca',
            'prueba': 'Prohibir immediatament tots els desnonaments',
        },
        {
            'plazo': 'Inmediato',
            'texto': 'Moratoria sobre nuevas construcciones de alojamiento turístico',
            'prueba': 'Establir immediatament una moratòria sobre noves construccions',
        },
        {
            'plazo': '2018-2020',
            'texto': 'No renovar los conciertos educativos que finalizan contrato',
            'prueba': 'finalitzen contracte entre 2018 i 2020',
        },
    ],
    'orden_plazos': ['Inmediato', '2018-2020'],
    'deroga': {
        'Derogar el Pla de Gestió de Conques Internes': 'Pla de Gestió de Conques Internes',
        'Derogar la Llei d’estrangeria': 'Ley de Extranjería',
    },
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
