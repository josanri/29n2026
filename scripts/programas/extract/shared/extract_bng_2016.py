"""Extrae el programa de Nós–Candidatura Galega (BNG) para el 26J de 2016 (63 páginas, en gallego).

Estructura del PDF:
- Páginas 1 a 3: portada e índice.
- Páginas 4 a 8: «Limiar» y «A SOBERANÍA, CONDICIÓN INDISPENSÁBEL PARA MUDAR A SITUACIÓN DE GALIZA» -> `presentacion`.
- Páginas 9 a 63: 11 bloques temáticos (capítulos 2 a 12 del índice) subdivididos en secciones (`OpenSans-Bold` mayúsculas):
  * Casi todas las secciones enumeran sus propuestas con viñeta `` (Symbol), `•` o guion `-` al inicio de línea.
  * Las secciones sin viñetas («Un concerto económico para a Galiza», «Un modelo de financiamento acaído para os concellos
    galegos» y «Política industrial») formulan sus compromisos en párrafos concretos que también se recogen.
  * Las subviñetas (p. ej. bajo «Canto ao IVE», en Política industrial y las sangradas a x >= 175 en Igualdade) se conservan
    dentro de la medida que las introduce.

Uso: python scripts/programas/extract_bng_2016.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
import fitz  # noqa: E402
from prog_lib import COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias, frase_con, limpiar, titulo_y_texto, unir  # noqa: E402

# Capítulos (bloques) y sus secciones tal como aparecen en el PDF (p. 9-63).
# Cada entrada: (titulo_heading_pdf_prefix, bloque_id, titulo_seccion_limpio, categoria_default)
SECCIONES_DEF = [
    ('UN CONCERTO ECONÓMICO', 1, 'Un concerto económico para a Galiza', 'territorio'),
    ('UN MODELO DE FINANCIAMENTO ACAÍDO', 1, 'Un modelo de financiamento acaído para os concellos galegos', 'territorio'),
    ('POLÍTICA ORZAMENTARIA', 1, 'Política orzamentaria', 'fiscalidad'),
    ('UNHA NOVA FISCALIDADE', 1, 'Unha nova fiscalidade ao servizo da Galiza e das clases populares', 'fiscalidad'),
    ('EMPREGO ESTÁBEL E DE CALIDADE', 1, 'Emprego estábel e de calidade', 'empleo'),
    ('SISTEMA PÚBLICO DE PENSIÓNS', 1, 'Sistema público de pensións e seguranza social', 'social'),
    ('ENERXÍA', 1, 'Enerxía', 'energia'),
    ('I+D+i', 1, 'I+D+i', 'innovacion'),
    ('TIC', 1, 'TIC', 'innovacion'),
    ('FAVORECER QUE O AFORRO GALEGO', 1, 'Favorecer que o aforro galego se traduza en crédito ao tecido produtivo', 'innovacion'),
    ('POLÍTICA INDUSTRIAL', 1, 'Política industrial: pór ao noso país a producir', 'innovacion'),
    ('MEDIO RURAL', 1, 'Medio rural', 'rural'),
    ('PESCA', 1, 'Pesca', 'rural'),
    ('INFRAESTRUTURAS E TRANSPORTE', 1, 'Infraestruturas e transporte', 'infraestructuras'),
    ('DEFENSA DAS INSTITUCIÓNS DE AUTOGOBERNO', 2, 'Defensa das institucións de autogoberno e racionalización administrativa', 'administracion'),
    ('EDUCACIÓN', 3, 'Educación', 'educacion'),
    ('SANIDADE', 3, 'Sanidade', 'sanidad'),
    ('PROTECCIÓN SOCIAL', 3, 'Protección social', 'social'),
    ('VIVENDA', 3, 'Vivenda', 'vivienda'),
    ('DEPORTE', 4, 'Deporte', 'identidad'),
    ('CULTURA E PATRIMONIO', 5, 'Cultura e patrimonio', 'identidad'),
    ('PODER XUDICIAL', 6, 'Poder xudicial', 'justicia'),
    ('DEREITO Á INFORMACIÓN', 6, 'Dereito á información', 'democracia'),
    ('LAICIDADE', 6, 'Laicidade', 'democracia'),
    ('RELACIÓN ENTRE A SOCIEDADE', 6, 'Relación entre a sociedade e as persoas que a representan', 'democracia'),
    ('CONTROL DEMOCRÁTICO', 6, 'Control democrático', 'democracia'),
    ('TRANSPARENCIA', 6, 'Transparencia', 'democracia'),
    ('PARTICIPACIÓN SOCIAL', 6, 'Participación social', 'democracia'),
    ('REFORMA DA LEI ELECTORAL', 6, 'Reforma da lei electoral', 'democracia'),
    ('CONTROL PÚBLICO', 6, 'Control público', 'administracion'),
    ('LIBERDADES INDIVIDUAIS E DEREITOS CIVÍS', 6, 'Liberdades individuais e dereitos civís', 'justicia'),
    ('APOSTA POLA IGUALDADE DE DEREITOS', 7, 'Igualdade de dereitos entre mulleres e homes', 'social'),
    ('DEREITOS LGBTI', 8, 'Dereitos LGBTI', 'social'),
    ('POLÍTICAS PARA A MOCIDADE', 9, 'Políticas para a mocidade', 'empleo'),
    ('MEDIO AMBIENTE', 10, 'Medio ambiente', 'energia'),
    ('COMPROMISO COA DEFENSA DOS ANIMAIS', 10, 'Compromiso coa defensa dos animais', 'justicia'),
    ('DEFENSA DUN IDEARIO ANTIIMPERIALISTA', 11, 'Defensa dun ideario antiimperialista e pola paz mundial', 'exterior'),
    ('GALIZA TERRA DE ACOLLIDA', 11, 'Galiza, terra de acollida', 'inmigracion'),
]

BLOQUES_DEF = [
    (1, 'Economía ao servizo das persoas', 9),
    (2, 'Racionalización administrativa e do gasto público', 32),
    (3, 'Servizos públicos de calidade', 33),
    (4, 'Deporte', 42),
    (5, 'Cultura e patrimonio', 44),
    (6, 'Democracia de calidade, control democrático e participación social', 47),
    (7, 'Igualdade de dereitos entre mulleres e homes', 53),
    (8, 'Dereitos LGBTI', 57),
    (9, 'Políticas para a mocidade', 57),
    (10, 'Medio ambiente', 58),
    (11, 'Ideario antiimperialista, paz mundial e acollida', 61),
]

SUBSECCIONES_IGNORAR = {
    'ECONOMÍA AO SERVIZO DAS PERSOAS',
    'SERVIZOS PÚBLICOS DE CALIDADE',
    'POR UNHA DEMOCRACIA DE CALIDADE, CONTROL DEMOCRÁTICO E',
}

CIFRAS = [
    {'valor': '35', 'unidad': 'horas semanales', 'texto': 'reducción de la jornada laboral hacia las 35 horas semanales',
     'contexto': 'xornada de 35 horas semanais'},
    {'valor': '65 / 35', 'unidad': 'años', 'texto': 'jubilación ordinaria a los 65 años y voluntaria con 35 años cotizados',
     'contexto': 'xubilación ordinaria aos 65 anos e voluntaria con 35 anos cotizados'},
    {'valor': '16 % / 7 %', 'unidad': 'tipos de IVA', 'texto': 'rebaja del IVA general al 16 % y del reducido al 7 % (4 % en luz, alimentación y cultura)',
     'contexto': 'ao 16% e 7%'},
    {'valor': '3 %', 'unidad': 'del PIB en I+D+i', 'texto': 'objetivo de inversión en investigación en 10 años',
     'contexto': '3% de investimento en I+D+i'},
    {'valor': '1,5 %', 'unidad': 'del PIB', 'texto': 'referencia de financiación para las universidades públicas',
     'contexto': 'o 1.5% do PIB'},
    {'valor': '16', 'unidad': 'años', 'texto': 'edad mínima de voto propuesta',
     'contexto': 'dereito a voto aos 16 anos'},
]

PLAZOS = [
    {'plazo': 'Inmediato', 'texto': 'Suprimir los Programas Nacionais de Reformas enviados a la Comisión Europea',
     'prueba': 'Suprimir de xeito inmediato os Programas Nacionais de Reformas'},
    {'plazo': 'Inmediato', 'texto': 'Aplicar un plan de choque ante el pico del petróleo',
     'prueba': 'Desenvolver inmediatamente un plan de choque'},
    {'plazo': 'En 10 años', 'texto': 'Alcanzar el 3 % del PIB en inversión en I+D+i',
     'prueba': 'en 10 anos chegar ao 3%'},
    {'plazo': 'Inmediato', 'texto': 'Derogar la Ley de Seguridad Ciudadana (Ley Mordaza)',
     'prueba': 'Derrogar, de xeito inmediato, a chamada “Lei Mordaza”'},
]

DEROGA = {
    'Derrogar a normativa que impulsa a doutrina': 'Normativa de estabilidad presupuestaria y límite de déficit',
    'Derrogar as últimas reformas laborais': 'Reformas laborales',
    'Derrogar a Reforma da Lei de Mutuas': 'Reforma de la Ley de Mutuas',
    'Derrogar as reformas das pensións': 'Reformas de las pensiones',
    'Derrogar o “imposto ao sol”': 'Impuesto al sol (RD de autoconsumo)',
    'Derrogar a recente lexislación lesiva da liberdade de expresión': 'Legislación restrictiva de derechos digitales',
    'Derrogar a Lei de acción e do servizo exterior': 'Ley de Acción y del Servicio Exterior',
    'Derrogar a LOMCE': 'LOMCE',
    'Derrogar o R/D 43/2015': 'RD 43/2015 de planes universitarios (3+2)',
    'Derrogar o Decreto-lei 14/2012': 'RDL 14/2012 de recortes educativos',
    'Derrogar o Real decreto 20/2012': 'RD 20/2012 sobre la Ley de Dependencia',
    'Derrogar as normas aprobadas polo Partido Popular': 'Normas del PP que restringen el acceso universal a la sanidad (RDL 16/2012)',
    'Derrogar a Lei 27/2013': 'Ley 27/2013 de Racionalización y Sostenibilidad Local',
    'Derrogar a reforma estatal do sector audiovisual': 'Reforma estatal del sector audiovisual',
    'Derrogar os Acordos Igrexa-Estado de 1979': 'Acuerdos Iglesia-Estado de 1979',
    'Derrogar, de xeito inmediato, a chamada “Lei Mordaza”': 'Ley de Seguridad Ciudadana (Ley Mordaza)',
    'Derrogar a prisión permanente revisábel': 'Prisión permanente revisable',
    'Derrogar as reformas da Lei de Costas': 'Reformas de la Ley de Costas, Responsabilidad Medioambiental y Evaluación Ambiental',
}


def lineas_pag(pagina):
    filas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            spans = sorted(l['spans'], key=lambda s: s['bbox'][0])
            txt = ''.join(s['text'] for s in spans).strip()
            if not txt:
                continue
            s0 = spans[0]
            filas.append({
                'x': l['bbox'][0], 'y': l['bbox'][1],
                'fuente': s0['font'], 'tamano': round(s0['size'], 1),
                'texto': txt,
            })
    filas.sort(key=lambda r: (r['y'], r['x']))
    bandas = []
    for r in filas:
        if bandas and abs(r['y'] - bandas[-1][0]['y']) < 4.0:
            bandas[-1].append(r)
        else:
            bandas.append([r])
    out = []
    for b_filas in bandas:
        b_filas.sort(key=lambda r: r['x'])
        out.extend(b_filas)
    return out


def presentacion(doc):
    piezas = []
    for pno in range(4, 9):
        for f in lineas_pag(doc[pno - 1]):
            t = f['texto']
            if f['y'] > 740 and t.isdigit():
                continue
            if t == 'LIMIAR':
                continue
            piezas.append(t)
    return unir(piezas)


def parse(doc):
    bloques = [{'id': bid, 'titulo': tit, 'lema': '', 'cita': '', 'intro': '', 'pagina': pag}
               for bid, tit, pag in BLOQUES_DEF]
    secciones = []
    medidas = []

    sec_actual = None
    actual = None
    sub_ive = False
    sub_pimes = False
    prose_buf = []
    ultimo_y = None

    def flush_prose():
        nonlocal prose_buf
        if prose_buf and sec_actual is not None:
            txt = unir(prose_buf)
            if txt:
                medidas.append({
                    'bloque': sec_actual['bloque'], 'seccion': sec_actual['id'],
                    'pagina': sec_actual['_p'], 'piezas': [txt],
                })
        prose_buf = []

    def cerrar_medida():
        nonlocal actual
        if actual is not None:
            partes = []
            for p_tipo, p_lineas in actual['partes']:
                txt = unir(p_lineas)
                if not txt:
                    continue
                partes.append(('– ' + txt) if p_tipo == 'sub' else txt)
            if partes:
                medidas.append({
                    'bloque': actual['bloque'], 'seccion': actual['seccion'],
                    'pagina': actual['pagina'], 'partes': partes,
                })
            actual = None

    def abrir_seccion(def_entry, pno):
        nonlocal sec_actual, sub_ive, sub_pimes, ultimo_y
        cerrar_medida()
        flush_prose()
        _, bid, tit, cat = def_entry
        ord_s = sum(1 for s in secciones if s['bloque'] == bid) + 1
        sec_actual = {
            'id': f'{bid}.{ord_s}', 'bloque': bid, 'titulo': tit, 'tituloFrase': tit,
            'intro': '', 'pagina': pno, 'subapartados': [], '_cat': cat, '_p': pno,
        }
        secciones.append(sec_actual)
        sub_ive = False
        sub_pimes = False
        ultimo_y = None

    for pno in range(9, len(doc) + 1):
        for f in lineas_pag(doc[pno - 1]):
            t = limpiar(re.sub(r'[\x00-\x1f\x7f]', ' ', f['texto']))
            if not t:
                continue
            if f['y'] > 740 and t.isdigit():
                continue

            # Detectar cabeceras en Bold mayúsculas en x ≈ 90
            if 'Bold' in f['fuente'] and f['x'] < 95 and t.replace('I+D+i', 'I+D+I').isupper():
                if t in SUBSECCIONES_IGNORAR or t in ('GALEGOS', 'POPULARES', 'TECIDO PRODUTIVO DO PAÍS', 'ADMINISTRATIVA E DO GASTO PÚBLICO', 'PARTICIPACIÓN SOCIAL', 'DESDE UNHA CHAVE FEMINISTA E TRANSFORMADORA', 'CONVIVENCIA DOS POBOS E NACIÓNS'):
                    continue
                match_def = next((d for d in SECCIONES_DEF if t.startswith(d[0])), None)
                if match_def and (sec_actual is None or sec_actual['titulo'] != match_def[2]):
                    abrir_seccion(match_def, pno)
                    continue

            if sec_actual is None:
                continue

            sid = sec_actual['id']

            # Caso especial 1: secciones en prosa sin viñetas (Un concerto económico / Un modelo de financiamento)
            if sec_actual['titulo'].startswith(('Un concerto económico', 'Un modelo de financiamento')):
                if t.startswith(('Exixiremos ao Goberno', 'En tanto o financiamento')) or prose_buf:
                    prose_buf.append(t)
                continue

            # Caso especial 2: Política industrial (p. 24-26): cuatro subapartados en negrita + viñetas • dentro de PEMES
            if sec_actual['titulo'].startswith('Política industrial'):
                if t.startswith(('Políticas Sectoriais.', 'Apoio á internacionalización.', 'Apoio ás PEMES', 'Unha política real de impulso ao sector naval.')):
                    cerrar_medida()
                    sub_pimes = t.startswith('Apoio ás PEMES')
                    actual = {'bloque': sec_actual['bloque'], 'seccion': sid, 'pagina': pno, 'partes': [('main', [t])]}
                    continue
                if actual is not None:
                    if t.startswith('•'):
                        actual['partes'].append(('sub', [t.lstrip('•').strip()]))
                    elif sub_pimes and t.startswith('Ademais, debería favorecerse'):
                        actual['partes'].append(('main', [t]))
                    else:
                        actual['partes'][-1][1].append(t)
                continue

            # Viñetas estándar:  (Symbol), •, o guion - al principio (x <= 130)
            es_bul_sym = t.startswith('')
            es_bul_dot = t.startswith('•')
            es_bul_dash = bool(re.match(r'^-\s*\S', t)) and f['x'] <= 132

            if es_bul_sym or es_bul_dot or es_bul_dash:
                limpio = re.sub(r'^[•\-]\s*', '', t).strip()
                # Subviñetas de IVE (p. 13-14) o sangradas en Igualdade (x >= 175)
                if sub_ive and f['x'] >= 115 and not limpio.startswith(('As persoas autónomas', 'Desaparición das SICAV', 'Exixirase o pagamento', 'Suprimiranse os incentivos', 'Ademais, deben afrontarse')):
                    if actual is not None:
                        actual['partes'].append(('sub', [limpio] if limpio else []))
                    continue
                if f['x'] >= 175 and actual is not None:
                    actual['partes'].append(('sub', [limpio] if limpio else []))
                    continue

                cerrar_medida()
                sub_ive = limpio.startswith('Canto ao IVE')
                actual = {'bloque': sec_actual['bloque'], 'seccion': sid, 'pagina': pno, 'partes': [('main', [limpio] if limpio else [])]}
                ultimo_y = f['y']
                continue

            # Continuación de viñeta abierta
            if actual is not None:
                if t.startswith(('Todo modelo social que procure', 'LINGUA GALEGA', 'Construír unha democracia de calidade')):
                    cerrar_medida()
                    continue
                # Cortar si empieza un párrafo narrativo nuevo a x <= 95 en sección con viñetas a x >= 115
                if f['x'] < 95 and actual['partes'][0][0] == 'main' and re.search(r'[.!?]$', ' '.join(actual['partes'][-1][1])) and (
                    'Bold' in f['fuente'] or t.startswith(('As ', 'Os ', 'O ', 'A ', 'Nos ', 'Unha ', 'Desde ', 'A actual', 'Un elemento', 'Para ', 'Por '))
                ):
                    # Excepción: líneas continuadas de viñetas que empiezan en x=90 (Fiscalidade p.13, Deporte p.43, etc.)
                    hueco = (f['y'] - ultimo_y) if ultimo_y is not None else 0
                    if 'Bold' in f['fuente'] or hueco > 22:
                        cerrar_medida()
                        continue
                actual['partes'][-1][1].append(t)
                ultimo_y = f['y']

    cerrar_medida()
    flush_prose()

    # Limpieza de sub-campos temporales y construcción de medidas finales
    out_medidas = []
    sec_cat = {s['id']: s.pop('_cat') for s in secciones}
    for s in secciones:
        s.pop('_p', None)

    for n, m in enumerate(medidas, 1):
        if 'partes' in m:
            partes = m['partes']
            completo = '\n'.join(partes)
            tit, sigue = titulo_y_texto(partes[0])
            tit = tit.rstrip(' .:')
            if len(tit) > 125:
                tit = tit[:122].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
                texto = completo
            else:
                resto = '\n'.join(([sigue] if sigue else []) + partes[1:])
                texto = resto if resto else tit
        else:
            completo = m['piezas'][0]
            tit, sigue = titulo_y_texto(completo)
            tit = tit.rstrip(' .:')
            if len(tit) > 125:
                tit = tit[:122].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
                texto = completo
            else:
                texto = sigue if sigue else tit
        cat = sec_cat[m['seccion']]
        out_medidas.append({
            'n': n, 'bloque': m['bloque'], 'seccion': m['seccion'], 'pagina': m['pagina'],
            'subapartado': None, 'titulo': tit, 'tituloFrase': tit, 'texto': texto, 'oculta': False,
            'categoria': cat,
            'colectivos': coincidencias(completo, COLECTIVOS),
            'palancas': coincidencias(completo, PALANCAS),
            'territorios': coincidencias(completo, TERRITORIOS),
            'cifras': [], 'plazo': None, 'deroga': None,
            '_completo': completo,
        })

    # Ajustes puntuales de categoría en secciones mixtas
    for m in out_medidas:
        c_txt = m['_completo'].lower()
        if m['seccion'] == '10.2':  # Defensa dos animais
            if 'caza' in c_txt or 'fauna' in c_txt or 'monte' in c_txt:
                m['categoria'] = 'rural'
            elif 'espectáculo' in c_txt or 'circo' in c_txt or 'taur' in c_txt:
                m['categoria'] = 'identidad'
        elif 'enriquecemento' in c_txt or 'malversación' in c_txt or 'amnistía fiscal' in c_txt:
            m['categoria'] = 'justicia'
        elif 'incendio' in c_txt:
            m['categoria'] = 'emergencias'
        elif 'policía nacional' in c_txt or 'garda civil' in c_txt:
            m['categoria'] = 'seguridad'
        elif 'seguridade vial' in c_txt or 'a-8' in c_txt or 'angrois' in c_txt or 'ferroviari' in c_txt:
            m['categoria'] = 'infraestructuras'
        elif 'gasto militar' in c_txt or 'forzas armadas' in c_txt or 'armamento' in c_txt or re.search(r'\botan\b', c_txt):
            m['categoria'] = 'defensa' if ('forzas armadas' in c_txt or 'gasto militar' in c_txt) else 'exterior'

    def buscar(prueba):
        halladas = [m for m in out_medidas if prueba in m['_completo']]
        assert len(halladas) == 1, f'«{prueba}» está en {len(halladas)} medidas'
        return halladas[0]

    cifras = []
    for c in CIFRAS:
        m = buscar(c['contexto'])
        txt_c = frase_con(m['_completo'], c['contexto'])
        if txt_c not in m['cifras']:
            m['cifras'].append(txt_c)
        cifras.append({**c, 'medida': m['n']})

    plazos = []
    for p in PLAZOS:
        m = buscar(p['prueba'])
        m['plazo'] = p['plazo']
        plazos.append({'plazo': p['plazo'], 'texto': p['texto'], 'medida': m['n']})

    for prueba, ley in DEROGA.items():
        m = buscar(prueba)
        m['deroga'] = ley

    for m in out_medidas:
        del m['_completo']

    return bloques, secciones, out_medidas


def main():
    args = sys.argv[1:]
    doc = fitz.open(args[0])
    assert len(doc) == 63, f'Esperadas 63 páginas, hay {len(doc)}'
    bloques, secciones, medidas = parse(doc)
    programa = {
        'id': 'bng',
        'partido': 'Bloque Nacionalista Galego',
        'siglas': 'BNG',
        'comunidad': 'Galicia',
        'coalicion': True,
        'color': '#5bb5e6',
        'colorClaro': '#d6ecf9',
        'vacio': False,
        'programa': 'Programa electoral de Nós, Candidatura Galega',
        'subtitulo': 'Programa electoral de Nós, Candidatura Galega para as eleccións xerais do 26 de xuño de 2016',
        'elecciones': 'Elecciones generales · 26 de junio de 2016',
        'pdf': '/programas/bng-nos-programa-26j-2016.pdf',
        'fuentePdf': 'https://www.bng.gal/media/bnggaliza/files/2016/06/02//programaelectoral-xerais16.pdf',
        'paginas': 63,
        'fechaPdf': '2015-11-30',
        'unidadMedida': 'medida',
        'unidadMedidas': 'medidas',
        'observaciones': [
            'El programa está publicado originalmente en gallego bajo la denominación de la candidatura «Nós – Candidatura Galega», con el mismo folleto de 63 páginas empleado en las elecciones de diciembre de 2015.',
            'Cada viñeta de las secciones temáticas (y las propuestas principales de las secciones redactadas en prosa sin viñetas) se recoge como una medida numerada por orden de aparición.',
        ],
        'presentacion': {'titulo': 'Limiar', 'texto': presentacion(doc)},
        'cifras': [],
        'plazos': [],
        'ordenPlazos': ['Inmediato', 'En 10 años'],
        'verbos': [],
        'bloques': bloques,
        'secciones': secciones,
        'medidas': medidas,
    }
    # Poblar cifras y plazos desde las medidas ya asignadas (manteniendo el orden de CIFRAS/PLAZOS)
    for c in CIFRAS:
        m = next(x for x in medidas if any(c['contexto'] in cf for cf in x['cifras']))
        programa['cifras'].append({**c, 'medida': m['n']})
    for p in PLAZOS:
        m = next(x for x in medidas if x['plazo'] == p['plazo'] and p['texto'] and p['prueba'])
        programa['plazos'].append({'plazo': p['plazo'], 'texto': p['texto'], 'medida': m['n']})

    with open(args[1], 'w', encoding='utf-8', newline='\n') as f:
        json.dump(programa, f, ensure_ascii=False, indent=1)
        f.write('\n')
    if '--depurar' in args:
        with open(args[args.index('--depurar') + 1], 'w', encoding='utf-8') as v:
            for b in bloques:
                v.write(f"\n######## BLOQUE {b['id']} {b['titulo']}\n")
            for m in medidas:
                v.write(f"#{m['n']} p{m['pagina']} s={m['seccion']} [{m['categoria']}] {m['titulo']}\n{m['texto']}\n")
    print(f"{len(medidas)} medidas, {len(bloques)} bloques, {len(secciones)} secciones")


if __name__ == '__main__':
    main()
