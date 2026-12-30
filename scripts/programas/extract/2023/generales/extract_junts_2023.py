"""Extrae el programa de Junts per Catalunya para las generales del 23 de julio de 2023.

El PDF (148 páginas, Word, en catalán, tipografía SteradianRegular) no tiene marcadores:
- Pie «Janhihaprou.cat» en todas las páginas.
- Bloques y apartados: títulos de 13,8-17,8 pt al margen (x ≈ 72). Subapartados: títulos de 11,9-12 pt.
- Propuestas: puntos «●» o «•» (TimesNewRoman/Symbol) en x ≈ 90, con su texto en x ≈ 108. Los puntos «○» en
  x ≈ 126 son detalles de la propuesta; si cuelgan de un rótulo («Formació:») cada uno es una propuesta.
- El análisis y los agravios van en prosa al margen. El apartado 1.a (páginas 8-20) no tiene propuestas: solo su
  estrategia (páginas 9-11) entra en la presentación.
- Las líneas justificadas llegan partidas en varias piezas a la misma altura: se unen y se ordenan por su x.

Uso: python scripts/extract_junts_2023.py <pdf> <salida.json> [--depurar <volcado.txt>]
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

PAGINAS = 148
FUENTE = 'https://img.beteve.cat/wp-content/uploads/2023/07/programa-junts-per-catalunya-eleccions-generals-2023.pdf'
PDF_PUBLICO = '/programas/jxcat-per-catalunya-2023.pdf'

# Bloques: título y página en la que empiezan. El texto anterior a su primer apartado es su introducción.
BLOQUES = [
    ('Repressió político-judicial i regeneració democràtica', 21),
    ('Acció exterior', 27),
    ('Dèficit fiscal i de finançament', 33),
    ('Dèficit estructural d’inversions', 37),
    ('Dèficit d’infraestructures', 40),
    ('L’economia i l’ocupació al servei de Catalunya', 52),
    ('Drets i polítiques socials', 89),
    ('Drets i polítiques culturals i lingüístiques', 136),
    ('Drets i polítiques mediambientals i animals', 141),
]

# Apartados: (bloque, página, principio del título en el PDF, título, categoría base).
SECCIONES = [
    (1, 21, 'ACCIÓ POLÍTICA I DENÚNCIA', 'Acció política i denúncia', 'democracia'),
    (2, 27, 'Catalunya i la Unió Europea', 'Catalunya i la Unió Europea', 'exterior'),
    (2, 29, 'Catalunya i l’acció exterior', 'Catalunya i l’acció exterior', 'exterior'),
    (3, 33, 'i. Dèficit fiscal', 'Dèficit fiscal', 'territorio'),
    (3, 34, 'ii. Infrafinançament', 'Infrafinançament injust de Catalunya', 'territorio'),
    (3, 35, 'iii. La trampa', 'La trampa del FLA', 'territorio'),
    (4, 37, 'i. Incompliment', 'Incompliment d’execució d’inversions', 'territorio'),
    (4, 37, 'ii. Baix pes', 'Baix pes de la inversió de l’Estat a Catalunya', 'territorio'),
    (4, 39, 'iii. Impagament', 'Impagament de la disposició addicional 3a de l’Estatut', 'territorio'),
    (5, 41, 'Prioritzar la inversió', 'Prioritzar la inversió pública amb criteris de productivitat i eficiència social',
     'infraestructuras'),
    (5, 42, 'i. Aeroports', 'Aeroports', 'infraestructuras'),
    (5, 43, 'ii. Ferrocarrils', 'Ferrocarrils', 'infraestructuras'),
    (5, 45, 'iii. Ports', 'Ports', 'infraestructuras'),
    (5, 45, 'iv. Transport', 'Transport', 'infraestructuras'),
    (5, 46, 'v. Infraestructures hidràuliques', 'Infraestructures hidràuliques i d’abastament d’aigua',
     'infraestructuras'),
    (5, 47, 'vi. Xarxa viària', 'Xarxa viària', 'infraestructuras'),
    (5, 47, 'vii. Tecnologies', 'Tecnologies de la informació i de la comunicació', 'innovacion'),
    (6, 52, 'I. Política econòmica', 'Política econòmica', 'innovacion'),
    (6, 56, 'ii. Política fiscal', 'Política fiscal. Estimular l’economia, reduir les desigualtats', 'fiscalidad'),
    (6, 60, 'iii. Política financera', 'Política financera. Al costat de l’economia productiva', 'innovacion'),
    (6, 61, 'iv. Polítiques d’ocupació', 'Polítiques d’ocupació i treball autònom', 'empleo'),
    (6, 73, 'v. Polítiques sectorials', 'Polítiques sectorials', 'innovacion'),
    (6, 80, '5. Competitivitat', 'Competitivitat empresarial', 'innovacion'),
    (6, 83, '6. Defensa de la micro', 'Defensa de la micro, petita i mitjana empresa i dels emprenedors',
     'innovacion'),
    (6, 84, '7. Model energètic', 'Model energètic', 'energia'),
    (7, 90, 'i. Pobresa', 'Pobresa, inclusió social i treball digne', 'social'),
    (7, 91, 'ii. Suport a les famílies', 'Suport a les famílies amb nens', 'familia'),
    (7, 93, 'iii. Polítiques d’habitatge', 'Polítiques d’habitatge social', 'vivienda'),
    (7, 97, 'iv. Polítiques per als joves', 'Polítiques per als joves', 'social'),
    (7, 99, 'v. Pensions', 'Pensions', 'social'),
    (7, 102, 'vi. Gent gran', 'Gent gran i persones en situació de dependència', 'social'),
    (7, 104, 'vii. Persones amb discapacitat', 'Persones amb discapacitat', 'social'),
    (7, 105, 'viii. Cooperació', 'Cooperació amb la iniciativa social del tercer sector i el voluntariat', 'social'),
    (7, 107, 'ix. Cooperació al desenvolupament', 'Cooperació al desenvolupament', 'exterior'),
    (7, 107, 'x. Fluxos migratoris', 'Fluxos migratoris i acollida de refugiats', 'inmigracion'),
    (7, 108, 'xi. Salut', 'Salut', 'sanidad'),
    (7, 110, 'xii. Igualtat', 'Igualtat', 'social'),
    (7, 113, 'xiii. Ensenyament', 'Ensenyament', 'educacion'),
    (7, 118, 'xiv. Una administració', 'Una administració pública al servei del ciutadà', 'administracion'),
    (7, 120, 'xv. Una Administració de justícia', 'Una administració de justícia al servei del ciutadà', 'justicia'),
    (7, 128, 'xvi. Seguretat', 'Seguretat i defensa', 'seguridad'),
    (7, 133, 'xvii. Esport', 'Esport', 'identidad'),
    (8, 136, 'i. Cultura i llengua', 'Cultura i llengua', 'identidad'),
    (8, 139, 'ii. M', 'Mitjans de comunicació', 'identidad'),
    (9, 141, 'i. Natura', 'Natura, medi ambient i canvi climàtic', 'energia'),
    (9, 144, 'II. Benestar animal', 'Benestar animal', 'social'),
]

# Subapartados: (página, principio del título en el PDF).
SUBTITULOS = [
    (22, 'PRENDRE LA INICIATIVA'), (38, 'Augmentar la inversió efectiva'), (47, 'Infraestructures TIC'),
    (48, 'Serveis de telecomunicacions'), (48, 'Serveis de plataformes'), (49, 'Indústria TIC'),
    (50, 'Regulació de la Intel'), (51, 'Ciberseguretat'), (51, 'Societat digital'), (51, 'Administració digital'),
    (63, 'Polítiques per mantenir'), (63, 'Impuls al creixement'), (63, 'Millorar salaris'),
    (63, 'Augmentar la seguretat'), (64, 'Més recursos per a les polítiques'), (65, 'Millor formació'),
    (66, 'Reforçar la protecció'), (66, 'Implementar polítiques actives'), (66, 'Més ocupacions'),
    (68, 'Atenció als treballadors'), (68, 'Suport a l’emprenedoria i al'), (69, 'Revisió de l’Estatut'),
    (70, 'Apropar la càrrega'), (70, 'Actualitzar la normativa que regula'), (71, 'Suport a l’emprenedoria, a'),
    (72, 'Salut en el treball'), (72, 'Mutualitats laborals'), (72, 'Un mercat de treball'), (74, '1. Agricultura'),
    (77, '2. Comerç'), (78, '3. Indústria'), (80, '4. Turisme'), (84, 'Polítiques d’estalvi'),
    (85, 'Augmentar l’ús'), (86, 'Potenciar una mobilitat'), (86, 'Democratització'), (87, 'Decisió sobre'),
    (88, 'Mix elèctric'), (88, 'Subhasta'), (110, 'Igualtat de gènere'), (112, 'Igualtat amb el col'),
    (113, 'Defensem el model'), (115, 'Els reptes del sistema'), (118, 'ADMINISTRACIONS LOCALS'),
    (120, 'GOVERN OBERT'), (121, '1. EL FINANÇAMENT'), (122, '2. EL CATALÀ'), (123, '3. LA DEFENSA'),
    (124, '4. JUSTÍCIA EFICIENT'), (126, '5. PROPOSTES'), (127, '6. ÀMBIT'), (127, '7. MEMÒRIA'),
    (127, '8. ALTRES'), (127, 'SECRETARIS I INTERVENTORS'), (129, 'Àrea de Policia'), (130, 'Actuacions'),
    (130, 'Trànsit i seguretat'), (131, 'Emergències, protecció'), (131, 'Ciberseguretat'), (132, 'Defensa'),
    (132, 'Addicionalment promourem'), (137, 'Llengua.'), (138, 'Patrimoni'), (138, 'Equipaments'),
    (138, 'Legislació'), (139, 'Creadors'),
]

# Puntos que no proponen nada (datos, balance o entradilla de una lista): van como texto del apartado.
NO_PROPUESTAS = (
    'L’any 2021 Catalunya va rebre només', 'Les últimes dades publicades', 'La política fiscal que avui ens imposa',
    'El model centralitzat aeroportuari espanyol', 'El Prat aporta', 'Davant d’aquest fet llargament',
    'Entre els aspectes a endegar', 'Durant aquesta última legislatura hem vetllat',
    'Addicionalment, hi ha diverses mesures', 'Les competències son concurrents',
)

# Excepciones a la categoría del apartado, por número de propuesta (leídas una a una; «(252, 265)» es un rango).
# La taxonomía no tiene protección animal ni deporte: los animales van a la categoría más cercana y el deporte a
# «identidad». Los traspasos de competencias y la financiación territorial van a «territorio».
EXCEPCIONES = {
    'identidad': [6, 12, 101, 522, 523, 543, 637],
    'justicia': [5, 10, 13, 114, 323, 325, 486, 627],
    'democracia': [39, 119, 415],
    'innovacion': [60, 302, 607, 644],
    'seguridad': [116, 485],
    'administracion': [122, 123, 124, 251, 303, 334, 460, 541, 544],
    'educacion': [131, 405, 406, 407],
    'social': [177, 200, 402],
    'fiscalidad': [226, 228, 229, 232, 282, 283, 287, 310, 315, 317, 330, 378, 459, 461, 464, 581, 611, 612, 628],
    'territorio': [249, 250, 279, 299, 300, 458],
    'rural': [(252, 265), 267, 268, 269, (270, 278), 633, 635, 638, 641, 642, 643],
    'emergencias': [266, (561, 565)],
    'infraestructuras': [301, 345, (557, 560), 616, 620],
    'inmigracion': [307],
    'empleo': [333, 365, (409, 412), 446, 450, 451, 452, 454, 629],
    'vivienda': [408],
    'energia': [403, 404, 632],
    'sanidad': [413, 414],
    'familia': [490, 493, 494, 495],
    'defensa': [(568, 572)],
}

ENTRADILLAS = ('Dotar de suficients recursos els ajuntaments',
               'Derogar la Llei de Reforma i Sostenibilitat de l’Administració Local (LRSAL)')

# Cifras (solo compromisos), plazos y derogaciones. La propuesta se busca por un texto que solo ella tiene.
CIFRAS = [
    {'valor': '15 %', 'unidad': 'tope', 'texto': 'de la aportación del Estado en consorcios y fundaciones privadas, sobre todo de política exterior',
     'contexto': 'no pugui ser superior al 15%'},
    {'valor': '19 %', 'unidad': 'de la inversión', 'texto': 'del Estado en Cataluña, según el peso de su PIB',
     'contexto': '(al voltant del 19%), tal com estableix'},
    {'valor': '759 M€', 'unidad': 'de deuda', 'texto': 'del Estado con la Generalitat por la disposición adicional 3.ª del Estatuto (2008)',
     'contexto': 'el deute que manté amb la Generalitat de 759M€'},
    {'valor': '3.052 M€', 'unidad': 'de deuda', 'texto': 'por la misma disposición, de 2009 a 2013',
     'contexto': 'també el deute de 3.052 M€'},
    {'valor': '400 M€', 'unidad': 'al año', 'texto': 'que el Estado debería transferir para el transporte público',
     'contexto': 'uns 400M€/any'},
    {'valor': '3 %', 'unidad': 'del PIB en I+D', 'texto': 'como mínimo al final de la legislatura, con un alza del 10 % anual',
     'contexto': 'com a mínim, el 3% del PIB'},
    {'valor': '20 %', 'unidad': 'en Sociedades', 'texto': 'tipo nominal para las pymes, desde el 25 %',
     'contexto': 'ha de baixar del 25 % al 20 %'},
    {'valor': '8 %', 'unidad': 'de deducción', 'texto': 'en la cuota, al recuperar la deducción por inversiones ambientales',
     'contexto': 'deducció en la quota del 8 %'},
    {'valor': '1.319 €', 'unidad': 'de salario mínimo', 'texto': 'al mes como punto de partida de un salario mínimo catalán',
     'contexto': 'partir dels 1.319€/mes'},
    {'valor': '1 %', 'unidad': 'del PIB', 'texto': 'para políticas activas de empleo, gestionadas por la Generalitat',
     'contexto': '(1% del PIB)'},
    {'valor': '100 %', 'unidad': 'de bonificación', 'texto': 'de las cotizaciones en nuevos contratos en prácticas y de formación, dos años',
     'contexto': 'una bonificació del 100% de les cotitzacions socials'},
    {'valor': '50 %', 'unidad': 'de bonificación', 'texto': 'en las cotizaciones del autónomo por su primer trabajador, dos años',
     'contexto': 'una bonificació del 50%durant 2 anys'},
    {'valor': '75 %', 'unidad': 'de los fondos PAC', 'texto': 'del Plan de Desarrollo Rural de Cataluña 2014-2020, que el Estado debe volver a financiar',
     'contexto': 'tornar a finançar el 75%'},
    {'valor': '4 %', 'unidad': 'de IVA', 'texto': 'para todos los alimentos, desde el 10 %',
     'contexto': "Reduir l'IVA del 10% al 4%"},
    {'valor': '20 %', 'unidad': 'del presupuesto del ICEX', 'texto': 'transferido a ACCIÓ',
     'contexto': 'transferència del 20% del pressupost'},
    {'valor': '100 %', 'unidad': 'de la gestión', 'texto': 'de las prestaciones delegadas, financiada por el Estado',
     'contexto': 'transferir el 100% del finançament'},
    {'valor': '0,6 %', 'unidad': 'del PIB en vivienda', 'texto': 'fondos estatales a medio plazo, en la media europea',
     'contexto': 'del 0,6 % del PIB'},
    {'valor': '30 %', 'unidad': 'de los pisos vacíos', 'texto': 'de la SAREB en Cataluña, para la Generalitat y los ayuntamientos',
     'contexto': 'del 30% dels pisos buits'},
    {'valor': '75 %', 'unidad': 'de la base reguladora', 'texto': 'en las pensiones no contributivas de las rentas bajas',
     'contexto': 'fins al 75% per rendes baixes'},
    {'valor': '1 %', 'unidad': 'del IRPF', 'texto': 'para fines sociales y medioambientales, desde el 0,7 %',
     'contexto': 'passi del 0,7 a l’1 %'},
    {'valor': '0,7 %', 'unidad': 'del PIB', 'texto': 'para cooperación al desarrollo',
     'contexto': 'destinar el 0,7 % del PIB'},
    {'valor': '50 %', 'unidad': 'de bonificación', 'texto': 'en las cuotas de las empresas con trabajadores en guarda legal',
     'contexto': 'bonificacions del 50 %'},
    {'valor': '0,60 %', 'unidad': 'del PIB en universidades', 'texto': 'en cinco años, desde el 0,40 %',
     'contexto': 'fins al 0,60% del PIB'},
    {'valor': '100 %', 'unidad': 'del IVA', 'texto': 'de la investigación, devuelto',
     'contexto': 'Retornar el 100% de l’IVA'},
    {'valor': '4 %', 'unidad': 'de IVA', 'texto': 'explícito para los derechos de propiedad intelectual',
     'contexto': "Fer explícit l'IVA del 4%"},
]
PLAZOS = [
    {'plazo': 'De inmediato', 'texto': 'Pagar la deuda de 759 M€ con la Generalitat',
     'prueba': 'L’Estat ha de pagar immediatament el deute'},
    {'plazo': 'De inmediato', 'texto': 'Regular el trabajo autónomo a tiempo parcial',
     'prueba': 'Urgeix reglamentar de forma immediata'},
    {'plazo': 'De inmediato', 'texto': 'Aprobar la regulación de las comunidades energéticas',
     'prueba': 'Aprovar immediatament la regulació sobre comunitats'},
    {'plazo': 'De inmediato', 'texto': 'Derogar la «ley mordaza»',
     'prueba': 'En el futur immediat, cal fer-ho'},
    {'plazo': 'Con urgencia', 'texto': 'Traspasar los equipamientos del cuartel del Bruc',
     'prueba': 'El traspàs urgent dels equipaments'},
    {'plazo': 'A corto plazo', 'texto': 'Aumentar los recursos transferidos para vivienda',
     'prueba': 'A curt termini, augmentar la capacitat'},
    {'plazo': 'En la legislatura', 'texto': 'Eliminar los déficits anuales de la Seguridad Social',
     'prueba': 'en la propera legislatura urgeix eliminar'},
    {'plazo': 'Al final de la legislatura', 'texto': 'Dedicar a la I+D al menos el 3 % del PIB',
     'prueba': 'al final de la legislatura; i, segon'},
    {'plazo': 'A medio plazo', 'texto': 'Situar los fondos estatales de vivienda en la media europea',
     'prueba': 'A mitjà termini, augmentar progressivament'},
    {'plazo': 'En 5 años', 'texto': 'Invertir en universidades el 0,60 % del PIB',
     'prueba': 'fins al 0,60% del PIB en cinc anys'},
]
ORDEN_PLAZOS = ['De inmediato', 'Con urgencia', 'A corto plazo', 'En la legislatura', 'Al final de la legislatura',
                'A medio plazo', 'En 5 años']
DEROGA = {
    'Cal tornar a plantejar la derogació d’aquest article':
        'Artículo 384 bis de la Ley de Enjuiciamiento Criminal',
    'Derogació de la inelegibilitat sobrevinguda':
        'Inelegibilidad sobrevenida de representantes electos (artículo 6 de la LOREG)',
    'derogació del Real Decret que fixa els cabals mínims':
        'Real decreto de caudales mínimos en la desembocadura del Ebro',
    'Derogar la llei d’unitat de mercat':
        'Ley de unidad de mercado',
    'Derogar la part que no ha estat declarada inconstitucional':
        'Ley 20/2013 de garantía de la unidad de mercado (parte no anulada)',
    'derogant les disposicions de la LRSAL':
        'Disposiciones de la LRSAL sobre competencias en servicios sociales',
    'Cal derogar la llei 43/2015':
        'Leyes 43/2015 del Tercer Sector de Acción Social y 45/2015 del Voluntariado',
    'derogant la Disposició Addicional 10ª':
        'Disposición adicional 10.ª de la Ley Orgánica 4/2000 (devoluciones en caliente)',
    'Derogar la Llei de Reforma i Sostenibilitat':
        'Ley de racionalización y sostenibilidad de la Administración local (LRSAL)',
    'El PSOE es va comprometre a derogar-la':
        'Ley de seguridad ciudadana («ley mordaza»)',
    'Derogar la prohibició estatal de mancomunar':
        'Prohibición estatal de mancomunar el servicio de Policía Local',
    'derogació de les modificacions normatives que han reduït':
        'Cambios normativos que redujeron las competencias de la Generalitat en medio ambiente',
    'derogació de la declaració de la tauromàquia':
        'Declaración de la tauromaquia como patrimonio cultural',
}


def filas(doc, numero):
    """Las líneas de una página: piezas a la misma altura, ordenadas por su x."""
    piezas = [s for b in doc[numero - 1].get_text('dict')['blocks'] for linea in b.get('lines', [])
              for s in linea['spans'] if s['text'].strip() and not s['text'].startswith('Janhihaprou')]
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
        # Algunas tildes están dos veces: la letra acentuada y el acento combinado.
        texto = re.sub('(?<=[àèéíòóú])[̀́]', '', limpiar(texto))
        tam = max(spans, key=lambda s: len(s['text'].strip()))['size']
        yield {'pagina': numero, 'x': spans[0]['bbox'][0], 'y': y, 'tam': tam, 'texto': texto}


class Parrafos:
    def __init__(self):
        self.grupos: list[list[str]] = []
        self.ultimo = None

    def linea(self, fila, texto=None, nuevo=False):
        texto = fila['texto'] if texto is None else texto
        salto = self.ultimo is not None and self.ultimo[0] == fila['pagina'] and fila['y'] - self.ultimo[1] > 24
        if not self.grupos or nuevo or salto:
            self.grupos.append([])
        self.grupos[-1].append(texto)
        self.ultimo = (fila['pagina'], fila['y'])

    def texto(self):
        return '\n\n'.join(p for p in (unir(g) for g in self.grupos) if p and p != '–')


def nuevo_apartado(**datos):
    return {**datos, 'intro': Parrafos(), 'subapartados': []}


def extraer(doc):
    presentacion = Parrafos()
    bloques = [nuevo_apartado(titulo=t, pagina=p) for t, p in BLOQUES]
    secciones, puntos = [], []
    pendientes_s, pendientes_t = list(SECCIONES), list(SUBTITULOS)
    bloque, seccion, punto, texto_en = 0, None, None, None
    estrategia, titulando = False, False

    for numero in range(4, PAGINAS + 1):
        for fila in filas(doc, numero):
            texto, x, tam = fila['texto'], fila['x'], fila['tam']
            marca = re.match(r'^([●•○·])\s*', texto) or (numero in (4, 5, 6, 7, 40) and re.match(r'^(-)\s+', texto))
            if numero < 12:
                # La presentación es la introducción (páginas 4-7) y la estrategia (de la 9 a la 11).
                estrategia = estrategia or texto.startswith('ESTRATÈGIA GENERAL')
                if numero == 11 and texto.startswith('ii. Diferents'):
                    estrategia, bloque = False, -1
                if bloque == -1 or not (numero < 8 or estrategia):
                    continue
                if marca:
                    presentacion.linea(fila, '– ' + texto[marca.end():], nuevo=True)
                    titulando = False
                    continue
                titulo = tam > 13 or texto.startswith('ESTRATÈGIA')
                presentacion.linea(fila, nuevo=titulo != titulando)
                titulando = titulo
                if texto.startswith('ESTRATÈGIA'):
                    titulando, presentacion.ultimo = False, (numero, -100)
                continue
            if numero < BLOQUES[0][1]:
                continue
            titular = tam >= 13.5 and x < 95 and not marca

            if pendientes_s and pendientes_s[0][1] == numero and texto.startswith(pendientes_s[0][2]):
                b, pagina, _, titulo, categoria = pendientes_s.pop(0)
                bloque = b
                seccion = nuevo_apartado(bloque=b, pagina=pagina, titulo=titulo, categoria=categoria)
                secciones.append(seccion)
                punto, texto_en = None, seccion['intro']
                continue
            if pendientes_t and pendientes_t[0][0] == numero and texto.startswith(pendientes_t[0][1]):
                pendientes_t.pop(0)
                sub = {'titulo': texto.rstrip(' .:'), 'intro': Parrafos(), 'y': fila['y'], 'pagina': numero,
                       'orden': (numero, fila['y'])}
                seccion['subapartados'].append(sub)
                punto, texto_en = None, sub['intro']
                continue
            if titular:
                empieza = next((i for i, (_, p) in enumerate(BLOQUES, 1) if p == numero and i > bloque), None)
                if empieza:
                    bloque, seccion = empieza, None
                    punto, texto_en = None, bloques[bloque - 1]['intro']
                # Líneas siguientes de un título: la parte, el bloque o un apartado.
                continue
            sub = seccion['subapartados'][-1] if seccion and seccion['subapartados'] else None
            if sub and sub.get('pagina') == numero and 0 < fila['y'] - sub['y'] < 22 and len(texto) < 75 and not marca \
                    and not texto.endswith('.') and (not texto.endswith(':') or texto[0].islower()) and not sub['intro'].grupos and punto is None:
                sub['titulo'] += ' ' + texto.rstrip(' .:')
                sub['y'] = fila['y']
                continue

            if marca:
                simbolo, cuerpo = marca.group(1), texto[marca.end():]
                if simbolo == '-':
                    texto_en.linea(fila, '– ' + cuerpo, nuevo=True)
                    punto = None
                    continue
                if simbolo in '●•' or punto is None:
                    assert seccion, f'Página {numero}: punto sin apartado: {texto}'
                    punto = {'seccion': len(secciones) - 1, 'sub': len(seccion['subapartados']) - 1,
                             'pagina': numero, 'orden': (numero, fila['y']), 'simbolo': simbolo, 'cuerpo': Parrafos(), 'hijos': []}
                    puntos.append(punto)
                    punto['cuerpo'].linea(fila, cuerpo)
                else:
                    hijo = {'pagina': numero, 'cuerpo': Parrafos()}
                    hijo['cuerpo'].linea(fila, '– ' + cuerpo, nuevo=True)
                    punto['hijos'].append(hijo)
                continue

            letra = numero == 112 and x > 150 and re.match(r'^[ab]\. ', texto)
            if punto is not None and x >= 85:
                destino = punto['hijos'][-1]['cuerpo'] if punto['hijos'] else punto['cuerpo']
                if letra or texto.startswith('■'):
                    destino.linea(fila, '– ' + texto.lstrip('■ '), nuevo=True)
                else:
                    destino.linea(fila)
                continue
            if numero == 112 and punto is None and puntos and (letra or x > 150):
                destino = puntos[-1]['cuerpo']
                destino.linea(fila, '– ' + texto if letra else texto, nuevo=bool(letra))
                continue
            if numero == 112 and puntos and puntos[-1]['cuerpo'].grupos[0][0].startswith('Proposició de Llei') \
                    and seccion['subapartados'][-1]['titulo'].startswith('Igualtat de gènere'):
                puntos[-1]['cuerpo'].linea(fila, nuevo=punto is not None)
                punto = None
                continue
            punto = None
            texto_en.linea(fila)

    assert not pendientes_s, f'Apartados sin encontrar: {[s[2] for s in pendientes_s]}'
    assert not pendientes_t, f'Subapartados sin encontrar: {pendientes_t[:5]}'
    return presentacion.texto(), bloques, secciones, puntos


def propuestas(secciones, puntos):
    """Aparta los puntos que no proponen y separa los que cuelgan de un rótulo."""
    salida = []
    for punto in puntos:
        seccion = secciones[punto['seccion']]
        propio = punto['cuerpo'].texto()
        hijos = [h['cuerpo'].texto() for h in punto['hijos']]
        rotulo = hijos and propio.endswith(':') and len(propio) < 90
        if propio.startswith(NO_PROPUESTAS):
            if hijos:
                for hijo, texto in zip(punto['hijos'], hijos):
                    salida.append({**punto, 'pagina': hijo['pagina'], 'texto': texto[2:]})
            else:
                destino = seccion['subapartados'][punto['sub']]['intro'] if punto['sub'] >= 0 else seccion['intro']
                destino.grupos.append([propio if propio.endswith(':') else '– ' + propio])
        elif rotulo:
            seccion['subapartados'].append({'titulo': propio.rstrip(' :'), 'intro': Parrafos(),
                                            'orden': punto['orden']})
            for hijo, texto in zip(punto['hijos'], hijos):
                salida.append({**punto, 'sub': len(seccion['subapartados']) - 1, 'pagina': hijo['pagina'],
                               'texto': texto[2:]})
        else:
            salida.append({**punto, 'texto': '\n\n'.join([propio, *hijos])})
    return salida


def construir(pdf):
    doc = fitz.open(pdf)
    assert len(doc) == PAGINAS, f'Esperadas {PAGINAS} páginas, hay {len(doc)}'
    presentacion, bloques_raw, secciones_raw, puntos = extraer(doc)
    puntos = propuestas(secciones_raw, puntos)
    # Los subapartados, en el orden del documento y sin los que quedan vacíos.
    for i, s in enumerate(secciones_raw):
        propios = [p for p in puntos if p['seccion'] == i]
        usados = [(n, a) for n, a in enumerate(s['subapartados'])
                  if a['intro'].grupos or any(p['sub'] == n for p in propios)]
        usados.sort(key=lambda par: par[1]['orden'])
        nuevo = {n: k for k, (n, _) in enumerate(usados)}
        for p in propios:
            p['sub'] = nuevo.get(p['sub'], -1)
        s['subapartados'] = [a for _, a in usados]

    orden = Counter()
    secciones = []
    for s in secciones_raw:
        orden[s['bloque']] += 1
        secciones.append({
            'id': f"{s['bloque']}.{orden[s['bloque']]}", 'bloque': s['bloque'], 'titulo': s['titulo'],
            'tituloFrase': frase(s['titulo']), 'intro': s['intro'].texto(), 'pagina': s['pagina'],
            'subapartados': [{'titulo': a['titulo'], 'intro': a['intro'].texto()} for a in s['subapartados']],
        })

    excepciones = {n: categoria for categoria, lista in EXCEPCIONES.items() for item in lista
                   for n in (range(item[0], item[1] + 1) if isinstance(item, tuple) else [item])}
    medidas = []
    for n, p in enumerate(puntos, 1):
        completo = p['texto']
        for entradilla in ENTRADILLAS:
            if completo.startswith(entradilla + ' '):
                completo = entradilla + '.' + completo[len(entradilla):]
        primero, *resto = completo.split('\n\n')
        titulo, sigue = titulo_y_texto(primero)
        texto = '\n\n'.join(([sigue] if sigue else []) + resto)
        seccion = secciones[p['seccion']]
        categoria = excepciones.get(n, secciones_raw[p['seccion']]['categoria'])
        medidas.append({
            'n': n, 'bloque': seccion['bloque'], 'seccion': seccion['id'], 'pagina': p['pagina'],
            'subapartado': p['sub'] if p['sub'] >= 0 else None, 'titulo': titulo, 'tituloFrase': frase(titulo),
            'texto': texto, 'oculta': False, 'categoria': categoria,
            'colectivos': coincidencias(completo, COLECTIVOS), 'palancas': coincidencias(completo, PALANCAS),
            'territorios': coincidencias(completo, TERRITORIOS), 'cifras': [], 'plazo': None, 'deroga': None,
        })

    def cuerpo(m):
        return f"{m['titulo']} {m['texto']}"

    def buscar(prueba):
        halladas = [m for m in medidas if prueba in cuerpo(m)]
        assert len(halladas) == 1, f'«{prueba}» está en {len(halladas)} propuestas'
        return halladas[0]

    cifras, plazos = [], []
    for cifra in CIFRAS:
        m = buscar(cifra['contexto'])
        cita = frase_con(cuerpo(m), cifra['contexto'])
        if cita not in m['cifras']:
            m['cifras'].append(cita)
        cifras.append({**cifra, 'medida': m['n']})
    for plazo in PLAZOS:
        m = buscar(plazo['prueba'])
        m['plazo'] = plazo['plazo']
        plazos.append({'plazo': plazo['plazo'], 'texto': plazo['texto'], 'medida': m['n']})
    for prueba, ley in DEROGA.items():
        m = buscar(prueba)
        assert re.search('derog', cuerpo(m), re.I), f"La propuesta {m['n']} no dice «derog»"
        m['deroga'] = ley

    return {
        'id': 'jxcat', 'partido': 'Junts per Catalunya', 'siglas': 'JxCat', 'comunidad': 'Cataluña',
        'color': '#1f7a8c', 'colorClaro': '#9ac3cb', 'vacio': False,
        'programa': 'Ja n’hi ha prou',
        'subtitulo': 'Programa electoral de Junts per Catalunya per a les eleccions generals de 2023',
        'elecciones': 'Elecciones generales · 23 de julio de 2023',
        'pdf': PDF_PUBLICO, 'fuentePdf': FUENTE, 'fuenteNoOficial': True, 'paginas': PAGINAS,
        'fechaPdf': '2023-07-07', 'unidadMedida': 'propuesta', 'unidadMedidas': 'propuestas',
        'observaciones': [
            'El PDF es una copia publicada por betevé, el medio público de Barcelona: la web de Junts rechaza la '
            'descarga automática.',
            'El programa está en catalán y no numera sus propuestas: aquí cada punto de lista es una propuesta, '
            'numerada por su orden. Los puntos secundarios son parte de la propuesta de la que cuelgan; si cuelgan '
            'de un rótulo («Formació:»), cada uno es una propuesta.',
            'El análisis en prosa va en las introducciones. El apartado «Perquè ja n’hi ha prou» (páginas 8-20: '
            'vulneración de derechos, memorial de agravios y pérdida de autogobierno) no tiene propuestas: aquí solo '
            'está su estrategia, en la presentación. El resto se lee en el PDF.',
            'La taxonomía común no tiene una categoría de protección animal ni de deporte. Los animales van a la '
            'categoría más cercana y el deporte a Lengua, cultura y memoria.',
        ],
        'presentacion': {'titulo': 'Per Catalunya', 'texto': presentacion},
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
