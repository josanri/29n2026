"""Extrae el programa electoral COMPLETO del PSOE Aragón para las elecciones a las Cortes de Aragón (28M 2023, 73 páginas).

Sustituye a la edición de lectura fácil (`extract_psoe_aragon_2023.py`, 99 medidas), que se conserva en el repositorio.

Maquetación del PDF (Adobe InDesign, tipografía GothamHTF), a dos columnas (columna izquierda x < 300):
- Páginas 1 a 5: portada, carta de Javier Lambán (`GothamHTF-Book` 9 pt) e índice.
- Diez capítulos. Cada uno empieza con una página de portadilla (`GothamHTF-Bold` 36 pt blanco y un número de 480 pt,
  que se ignoran) y su título real en `GothamHTF-Bold` 20 pt rojo (#ed1c24), arriba de la primera página de texto.
- Apartados: `GothamHTF-Bold` 14 pt rojo, con código «N.M» o «N.M.K» (a veces «8. 2»); el título ocupa varias líneas.
  Los apartados «N.M.K» del capítulo 5 son subapartados de «5.M».
- Cuerpo: `GothamHTF-Book` 9 pt (#231f20), en párrafos con viñeta «•». Un párrafo puede seguir en la columna o la
  página siguientes. Hay fragmentos en `GothamHTF-Bold` 9 pt (énfasis dentro del párrafo).
- Cabecera y pie (`GothamHTF-Book` 7 pt, `GothamHTF-Light` 11 pt rojo, y > 800) se ignoran.

Qué es una propuesta: el programa mezcla diagnóstico, balance de gestión y compromisos en los mismos párrafos con viñeta.
Cada párrafo con viñeta es un candidato, y solo cuenta como propuesta el que contiene un compromiso (verbo en futuro
o en perífrasis de intención: «impulsaremos», «se creará», «vamos a», «debemos seguir», «proponemos»…; ver
`ES_COMPROMISO`). Los párrafos de diagnóstico o de balance quedan fuera y se cuentan en la nota de método.

Uso: python scripts/programas/extract_psoe_aragon_2023_completo.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

from prog_lib import construir, frase_titulo, unir

PAGINAS = 73
TOTAL_CAPITULOS = 10
LIMITE_Y = 800

# Un párrafo con viñeta es una propuesta si dice qué se hará.
# (1) Empieza por un infinitivo o por un nombre de acción («Mantener…», «Creación de…», «Mayor financiación…»).
EMPIEZA_ACCION = re.compile(
    r'^(?:[A-ZÁÉÍÓÚ][a-záéíóúñ]*(?:ar|er|ir)\b|(?:Mayor|Más|Apertura|Reforma|Plan|Programa|Estrategia|Medidas\s+para\s+impulsar|Mejor|Nuevo|Nueva|Puesta|Impulso|Incremento|Refuerzo|'
    r'Fomento|Apoyo|Desarrollo|Mejora|Ampliación|Aumento|Reducción|Creación|Elaboración|Dotación|Aprobación)\b|'
    r'[A-ZÁÉÍÓÚ][a-záéíóúñ]+(?:ción|sión|miento)\b)')
# (2) Dice en cualquier punto que se hará: futuro, intención o necesidad expresa.
DICE_COMPROMISO = re.compile(
    r'(?i)\b(?:\w+(?:remos|ré|rá|rán|réis)|'
    r'se\s+(?:va|van)\s+a|vamos\s+a|queremos|pretendemos|apostamos|proponemos|nos\s+comprometemos|'
    r'comprometi[ée]ndonos|debemos|debe[rn]?\s+(?:seguir|ser|contar|garantizar|impulsar|reforzar|continuar|crearse|'
    r'incluir|asegurar)|se\s+debe|hay\s+que|es\s+(?:necesari[oa]|imprescindible|fundamental)|urge|'
    r'seguiremos|aspiramos|tenemos\s+que|asegura(?:mos|remos)|nuestra\s+intenci[oó]n|'
    r'(?:estamos|seguimos)\s+(?:comprometid[oa]s|empeñad[oa]s)|es\s+urgente|trabajamos\s+por|se\s+necesita|'
    r'defendamos|deben?|se\s+compromete|compromiso\s+(?:es|de)|reafirmamos\s+nuestro\s+compromiso|'
    r'antes\s+de\s+que\s+concluya|a\s+impulsar)\b')


# Párrafos que siguen un compromiso anterior y no tienen verbo propio de compromiso.
FORZADAS = (
    'los trámites necesarios para poner a disposición de un programa de vivienda pública',
)


def es_propuesta(texto):
    if EMPIEZA_ACCION.search(texto):
        return True
    if texto.rstrip().endswith(':'):
        return False  # anuncia una lista («Medidas concretas:»): las propuestas son los puntos que siguen
    return bool(DICE_COMPROMISO.search(texto) or any(c in texto for c in FORZADAS))


def lineas(pagina):
    filas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = sorted(l['spans'], key=lambda x: x['bbox'][0])
            texto = ''.join(x['text'] for x in s).replace('\n', ' ').strip()
            if not texto or l['bbox'][1] > LIMITE_Y:
                continue
            if texto.endswith('•'):  # la viñeta (otra fuente) queda al final de la línea: se pasa al principio
                texto = '• ' + texto[:-1].strip()
            filas.append({'col': 0 if l['bbox'][0] < 300 else 1, 'y': l['bbox'][1], 'x': l['bbox'][0],
                          'tamano': round(s[0]['size'], 1), 'color': s[0]['color'], 'texto': texto})
    filas.sort(key=lambda f: (f['col'], f['y']))
    return filas


def parse(doc):
    capitulos, apartados, parrafos = [], [], []
    actual = None  # párrafo abierto
    cabecera = None  # (nivel, [líneas]) del título que se está leyendo

    def cerrar_cabecera():
        nonlocal cabecera
        if not cabecera:
            return
        nivel, piezas = cabecera
        texto = ' '.join(piezas)
        texto = re.sub(r'\s+', ' ', texto).strip()
        if nivel == 20:
            m = re.match(r'^(\d+)\.\s*(.*)$', texto)
            capitulos.append({'num': int(m.group(1)), 'titulo': m.group(2).strip(), 'pagina': cabecera_pag})
        else:
            m = re.match(r'^(\d+)\.\s*(\d+)(?:\.(\d+))?\s*(.*)$', texto)
            assert m, f'Apartado raro: {texto!r}'
            apartados.append({'cap': int(m.group(1)), 'sec': int(m.group(2)),
                              'sub': int(m.group(3)) if m.group(3) else None,
                              'titulo': m.group(4).strip(' .'), 'pagina': cabecera_pag, 'capitulo_idx': len(capitulos)})
        cabecera = None

    cabecera_pag = 0
    for num in range(6, PAGINAS + 1):
        fil = lineas(doc[num - 1])
        if any(f['tamano'] >= 400 for f in fil):
            continue  # portadilla del capítulo
        for f in fil:
            t, tam = f['texto'], f['tamano']
            if tam in (7.0, 11.0) or f['color'] == 0xffffff:
                continue
            if tam in (14.0, 20.0):
                if cabecera and (cabecera[0] != tam or (tam == 14.0 and re.match(r'^\d+\.\s*\d', t))
                                 or (tam == 20.0 and re.match(r'^\d+\.', t))):
                    cerrar_cabecera()
                if not cabecera:
                    cabecera = (tam, [])
                    cabecera_pag = num
                    if actual:
                        parrafos.append(actual)
                        actual = None
                cabecera[1].append(t)
                continue
            cerrar_cabecera()
            assert tam == 9.0, (num, tam, t)
            if t.startswith('•'):
                if actual:
                    parrafos.append(actual)
                actual = {'pagina': num, 'cap': len(capitulos), 'ap': len(apartados), 'piezas': [t.lstrip('• ').strip()]}
            else:
                assert actual, (num, t)
                actual['piezas'].append(t)
    cerrar_cabecera()
    if actual:
        parrafos.append(actual)
    return capitulos, apartados, parrafos


def presentacion(doc):
    piezas = []
    for f in lineas(doc[2]):
        if f['tamano'] == 9.0:
            piezas.append(f['texto'])
    texto = unir(piezas)
    texto = re.sub(r'^Estimado lector/a,\s*Javier Lambán\s*PSOE Aragón\s*', '', texto)
    texto = re.sub(r'^nte ti', 'Ante ti', re.sub(r'^A\s+nte ti', 'Ante ti', texto))
    return texto


CFG = {
    'id': 'psoe', 'partido': 'PSOE Aragón', 'siglas': 'PSOE', 'comunidad': 'Aragón',
    'color': '#e30613', 'claro': '#f7b4b8',
    'programa': 'Programa electoral 2023–2027',
    'subtitulo': 'Programa electoral completo del PSOE Aragón para las elecciones a las Cortes de Aragón del 28 de mayo de 2023, con Javier Lambán como candidato a la Presidencia del Gobierno de Aragón',
    'elecciones': 'Elecciones autonómicas de Aragón · 28 de mayo de 2023',
    'pdf': '/programas/psoe-programa-completo-aragon-2023.pdf', 'paginas': PAGINAS, 'fecha': '2023-05-09',
    'fuente': 'https://www.aragonpsoe.es/wp-content/uploads/2023/05/PROGRAMA-ELECTORAL-PSOE-ARAGON-2023.pdf',
    'unidad': 'propuesta', 'presentacion': presentacion,
    'presentacion_titulo': 'Carta de Javier Lambán',
    'retoques_titulos': {
        'aragón': 'Aragón', 'europa': 'Europa', 'españa': 'España', 'nextgenerationeu': 'NextGenerationEU',
        'pymes': 'pymes', 'lgtbi': 'LGTBI', 'aragonés': 'Aragonés', 'socialdemocracia': 'socialdemocracia',
    },
    'observaciones': [
        'Es el programa electoral completo (73 páginas), no la edición en Lectura Fácil que la web tuvo antes.',
        'El programa mezcla en los mismos párrafos con viñeta el diagnóstico, el balance de gestión y los compromisos. Solo se cuentan como propuesta los párrafos que dicen qué se hará; los demás quedan fuera.',
        'Los apartados del capítulo 5 (Servicios Sociales, Educación y Sanidad) se dividen en subapartados.',
    ],
    'categorias': {1: 'exterior', 2: 'territorio', 3: 'innovacion', 4: 'empleo', 5: 'social', 6: 'familia',
                   7: 'social', 8: 'innovacion', 9: 'identidad', 10: 'democracia'},
    'total': None,
}

# Categoría por apartado (capítulo, apartado); lo que no está aquí usa la del capítulo.
CATEGORIA_APARTADO = {
    (1, 1): 'infraestructuras', (1, 2): 'rural', (1, 3): 'exterior', (1, 4): 'exterior', (1, 5): 'innovacion',
    (2, 1): 'territorio', (2, 2): 'territorio', (3, 1): 'innovacion',
    (4, 1): 'empleo', (4, 2): 'innovacion', (4, 3): 'empleo', (4, 4): 'vivienda', (4, 5): 'energia',
    (4, 6): 'energia', (4, 7): 'energia', (4, 8): 'innovacion', (4, 9): 'infraestructuras', (4, 10): 'rural',
    (4, 11): 'innovacion',
    (5, 1): 'social', (5, 2): 'educacion', (5, 3): 'sanidad', (5, 4): 'identidad',
    (6, 1): 'familia', (6, 2): 'familia', (6, 3): 'empleo',
    (7, 1): 'social', (7, 2): 'social', (7, 3): 'inmigracion', (7, 4): 'exterior',
    (8, 1): 'infraestructuras', (8, 2): 'innovacion', (8, 3): 'democracia',
    (9, 1): 'identidad', (9, 2): 'identidad',
    (10, 1): 'democracia', (10, 2): 'identidad', (10, 3): 'democracia', (10, 4): 'justicia', (10, 5): 'democracia',
}
# Excepciones por texto dentro de un apartado: (capítulo, apartado, expresión, categoría).
CATEGORIA_TEXTO = [
    (6, 1, r'(?i)vivienda', 'vivienda'),
]

# Cifras: solo compromisos con número. `contexto` es una cita literal del párrafo.
CIFRAS = [
    {'valor': '20.000', 'unidad': 'viviendas en 20 años',
     'texto': 'Impulsar la construcción de 20.000 viviendas públicas de alquiler asequible en los próximos veinte años',
     'contexto': 'Impulsaremos la construcción de 20.000 viviendas en los próximos veinte años'},
    {'valor': '400', 'unidad': 'viviendas al año',
     'texto': 'Financiar con recursos propios 400 viviendas públicas de alquiler asequible cada año durante veinte ejercicios',
     'contexto': 'la construcción de 400 viviendas públicas de alquiler asequible'},
    {'valor': '8.000', 'unidad': 'viviendas de alquiler asequible',
     'texto': 'Garantizar suelo público para un mínimo de 8.000 viviendas de alquiler asequible',
     'contexto': 'un mínimo de 8.000 viviendas de alquiler asequible'},
    {'valor': '15 %', 'unidad': 'aval a la compra de la primera vivienda',
     'texto': 'Línea de avales públicos que cubra el 15 % del precio de compra de la primera vivienda',
     'contexto': 'cubrir el 15% del precio de compra de la primera vivienda'},
    {'valor': '25 %', 'unidad': 'más presupuesto en servicios sociales',
     'texto': 'Aumentar el presupuesto de servicios sociales un 25 % en cuatro años',
     'contexto': 'hasta aumentar el mismo en un 25% en cuatro años'},
    {'valor': '17 %', 'unidad': 'del presupuesto autonómico en educación',
     'texto': 'Elevar el presupuesto de educación hasta el 17 % del presupuesto autonómico',
     'contexto': 'el 17% del presupuesto autonómico'},
    {'valor': '10 %', 'unidad': 'abandono escolar temprano',
     'texto': 'Reducir el abandono escolar temprano por debajo del 10 %',
     'contexto': 'reducir la tasa de abandono escolar temprano por debajo del 10%'},
    {'valor': '21 millones', 'unidad': 'euros en deporte',
     'texto': 'Duplicar el presupuesto en deporte hasta los 21 millones al final de la legislatura',
     'contexto': 'Duplicar el presupuesto en Deporte del Gobierno de Aragón'},
]
PLAZOS = [
    {'plazo': 'Primer semestre de 2023', 'texto': 'Instalar el primer acelerador lineal de la provincia de Huesca',
     'prueba': 'en el primer semestre de 2023'},
    {'plazo': 'Durante 2023', 'texto': 'Poner en funcionamiento la cirugía robótica en los hospitales públicos de referencia',
     'prueba': 'durante 2023 la cirugía robótica'},
    {'plazo': 'A lo largo de 2023', 'texto': 'Licitar el proyecto de ampliación de Urgencias del Hospital de Calatayud',
     'prueba': 'A lo largo de este 2023 licitaremos'},
    {'plazo': 'Antes de que acabe 2023', 'texto': 'Iniciar las obras de las primeras 400 viviendas',
     'prueba': 'Impulsaremos la construcción de 20.000 viviendas'},
    {'plazo': 'En 12 meses', 'texto': 'Modificar la legislación para garantizar suelo público para 8.000 viviendas',
     'prueba': 'En el plazo máximo de doce meses'},
    {'plazo': 'En cuatro años', 'texto': 'Aumentar un 25 % el presupuesto de servicios sociales',
     'prueba': 'hasta aumentar el mismo en un 25% en cuatro años'},
    {'plazo': 'Legislatura 2023-2027', 'texto': 'Duplicar el presupuesto en deporte',
     'prueba': 'Duplicar el presupuesto en Deporte del Gobierno de Aragón'},
    {'plazo': 'En 2030', 'texto': 'Reducir las emisiones difusas de gases de efecto invernadero hasta el 40 % respecto a 2015',
     'prueba': 'reducir las emisiones difusas de GEI hasta el 40% en 2030'},
    {'plazo': 'En 2050', 'texto': 'Aragón será climáticamente neutra',
     'prueba': 'será climáticamente neutra en 2050'},
]
ORDEN_PLAZOS = ['Primer semestre de 2023', 'Durante 2023', 'A lo largo de 2023', 'Antes de que acabe 2023',
                'En 12 meses', 'En cuatro años', 'Legislatura 2023-2027', 'En 2030', 'En 2050']

NOTA_METODO = (
    'El programa completo del PSOE Aragón ({pdf}) es un texto en prosa con párrafos con viñeta que mezclan '
    'diagnóstico, balance del Gobierno de Lambán y compromisos, sin medidas numeradas. Cada párrafo con viñeta es un '
    'candidato y solo se cuenta como propuesta el que empieza por un verbo en infinitivo o un nombre de acción '
    '(«Mantener…», «Creación de…») o dice en alguna parte que se hará (futuro, «nos comprometemos», «debemos», '
    '«es necesario»). Los párrafos de balance o de diagnóstico y los que anuncian una lista («Medidas concretas:») '
    'quedan fuera. La regla es automática y aproximada: algunos párrafos de diagnóstico con una frase de intención '
    'entran, y algún compromiso sin esas marcas se queda fuera. Los números de propuesta son correlativos en el orden '
    'del documento. Los capítulos son los bloques; los apartados del índice, las secciones; y los apartados '
    'numerados del capítulo 5 (por ejemplo 5.3.4), los subapartados. La categoría sale del apartado y los colectivos, '
    'palancas y territorios, de expresiones regulares sobre el texto. Las cifras y los plazos solo recogen compromisos.'
)


def titulo_bonito(titulo, retoques):
    titulo = frase_titulo(titulo)
    titulo = re.sub(r'(\.) ([a-záéíóú])', lambda m: f'{m.group(1)} {m.group(2).upper()}', titulo)
    for mal, bien in retoques.items():
        titulo = re.sub(mal, bien, titulo, flags=re.I) if mal == 'nextgenerationeu' else titulo.replace(mal, bien)
    return titulo


def montar(doc):
    caps, aps, pars = parse(doc)
    assert len(caps) == TOTAL_CAPITULOS, len(caps)
    for num, cap in enumerate(caps, 1):
        assert cap['num'] == num
    apartados = [{'titulo': c['titulo'], 'pagina': c['pagina']} for c in caps]
    puntos, info = [], []
    for par in pars:
        completo = unir(par['piezas'])
        completo = re.sub(r'\bT\s+\S\s+ecnif', 'Tecnif', completo)
        if not es_propuesta(completo):
            continue
        cap = par['cap']
        ap = aps[par['ap'] - 1] if par['ap'] > 0 and aps[par['ap'] - 1]['cap'] == cap else None
        piezas = [re.sub(r'\bT\s+\S\s+ecnif', 'Tecnif', x) for x in par['piezas']]  # letra suelta del PDF
        puntos.append({'apartado': cap, 'pagina': par['pagina'], 'piezas': piezas})
        info.append((cap, ap['sec'] if ap else 0, ap['sub'] if ap else None, completo))
    return apartados, puntos, aps, info


def principal(argv):
    import fitz
    cfg = dict(CFG)
    doc = fitz.open(argv[0])
    assert len(doc) == PAGINAS
    apartados, puntos, aps, info = montar(doc)
    cfg['presentacion'] = presentacion(doc)
    programa = construir(cfg, apartados, puntos)
    for b in programa['bloques']:
        for mal, bien in cfg['retoques_titulos'].items():
            b['titulo'] = b['titulo'].replace(mal, bien)
    medidas = programa['medidas']
    # Secciones: los apartados «N.M» del índice con al menos una propuesta, más una «Introducción» si hace falta.
    secciones, clave_a_id = [], {}
    for b in programa['bloques']:
        k = b['id']
        presentes = sorted({sec for (cap, sec, sub, _) in info if cap == k})
        lista = []
        for sec in presentes:
            if sec == 0:
                titulo = 'Introducción del capítulo'
                pagina = b['pagina']
                subs = []
            else:
                ap = next(a for a in aps if a['cap'] == k and a['sec'] == sec and a['sub'] is None)
                titulo = titulo_bonito(ap['titulo'], cfg['retoques_titulos'])
                pagina = ap['pagina']
                subs = [a for a in aps if a['cap'] == k and a['sec'] == sec and a['sub'] is not None]
            sid = f'{k}.{len(lista) + 1}'
            clave_a_id[(k, sec)] = sid
            lista.append({'id': sid, 'bloque': k, 'titulo': titulo, 'tituloFrase': titulo, 'intro': '',
                          'pagina': pagina, 'subapartados': [], '_subs': subs})
        secciones += lista
    for m, (cap, sec, sub, completo) in zip(medidas, info):
        m['seccion'] = clave_a_id[(cap, sec)]
        sec_obj = next(x for x in secciones if x['id'] == m['seccion'])
        m['subapartado'] = None
        if sub is not None:
            for i, a in enumerate(sec_obj['_subs']):
                if a['sub'] == sub:
                    m['subapartado'] = i
        cat = CATEGORIA_APARTADO.get((cap, sec), cfg['categorias'][cap])
        for c, s_, rx, cat2 in CATEGORIA_TEXTO:
            if (c, s_) == (cap, sec) and re.search(rx, completo):
                cat = cat2
        m['categoria'] = cat
    for x in secciones:
        subs = x.pop('_subs')
        # Solo quedan los subapartados que tienen alguna propuesta, para no dejar ninguno con 0.
        usados = {m['subapartado'] for m in medidas if m['seccion'] == x['id'] and m['subapartado'] is not None}
        mapa = {}
        for i, a in enumerate(subs):
            if i in usados:
                mapa[i] = len(x['subapartados'])
                x['subapartados'].append({'titulo': titulo_bonito(a['titulo'], cfg['retoques_titulos']), 'intro': ''})
        for m in medidas:
            if m['seccion'] == x['id'] and m['subapartado'] is not None:
                m['subapartado'] = mapa[m['subapartado']]
    programa['secciones'] = secciones
    assert all(any(m['seccion'] == x['id'] for m in medidas) for x in secciones), 'Sección sin propuestas'
    # Cifras y plazos
    por_texto = {}
    for m in medidas:
        por_texto[m['n']] = m
    textos = {m['n']: m['titulo'] + ' ' + m['texto'] for m in medidas}

    def buscar(prueba):
        n = [n for n, t in textos.items() if prueba in re.sub(r'\s+', ' ', t)]
        assert len(n) == 1, f'«{prueba}» está en {len(n)} propuestas'
        return por_texto[n[0]]

    from prog_lib import frase_con
    cifras, plazos = [], []
    for c in CIFRAS:
        m = buscar(c['contexto'])
        fr = frase_con(textos[m['n']], c['contexto'])
        if fr not in m['cifras']:
            m['cifras'].append(fr)
        cifras.append({**c, 'medida': m['n']})
    for pz in PLAZOS:
        m = buscar(pz['prueba'])
        assert not m['plazo'], f"La propuesta {m['n']} ya tiene plazo"
        m['plazo'] = pz['plazo']
        plazos.append({'plazo': pz['plazo'], 'texto': pz['texto'], 'medida': m['n']})
    programa['cifras'], programa['plazos'] = cifras, plazos
    programa['ordenPlazos'] = [p for p in ORDEN_PLAZOS if any(x['plazo'] == p for x in plazos)]
    programa['notaMetodo'] = NOTA_METODO
    with open(argv[1], 'w', encoding='utf-8', newline='\n') as salida:
        json.dump(programa, salida, ensure_ascii=False, indent=1)
        salida.write('\n')
    if '--depurar' in argv:
        with open(argv[argv.index('--depurar') + 1], 'w', encoding='utf-8') as volcado:
            for b in programa['bloques']:
                volcado.write(f"\n######## BLOQUE {b['id']} {b['titulo']}\n")
                for x in (x for x in secciones if x['bloque'] == b['id']):
                    volcado.write(f"\n---- {x['id']} {x['titulo']}\n")
                    for m in (m for m in medidas if m['seccion'] == x['id']):
                        volcado.write(f"#{m['n']} p{m['pagina']} [{m['categoria']}] sub={m['subapartado']} {m['titulo']}\n{m['texto']}\n")
    print(f"{len(medidas)} propuestas, {len(programa['bloques'])} bloques, {len(secciones)} secciones, "
          f"{len(cifras)} cifras, {len(plazos)} plazos")


if __name__ == '__main__':
    principal(sys.argv[1:])
