"""Extrae el programa de Izquierda Unida para las elecciones generales del 28 de abril de 2019 (252 páginas).

Maquetación del PDF (Word, Arial 10,6 pt):
- Páginas 2-5: índice. Cada parte («Un país que lucha por…») aparece en el índice en Calibri-Bold 10,1 pt con su
  página; su portadilla usa `IzquierdaCondensad` 64 pt y el cuerpo empieza en la página siguiente.
- Secciones numeradas: `Arial-BoldMT` 15,1 pt («1.» a x = 85 y el título a x = 120, a veces en dos líneas).
- Subtítulos en `Arial-BoldMT` 13 pt: no se cuentan (son rótulos dentro de la sección).
- Propuestas: cada viñeta de primer nivel («-» en `SymbolMT` a x = 96 o 102, `CourierNewPSMT` a x = 85, o
  `Calibri` cuando no hay otra abierta) es una propuesta. La viñeta puede estar en una línea aparte, con el texto en
  la siguiente. Las viñetas de segundo nivel (a una x mayor, o «o») se integran en su propuesta como párrafos «– ».
- La prosa (diagnósticos, descripciones) a x = 85 no es una propuesta y se descarta. Lo mismo la nota al pie
  (< 10 pt) y el número de página.

Estructura → esquema: parte → bloque; sección numerada → sección; viñeta de primer nivel → propuesta (numeradas de
forma correlativa). Las secciones sin viñetas (pura prosa) se descartan y se renumera.

Uso: python scripts/programas/extract_iu_2019.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
from collections import Counter

from prog_lib import construir, fitz, frase_titulo, limpiar, titulo_y_texto, unir

PAGINAS = 252
PRIMERA_PAGINA_CUERPO = 6
MARCADORES = {'SymbolMT', 'CourierNewPSMT'}

CATEGORIA_PARTE = {
    1: 'democracia', 2: 'democracia', 3: 'empleo', 4: 'fiscalidad', 5: 'innovacion', 6: 'educacion',
    7: 'sanidad', 8: 'social', 9: 'justicia', 10: 'energia', 11: 'social', 12: 'rural', 13: 'familia',
    14: 'social', 15: 'inmigracion', 16: 'exterior', 17: 'social',
}
CATEGORIA_SECCION = [
    (r'estado federal|constituci|ley electoral|democracia plena|corrupci|transparencia|laicismo|memoria', 'democracia'),
    (r'competencias y financiaci', 'territorio'),
    (r'pensiones|renta y recursos', 'social'),
    (r'deuda|135|fiscal|fraude|tribut|elusi', 'fiscalidad'),
    (r'vivienda', 'vivienda'),
    (r'comunicaci|cultura', 'identidad'),
    (r'justicia', 'justicia'),
    (r'agrari|agrar|alimentaria|miner|turismo|comercio|rural', 'rural'),
    (r'dependencia|servicios sociales|discapacidad|funcional|infancia', 'social'),
]

CFG = {
    'id': 'iu', 'partido': 'Izquierda Unida', 'siglas': 'IU',
    'color': '#a91e22', 'claro': '#e8c4c5',
    'programa': 'Programa para un país que lucha',
    'subtitulo': 'Programa de Izquierda Unida para las elecciones generales del 28 de abril de 2019',
    'elecciones': 'Elecciones generales · 28 de abril de 2019',
    'pdf': '/2019/generales/programas/iu-programa-28a-2019.pdf', 'paginas': PAGINAS, 'fecha': '2019-04-09',
    'fuente': 'https://izquierdaunida.org/wp-content/uploads/2019/04/Programa-Electoral-de-Izquierda-Unida-para-las-Elecciones-Generales-28A.pdf',
    'unidad': 'propuesta', 'resultados': ['unidas-podemos'],
    'observaciones': [
        'Izquierda Unida concurrió el 28A dentro de la coalición Unidas Podemos, cuyo programa conjunto es otro '
        'documento (ficha «Unidas Podemos»). Este es el programa propio de Izquierda Unida.',
        'Cada viñeta de primer nivel cuenta como una propuesta; las viñetas de segundo nivel se conservan dentro de su '
        'propuesta. Las secciones que son solo diagnóstico no cuentan.',
    ],
    'presentacion_titulo': 'Introducción',
}


def lineas(pagina):
    filas = []
    for b in pagina.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            s = sorted(l['spans'], key=lambda x: x['bbox'][0])
            txt = ''.join(x['text'] for x in s)
            if not txt.strip() or l['bbox'][1] > 750 or l['bbox'][1] < 20:
                continue
            filas.append({'x': l['bbox'][0], 'y': l['bbox'][1], 'fuente': s[0]['font'], 'tamano': round(s[0]['size'], 1),
                          'texto': limpiar(txt), 'bruto': txt.strip()})
    filas.sort(key=lambda f: (round(f['y'] / 2), f['x']))
    return filas


def partes_del_indice(doc):
    partes = []
    for numero in range(2, 6):
        for f in lineas(doc[numero - 1]):
            if f['fuente'] == 'Calibri-Bold' and re.search(r'\.{4,}\s*\d+\s*$', f['texto']):
                m = re.match(r'(.*?)[\s.]*?\.{4,}\s*(\d+)$', f['texto'])
                partes.append({'titulo': re.sub(r'\s+', ' ', m.group(1)).strip(), 'pagina': int(m.group(2))})
    return partes


def es_marcador(f):
    t = f['bruto']
    if f['tamano'] < 7 or f['tamano'] > 11:
        return False
    return f['fuente'] in MARCADORES | {'Calibri'} and t[:1] == '-'


def parse(doc):
    partes = partes_del_indice(doc)
    assert len(partes) == 17, len(partes)
    secciones, puntos = [], []
    actual = None
    seccion = None
    cabecera = None
    parte_idx = 0
    presentacion = []
    for numero in range(PRIMERA_PAGINA_CUERPO, len(doc) + 1):
        while parte_idx < len(partes) and partes[parte_idx]['pagina'] <= numero:
            parte_idx += 1
            # Sección implícita con el título de la parte, para las propuestas anteriores al primer apartado numerado
            # (o de una parte sin apartados numerados, como los derechos de los animales). Si queda vacía, se descarta.
            secciones.append({'titulo': titulo_parte(partes[parte_idx - 1]['titulo']), 'parte': parte_idx,
                              'pagina': numero})
            seccion = len(secciones)
            actual = None
        for f in lineas(doc[numero - 1]):
            if f['fuente'].startswith('Izquierda') or f['tamano'] <= 1.0 or f['tamano'] == 12.0 or f['tamano'] < 9.5:
                continue
            t = f['texto']
            if f['fuente'] == 'Arial-BoldMT' and f['tamano'] == 15.1:
                if re.fullmatch(r'\d+\.', t):
                    cabecera = {'titulo': '', 'parte': parte_idx, 'pagina': numero}
                    secciones.append(cabecera)
                    seccion = len(secciones)
                    actual = None
                elif cabecera is not None:
                    cabecera['titulo'] = (cabecera['titulo'] + ' ' + t).strip()
                continue
            cabecera = None
            if f['fuente'] == 'Arial-BoldMT' and f['tamano'] == 13.0:
                actual = None
                continue
            sub_o = (f['fuente'] in ('ArialMT', 'Arial-BoldMT') and re.match(r'o\s', t) and f['x'] >= 99
                     and actual is not None)
            if es_marcador(f) or sub_o:
                resto = re.sub(r'^[-o]\s*', '', t)
                if actual is not None and f['x'] > actual['x'] + 8:
                    actual['parrafos'].append([resto] if resto else [])
                    continue
                if seccion is None:
                    actual = None
                    continue
                actual = {'seccion': seccion, 'pagina': numero, 'x': f['x'], 'parrafos': [[resto] if resto else []]}
                puntos.append(actual)
                continue
            if actual is not None and f['x'] >= 98:
                actual['parrafos'][-1].append(t)
            elif f['x'] < 92:
                actual = None
                if seccion is None and f['tamano'] == 10.6:
                    presentacion.append(t)
    return partes, secciones, puntos, presentacion


def excluida(secciones, punto):
    """Viñetas que describen (rasgos del modelo actual, causas del deterioro) y no proponen nada."""
    titulo = secciones[punto['seccion'] - 1]['titulo'].lower()
    if titulo.startswith('estado federal') and punto['pagina'] <= 13:
        return True
    return titulo.startswith('diagnóstico')


def categoria(parte_idx, titulo_seccion):
    for patron, cat in CATEGORIA_SECCION:
        if re.search(patron, titulo_seccion.lower()):
            return cat
    return CATEGORIA_PARTE[parte_idx]


def titulo_parte(t):
    t = re.sub(r'^UN PA[ÍI]S QUE LUCHA\s+(POR\s+)?', '', t.replace('POR POR', 'POR'), flags=re.I)
    return frase_titulo(t)


def c(valor, unidad, texto, contexto):
    return {'valor': valor, 'unidad': unidad, 'texto': texto, 'contexto': contexto}


CIFRAS = [
    c('16 años', 'edad de voto', 'derecho de sufragio a partir de los 16 años, también para inmigrantes con 2 años de residencia', 'a partir de los 16 años'),
    c('35 horas', 'semanales', 'jornada normal de 35 horas semanales', 'jornada normal en 35 horas semanales'),
    c('1.176 €', 'al mes (14 pagas)', 'salario mínimo del 60 % del salario medio', 'el 60% del salario medio (1176 euros al mes en 14 pagas)'),
    c('45 días', 'por año', 'indemnización por despido de hasta 45 días y recuperación de los salarios de tramitación', 'indemnizaciones por despido hasta 45 días'),
    c('1.000.000', 'puestos de trabajo', 'creación directa en un primer año con contratos indefinidos', 'Creación directa de un millón de puestos de trabajo'),
    c('35 %', 'tipo máximo', 'tipo del 35 % para bases imponibles superiores al millón de euros', 'un tipo del 35% para las bases imponibles superiores al millón de euros'),
    c('0,3 %', 'impuesto', 'impuesto sobre las transacciones financieras sobre compras de acciones y derivados', 'Se gravarán con un 0,3% las compras de acciones y derivados'),
    c('3 puntos de PIB', 'fraude máximo', 'reducir el fraude fiscal hasta un máximo de 3 puntos de PIB', 'Reducir el fraude fiscal hasta un máximo de 3 puntos de PIB'),
    c('6,7 % del PIB', 'sanidad', 'financiación sanitaria pública mínima', 'hasta alcanzar como mínimo el 6,7% del PIB'),
    c('2 % del PIB', 'universidades', 'financiación pública mínima de las universidades públicas', 'destinando al menos el 2% del PIB'),
    c('2 % del PIB', 'investigación', 'inversión en investigación en la legislatura y 30-50 % más de personal de I+D', 'alcanzar el 2% del PIB en la investigación'),
    c('1 %', 'de los Presupuestos', 'destino a políticas de juventud', 'Destinar el 1% de los Presupuestos Generales del Estado'),
    c('70 %', 'electricidad renovable', 'electricidad renovable en 2035', 'en 2035 el 70% de la electricidad se produzca con fuentes renovables'),
    c('100 %', 'energía renovable', 'reducir la demanda energética un 50 % y cubrir el 100 % con renovables en 2050', 'cubrir el 100% de la'),
    c('5 %', 'trabajadores con discapacidad', 'cuota en empresas de más de 50 trabajadores', 'Aumentar hasta el 5% de trabajadores con Discapacidad'),
]
CIFRAS_MEDIDA = []
PLAZOS = [
    {'prueba': 'Derogación inmediata de la Ley 23/2013', 'plazo': 'Inmediata', 'texto': 'Derogación de la Ley 23/2013 del factor de sostenibilidad de las pensiones'},
    {'prueba': 'Derogación inmediata de las reformas laborales PP y del PSOE', 'plazo': 'Inmediata', 'texto': 'Derogación de las reformas laborales del PP y del PSOE'},
    {'prueba': 'con carácter inmediato se igualará la inversión pública educativa', 'plazo': 'Inmediata', 'texto': 'Igualar la inversión pública educativa con la media europea'},
    {'prueba': 'Creación directa de un millón de puestos de trabajo', 'plazo': 'En el primer año', 'texto': 'Crear de forma directa un millón de puestos de trabajo'},
    {'prueba': 'Duplicar en los primeros dos años de aplicación de la Ley', 'plazo': 'En los dos primeros años', 'texto': 'Duplicar el personal funcionario hasta los ratios de la UE'},
    {'prueba': 'al menos un 5% en los próximos 4 años', 'plazo': 'En 4 años', 'texto': 'Presupuesto de igualdad de género de al menos el 5 %'},
    {'prueba': 'Duplicar los efectivos de Inspección de Trabajo en el plazo de una legislatura', 'plazo': 'En la legislatura', 'texto': 'Duplicar los efectivos de la Inspección de Trabajo'},
    {'prueba': 'Limitar a un máximo del 5% en la legislatura', 'plazo': 'En la legislatura', 'texto': 'Limitar al 5 % los contratos eventuales en las administraciones'},
    {'prueba': 'El objetivo para la presente legislatura es alcanzar el 2% del PIB', 'plazo': 'En la legislatura', 'texto': 'Llegar al 2 % del PIB en investigación'},
    {'prueba': 'en 2035 el 70% de la electricidad', 'plazo': 'Para 2035', 'texto': 'Producir el 70 % de la electricidad con renovables'},
    {'prueba': 'Para 2050, reducir la demanda de energía', 'plazo': 'Para 2050', 'texto': 'Reducir la demanda de energía un 50 % y cubrir el 100 % con renovables'},
]
ORDEN_PLAZOS = ['Inmediata', 'En el primer año', 'En los dos primeros años', 'En 4 años', 'En la legislatura', 'Para 2035', 'Para 2050']
DEROGA = {
    'Derogación del art. 315.3 y 558 del Código Penal': 'Artículos 315.3 y 558 del Código Penal (huelga y acción sindical)',
    'Derogación inmediata de la Ley 23/2013': 'Ley 23/2013 (factor de sostenibilidad de las pensiones)',
    'Derogación del Real Decreto-ley 20/2012': 'Real Decreto-ley 20/2012 (IVA)',
    'Derogar la Disposición final primera del Real Decreto-Ley 12/2012': 'Disposición final primera del Real Decreto-ley 12/2012 (regularización fiscal)',
    'Derogación de la LOMCE': 'LOMCE',
    'derogación de los acuerdos con el Vaticano': 'Acuerdos con el Vaticano y otras confesiones religiosas',
    'Derogación de la Ley Orgánica 1/2014': 'Ley Orgánica 1/2014 (jurisdicción universal)',
    'Derogar la Ley de Seguridad Ciudadana 4/2015': 'Ley de Seguridad Ciudadana 4/2015',
    'Impulsar la derogación de la actual Ley de Propiedad Intelectual': 'Ley de Propiedad Intelectual',
    'Derogación de la Ley de Secretos Oficiales': 'Ley de Secretos Oficiales',
    'derogación y nueva redacción de la Ley del Sector Eléctrico': 'Ley del Sector Eléctrico',
    'Derogar la Ley 27/2013': 'Ley 27/2013 (racionalización y sostenibilidad de la Administración local)',
    'Derogación del Real Decreto-Ley 16/2012': 'Real Decreto-ley 16/2012 (asistencia sanitaria)',
    'Derogación inmediata de las reformas laborales PP y del PSOE': 'Reformas laborales del PP y del PSOE',
    'Derogación de la actual la Ley de Extranjería': 'Ley de Extranjería',
    'Derogación de las dos últimas reformas laborales': 'Dos últimas reformas laborales',
    'Derogar la reforma de la Ley de Enjuiciamiento Criminal que limita el plazo de instrucción': 'Reforma de la Ley de Enjuiciamiento Criminal (plazo de instrucción)',
    'Derogación de las normas de contratación pública que impiden la reabsorción': 'Normas de contratación pública que impiden reabsorber plantillas',
    'Derogación de leyes de caza autonómicas': 'Leyes de caza autonómicas que vulneren la protección de la fauna',
}
EXCEPCIONES = {}
RETOQUES = {'lgtbi': 'LGTBI', ' pib': ' PIB', 'i+d+i': 'I+D+I', 'otan': 'OTAN', 'Educacion': 'Educación'}


def main(args):
    doc = fitz.open(args[0])
    assert len(doc) == PAGINAS, len(doc)
    partes, secciones, puntos, pres = parse(doc)
    puntos = [p for p in puntos if any(unir(x) for x in p['parrafos']) and not excluida(secciones, p)]
    con = {p['seccion'] for p in puntos}
    secciones_ok = [(i, s) for i, s in enumerate(secciones, 1) if i in con]
    nuevo = {i: k for k, (i, _) in enumerate(secciones_ok, 1)}
    parte_nueva = {p: k for k, p in enumerate(sorted({s['parte'] for _, s in secciones_ok}), 1)}
    for _, s in secciones_ok:
        s['titulo'] = frase_titulo(re.sub(r'\s+', ' ', s['titulo']))
    apartados = [{'titulo': s['titulo'], 'pagina': s['pagina']} for _, s in secciones_ok]
    items = []
    for p in puntos:
        parrafos = [unir(x) for x in p['parrafos'] if unir(x)]
        titulo, resto = titulo_y_texto(parrafos[0])
        titulo = titulo.rstrip(' .:')
        if len(titulo) > 125:
            titulo = titulo[:122].rsplit(' ', 1)[0].rstrip(' ,;') + '…'
            texto = parrafos[0]
        else:
            texto = resto
        extra = ['– ' + x for x in parrafos[1:]]
        texto = '\n\n'.join(x for x in [texto] + extra if x)
        items.append({'apartado': nuevo[p['seccion']], 'pagina': p['pagina'], 'titulo': titulo, 'texto': texto})
    cats = {nuevo[i]: categoria(s['parte'], s['titulo']) for i, s in secciones_ok}
    cfg = {**CFG, 'categorias': cats, 'presentacion': unir(pres), 'cifras': CIFRAS, 'cifras_medida': CIFRAS_MEDIDA,
           'plazos': PLAZOS, 'orden_plazos': ORDEN_PLAZOS, 'deroga': DEROGA, 'excepciones': EXCEPCIONES}
    programa = construir(cfg, apartados, items)
    bloques = [{'id': k, 'titulo': titulo_parte(partes[p - 1]['titulo']), 'lema': '', 'cita': '', 'intro': '',
                'pagina': partes[p - 1]['pagina']} for p, k in parte_nueva.items()]
    secs, orden = [], Counter()
    for i, s in secciones_ok:
        b = parte_nueva[s['parte']]
        orden[b] += 1
        secs.append({'id': f"{b}.{orden[b]}", 'bloque': b, 'titulo': s['titulo'], 'tituloFrase': s['titulo'], 'intro': '',
                     'pagina': s['pagina'], 'subapartados': [], '_i': nuevo[i]})
    por_sec = {s['_i']: s for s in secs}
    for m in programa['medidas']:
        s = por_sec[m['bloque']]
        m['bloque'], m['seccion'] = s['bloque'], s['id']
    for s in secs:
        del s['_i']
    for x in bloques + secs:
        for mal, bien in RETOQUES.items():
            x['titulo'] = x['titulo'].replace(mal, bien)
            if 'tituloFrase' in x:
                x['tituloFrase'] = x['titulo']
    programa['bloques'], programa['secciones'] = bloques, secs
    assert all(any(m['seccion'] == s['id'] for m in programa['medidas']) for s in secs)
    with open(args[1], 'w', encoding='utf-8', newline='\n') as salida:
        json.dump(programa, salida, ensure_ascii=False, indent=1)
        salida.write('\n')
    if '--depurar' in args:
        with open(args[args.index('--depurar') + 1], 'w', encoding='utf-8') as v:
            v.write(f"PRESENTACION\n{programa['presentacion']['texto']}\n")
            for b in bloques:
                v.write(f"\n######## BLOQUE {b['id']} {b['titulo']}\n")
                for s in (s for s in secs if s['bloque'] == b['id']):
                    v.write(f"\n---- {s['id']} {s['titulo']}\n")
                    for m in (m for m in programa['medidas'] if m['seccion'] == s['id']):
                        v.write(f"#{m['n']} p{m['pagina']} [{m['categoria']}] {m['titulo']}\n{m['texto']}\n")
    print(f"{len(programa['medidas'])} propuestas, {len(bloques)} bloques, {len(secs)} secciones")


if __name__ == '__main__':
    main(sys.argv[1:])
