"""Extrae el programa del PDeCAT-Espai CiU para las generales del 23 de julio de 2023.

El PDF (35 páginas, LibreOffice, en catalán, tipografía AktivGroteskCorp) no numera sus propuestas:
- Número de página al pie (y > 780).
- Bloques «2.» a «7.», apartados y subapartados: líneas en mayúsculas. El apartado «1. El nostre compromís a
  Madrid» (página 4) resume el programa y va entero a la presentación.
- Propuestas: puntos «•». Los guiones «–» y los números «1.», «2.» son detalles de la propuesta de la que cuelgan.
- El texto al margen es la introducción del apartado, salvo dos frases que encabezan una lista incompleta: esas
  forman una sola propuesta con sus puntos.

Uso: python scripts/extract_pdecat_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fitz  # noqa: E402

from extract_junts import (  # noqa: E402
    COLECTIVOS, PALANCAS, TERRITORIOS, coincidencias, frase, frase_con, limpiar, titulo_y_texto, unir,
)

PAGINAS = 35
TOTAL = 260
FUENTE = 'https://www.elnacional.cat/oneconomia/uploads/s1/42/84/24/75/programa-electoral-generals-2023-v2.pdf'
PDF_PUBLICO = '/programas/pdecat-espai-ciu-programa-2023.pdf'

# En orden: (página, principio del título en el PDF, nivel, título, categoría base).
# Nivel «b»: bloque. «s»: apartado. «a»: subapartado.
TITULOS = [
    (5, '2. EL REPTE', 'b', 'El repte nacional: més per Catalunya', None),
    (5, None, 's', 'El repte nacional: més per Catalunya', 'territorio'),
    (5, 'GESTIONAR EL PRESENT', 'a', 'Gestionar el present', None),
    (5, 'AMBICIONAR EL FUTUR', 'a', 'Ambicionar el futur', None),
    (6, '3. PER UN NOU', 'b', 'Per un nou pacte intergeneracional', None),
    (6, 'COMPROMESOS AMB LA INFÀNCIA', 's', 'Compromesos amb la infància i l’adolescència', 'familia'),
    (6, 'COMPROMÍS AMB ELS JOVES', 's', 'Compromís amb els joves: l’accés a l’ocupació', 'empleo'),
    (7, 'ARTICULAR POLÍTIQUES', 's', 'Habitatge social en lloguer assequible per als joves', 'vivienda'),
    (7, 'GENT GRAN', 's', 'Gent gran: pensions', 'social'),
    (7, 'ATENCIÓ A LA DEPENDÈNCIA', 's', 'Atenció a la dependència', 'social'),
    (8, 'MILLOR SISTEMA', 's', 'Millor sistema de protecció social', 'social'),
    (8, 'REFORÇAR LA PROTECCIÓ JURÍDICA', 's', 'Protecció jurídica de les persones grans', 'justicia'),
    (8, 'COMPROMÍS AMB LES PERSONES AMB DISCAPACITAT', 's',
     'Compromís amb les persones amb discapacitat intel·lectual', 'social'),
    (10, '4. POLÍTIQUES SOCIALS', 'b', 'Polítiques socials', None),
    (10, 'SALUT', 's', 'Salut', 'sanidad'),
    (10, 'EDUCACIÓ', 's', 'Educació', 'educacion'),
    (11, 'HABITATGE', 's', 'Habitatge', 'vivienda'),
    (11, 'SÍ A L’HABITATGE', 'a', 'Sí a l’habitatge social. No a l’okupació', None),
    (12, 'MILLORAR LA SEGONA', 's', 'La segona oportunitat per a les persones endeutades', 'social'),
    (12, 'EL TERCER SECTOR', 's', 'El tercer sector', 'social'),
    (12, 'IMMIGRACIÓ', 's', 'Immigració', 'inmigracion'),
    (13, 'FEMINISME', 's', 'Feminisme i polítiques d’igualtat', 'social'),
    (13, 'CULTURA I LLENGUA', 's', 'Cultura i llengua', 'identidad'),
    (14, 'LA LLENGUA', 'a', 'La llengua', None),
    (14, 'ESPORT', 's', 'Esport: salut i qualitat de vida', 'identidad'),
    (16, '5. REPTES GLOBALS', 'b', 'Reptes globals que hem d’afrontar', None),
    (16, 'MEDI AMBIENT', 's', 'Medi ambient i biodiversitat', 'energia'),
    (16, 'TRANSICIÓ ENERGÈTICA', 's', 'Transició energètica i canvi climàtic', 'energia'),
    (17, 'REDUIR LA TARIFA', 'a', 'Reduir la tarifa elèctrica i lluitar contra la pobresa energètica', None),
    (17, 'ENERGIA', 'a', 'Energia', None),
    (18, 'AVANÇAR CAP', 'a', 'Avançar cap a una economia descarbonitzada', None),
    (18, 'LES UNIVERSITATS', 's', 'Les universitats, fonament de la societat del coneixement', 'educacion'),
    (18, 'LA RECERCA', 's', 'La recerca per innovar i estimular el creixement econòmic', 'innovacion'),
    (19, 'LLUITAR CONTRA LA BRETXA', 's', 'Lluitar contra la bretxa digital', 'social'),
    (19, 'TECNOLOGIES', 's', 'Tecnologies de la comunicació i la informació', 'infraestructuras'),
    (19, 'TRANSFORMAR LA MOBILITAT', 's', 'Transformar la mobilitat', 'infraestructuras'),
    (20, 'LES INFRAESTRUCTURES', 's', 'Les infraestructures de transports i comunicacions que necessitem',
     'infraestructuras'),
    (20, 'SOBRE FINANÇAMENT', 'a', 'Sobre finançament', None),
    (20, 'SOBRE FERROCARRILS', 'a', 'Sobre ferrocarrils', None),
    (20, 'SOBRE LA XARXA VIÀRIA', 'a', 'Sobre la xarxa viària', None),
    (21, 'SOBRE ELS PEATGES', 'a', 'Sobre els peatges a les autopistes', None),
    (21, 'SOBRE AEROPORTS', 'a', 'Sobre aeroports', None),
    (21, 'SOBRE PORTS', 'a', 'Sobre ports', None),
    (22, '6. ECONOMIA', 'b', 'Economia i treball', None),
    (22, 'REFORÇAR L’AUTONOMIA', 's', 'Reforçar l’autonomia fiscal catalana i la lluita contra el frau fiscal',
     'fiscalidad'),
    (22, 'ESTIMULAR L’ECONOMIA', 's', 'Estimular l’economia, reduir les desigualtats', 'fiscalidad'),
    (23, 'PRESSIONAR L’ESTAT', 's', 'Un sistema fiscal més eficient i competitiu dins la UE', 'fiscalidad'),
    (25, 'UNA FISCALITAT QUE PERMETI', 'a', 'Una fiscalitat per a l’equilibri territorial i el país rural', None),
    (26, 'MÉS CAPACITAT', 's', 'Més capacitat per executar política financera des de Catalunya', 'innovacion'),
    (26, 'LLUITAR CONTRA LA MOROSITAT', 's', 'Lluitar contra la morositat', 'innovacion'),
    (26, 'SISTEMA DE PENSIONS', 's', 'Sistema de pensions', 'social'),
    (26, 'POLÍTICA LABORAL', 's', 'Política laboral', 'empleo'),
    (27, 'MÉS RECURSOS', 'a', 'Més recursos per a les polítiques actives d’ocupació', None),
    (27, 'INSPECCIÓ DE TREBALL', 'a', 'Inspecció de treball', None),
    (28, 'INGRÉS MÍNIM VITAL', 'a', 'Ingrés mínim vital', None),
    (28, 'SUPORT AL TREBALL', 's', 'Suport al treball autònom', 'empleo'),
    (29, 'LES POLÍTIQUES SECTORIALS', 's', 'Les polítiques sectorials', 'innovacion'),
    (29, 'INDÚSTRIA', 'a', 'Indústria', None),
    (29, 'COMERÇ', 'a', 'Comerç', None),
    (30, 'AGRICULTURA', 'a', 'Agricultura', None),
    (31, 'ECONOMIA COL', 's', 'Economia col·laborativa, social i solidària', 'innovacion'),
    (31, 'CONSUM', 's', 'Consum', 'energia'),
    (32, 'FONS EUROPEUS', 's', 'Fons europeus', 'administracion'),
    (33, '7. GOVERNANÇA', 'b', 'Governança', None),
    (33, 'TRANSPARÈNCIA', 's', 'Transparència', 'democracia'),
    (33, 'LLUITA CONTRA LA CORRUPCIÓ', 's', 'Lluita contra la corrupció', 'justicia'),
    (33, 'ADMINISTRACIONS PÚBLIQUES', 's', 'Administracions públiques', 'administracion'),
    (33, 'PER UN MUNICIPALISME', 's', 'Per un municipalisme renovat', 'territorio'),
    (33, 'CATALUNYA I LA GESTIÓ', 's', 'Catalunya i la gestió de la justícia', 'justicia'),
    (34, 'MEMÒRIA DEMOCRÀTICA', 's', 'Memòria democràtica', 'identidad'),
    (34, 'SEGURETAT', 's', 'Seguretat', 'seguridad'),
]

# Frases al margen que encabezan una lista de puntos incompletos: son una propuesta con sus puntos.
ENCABEZADOS = ('El canvi climàtic generarà catàstrofes', 'Així mateix, reclamarem al govern central')

# Excepciones a la categoría del apartado, por número de propuesta.
EXCEPCIONES = {
    'familia': [8, 82],
    'justicia': [12, 260],
    'social': [34],
    'vivienda': [39, 40],
    'empleo': [41, 42, 43, 57],
    'inmigracion': [128],
    'energia': [212],
    'democracia': [242],
    'rural': [186, 188, 189, 190, 217, 218, 219, 220, 221, 222, 223, 224, 225, 226],
}

CIFRAS = [
    {'valor': '7.000 M€', 'unidad': 'o más al año', 'texto': 'de financiación adicional para Cataluña a corto plazo, hasta 10.000 M€',
     'contexto': 'entre 7.000 i 10.000 milions d’euros anuals'},
    {'valor': '50 %', 'unidad': 'del coste', 'texto': 'de la dependencia que el Estado debe pagar en la legislatura',
     'contexto': 'arribi a finançar la meitat del cost'},
    {'valor': '4 %', 'unidad': 'de IVA', 'texto': 'siempre, en el pago de servicios de atención a la dependencia',
     'contexto': 'al tipus mínim del 4%'},
    {'valor': '75 %', 'unidad': 'del salario mínimo', 'texto': 'que deben cubrir los recursos a los centros especiales de trabajo',
     'contexto': 'fins a cobrir el 75% del SMI'},
    {'valor': '0,6 %', 'unidad': 'del PIB', 'texto': 'de fondos estatales para vivienda, a medio plazo',
     'contexto': 'del 0,6 % del PIB'},
    {'valor': '1 %', 'unidad': 'del IRPF', 'texto': 'para fines sociales y medioambientales, en lugar del 0,7 %',
     'contexto': 'passi del 0,7 a l’1 %'},
    {'valor': '32', 'unidad': 'semanas', 'texto': 'de permiso por nacimiento para el progenitor de un hogar monoparental',
     'contexto': '32 setmanes de baixa'},
    {'valor': '0,60 %', 'unidad': 'del PIB', 'texto': 'de inversión en universidades en cinco años, desde el 0,40 %',
     'contexto': 'fins al 0,60% del PIB en cinc anys'},
    {'valor': '3.367 M€', 'unidad': 'de deuda', 'texto': 'de inversión no ejecutada según el Estatuto, que el Estado debe pagar',
     'contexto': 'dels 3.367 milions d’euros'},
    {'valor': '894 M€', 'unidad': 'en traspaso', 'texto': 'para la N-II, la C-32, la AP-7, la AP-2 y la N-260',
     'contexto': 'Exigir el traspàs de 894 milions d’euros'},
    {'valor': '20 %', 'unidad': 'en Sociedades', 'texto': 'como tipo para las pymes, en lugar del 23 %',
     'contexto': 'ha de baixar del 23 % al 20 %'},
    {'valor': '1 %', 'unidad': 'del PIB', 'texto': 'para políticas activas de empleo gestionadas por la Generalitat',
     'contexto': 'polítiques actives d’ocupació (1% del PIB)'},
]

# Otras propuestas con una cifra comprometida que no están en la cabecera.
CIFRAS_MEDIDA = [
    'quota de reserva actual fins a un 4%', 'del 21% actual al tipus reduït del 10%', 'Aplicar un IVA del 0%',
    'Establir un IVA del 10%', 'IVA superreduït del 4%', 'del 21 al 10%', 'per import màxim de 450€ al mes',
    'el de la Generalitat de l’any 2023, que fou de 490 M€', 'deducció en la quota del 8 %',
    'bonificació del 30 %', 'bonificació del 50 % durant dos anys', 'durant deu anys',
]

PLAZOS = [
    {'plazo': 'De inmediato', 'texto': 'Regular el trabajo autónomo a tiempo parcial',
     'prueba': 'Reglamentar, de forma immediata'},
    {'plazo': 'En el segundo semestre de 2023', 'texto': 'Acordar cómo se paga el déficit de Rodalies y Regionales',
     'prueba': 'en el segon semestre de 2023'},
    {'plazo': 'A corto plazo', 'texto': 'Subir la financiación de Cataluña entre 7.000 y 10.000 M€ al año',
     'prueba': 'A curt termini, el finançament de Catalunya'},
    {'plazo': 'A corto plazo', 'texto': 'Doblar las transferencias estatales para vivienda',
     'prueba': 'A curt termini, doblar els recursos'},
    {'plazo': 'En la legislatura', 'texto': 'Consolidar el diálogo y las máximas cuotas de autogobierno',
     'prueba': 'En aquesta legislatura el PDeCAT'},
    {'plazo': 'En la legislatura', 'texto': 'Lograr que el Estado financie la mitad de la dependencia',
     'prueba': 'durant aquesta legislatura arribi a finançar'},
    {'plazo': 'A medio plazo', 'texto': 'Subir los fondos estatales de vivienda hasta el 0,6 % del PIB',
     'prueba': 'A mitjà termini, augmentar progressivament'},
    {'plazo': 'A medio plazo', 'texto': 'Reactivar el pequeño comercio de proximidad, a medio y largo plazo',
     'prueba': 'a mitjà i llarg termini, amb una atenció'},
    {'plazo': 'En 5 años', 'texto': 'Subir la inversión en universidades al 0,60 % del PIB',
     'prueba': 'fins al 0,60% del PIB en cinc anys'},
    {'plazo': 'Hasta 2030', 'texto': 'Ejecutar el Plan de Rodalies 2020-30, de 6.346 M€',
     'prueba': 'del nou Pla de Rodalies 2020-30'},
]
ORDEN_PLAZOS = ['De inmediato', 'En el segundo semestre de 2023', 'A corto plazo', 'En la legislatura',
                'A medio plazo', 'En 5 años', 'Hasta 2030']
DEROGA = {
    'Derogar la Llei 12/2023': 'Ley 12/2023, por el derecho a la vivienda',
    'Reclamarem derogar el caràcter bàsic': 'Carácter básico de la normativa estatal de comercio y horarios',
}


def filas(doc, numero):
    piezas = [s for b in doc[numero - 1].get_text('dict')['blocks'] for linea in b.get('lines', [])
              for s in linea['spans'] if s['text'].strip() and s['origin'][1] < 780]
    grupos = []
    for s in sorted(piezas, key=lambda s: s['origin'][1]):
        if grupos and s['origin'][1] - grupos[-1][0] < 4:
            grupos[-1][1].append(s)
        else:
            grupos.append((s['origin'][1], [s]))
    for y, spans in grupos:
        spans.sort(key=lambda s: s['bbox'][0])
        texto, anterior = '', None
        for s in spans:
            if anterior and s['bbox'][0] - anterior['bbox'][2] > 1 and not texto.endswith(' ') \
                    and not s['text'].startswith(' '):
                texto += ' '
            texto += s['text']
            anterior = s
        yield {'pagina': numero, 'x': spans[0]['bbox'][0], 'y': y, 'texto': limpiar(texto)}


class Parrafos:
    def __init__(self):
        self.grupos: list[list[str]] = []
        self.ultimo = None

    def linea(self, fila, texto=None, nuevo=False):
        texto = fila['texto'] if texto is None else texto
        if self.ultimo is None:
            salto = False
        elif self.ultimo[0] == fila['pagina']:
            salto = fila['y'] - self.ultimo[1] > 19
        else:
            salto = self.grupos[-1][-1].rstrip().endswith(('.', ':'))
        if not self.grupos or nuevo or salto:
            self.grupos.append([])
        self.grupos[-1].append(texto)
        self.ultimo = (fila['pagina'], fila['y'])

    def texto(self):
        return '\n\n'.join(p for p in (unir(g) for g in self.grupos) if p)


def apartado(**datos):
    return {**datos, 'intro': Parrafos(), 'subapartados': []}


def en_mayusculas(texto):
    resto = texto.replace('PDeCAT', '')
    return any(c.isalpha() for c in resto) and resto == resto.upper()


def extraer(doc):
    presentacion = Parrafos()
    for fila in filas(doc, 4):
        numerado = re.match(r'^(\d{1,2})\)\s*', fila['texto'])
        if fila['texto'].startswith('1. EL NOSTRE'):
            continue
        presentacion.linea(fila, nuevo=bool(numerado))

    bloques, secciones, puntos = [], [], []
    pendientes = list(TITULOS)
    punto, texto_en, sub, titular, encabezado = None, None, None, None, None

    for numero in range(5, PAGINAS + 1):
        for fila in filas(doc, numero):
            texto, x = fila['texto'], fila['x']
            marca = re.match(r'^•\s*', texto)
            if not marca and en_mayusculas(texto) and x < 100:
                if pendientes and pendientes[0][0] == numero and pendientes[0][1] \
                        and texto.startswith(pendientes[0][1]):
                    _, _, nivel, titulo, categoria = pendientes.pop(0)
                    punto, encabezado = None, None
                    if nivel == 'b':
                        bloques.append(apartado(titulo=titulo, pagina=numero))
                        texto_en, sub = bloques[-1]['intro'], None
                        if pendientes[0][1] is None:
                            _, _, _, titulo, categoria = pendientes.pop(0)
                            nivel = 's'
                    if nivel == 's':
                        secciones.append(apartado(bloque=len(bloques), pagina=numero, titulo=titulo,
                                                  categoria=categoria))
                        texto_en, sub = secciones[-1]['intro'], None
                    elif nivel == 'a':
                        secciones[-1]['subapartados'].append({'titulo': titulo, 'intro': Parrafos()})
                        sub = len(secciones[-1]['subapartados']) - 1
                        texto_en = secciones[-1]['subapartados'][sub]['intro']
                else:
                    assert titular and titular[0] == numero and fila['y'] - titular[1] < 30, \
                        f'Página {numero}: título inesperado: {texto}'
                titular = (numero, fila['y'])
                continue

            if marca:
                cuerpo = texto[marca.end():]
                if encabezado is not None:
                    encabezado['cuerpo'].linea(fila, '– ' + cuerpo, nuevo=True)
                    punto = encabezado
                    continue
                punto = {'seccion': len(secciones) - 1, 'sub': sub, 'pagina': numero, 'x': x, 'cuerpo': Parrafos()}
                puntos.append(punto)
                punto['cuerpo'].linea(fila, cuerpo)
                continue
            if texto.startswith(ENCABEZADOS):
                encabezado = {'seccion': len(secciones) - 1, 'sub': sub, 'pagina': numero, 'x': -99,
                              'cuerpo': Parrafos()}
                puntos.append(encabezado)
                encabezado['cuerpo'].linea(fila)
                punto = encabezado
                continue
            if punto is not None and x >= 100:
                detalle = re.match(r'^(–|\d\.)\s+', texto)
                if detalle:
                    punto['cuerpo'].linea(fila, '– ' + texto[detalle.end():], nuevo=True)
                else:
                    punto['cuerpo'].linea(fila)
                continue
            if punto is not None and abs(x - punto['x']) < 3 and punto['cuerpo'].ultimo[0] == numero \
                    and fila['y'] - punto['cuerpo'].ultimo[1] < 17:
                punto['cuerpo'].linea(fila)
                continue
            if encabezado is not None and punto is encabezado and len(encabezado['cuerpo'].grupos) == 1:
                encabezado['cuerpo'].linea(fila)
                continue
            punto, encabezado = None, None
            texto_en.linea(fila)

    assert not pendientes, f'Títulos sin encontrar: {[p[1] for p in pendientes[:5]]}'
    return presentacion.texto(), bloques, secciones, puntos


def construir(pdf):
    doc = fitz.open(pdf)
    assert len(doc) == PAGINAS, f'Esperadas {PAGINAS} páginas, hay {len(doc)}'
    presentacion, bloques_raw, secciones_raw, puntos = extraer(doc)

    orden = Counter()
    secciones = []
    for s in secciones_raw:
        orden[s['bloque']] += 1
        secciones.append({
            'id': f"{s['bloque']}.{orden[s['bloque']]}", 'bloque': s['bloque'], 'titulo': s['titulo'],
            'tituloFrase': s['titulo'], 'intro': s['intro'].texto(), 'pagina': s['pagina'],
            'subapartados': [{'titulo': a['titulo'], 'intro': a['intro'].texto()} for a in s['subapartados']],
        })

    excepciones = {n: categoria for categoria, lista in EXCEPCIONES.items() for n in lista}
    assert len(excepciones) == sum(map(len, EXCEPCIONES.values())), 'Una propuesta tiene dos excepciones'
    medidas = []
    for n, p in enumerate(puntos, 1):
        completo = p['cuerpo'].texto()
        primero, *resto = completo.split('\n\n')
        titulo, sigue = titulo_y_texto(primero)
        titulo = titulo.rstrip(' .:')
        if len(titulo) > 125:
            titulo, texto = frase(titulo), completo
        else:
            texto = '\n\n'.join(([sigue] if sigue else []) + resto)
        seccion = secciones[p['seccion']]
        medidas.append({
            'n': n, 'bloque': seccion['bloque'], 'seccion': seccion['id'], 'subapartado': p['sub'],
            'pagina': p['pagina'], 'titulo': titulo, 'tituloFrase': titulo, 'texto': texto, 'oculta': False,
            'categoria': excepciones.get(n, secciones_raw[p['seccion']]['categoria']),
            'colectivos': coincidencias(completo, COLECTIVOS), 'palancas': coincidencias(completo, PALANCAS),
            'territorios': coincidencias(completo, TERRITORIOS), 'cifras': [], 'plazo': None, 'deroga': None,
            '_completo': completo,
        })
    assert TOTAL is None or len(medidas) == TOTAL, f'Esperadas {TOTAL} propuestas, hay {len(medidas)}'

    def buscar(prueba):
        halladas = [m for m in medidas if prueba in m['_completo']]
        assert len(halladas) == 1, f'«{prueba}» está en {len(halladas)} propuestas'
        return halladas[0]

    cifras, plazos = [], []
    for cifra in CIFRAS:
        m = buscar(cifra['contexto'])
        cita = frase_con(m['_completo'], cifra['contexto'])
        if cita not in m['cifras']:
            m['cifras'].append(cita)
        cifras.append({**cifra, 'medida': m['n']})
    for prueba in CIFRAS_MEDIDA:
        m = buscar(prueba)
        cita = frase_con(m['_completo'], prueba)
        if cita not in m['cifras']:
            m['cifras'].append(cita)
    for plazo in PLAZOS:
        m = buscar(plazo['prueba'])
        assert not m['plazo'], f"La propuesta {m['n']} tiene dos plazos"
        m['plazo'] = plazo['plazo']
        plazos.append({'plazo': plazo['plazo'], 'texto': plazo['texto'], 'medida': m['n']})
    for prueba, ley in DEROGA.items():
        m = buscar(prueba)
        assert 'derog' in m['_completo'].lower(), f"La propuesta {m['n']} no dice «derog»"
        m['deroga'] = ley
    for m in medidas:
        del m['_completo']

    return {
        'id': 'pdecat-espai-ciu', 'partido': 'Partit Demòcrata Europeu Català - Espai CiU',
        'siglas': 'PDeCAT-E-CiU', 'comunidad': 'Cataluña', 'color': '#0033a0', 'colorClaro': '#99add9',
        'vacio': False, 'programa': 'Programa electoral',
        'subtitulo': 'Programa electoral del PDeCAT - Espai CiU per a les eleccions generals de 2023',
        'elecciones': 'Elecciones generales · 23 de julio de 2023',
        'pdf': PDF_PUBLICO, 'fuentePdf': FUENTE, 'fuenteNoOficial': True, 'paginas': PAGINAS,
        'fechaPdf': '2023-07-11', 'unidadMedida': 'propuesta', 'unidadMedidas': 'propuestas',
        'observaciones': [
            'El PDF es una copia publicada por ElNacional.cat: la web del partido rechaza la descarga automática.',
            'El programa está en catalán y no numera sus propuestas: aquí cada punto «•» es una propuesta, numerada '
            'por su orden. Los guiones y los números que cuelgan de un punto son parte de la propuesta.',
            'La primera parte, «El nostre compromís a Madrid», resume el programa en diez ideas: está entera en la '
            'presentación y no se cuenta.',
            'El documento repite algunas propuestas en dos apartados (la protección jurídica de las personas mayores, '
            'la investigación industrial, el bono social): aquí se conservan las dos. El punto sobre las personas '
            'LGTBI acaba en «i dotar.»: la frase está incompleta en el original.',
            'La taxonomía común no tiene una categoría de deporte: va a Lengua, cultura y memoria.',
        ],
        'presentacion': {'titulo': 'El nostre compromís a Madrid', 'texto': presentacion},
        'cifras': cifras, 'plazos': plazos,
        'ordenPlazos': [p for p in ORDEN_PLAZOS if any(x['plazo'] == p for x in plazos)], 'verbos': [],
        'bloques': [{'id': i, 'titulo': b['titulo'], 'lema': '', 'cita': '', 'intro': b['intro'].texto(),
                     'pagina': b['pagina']} for i, b in enumerate(bloques_raw, 1)],
        'secciones': secciones, 'medidas': medidas,
    }


def main():
    args = sys.argv[1:]
    programa = construir(args[0])
    with open(args[1], 'w', encoding='utf-8', newline='\n') as salida:
        json.dump(programa, salida, ensure_ascii=False, indent=1)
        salida.write('\n')
    if '--depurar' in args:
        with open(args[args.index('--depurar') + 1], 'w', encoding='utf-8') as volcado:
            volcado.write(f"PRESENTACIÓN\n{programa['presentacion']['texto']}\n")
            for b in programa['bloques']:
                volcado.write(f"\n######## BLOQUE {b['id']} {b['titulo']}\n{b['intro']}\n")
                for s in (s for s in programa['secciones'] if s['bloque'] == b['id']):
                    volcado.write(f"\n==== {s['id']} {s['titulo']}\n{s['intro']}\n")
                    for i, a in enumerate(s['subapartados']):
                        volcado.write(f"  -- sub {i} {a['titulo']}: {a['intro']}\n")
                    for m in (m for m in programa['medidas'] if m['seccion'] == s['id']):
                        volcado.write(f"#{m['n']} p{m['pagina']} s{m['subapartado']} [{m['categoria']}] "
                                      f"{m['titulo']}\n{m['texto']}\n")
    print(f"{len(programa['medidas'])} propuestas, {len(programa['bloques'])} bloques, "
          f"{len(programa['secciones'])} apartados")


if __name__ == '__main__':
    main()
