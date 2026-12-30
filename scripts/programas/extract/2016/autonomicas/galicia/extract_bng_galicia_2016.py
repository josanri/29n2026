"""Extrae o programa electoral do BNG para as eleccións ao Parlamento de Galiza do 25 de setembro de 2016 (102 páxinas).

PDF oficial en galego («Galiza Con—tigo», Adobe InDesign, 12 de setembro de 2016, bng.gal).
Estrutura:
- Páxinas 1-2: portada.
- Páxinas 3-7: índice de 16 capítulos.
- Páxinas 8-9: presentación / transición.
- Páxinas 10-102: 16 bloques temáticos numerados («1. SOBERANÍA...» a «16. DEMOCRACIA, DEREITOS E LIBERDADES»).
  As propostas van encabezadas por raia («—») ou, no capítulo 11 (Memoria histórica), por puntos numerados (1..5).

Uso: python scripts/programas/extract_bng_galicia_2016.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

BLOQUES_META = [
    (1, 'Soberanía: única saída para conquistar un futuro de igualdade, traballo e democracia'),
    (2, 'Modelo económico ao servizo do pobo'),
    (3, 'Propostas para unha Galiza de futuro, desde a confianza nas capacidades de Galiza e ao servizo das maiorías sociais'),
    (4, 'Emprego digno na nosa terra'),
    (5, 'Servizos públicos de calidade'),
    (6, 'Políticas feministas e LGTBI para unha Galiza da igualdade'),
    (7, 'Coidado e recuperación do medio'),
    (8, 'Ordenación do territorio e transporte'),
    (9, 'Lingua'),
    (10, 'Cultura'),
    (11, 'Memoria histórica'),
    (12, 'Medios públicos para un espazo galego de comunicación'),
    (13, 'Deporte, actividade física e tempo libre'),
    (14, 'Galiza no mundo'),
    (15, 'A mocidade galega, motor do país'),
    (16, 'Democracia, dereitos e liberdades'),
]

CAT_BLOQUE = {
    1: 'territorio',
    2: 'fiscalidad',
    3: 'innovacion',
    4: 'empleo',
    5: 'social',
    6: 'social',
    7: 'energia',
    8: 'infraestructuras',
    9: 'identidad',
    10: 'identidad',
    11: 'identidad',
    12: 'identidad',
    13: 'identidad',
    14: 'exterior',
    15: 'empleo',
    16: 'democracia',
}

CAP_RE = [
    (1, re.compile(r'^1\.\s+SOBERANÍA')),
    (2, re.compile(r'^2\.\s+MODELO ECONÓMICO')),
    (3, re.compile(r'^3\.\s+PROPOSTAS PARA UNHA GALIZA')),
    (4, re.compile(r'^4\.\s+EMPREGO DIGNO')),
    (5, re.compile(r'^5\.\s+SERVIZOS PÚBLICOS')),
    (6, re.compile(r'^6\.\s+POLÍTICAS FEMINISTAS')),
    (7, re.compile(r'^7\.\s+COIDADO E RECUPERACIÓN')),
    (8, re.compile(r'^8\.\s+ORDENACIÓN DO TERRITORIO')),
    (9, re.compile(r'^9\.\s+LINGUA\b')),
    (10, re.compile(r'^10\.\s+CULTURA\b')),
    (11, re.compile(r'^11\.\s+MEMORIA HISTÓRICA')),
    (12, re.compile(r'^12\.\s+MEDIOS PÚBLICOS')),
    (13, re.compile(r'^13\.\s+DEPORTE')),
    (14, re.compile(r'^14\.\s+GALIZA NO MUNDO')),
    (15, re.compile(r'^15\.\s+A MOCIDADE GALEGA')),
    (16, re.compile(r'^16\.\s+DEMOCRACIA')),
]


def _limpia(texto):
    texto = texto.replace('\u00a0', ' ').replace('\u00ad', '')
    return re.sub(r'[ \t]+', ' ', texto).strip()


def _unir(lineas):
    res = ''
    for x in lineas:
        x = _limpia(x)
        if not x:
            continue
        if res and re.search(r'[a-záéíóúñ]-$', res) and re.match(r'[a-záéíóúñ]', x):
            res = res[:-1] + x
        else:
            res = f'{res} {x}'.strip()
    return res


def parse(doc):
    assert len(doc) == 102, f'Esperadas 102 páxinas, hai {len(doc)}'
    apartados = []
    vistos = set()
    puntos = []
    bloque_actual = 0
    sub_cat = None
    actual = None

    def cerrar():
        nonlocal actual
        if actual is None:
            return
        txt = _unir(actual['piezas'])
        if txt:
            puntos.append({
                'apartado': actual['apartado'],
                'pagina': actual['pagina'],
                'piezas': [txt],
                '_cat': actual['cat'],
            })
        actual = None

    for pag in range(10, len(doc) + 1):
        page = doc[pag - 1]
        blocks = sorted(page.get_text('blocks'), key=lambda b: (round(b[1], 1), round(b[0], 1)))
        for b in blocks:
            if b[6] != 0:
                continue
            y0, y1 = b[1], b[3]
            if y0 < 80 or y0 > 740:
                continue
            lineas = [_limpia(l) for l in b[4].splitlines() if _limpia(l)]
            if not lineas:
                continue
            primera = lineas[0]

            # Detectar inicio de capítulo
            nuevo_cap = None
            for num, rx in CAP_RE:
                if num not in vistos and rx.match(primera):
                    nuevo_cap = num
                    break
            if nuevo_cap is not None:
                cerrar()
                vistos.add(nuevo_cap)
                bloque_actual = nuevo_cap
                sub_cat = None
                apartados.append({'titulo': BLOQUES_META[nuevo_cap - 1][1], 'pagina': pag})
                continue

            if bloque_actual == 0:
                continue

            # Subtítulos de sección nos bloques 3 e 5 para afinar a categoría
            if bloque_actual == 3:
                if any(re.match(r'^[ABFG]\.\s+', l) for l in lineas):
                    sub_cat = 'innovacion'
                elif any(re.match(r'^C\.\s+ENERX', l, re.I) for l in lineas):
                    sub_cat = 'energia'
                elif any(re.match(r'^[DE]\.\s+(MEDIO|PESCA)', l, re.I) for l in lineas):
                    sub_cat = 'rural'
            elif bloque_actual == 5:
                if re.match(r'^A\.\s+SANIDADE', primera, re.I):
                    sub_cat = 'sanidad'
                elif re.match(r'^B\.\s+ENSINO', primera, re.I):
                    sub_cat = 'educacion'
                elif re.match(r'^C\.\s+SERVIZOS', primera, re.I):
                    sub_cat = 'social'
                elif re.match(r'^D\.\s+GARANTIR', primera, re.I):
                    sub_cat = 'vivienda'
                elif re.match(r'^E\.\s+SALVAMENTO', primera, re.I):
                    sub_cat = 'emergencias'

            # Proposta con raia «—»
            if primera.startswith('—') and not re.fullmatch(r'—\d+', primera):
                cerrar()
                lineas[0] = primera[1:].strip()
                actual = {'apartado': bloque_actual, 'pagina': pag, 'piezas': lineas, 'cat': sub_cat}
                if y1 < 710:
                    cerrar()
                continue

            # Capítulo 11 (Memoria histórica) usa 5 puntos numerados «1. ...» a «5. ...»
            if bloque_actual == 11 and re.match(r'^[1-5]\.\s+[A-ZÁÉÍÓÚÑ]', primera):
                cerrar()
                lineas[0] = re.sub(r'^[1-5]\.\s+', '', primera)
                actual = {'apartado': bloque_actual, 'pagina': pag, 'piezas': lineas, 'cat': None}
                if y1 < 710:
                    cerrar()
                continue

            # Capítulo 16 (Democracia, dereitos e liberdades): parágrafos directos sen raia até «PROGRAMA ABERTO»
            if bloque_actual == 16:
                if primera == 'PROGRAMA ABERTO':
                    cerrar()
                    bloque_actual = 0
                    continue
                cerrar()
                actual = {'apartado': 16, 'pagina': pag, 'piezas': lineas, 'cat': None}
                cerrar()
                continue

            # Continuación dunha proposta partida entre dúas páxinas
            if actual is not None and y0 < 170 and re.match(r'^[a-záéíóúñ,.;:)]', primera):
                actual['piezas'].extend(lineas)
                if y1 < 710:
                    cerrar()
                continue

            cerrar()

    cerrar()
    assert len(apartados) == 16, f'Esperados 16 bloques, atopados {len(apartados)}'
    exc = {}
    for idx, p in enumerate(puntos, 1):
        cat = p.pop('_cat')
        if cat and cat != CAT_BLOQUE[p['apartado']]:
            exc.setdefault(cat, []).append(idx)
    CFG['excepciones'] = exc
    return apartados, puntos


CFG = {
    'id': 'bng',
    'partido': 'Bloque Nacionalista Galego',
    'siglas': 'BNG',
    'comunidad': 'Galicia',
    'color': '#5bb5e6',
    'claro': '#e8f6fd',
    'programa': 'Galiza Contigo',
    'subtitulo': 'Programa electoral do BNG para as eleccións ao Parlamento de Galiza do 25 de setembro de 2016',
    'elecciones': 'Elecciones al Parlamento de Galicia · 25 de septiembre de 2016',
    'pdf': '/2016/autonomicas/galicia/programas/bng-galiza-contigo-2016.pdf',
    'fuente': 'https://www.bng.gal/media/bnggaliza/files/2016/09/12/programa_electoral_galegas_2016.pdf',
    'paginas': 102,
    'fecha': '2016-09-12',
    'total': 613,
    'unidad': 'propuesta',
    'presentacion_titulo': 'A Galiza que queremos',
    'presentacion': '',
    'observaciones': [
        'Programa electoral oficial do BNG para as eleccións ao Parlamento de Galiza do 25 de setembro de 2016 (102 páxinas), en galego sen tradución ao castelán.',
        'Recolle as propostas con raia («—») dos capítulos 1 a 15, os 5 puntos numerados do capítulo 11 (Memoria histórica) e os 12 parágrafos de medidas do capítulo 16 (Democracia, dereitos e liberdades); os parágrafos introdutorios en prosa non se contan.',
    ],
    'categorias': CAT_BLOQUE,
    'excepciones': {},
    'cifras': [
        {'valor': '100 millóns €', 'unidad': 'base impoñíbel',
         'texto': 'Gravame adicional no Imposto sobre Sociedades para bases que superen os 100 millóns de euros',
         'contexto': 'superen os 100 millóns de euros'},
        {'valor': '10 %', 'unidad': 'dos ingresos do fogar',
         'texto': 'Lei de pobreza enerxética para unidades de convivencia que destinan máis do 10 % dos ingresos',
         'contexto': 'destinan máis do 10% dos seus'},
        {'valor': '35 horas', 'unidad': 'semanais',
         'texto': 'Redución da xornada laboral até as 35 horas semanais sen redución de salario',
         'contexto': 'xornada laboral até as 35 horas semanais'},
        {'valor': '24 horas', 'unidad': 'hemodinámica en Lugo',
         'texto': 'Prestación da especialidade de hemodinámica 24 horas en Lugo',
         'contexto': 'hemodinámica 24 horas en Lugo'},
        {'valor': '24 horas', 'unidad': 'hemodinámica en Ourense',
         'texto': 'Prestación da especialidade de hemodinámica 24 horas en Ourense',
         'contexto': 'hemodinámica 24 horas en Ourense'},
        {'valor': '0 a 18 anos', 'unidad': 'ensino gratuíto',
         'texto': 'Educación como servizo público universal e gratuíto de 0 a 18 anos',
         'contexto': 'servizo público universal e gratuíto de 0 a 18 anos'},
    ],
    'plazos': [
        {'plazo': 'Inmediato', 'texto': 'Calendario de inicio inmediato para o Plan xeral de normalización da lingua galega',
         'prueba': 'calendario de inicio inmediato'},
        {'plazo': 'Urxente', 'texto': 'Derrogación urxente do Decreto 79/2010 sobre a lingua no ensino',
         'prueba': 'Derrogación urxente do Decreto 79/2010'},
    ],
    'orden_plazos': ['Inmediato', 'Urxente'],
    'deroga': {
        'Derrogar as subidas dos tipos impositivos no IVE': 'Subidas dos tipos do IVE',
        'derrogación do “imposto ao sol”': 'Imposto ao sol',
        'derrogación do Real Decreto-Lei 1/2012': 'Real Decreto-Lei 1/2012 (primas renovábeis)',
        'derrogando as Sociedades de Fomentos Forestal': 'Sociedades de Fomento Forestal (SOFOR)',
        'derrogando as últimas reformas do sistema público de pensións': 'Reformas do sistema público de pensións',
        'Nova lei de Garantías de Prestación Sanitaria, derrogando a actual': 'Lei de Garantías de Prestación Sanitaria',
        'Derrogar a LOMCE': 'LOMCE',
        'Derrogación da normativa pola que se modifican os plans de estudos do ensino universitario': 'Decreto universitario 3+2',
        'Derrogación urxente do Decreto 79/2010': 'Decreto 79/2010 (plurilingüismo no ensino)',
    },
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
