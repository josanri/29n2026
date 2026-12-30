"""Extrae el programa de ERC para las elecciones al Parlamento Europeo (13J 1999, 14 páginas, en catalán).

Maquetación del PDF (ITC Franklin Gothic, doble columna en páginas 2 a 14):
- Página 1: portada (sin texto extraíble).
- Página 2 (numerada 1): «INTRODUCCIÓ» (presentación).
- Páginas 3 a 9 (numeradas 2 a 8): 8 apartados temáticos numerados (`1` a `8`) con párrafo introductorio
  y 46 propuestas numeradas (`1.1`..`8.5`).
- Páginas 10 a 14 (numeradas 9 a 13): «65 PUNTS INSTITUCIONALS PER AL PROGRAMA ELECTORAL», en tres
  secciones (`A)`, `B)`, `C)`, con subapartados `a)`..`d)` en `C)`), numeradas del `1.` al `65.`.

Uso: python scripts/programas/extract_erc_eu_1999.py [pdf] [salida.json] [--depurar volcado.txt]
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
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pymupdf
from prog_lib import COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias, frase_con, limpiar

ROOT = Path(__file__).resolve().parents[5]
DEFAULT_PDF = ROOT / 'public/1999/europeas/programas/erc-europeas-1999.pdf'
DEFAULT_OUT = ROOT / 'src/data/1999/europeas/programas/erc.json'

SEC_TITLES = {
    1: "L'Europa dels ciutadans i de les ciutadanes",
    2: "L'especificitat cultural",
    3: "Una aposta ferma per a l'accés a l'educació i al treball",
    4: "El repte de la mundialització de l'economia",
    5: 'La protecció del medi ambient',
    6: "Redefinició de l'Europa de l'euro",
    7: "Construir l'Europa política",
    8: "L'Europa de la pau, els drets humans i la solidaritat",
}

PART2_SECTIONS = {
    'A': "Defensa de l'autogovern a Europa: mesures a prendre a l'Estat",
    'B': "Defensa de l'autogovern a Europa: mesures a nivell de la Unió Europea",
    'C': 'Disseny institucional de la Unió Europea',
}

SUBAPARTADOS_C = [
    ('a', 'Respecte de les identitats'),
    ('b', 'Un funcionament més democràtic'),
    ('c', 'Europa social i sostenible'),
    ('d', 'Propostes en relació amb les Institucions de la Unió Europea'),
]

CAT_DEFAULT = {
    '1.1': 'democracia',
    '1.2': 'identidad',
    '1.3': 'empleo',
    '1.4': 'innovacion',
    '1.5': 'energia',
    '1.6': 'administracion',
    '1.7': 'democracia',
    '1.8': 'exterior',
    '2.1': 'territorio',
    '2.2': 'territorio',
    '2.3': 'democracia',
}

CAT_REGLAS = [
    ('inmigracion', ('nouvinguts', 'nova ciutadania', 'estrangers', 'immigra', 'refugi', 'asil')),
    ('emergencias', ('incendis forestals', 'catàstrofes naturals')),
    ('energia', ('efecte hivernacle', 'energies renovables', 'contaminants', 'residus tòxics', 'medi ambient', 'ecològic')),
    ('rural', ('sector primari', 'política agrària', 'productes agraris', 'pesca')),
    ('fiscalidad', (r'\bfiscalitat\b', r'\bfiscal\b', r'\biva\b', 'paradisos fiscals', 'singularitat fiscal')),
    ('empleo', ('ocupació', 'treballadors', r'\batur\b', r'\baturats\b', 'salari mínim', '35 hores', 'negociació col·lectiva', 'temps de feina', 'temps de treball', 'dret de vaga')),
    ('sanidad', ('targeta de la seguretat social', 'salut', 'sanit')),
    ('identidad', ('llengües', 'llengua', 'català', 'euskera', 'patrimoni històric', 'patrimoni cultural', 'diversitat cultural', 'audiovisual', 'cinematogràfiques', 'literatura')),
    ('educacion', ('educació', 'universitat', 'estudiants', 'professorat', 'educació primària', 'educació secundària', 'títols acadèmics')),
    ('defensa', ('exèrcit europeu', 'aliança atlàntica', 'intervenció armada')),
    ('infraestructuras', ('transport públic', 'transfronterer', 'rodalies', 'metro', 'infraestructures')),
    ('justicia', ('tribunal de justícia', 'delictes', 'jurisdiccional', 'juridisccional')),
    ('innovacion', ('petites i mitjanes empreses', 'noves tecnologies', 'investigació')),
    ('exterior', ('desenvolupament', 'drets humans', 'països tercers', 'tercers països', '0,7%', '1% del pib', 'política exterior', 'cooperació', 'no ingerència', 'deure a la ingerència')),
    ('territorio', ('autogovern', 'nacions sense estat', 'lliure determinació', 'autodeterminació', 'circumscripció', 'circumscripcions', 'comunitats autònomes', 'generalitat', 'euroregions', 'insularitat', 'subsidiarietat', 'subsidarietat', 'subidiarietat', 'fons europeus', 'fons de cohesió', 'comitè de les regions', 'països catalans', 'bilateral', 'ccaa')),
    ('social', ('pobresa', 'cohesió', 'benestar', 'pensions', 'desfavorits', 'igualtat')),
    ('democracia', ('parlament europeu', 'consell', 'comissió', 'transparència', 'constitució europea', 'ciutadania europea', 'tractats')),
]

COLECTIVOS_CAT = {
    'jovenes': r'\bjoves\b|\bjoventut\b|\bjovent\b',
    'mujeres': r'\bdones\b|\bdona\b',
    'familias': r'\bfamílies\b|\bfamília\b',
    'infancia': r'\binfància\b|\bmà d\'obra infantil\b|\balumnes\b',
    'empresas': r'\bempreses\b|\bempresa\b|\bindustrials?\b',
    'autonomos': r'petites i mitjanes empreses',
    'rural': r'\bagràri[ae]s?\b|\bpescadors\b|\bsector primari\b',
    'funcionarios': r'\bfuncionaris\b|\badministració pública\b',
    'inmigrantes': r'\bnova ciutadania\b|\bimmm?igrants?\b',
    'mayores': r'\bmés grans de 45 anys\b|\bpensions de jubilació\b',
}

PALANCAS_CAT = {
    'ley': r'\bnormes\b|\bnormativa\b|\bordenament jurídic\b|\bprohibir\b|\babolir\b|\bsancionar\b|\breforma\b|\bconstitució\b|\bestatut\b|\blegislativ',
    'impuestos': r'\bfiscalitat\b|\bfiscal\b|\biva\b|\bimpost\b|\bparadisos fiscals\b',
    'gasto': r'\bfons europeus\b|\bfons de cohesió\b|\bajudes\b|\bsubvencionar\b|\bsubvenció\b|\bdestinar\b|\bpressupost|\b1% del pib\b',
    'organizacion': r'\bcrear\b|\bcreació\b|\bautoritat europea\b|\bòrgan específic\b|\balt comissionat\b|\bsegona cambra\b|\bcomissió bilateral\b|\bdelegació\b|\bcircumscripci',
    'plan': r'\bpla\b|\bestratègia\b|\bprogrames\b|\bcarta\b|\bdeclaració\b|\bmarc jurídic\b|\bmecanisme\b',
}

TERRITORIOS_CAT = {
    'Cataluña': r'\bCatalunya\b|\bcatalà\b|\bGeneralitat\b',
    'Països Catalans': r'\bPaïsos Catalans\b',
    'Euskadi': r'\bEuskadi\b|\beuskera\b|\bbasca\b',
    'Unión Europea': r'\bUnió Europea\b|\bParlament Europeu\b|\bComissió Europea\b|\bBanc Central Europeu\b|\bUE\b',
}

CIFRAS_CFG = [
    {'valor': '35 hores', 'unidad': 'jornada setmanal', 'texto': 'Reducció del temps de feina fins a les 35 hores dins la legislatura europea', 'contexto': '35 hores'},
    {'valor': '1 %', 'unidad': 'del PIB', 'texto': 'Destinar un 1 % del PIB dels països de la Unió a projectes de desenvolupament', 'contexto': '1% del PIB'},
    {'valor': '25-30', 'unidad': 'membres de la UE', 'texto': 'Reforma institucional per al funcionament adequat d’una Unió amb 25 o 30 membres', 'contexto': '25 o 30 membres'},
]

PLAZOS_CFG = [
    {'plazo': 'Aquesta legislatura', 'texto': 'Reduir la jornada de treball fins a les 35 hores dins la legislatura europea', 'prueba': '35 hores dins d\'aquesta mateixa legislatura'},
    {'plazo': 'Aquesta legislatura', 'texto': 'Possibilitar una relació directa de Catalunya i nacions sense estat amb la UE', 'prueba': 'Possibilitar en aquesta legislatura una relació directa'},
    {'plazo': 'Aquesta legislatura', 'texto': 'Promoure una reforma de les institucions de la UE per a 25 o 30 membres', 'prueba': '25 o 30 membres'},
    {'plazo': 'Pròxima legislatura', 'texto': 'Permetre que Catalunya i nacions sense estat siguin circumscripció europea', 'prueba': 'a partir de la pròxima legislatura, que aquestes nacions'},
    {'plazo': 'Dues legislatures', 'texto': 'Aconseguir una Constitució Europea simplificant els tractats', 'prueba': 'transcurs de les dues properes legislatures, una Constitució'},
    {'plazo': 'Dues legislatures', 'texto': "Destinar l'1 % del PIB de la UE a projectes de desenvolupament", 'prueba': 'termini de les dues properes legislatures, a destinar un 1% del PIB'},
    {'plazo': 'En 20 anys', 'texto': 'Reconversió dels edificis públics i habitatges socials existents a energies renovables', 'prueba': 'termini màxim de 20 anys'},
    {'plazo': 'En 20 anys', 'texto': 'Assolir un nivell de renda igual en tots els països de la Unió', 'prueba': 'pròxims 20 anys, un nivell de renda igual'},
]

ORDEN_PLAZOS = ['Aquesta legislatura', 'Pròxima legislatura', 'Dues legislatures', 'En 20 anys']


def unir_cat(piezas):
    """Une líneas en catalán preservando el guionado real y limpiando los guiones de fin de línea."""
    res = ''
    for p in piezas:
        p = p.replace('\xad', '').replace('æ', '—').strip()
        if not p:
            continue
        if re.search(r'[a-záéíóúñàèòçïü·]-$', res) and re.match(r'^[a-záéíóúñàèòçïü]', p):
            res = res[:-1] + p
        else:
            res = f'{res} {p}'.strip()
    return limpiar(res)


def cortar_titulo(texto):
    base = re.split(r'[:.]\s+', texto, maxsplit=1)[0].strip().rstrip('.,;:')
    if len(base) <= 95:
        return base
    return base[:92].rsplit(' ', 1)[0].rstrip(' ,;:') + '…'


def extraer_lineas_pagina(page, pno):
    """Devuelve líneas ordenadas por columna (x < 300 primero) y por coordenada y."""
    items = []
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = sorted(l['spans'], key=lambda s: s['bbox'][0])
            txt = ''.join(s['text'] for s in spans).strip()
            if not txt:
                continue
            x0, y0 = l['bbox'][0], l['bbox'][1]
            # Ignorar número de página al pie (y ≈ 792) y cabecera general de página 10
            if y0 > 770:
                continue
            if pno == 10 and y0 < 120:
                continue
            col = 0 if x0 < 300 else 1
            sz = round(spans[0]['size'], 1)
            bold = 'Dem' in spans[0]['font'] or 'Bold' in spans[0]['font']
            items.append((col, round(y0, 1), sz, bold, txt))
    items.sort(key=lambda t: (t[0], t[1]))
    return items


def extraer_presentacion(doc):
    piezas = []
    for _, _, sz, bold, txt in extraer_lineas_pagina(doc[1], 2):
        if bold and txt == 'INTRODUCCIÓ':
            continue
        if txt == 'maig 1999':
            continue
        piezas.append(txt)
    return unir_cat(piezas)


def clasificar(titulo, texto, sec_id):
    tl = f'{titulo} {texto}'.lower()
    for cand, kws in CAT_REGLAS:
        if any((re.search(k, tl) if k.startswith(r'\b') else k in tl) for k in kws):
            return cand
    return CAT_DEFAULT.get(sec_id, 'exterior')


def extraer_etiquetas(texto):
    cols = list(dict.fromkeys(coincidencias(texto, COLECTIVOS) + coincidencias(texto, COLECTIVOS_CAT)))
    pals = list(dict.fromkeys(coincidencias(texto, PALANCAS) + coincidencias(texto, PALANCAS_CAT)))
    ters = list(dict.fromkeys(coincidencias(texto, TERRITORIOS) + coincidencias(texto, TERRITORIOS_CAT)))
    return cols, pals, ters


def parse(doc):
    bloques = [
        {'id': 1, 'titulo': 'Programa electoral', 'lema': '', 'cita': '', 'intro': '', 'pagina': 3},
        {'id': 2, 'titulo': '65 punts institucionals per al programa electoral', 'lema': '', 'cita': '', 'intro': '', 'pagina': 10},
    ]
    secciones = []
    medidas = []

    # Bloque 1: páginas 3 a 9
    sec_lines = {}
    cur_sec_num = None
    for pno in range(3, 10):
        lines = extraer_lineas_pagina(doc[pno - 1], pno)
        i = 0
        while i < len(lines):
            col, y, sz, bold, txt = lines[i]
            if bold and sz == 12.0:
                m = re.match(r'^(\d+)\s+', txt)
                if m:
                    cur_sec_num = int(m.group(1))
                    sec_lines.setdefault(cur_sec_num, {'pagina': pno, 'items': []})
                # Saltar líneas de continuación del título en negrita 12pt
                while i + 1 < len(lines) and lines[i + 1][3] and lines[i + 1][2] == 12.0 and lines[i + 1][0] == col:
                    i += 1
                i += 1
                continue
            assert cur_sec_num is not None, f'Texto sin sección en p{pno}: {txt}'
            sec_lines[cur_sec_num]['items'].append((pno, txt))
            i += 1

    for snum in range(1, 9):
        info = sec_lines[snum]
        sid = f'1.{snum}'
        intro_piezas = []
        items = []
        cur_item = None
        for pno, txt in info['items']:
            m = re.match(rf'^{snum}\.(\d+)\s+(.*)$', txt)
            if m:
                if cur_item is not None:
                    items.append(cur_item)
                cur_item = {'pagina': pno, 'piezas': [m.group(2)]}
            elif cur_item is None:
                intro_piezas.append(txt)
            else:
                cur_item['piezas'].append(txt)
        if cur_item is not None:
            items.append(cur_item)

        secciones.append({
            'id': sid,
            'bloque': 1,
            'titulo': SEC_TITLES[snum],
            'tituloFrase': SEC_TITLES[snum],
            'intro': unir_cat(intro_piezas),
            'pagina': info['pagina'],
            'subapartados': [],
        })
        for it in items:
            texto = unir_cat(it['piezas'])
            titulo = cortar_titulo(texto)
            cols, pals, ters = extraer_etiquetas(texto)
            medidas.append({
                'n': len(medidas) + 1,
                'bloque': 1,
                'seccion': sid,
                'subapartado': None,
                'pagina': it['pagina'],
                'titulo': titulo,
                'tituloFrase': titulo,
                'texto': texto,
                'oculta': False,
                'categoria': clasificar(titulo, texto, sid),
                'colectivos': cols,
                'palancas': pals,
                'territorios': ters,
                'cifras': [],
                'plazo': None,
                'deroga': None,
            })

    # Bloque 2: páginas 10 a 14 (65 punts institucionals)
    part2_secs = {}
    cur_part = None
    cur_sub = None
    cur_pt = None

    def flush_pt():
        nonlocal cur_pt
        if cur_pt is not None:
            part2_secs[cur_pt['part']]['items'].append(cur_pt)
            cur_pt = None

    for pno in range(10, 15):
        lines = extraer_lineas_pagina(doc[pno - 1], pno)
        i = 0
        while i < len(lines):
            col, y, sz, bold, txt = lines[i]
            if bold and sz == 11.0:
                m_part = re.match(r'^([ABC])\)', txt)
                if m_part:
                    flush_pt()
                    cur_part = m_part.group(1)
                    cur_sub = None
                    part2_secs.setdefault(cur_part, {'pagina': pno, 'items': []})
                    while i + 1 < len(lines) and lines[i + 1][3] and lines[i + 1][2] == 11.0 and lines[i + 1][0] == col and not re.match(r'^[a-d]\)', lines[i + 1][4]):
                        i += 1
                    i += 1
                    continue
                m_sub = re.match(r'^([a-d])\)', txt)
                if m_sub:
                    flush_pt()
                    cur_sub = [k for k, _ in SUBAPARTADOS_C].index(m_sub.group(1))
                    while i + 1 < len(lines) and lines[i + 1][3] and lines[i + 1][2] == 11.0 and lines[i + 1][0] == col:
                        i += 1
                    i += 1
                    continue
            m_pt = re.match(r'^(\d{1,2})\.\s*(.*)$', txt)
            if m_pt:
                flush_pt()
                cur_pt = {
                    'part': cur_part,
                    'sub': cur_sub,
                    'pagina': pno,
                    'num': int(m_pt.group(1)),
                    'piezas': [m_pt.group(2)] if m_pt.group(2) else [],
                }
            elif cur_pt is not None:
                cur_pt['piezas'].append(txt)
            i += 1
    flush_pt()

    for idx, pkey in enumerate(('A', 'B', 'C'), 1):
        sid = f'2.{idx}'
        info = part2_secs[pkey]
        subs = [{'titulo': tit, 'intro': ''} for _, tit in SUBAPARTADOS_C] if pkey == 'C' else []
        secciones.append({
            'id': sid,
            'bloque': 2,
            'titulo': PART2_SECTIONS[pkey],
            'tituloFrase': PART2_SECTIONS[pkey],
            'intro': '',
            'pagina': info['pagina'],
            'subapartados': subs,
        })
        for it in info['items']:
            texto = unir_cat(it['piezas'])
            titulo = cortar_titulo(texto)
            cols, pals, ters = extraer_etiquetas(texto)
            medidas.append({
                'n': len(medidas) + 1,
                'bloque': 2,
                'seccion': sid,
                'subapartado': it['sub'],
                'pagina': it['pagina'],
                'titulo': titulo,
                'tituloFrase': titulo,
                'texto': texto,
                'oculta': False,
                'categoria': clasificar(titulo, texto, sid),
                'colectivos': cols,
                'palancas': pals,
                'territorios': ters,
                'cifras': [],
                'plazo': None,
                'deroga': None,
            })

    return bloques, secciones, medidas


def aplicar_cifras_y_plazos(medidas):
    def buscar(prueba):
        halladas = [m for m in medidas if prueba in m['texto']]
        assert len(halladas) == 1, f'«{prueba}» está en {len(halladas)} medidas'
        return halladas[0]

    cifras = []
    for c in CIFRAS_CFG:
        m = buscar(c['contexto'])
        frag = frase_con(m['texto'], c['contexto'])
        if frag not in m['cifras']:
            m['cifras'].append(frag)
        cifras.append({**c, 'medida': m['n']})

    plazos = []
    for p in PLAZOS_CFG:
        m = buscar(p['prueba'])
        assert not m['plazo'], f"La medida {m['n']} ya tiene plazo"
        m['plazo'] = p['plazo']
        plazos.append({'plazo': p['plazo'], 'texto': p['texto'], 'medida': m['n']})

    return cifras, plazos


def main():
    args = sys.argv[1:]
    pdf_path = Path(args[0]) if len(args) >= 1 and not args[0].startswith('--') else DEFAULT_PDF
    out_path = Path(args[1]) if len(args) >= 2 and not args[1].startswith('--') else DEFAULT_OUT

    with pymupdf.open(pdf_path) as doc:
        assert len(doc) == 14, f'Esperadas 14 páginas, hay {len(doc)}'
        presentacion = extraer_presentacion(doc)
        bloques, secciones, medidas = parse(doc)

    assert len(medidas) == 111, f'Esperadas 111 propuestas (46 + 65), hay {len(medidas)}'
    cifras, plazos = aplicar_cifras_y_plazos(medidas)

    programa = {
        'id': 'erc',
        'partido': 'Esquerra Republicana de Catalunya',
        'siglas': 'ERC',
        'comunidad': 'Cataluña',
        'color': '#ffb232',
        'colorClaro': '#ffefc7',
        'coalicion': False,
        'vacio': False,
        'programa': 'Eleccions al Parlament Europeu 1999',
        'subtitulo': "Programa electoral d'Esquerra Republicana de Catalunya per a les eleccions al Parlament Europeu del 13 de juny de 1999",
        'elecciones': 'Elecciones al Parlamento Europeo · 13 de junio de 1999',
        'pdf': '/programas/erc-europeas-1999.pdf',
        'fuentePdf': 'https://wayback.padicat.cat/wayback/20140513181329id_/http://www.esquerra.cat/partit/programes/eu1999_programa.pdf',
        'paginas': 14,
        'fechaPdf': '1999-06-01',
        'unidadMedida': 'propuesta',
        'unidadMedidas': 'propuestas',
        'observaciones': [
            'Recoge las 46 propuestas de los 8 apartados temáticos y los 65 puntos institucionales del programa oficial de ERC en catalán (original) para las elecciones europeas del 13J de 1999.',
            'En la maquetación original los guiones largos de inciso figuraban codificados como «æ»; se restituyen como «—» para preservar la lectura fiel del texto.',
        ],
        'presentacion': {'titulo': 'Introducció', 'texto': presentacion},
        'cifras': cifras,
        'plazos': plazos,
        'ordenPlazos': [p for p in ORDEN_PLAZOS if any(x['plazo'] == p for x in plazos)],
        'verbos': [],
        'bloques': bloques,
        'secciones': secciones,
        'medidas': medidas,
    }

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(programa, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')

    if '--depurar' in args:
        dep_path = Path(args[args.index('--depurar') + 1])
        with dep_path.open('w', encoding='utf-8') as f:
            f.write(f"PRESENTACIÓ\n{presentacion}\n")
            for b in bloques:
                f.write(f"\n######## BLOQUE {b['id']} {b['titulo']}\n")
                for s in (x for x in secciones if x['bloque'] == b['id']):
                    f.write(f"\n## SECCIÓN {s['id']} {s['titulo']}\n")
                    if s['intro']:
                        f.write(f"INTRO: {s['intro']}\n")
                    for idx, sub in enumerate(s['subapartados']):
                        f.write(f"  SUB [{idx}]: {sub['titulo']}\n")
                    for m in (x for x in medidas if x['seccion'] == s['id']):
                        f.write(f"#{m['n']} p{m['pagina']} sub={m['subapartado']} [{m['categoria']}] {m['titulo']}\n{m['texto']}\n")

    print(f'erc-eu-1999: {len(medidas)} propuestas, {len(secciones)} secciones, {len(bloques)} bloques')


if __name__ == '__main__':
    main()
