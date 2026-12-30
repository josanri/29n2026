"""Extrae «200 mesures, 200 solucions», el resum del programa d'Unió Democràtica de Catalunya (20D 2015, 28 pàgines).

Estructura del PDF (en català):
- Pàgina 1: portada («200 MESURES 200 SOLUCIONS · RESUM PROGRAMA ELECTORAL»).
- Pàgines 2 a 27: deu grans blocs en Impact 26.4 pt («I.- CATALUNYA» a «X.- L'ADMINISTRACIÓ»).
  * Alguns blocs es divideixen en seccions en Impact 18.1 pt taronja («II.A)», «III.A)», «VI.A)», «IX.A)», «X.A)»...).
  * Dins de les seccions hi ha epígrafs en ConduitITC-Bold 16 pt («Impost de societats», «INDÚSTRIA», «COMERÇ I CONSUM»...)
    que passen a `subapartados`, i tres paràgrafs introductoris en negreta (II.B, III.H, VII) que passen a `intro`.
  * Les mesures van numerades de l'1 al 200 en ConduitITC-Light 15 pt (la 32 es repeteix per error al PDF per a la
    segona vinyeta de «Mesures en relació a la venda il·legal» i s'hi fusiona). Les sub-vinyetes «•» queden dins
    el text de la mesura corresponent.
- Pàgina 28: contraportada de tancament.

Uso: python scripts/programas/extract_unio_cat_20d_2015.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

CATEGORIA_BLOQUE = {
    1: 'territorio',
    2: 'empleo',
    3: 'social',
    4: 'familia',
    5: 'infraestructuras',
    6: 'educacion',
    7: 'energia',
    8: 'democracia',
    9: 'exterior',
    10: 'administracion',
}

CATEGORIA_SECCION = {
    '2.1': 'fiscalidad',
    '2.2': 'empleo',
    '2.3': 'empleo',
    '3.1': 'social',
    '3.2': 'sanidad',
    '3.3': 'social',
    '3.4': 'seguridad',
    '3.5': 'social',
    '3.6': 'social',
    '3.7': 'vivienda',
    '3.8': 'inmigracion',
    '6.1': 'identidad',
    '6.2': 'identidad',
    '6.3': 'educacion',
    '6.4': 'educacion',
    '10.1': 'administracion',
    '10.2': 'justicia',
    '10.3': 'seguridad',
}

# Ajustes finos por subapartado o medida concreta.
EXCEPCIONES = {
    'fiscalidad': [27, 57, 115, 116],
    'innovacion': [25, 26, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 40, 41, 42, 43, 44],
    'infraestructuras': [39, 120, 121, 122, 123, 124, 125, 126, 127],
    'rural': [45, 46, 47, 48, 49, 50, 51, 52, 150, 151, 158],
    'energia': [53, 54, 146, 147, 148, 149, 152, 153, 154, 155, 156, 157],
    'empleo': [55, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 141],
    'territorio': [56, 182],
    'social': [70, 71, 72, 73, 81, 82, 83, 84, 85, 97, 98, 99, 100, 101, 102, 103, 104, 105],
    'familia': [86, 87, 88, 89, 90, 91, 92, 114, 117, 118, 119],
    'seguridad': [93, 94, 95, 96, 194, 196, 197, 199, 200],
    'emergencias': [195],
    'defensa': [198],
    'justicia': [185, 186, 187, 188, 189, 190, 191, 192, 193],
    'exterior': [165, 166, 167, 168, 169, 170, 171, 172, 173, 174, 175, 176, 177, 178, 179],
    'educacion': [136, 137, 138, 139, 140, 142, 143, 144, 145],
    'identidad': [128, 129, 130, 131, 132, 133, 134, 135],
}

INTRO_SECCION_TEXTOS = (
    'Aprovar un PLA DE XOC',
    'Les polítiques d’acolliment',
    'Garantir la participació de les Comunitats',
)

CIFRAS = [
    {'valor': '40 %', 'unidad': 'en mínimos IRPF', 'texto': 'subida de los mínimos personales (de 5.500 € a 7.500 €) y por descendiente',
     'contexto': 'Incrementar un 40% els mínims personals'},
    {'valor': '15 %', 'unidad': 'tipo mínimo efectivo', 'texto': 'suelo del Impuesto de Sociedades para grandes empresas y tipo específico para pymes',
     'contexto': 'com a mínim, del 15%'},
    {'valor': '3,5 %', 'unidad': 'en I+D+i', 'texto': 'aumento de la inversión en investigación, desarrollo e innovación',
     'contexto': 'Augmentar al 3,5% la inversió en R+D+i'},
    {'valor': '200 M€', 'unidad': 'para acogida', 'texto': 'recuperación del fondo de apoyo a la acogida e integración de inmigrantes',
     'contexto': '200 milions d’euros'},
    {'valor': '1.200 €/año', 'unidad': 'por hijo a cargo', 'texto': 'prestación económica de la Seguridad Social por hijo o menor acogido',
     'contexto': '1.200€/any'},
]

PLAZOS = [
    {'plazo': 'Final de legislatura', 'texto': 'Elevar el mínimo personal en el IRPF hasta 7.500 euros',
     'prueba': 'fins els 7.500€ a finals de la legislatura'},
    {'plazo': 'En 6 meses', 'texto': 'Presentar un proyecto de ley para impulsar el diálogo social en el Congreso',
     'prueba': 'termini de 6 mesos'},
]

DEROGA = {
    'derogació de la Llicència federativa única': 'Licencia deportiva única',
    'Derogar el Real Decret 591/2014': 'Real Decreto 591/2014 de regulación de becas y ayudas',
}


def limpiar_titulo_bloque(texto):
    t = re.sub(r'^[IVX]+\.\s*-\s*', '', texto).strip()
    return t[:1].upper() + t[1:].lower()


def limpiar_titulo_seccion(texto):
    t = re.sub(r'^[IVX]+\.[A-Z]\)\s*-?\s*', '', texto).strip()
    return t[:1].upper() + t[1:].lower()


def limpiar_subapartado(texto):
    t = re.sub(r'^\d+\)\s*', '', texto).strip().rstrip('.')
    if t.isupper():
        return t[:1].upper() + t[1:].lower()
    return t


def parse(doc):
    bloques = []
    secciones = []
    medidas = []

    bloque_actual = None
    seccion_actual = None
    sub_idx = None
    medida_actual = None
    bloque_en_curso = None
    intro_pendiente = []

    def cerrar_medida():
        nonlocal medida_actual
        if medida_actual is not None:
            partes = []
            for p_tipo, p_lineas in medida_actual['partes']:
                txt = unir(p_lineas)
                if not txt:
                    continue
                if p_tipo == 'bullet':
                    partes.append('– ' + txt)
                else:
                    partes.append(txt)
            completo = '\n'.join(partes)
            primera = partes[0] if partes else ''
            tit, sigue = titulo_y_texto(primera)
            tit = tit.rstrip(' .:')
            if len(tit) > 125:
                tit = tit[:122].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
                texto = completo
            else:
                resto = '\n'.join(([sigue] if sigue else []) + partes[1:])
                texto = resto if resto else tit
            medida_actual['titulo'] = tit
            medida_actual['texto'] = texto
            medida_actual['completo'] = completo
            medidas.append(medida_actual)
            medida_actual = None

    def flush_intro():
        nonlocal intro_pendiente
        if intro_pendiente and seccion_actual is not None:
            txt = unir(intro_pendiente)
            seccion_actual['intro'] = (seccion_actual['intro'] + '\n\n' + txt).strip() if seccion_actual['intro'] else txt
        intro_pendiente = []

    def asegurar_seccion(pagina):
        nonlocal seccion_actual, sub_idx
        if seccion_actual is None:
            sid = f"{bloque_actual['id']}.1"
            seccion_actual = {
                'id': sid, 'bloque': bloque_actual['id'], 'titulo': bloque_actual['titulo'],
                'tituloFrase': bloque_actual['titulo'], 'intro': '', 'pagina': pagina, 'subapartados': [],
            }
            secciones.append(seccion_actual)
            sub_idx = None

    for pno in range(2, 28):
        page = doc[pno - 1]
        filas = []
        for b in page.get_text('dict')['blocks']:
            for l in b.get('lines', []):
                spans = sorted(l['spans'], key=lambda s: s['bbox'][0])
                txt = ''.join(s['text'] for s in spans).strip()
                if not txt:
                    continue
                s0 = spans[0]
                if l['bbox'][1] < 35 and ('RESUM PROGRAMA' in txt or 'ELECCIONS GENERALS' in txt):
                    continue
                if txt == str(pno) and (l['bbox'][1] < 40 or l['bbox'][1] > 760):
                    continue
                filas.append({
                    'x': l['bbox'][0], 'y': l['bbox'][1],
                    'fuente': s0['font'], 'tamano': round(s0['size'], 1),
                    'texto': txt,
                })
        filas.sort(key=lambda f: (round(f['y'], 1), f['x']))

        for f in filas:
            t = limpiar(re.sub(r'[\x00-\x1f\x7f]', ' ', f['texto']))
            # Bloque principal (Impact 26.4)
            if f['fuente'] == 'Impact' and f['tamano'] >= 24.0:
                cerrar_medida()
                flush_intro()
                if bloque_en_curso and bloque_en_curso['pagina'] == pno and not t.startswith(('I.', 'II.', 'III.', 'IV.', 'V.', 'VI.', 'VII.', 'VIII.', 'IX.', 'X.')):
                    bloque_en_curso['titulo_raw'] += ' ' + t
                    bloque_en_curso['titulo'] = limpiar_titulo_bloque(bloque_en_curso['titulo_raw'])
                else:
                    bid = len(bloques) + 1
                    tit = limpiar_titulo_bloque(t)
                    bloque_actual = {'id': bid, 'titulo': tit, 'titulo_raw': t, 'lema': '', 'cita': '', 'intro': '', 'pagina': pno}
                    bloques.append(bloque_actual)
                    bloque_en_curso = bloque_actual
                    seccion_actual = None
                    sub_idx = None
                continue
            bloque_en_curso = None

            # Sección naranja (Impact 18.1)
            if f['fuente'] == 'Impact' and 16.0 <= f['tamano'] < 24.0:
                cerrar_medida()
                flush_intro()
                sec_ord = sum(1 for s in secciones if s['bloque'] == bloque_actual['id']) + 1
                tit = limpiar_titulo_seccion(t)
                seccion_actual = {
                    'id': f"{bloque_actual['id']}.{sec_ord}", 'bloque': bloque_actual['id'],
                    'titulo': tit, 'tituloFrase': tit, 'intro': '', 'pagina': pno, 'subapartados': [],
                }
                secciones.append(seccion_actual)
                sub_idx = None
                continue

            # Epígrafe o intro en negrita (ConduitITC-Bold 16.0)
            if f['fuente'] == 'ConduitITC-Bold' and f['tamano'] >= 15.0:
                cerrar_medida()
                asegurar_seccion(pno)
                if intro_pendiente or any(t.startswith(p) for p in INTRO_SECCION_TEXTOS):
                    intro_pendiente.append(t)
                else:
                    # Si el subapartado anterior acabó en línea previa de Bold (título de 2 líneas)
                    if seccion_actual['subapartados'] and seccion_actual['subapartados'][-1].get('_y') and seccion_actual['subapartados'][-1].get('_p') == pno and f['y'] - seccion_actual['subapartados'][-1]['_y'] < 24 and not seccion_actual['subapartados'][-1].get('_used'):
                        prev_raw = seccion_actual['subapartados'][-1]['_raw'] + ' ' + t
                        seccion_actual['subapartados'][-1]['_raw'] = prev_raw
                        seccion_actual['subapartados'][-1]['titulo'] = limpiar_subapartado(prev_raw)
                        seccion_actual['subapartados'][-1]['_y'] = f['y']
                    else:
                        sub_idx = len(seccion_actual['subapartados'])
                        seccion_actual['subapartados'].append({
                            'titulo': limpiar_subapartado(t), 'intro': '', '_raw': t, '_y': f['y'], '_p': pno, '_used': False,
                        })
                continue

            flush_intro()
            asegurar_seccion(pno)

            # Medida numerada («1.» .. «200.»)
            m_num = re.match(r'^(\d+)\.\s*(.*)$', t)
            if m_num and f['x'] < 105:
                num = int(m_num.group(1))
                resto = m_num.group(2).strip()
                # Caso especial p. 5: «32. • Actuació social...» es la segunda sub-vinyeta de la medida 32
                if num == 32 and (not resto or resto.startswith('•')) and medida_actual is not None and medida_actual['n'] == 32:
                    if resto:
                        medida_actual['partes'].append(('bullet', [resto.lstrip('•').strip()]))
                    continue
                cerrar_medida()
                if sub_idx is not None:
                    seccion_actual['subapartados'][sub_idx]['_used'] = True
                medida_actual = {
                    'n': num, 'bloque': bloque_actual['id'], 'seccion': seccion_actual['id'],
                    'subapartado': sub_idx, 'pagina': pno,
                    'partes': [('main', [resto] if resto else [])],
                }
                continue

            if medida_actual is not None:
                if t.startswith('•'):
                    medida_actual['partes'].append(('bullet', [t.lstrip('•').strip()]))
                else:
                    if not medida_actual['partes']:
                        medida_actual['partes'].append(('main', [t]))
                    else:
                        medida_actual['partes'][-1][1].append(t)

    cerrar_medida()
    for b in bloques:
        b.pop('titulo_raw', None)
    for s in secciones:
        for sub in s['subapartados']:
            sub.pop('_raw', None)
            sub.pop('_y', None)
            sub.pop('_p', None)
            sub.pop('_used', None)
    return bloques, secciones, medidas


def construir(doc):
    bloques, secciones, raw_medidas = parse(doc)
    assert len(raw_medidas) == 200, f'Esperadas 200 medidas, hay {len(raw_medidas)}'
    assert [m['n'] for m in raw_medidas] == list(range(1, 201)), 'Numeración discontinua'

    exc_map = {n: cat for cat, nums in EXCEPCIONES.items() for n in nums}
    medidas = []
    for m in raw_medidas:
        cat = exc_map.get(m['n']) or CATEGORIA_SECCION.get(m['seccion']) or CATEGORIA_BLOQUE[m['bloque']]
        comp = m['completo']
        medidas.append({
            'n': m['n'], 'bloque': m['bloque'], 'seccion': m['seccion'], 'pagina': m['pagina'],
            'subapartado': m['subapartado'], 'titulo': m['titulo'], 'tituloFrase': m['titulo'],
            'texto': m['texto'], 'oculta': False, 'categoria': cat,
            'colectivos': coincidencias(comp, COLECTIVOS), 'palancas': coincidencias(comp, PALANCAS),
            'territorios': coincidencias(comp, TERRITORIOS), 'cifras': [], 'plazo': None, 'deroga': None,
            '_completo': comp,
        })

    def buscar(prueba):
        halladas = [m for m in medidas if prueba in m['_completo']]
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

    for m in medidas:
        del m['_completo']

    return {
        'id': 'unio-cat',
        'partido': 'Unió Democràtica de Catalunya',
        'siglas': 'unio.cat',
        'comunidad': 'Cataluña',
        'resultados': ['x-unio-cat'],
        'color': '#0033A9',
        'colorClaro': '#bfccea',
        'vacio': False,
        'programa': '200 mesures, 200 solucions',
        'subtitulo': "Resum del programa electoral d'Unió per a les eleccions generals del 20 de desembre de 2015",
        'elecciones': 'Elecciones generales · 20 de diciembre de 2015',
        'pdf': '/programas/unio-cat-20d-2015.pdf',
        'fuentePdf': 'https://wayback.padicat.cat/wayback/20151211100558id_/http://www.unio.cat/sites/default/files/documents/07-12-2015/ResumPrograma%20electoral20D.pdf',
        'paginas': 28,
        'fechaPdf': '2015-12-07',
        'unidadMedida': 'medida',
        'unidadMedidas': 'medidas',
        'observaciones': [
            'El programa está publicado originalmente en catalán; las medidas conservan el texto original del PDF.',
            'En la página 5, la segunda viñeta de la medida 32 aparece repetida con el número «32.» en el PDF original y se integra en la misma medida 32.',
        ],
        'presentacion': {
            'titulo': 'Resum programa electoral · 200 mesures, 200 solucions',
            'texto': 'Resumen programático de Unió Democràtica de Catalunya para las elecciones generales del 20 de diciembre de 2015, estructurado en 200 medidas concretas en diez bloques temáticos.',
        },
        'cifras': cifras,
        'plazos': plazos,
        'ordenPlazos': ['En 6 meses', 'Final de legislatura'],
        'verbos': [],
        'bloques': bloques,
        'secciones': secciones,
        'medidas': medidas,
    }


def main():
    args = sys.argv[1:]
    doc = fitz.open(args[0])
    assert len(doc) == 28, f'Esperadas 28 páginas, hay {len(doc)}'
    programa = construir(doc)
    with open(args[1], 'w', encoding='utf-8', newline='\n') as f:
        json.dump(programa, f, ensure_ascii=False, indent=1)
        f.write('\n')
    if '--depurar' in args:
        with open(args[args.index('--depurar') + 1], 'w', encoding='utf-8') as v:
            for b in programa['bloques']:
                v.write(f"\n######## BLOQUE {b['id']} {b['titulo']}\n")
            for m in programa['medidas']:
                v.write(f"#{m['n']} p{m['pagina']} s={m['seccion']} sub={m['subapartado']} [{m['categoria']}] {m['titulo']}\n{m['texto']}\n")
    print(f"{len(programa['medidas'])} medidas, {len(programa['bloques'])} bloques, {len(programa['secciones'])} secciones")


if __name__ == '__main__':
    main()
