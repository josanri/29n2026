"""Extrae el programa de Ciudadanos («La fuerza de la unión») para las europeas de 2014 (14 páginas).

Maquetación del PDF (documento escaneado sin capa de texto):
- Páginas 1–3: portada, perfiles de candidatos y lema.
- Página 4: presentación («La Unión Europea una necesidad»).
- Páginas 5–13: 6 bloques («I.» y «2.» a «6.») con 40 medidas numeradas en dos columnas.
- Página 14: contraportada.

Uso:
  uv run --no-project --with pymupdf --with rapidocr-onnxruntime --with numpy \\
    python scripts/programas/extract_cs_eu_2014.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import re
import numpy as np
from rapidocr_onnxruntime import RapidOCR
from prog_lib import ejecutar, limpiar, unir

TOTAL = 40
BLOQUE_RE = re.compile(r'^(I|[2-6])\.\s*(.+)$')
MEDIDA_RE = re.compile(r'^(\d{1,2})\.\s*(.+)$')

# Correcciones de palabras pegadas o caracteres corruptos específicos de OCR (reemplazo literal)
SPLITS_OCR = [
    ('I.Una', 'I. Una'),
    ('4.Ensenanza', '4. Enseñanza'),
    ("EnestaseleccioneseuropeasC'squierecomprometerse", "En estas elecciones europeas C's quiere comprometerse"),
    ('EnestaseleccioneseuropeasC', 'En estas elecciones europeas C'),
    ('squierecomprometerse', 's quiere comprometerse'),
    ('losespanoles', 'los españoles'),
    ('desandarel', 'desandar el'),
    ('caminorecorrido', 'camino recorrido'),
    ('orientaciones macroeconomicas,donde', 'orientaciones macroeconómicas, donde'),
    ('estimuloseconomicos', 'estímulos económicos'),
    ('Elproyectoeuropeoavanza', 'El proyecto europeo avanza'),
    ('deprecios', 'de precios'),
    ('politicaysocialmenteya', 'política y socialmente y a'),
    ('ellodedicara', 'ello dedicará'),
    ('tambiénestáahoraprevisto', 'también está ahora previsto'),
    ('enlosTratados', 'en los Tratados'),
    ('losTratados', 'los Tratados'),
    ('losEstados', 'los Estados'),
    (']:que', '): que'),
    ('):que', '): que'),
    ('UEy ', 'UE y '),
    ('de lante', 'delante'),
    ('sa larial', 'salarial'),
    ('pertenezcan a no', 'pertenezcan o no'),
    ('ni tan si quiera', 'ni siquiera'),
    ('α operar', 'a operar'),
    ('Comisarios"defienden"los', 'Comisarios "defienden" los'),
    ('de"intereses divergentes"entre', 'de "intereses divergentes" entre'),
    ('es"prisionera"del', 'es "prisionera" del'),
    ('Europa:"Los', 'Europa: "Los'),
    ('deberansiempreserinterpretados', 'deberán siempre ser interpretados'),
    ('acuerdoconlo', 'acuerdo con lo'),
    ('Comisiony', 'Comisión y'),
    ('ComisionParlamentaria', 'Comisión Parlamentaria'),
    ('actuacionesdela', 'actuaciones de la'),
    ('actuacionesde', 'actuaciones de'),
    ('reconversiondepuestosdetrabajoyformacion', 'reconversión de puestos de trabajo y formación'),
    ('elempleo', 'el empleo'),
    ('suficientespara', 'suficientes para'),
    ('financiación(', 'financiación ('),
    ('financiacion[a', 'financiación (a'),
    ('desarrollorural(', 'desarrollo rural ('),
    ('desarrollorural[actualmente', 'desarrollo rural (actualmente'),
    ('alrededordeuna', 'alrededor de una'),
    ('subvencionardirectamentea', 'subvencionar directamente a'),
    ('susproductoslyportanto', 'sus productos (y por tanto'),
    ('productoslyportanto', 'productos (y por tanto'),
    ('agricolaspara', 'agrícolas para'),
    ('deesamanera', 'de esa manera'),
    ('evitarsu', 'evitar su'),
    ('quehanidosurgiendocomolos', 'que han ido surgiendo como los'),
    ('efectosestrogenicos', 'efectos estrogénicos'),
    ('grupoyla', 'grupo y la'),
    ('UnionBancaria', 'Unión Bancaria'),
    ('harevelado', 'ha revelado'),
    ('sociales(', 'sociales ('),
    ('sociales[educacion,', 'sociales (educación,'),
    ('escolaroeldesempleojuvenilyelaccesodelos', 'escolar o el desempleo juvenil y el acceso de los'),
    ('desempleojuvenil', 'desempleo juvenil'),
    ('fracasoescolar', 'fracaso escolar'),
    ('objetivosdelalucha', 'objetivos de la lucha'),
    ('objetivosde', 'objetivos de'),
    ('lalucha', 'la lucha'),
    ('lapobreza', 'la pobreza'),
    ('EspecificamenteCiudadanosdefiende', 'Específicamente Ciudadanos defiende'),
    ('Igualmentevelaranpor', 'Igualmente velarán por'),
    ('publicoseficientesyeficaces', 'públicos eficientes y eficaces'),
    ('Estamosa favordeuna', 'Estamos a favor de una'),
    ('cuestionesdegenero', 'cuestiones de género'),
    ('apromoveruna', 'a promover una'),
    ('AgenciaEuropeadeDerechosHumanosensituaciones', 'Agencia Europea de Derechos Humanos en situaciones'),
    ('elpodersancionador', 'el poder sancionador'),
    ('devulneraciondederechos', 'de vulneración de derechos'),
    ('centrosdeproductividadoclusters', 'centros de productividad o clusters'),
    ('dondese', 'donde se'),
    ('apuestaporlasenergiasrenovables', 'apuesta por las energías renovables'),
    ('Somospartidariosdenopenalizarel', 'Somos partidarios de no penalizar el'),
    ('autoconsumoyde', 'autoconsumo y de'),
    ('talesbajolosprincipiosdelibrecompetenciaylaatenta', 'tales bajo los principios de libre competencia y la atenta'),
    ('publicoysostenibleambientalmente', 'público y sostenible ambientalmente'),
    ('constituyeelnucleodelaestrategiadedesarrollo', 'constituye el núcleo de la estrategia de desarrollo'),
    ('supresiondecuellosdebotellaenel', 'supresión de cuellos de botella en el'),
    ('sectorferroviario', 'sector ferroviario'),
    ('inteligentescontaran', 'inteligentes contarán'),
    ('conlainfraestructura', 'con la infraestructura'),
    ('urbanizacionintensiva', 'urbanización intensiva'),
    ('cumplimientodetodosestosderechoshabilitando', 'cumplimiento de todos estos derechos habilitando'),
    ('necesidadderendicionde', 'necesidad de rendición de'),
    ('deestablecer', 'de establecer'),
    ('derechosentretodoslos', 'derechos entre todos los'),
    ('intercambiosentre', 'intercambios entre'),
    ('estudiantesyprofesores', 'estudiantes y profesores'),
    ('introducciondeespeciesextinguidasenzonasdondesu', 'introducción de especies extinguidas en zonas donde su'),
    ('importacionesdeproductosprocedentesdepaisesdonde', 'importaciones de productos procedentes de países donde'),
    ('economicasyfiscales', 'económicas y fiscales'),
    ('nacionalesde', 'nacionales de'),
    ('construcciondeun', 'construcción de un'),
    ('esencialenla', 'esencial en la'),
    ('democratizarlosprocesos', 'democratizar los procesos'),
    ('lasresoluciones', 'las resoluciones'),
    ('aplicacionde', 'aplicación de'),
    ('descensode', 'descenso de'),
    ('favordeuna', 'favor de una'),
    ('comunque', 'común que'),
    ('contercerospaises', 'con terceros países'),
    ('unirtodoslosrecursos', 'unir todos los recursos'),
    ('AltaRepresentantedelaPoliticaExterior', 'Alta Representante de la Política Exterior'),
    ('votacionesporunanimidad', 'votaciones por unanimidad'),
    ('sueldosylas', 'sueldos y las'),
    ('crisisque', 'crisis que'),
    ('acordoenvotacionporelParlamentoeuropeoen', 'acordó en votación por el Parlamento europeo en'),
    ('enesencia', 'en esencia'),
    ('quepara', 'que para'),
    ('quelas', 'que las'),
    ('informacioninteligible', 'información inteligible'),
    ('ejerciciotransparente', 'ejercicio transparente'),
    ('poderfiscalizador', 'poder fiscalizador'),
    ('unamejora', 'una mejora'),
    ('ointervenir', 'o intervenir'),
    ('estudiartambién', 'estudiar también'),
    ('EuropeodeDerechos', 'Europeo de Derechos'),
    ('laAdhesional', 'la Adhesión al'),
    ('Enun ', 'En un '),
    ('Enlasgrandes', 'En las grandes'),
    ('endeudarseenel', 'endeudarse en el'),
    ('Europadebevelar', 'Europa debe velar'),
    ('talesbajolosprincipios', 'tales bajo los principios'),
    ('y laAtenta', 'y la atenta'),
    ('eldesempleo', 'el desempleo'),
    ('elaccesode', 'el acceso de'),
    ('delalucha', 'de la lucha'),
    ('Exteriory', 'Exterior y'),
    ('exteriory', 'exterior y'),
    ('socialy', 'social y'),
    ('educativoy', 'educativo y'),
    ('laUE', 'la UE'),
    ('delas', 'de las'),
    ('delos', 'de los'),
    ('dela', 'de la'),
    ('enla', 'en la'),
    ('enlas', 'en las'),
    ('enel', 'en el'),
    ('conla', 'con la'),
    ('conlos', 'con los'),
    ('conlas', 'con las'),
    ('conuna', 'con una'),
    ('porla', 'por la'),
    ('porlos', 'por los'),
    ('porlas', 'por las'),
    ('yde', 'y de'),
    ('yla', 'y la'),
    ('ylos', 'y los'),
    ('ylas', 'y las'),
    ('ytodas', 'y todas'),
    ('ytransparente', 'y transparente'),
    ('yjusticia', 'y justicia'),
]

# Reemplazos por palabra completa (\b...\b) para no alterar subcadenas
PALABRAS_OCR = {
    'Espana': 'España', 'espanol': 'español', 'espanoles': 'españoles',
    'ano': 'año', 'anos': 'años', 'Anos': 'Años',
    'anadido': 'añadido', 'anadirse': 'añadirse', 'anadir': 'añadir',
    'desempenar': 'desempeñar', 'campanas': 'campañas',
    'ninos': 'niños', 'ninas': 'niñas', 'pequenas': 'pequeñas', 'pequenos': 'pequeños',
    'Ensenanza': 'Enseñanza', 'ensenanza': 'enseñanza', 'ensenianza': 'enseñanza',
    'disenos': 'diseños', 'disenios': 'diseños', 'camaras': 'cámaras', 'educacion': 'educación',
    'inmigracion': 'inmigración', 'Inmigracion': 'Inmigración', 'jovenes': 'jóvenes', 'Jovenes': 'Jóvenes',
    'apoyard': 'apoyará', 'aseguraria': 'aseguraría', 'significaria': 'significaría',
    'quedaria': 'quedaría', 'contribuiria': 'contribuiría',
    'tambien': 'también', 'emple0': 'empleo', 'EoRl': 'EORI', 'LiMOSA': 'LIMOSA',
    'infnidad': 'infinidad', 'frme': 'firme', 'maáximo': 'máximo', 'C02': 'CO2',
    '20ll': '2011', 'IaUE': 'la UE', 'mus': 'más', 'mds': 'más', 'ademus': 'además',
    'estu': 'está', 'llegard': 'llegará', 'propondra': 'propondrá', 'instard': 'instará',
    'velard': 'velará', 'respaldard': 'respaldará', 'supondrd': 'supondrá', 'serd': 'será',
    'impulsard': 'impulsará', 'trabajara': 'trabajará', 'fortaleceria': 'fortalecería',
    'agilizaria': 'agilizaría', 'ocuparia': 'ocuparía', 'dia': 'día', 'dias': 'días',
    'paises': 'países', 'pais': 'país', 'simplifcaria': 'simplificaría',
    'Accion': 'Acción', 'Africa': 'África', 'Agricola': 'Agrícola', 'Asociacion': 'Asociación',
    'Comision': 'Comisión', 'Comun': 'Común', 'Concertacion': 'Concertación',
    'Contribucion': 'Contribución', 'Cooperacion': 'Cooperación', 'Coordinacion': 'Coordinación',
    'Creacion': 'Creación', 'Economica': 'Económica', 'Economico': 'Económico',
    'Educacion': 'Educación', 'Eurocamara': 'Eurocámara', 'Formacion': 'Formación',
    'Gestion': 'Gestión', 'Investigacion': 'Investigación', 'Politica': 'Política',
    'Todavia': 'Todavía', 'Union': 'Unión', 'academicos': 'académicos', 'accion': 'acción',
    'activacion': 'activación', 'actuacion': 'actuación', 'adaptacion': 'adaptación',
    'adhesion': 'adhesión', 'admision': 'admisión', 'adopcion': 'adopción',
    'agricola': 'agrícola', 'agricolas': 'agrícolas', 'ampliacion': 'ampliación',
    'analisis': 'análisis', 'antagonicas': 'antagónicas', 'aparicion': 'aparición',
    'aplicacion': 'aplicación', 'apoyara': 'apoyará', 'asi': 'así',
    'asignacion': 'asignación', 'atlantico': 'atlántico', 'aumentaria': 'aumentaría',
    'autentica': 'auténtica', 'autentico': 'auténtico', 'autonomos': 'autónomos',
    'ayudaria': 'ayudaría', 'basicos': 'básicos', 'caracteristicas': 'características',
    'cibernetica': 'cibernética', 'ciberneticos': 'cibernéticos', 'circulacion': 'circulación',
    'climatico': 'climático', 'climaticos': 'climáticos', 'cohesion': 'cohesión',
    'colaboracion': 'colaboración', 'compensacion': 'compensación', 'comun': 'común',
    'comunicacion': 'comunicación', 'concertacion': 'concertación', 'concesion': 'concesión',
    'conciliacion': 'conciliación', 'consolidacion': 'consolidación', 'constitucion': 'constitución',
    'constituira': 'constituirá', 'construccion': 'construcción', 'cooperacion': 'cooperación',
    'coordinacion': 'coordinación', 'correccion': 'corrección', 'corrupcion': 'corrupción',
    'creacion': 'creación', 'deberan': 'deberán', 'deberia': 'debería', 'deberian': 'deberían',
    'decia': 'decía', 'decision': 'decisión', 'democratica': 'democrática',
    'democratico': 'democrático', 'democraticos': 'democráticos', 'desafios': 'desafíos',
    'diferenciacion': 'diferenciación', 'dificiles': 'difíciles', 'diplomatico': 'diplomático',
    'direccion': 'dirección', 'discriminacion': 'discriminación', 'diversificacion': 'diversificación',
    'division': 'división', 'ecologica': 'ecológica', 'ecologico': 'ecológico',
    'economia': 'economía', 'economias': 'economías', 'economica': 'económica',
    'economicamente': 'económicamente', 'economicas': 'económicas', 'economico': 'económico',
    'economicos': 'económicos', 'elaboracion': 'elaboración', 'eleccion': 'elección',
    'electronico': 'electrónico', 'eliminacion': 'eliminación', 'energetica': 'energética',
    'energia': 'energía', 'energias': 'energías', 'envian': 'envían', 'erradicacion': 'erradicación',
    'especializacion': 'especialización', 'especifico': 'específico', 'especificos': 'específicos',
    'espiritu': 'espíritu', 'estimulos': 'estímulos', 'exclusion': 'exclusión',
    'exigira': 'exigirá', 'explotacion': 'explotación', 'extincion': 'extinción',
    'financiacion': 'financiación', 'formacion': 'formación', 'formulacion': 'formulación',
    'fosiles': 'fósiles', 'funcion': 'función', 'generacion': 'generación', 'genero': 'género',
    'geopolitica': 'geopolítica', 'gestion': 'gestión', 'globalizacion': 'globalización',
    'habia': 'había', 'hidricas': 'hídricas', 'hidrogeno': 'hidrógeno',
    'homologacion': 'homologación', 'ilusion': 'ilusión', 'implantacion': 'implantación',
    'implicacion': 'implicación', 'inaccion': 'inacción', 'informacion': 'información',
    'innovacion': 'innovación', 'integracion': 'integración', 'interes': 'interés',
    'introduccion': 'introducción', 'inversion': 'inversión', 'investigacion': 'investigación',
    'juridica': 'jurídica', 'legislacion': 'legislación', 'linguistica': 'lingüística',
    'linguisticos': 'lingüísticos', 'logistica': 'logística', 'macroeconomicas': 'macroeconómicas',
    'maritimo': 'marítimo', 'mayoria': 'mayoría', 'mediterraneo': 'mediterráneo',
    'mencion': 'mención', 'mercaderias': 'mercaderías', 'mercancias': 'mercancías',
    'migracion': 'migración', 'minimo': 'mínimo', 'mision': 'misión',
    'modificacion': 'modificación', 'mundializacion': 'mundialización', 'mutilacion': 'mutilación',
    'mutualizacion': 'mutualización', 'ningun': 'ningún', 'nucleo': 'núcleo',
    'numero': 'número', 'pacifica': 'pacífica', 'paraisos': 'paraísos',
    'participacion': 'participación', 'pasaran': 'pasarán', 'permitiria': 'permitiría',
    'poblacion': 'población', 'politica': 'política', 'politicas': 'políticas',
    'politico': 'político', 'politicos': 'políticos', 'posicion': 'posición',
    'practica': 'práctica', 'practicas': 'prácticas', 'preservacion': 'preservación',
    'produccion': 'producción', 'profundizacion': 'profundización',
    'promocion': 'promoción', 'promovera': 'promoverá', 'proteccion': 'protección',
    'proyeccion': 'proyección', 'publica': 'pública', 'publicacion': 'publicación',
    'publicas': 'públicas', 'publicos': 'públicos', 'recepcion': 'recepción',
    'reconversion': 'reconversión', 'reduccion': 'reducción', 'reduciria': 'reduciría',
    'reforzara': 'reforzará', 'reintroduccion': 'reintroducción', 'relacion': 'relación',
    'religion': 'religión', 'reposicion': 'reposición', 'reunen': 'reúnen',
    'revitalizacion': 'revitalización', 'seguira': 'seguirá', 'separacion': 'separación',
    'simplificacion': 'simplificación', 'situacion': 'situación', 'soberania': 'soberanía',
    'solucion': 'solución', 'supervision': 'supervisión', 'supondria': 'supondría',
    'tecnologicos': 'tecnológicos', 'todavia': 'todavía', 'trabajara': 'trabajará',
    'trafico': 'tráfico', 'trataria': 'trataría', 'unica': 'única', 'unicamente': 'únicamente',
    'unico': 'único', 'union': 'unión', 'urbanistica': 'urbanística', 'urbanistico': 'urbanístico',
    'vehiculo': 'vehículo', 'vehiculos': 'vehículos', 'velaran': 'velarán', 'verian': 'verían',
    'vias': 'vías', 'vocacion': 'vocación',
    'aun': 'aún', 'India': 'India', 'garantia': 'garantía', 'seria': 'sería', 'podria': 'podría',
    'estaria': 'estaría', 'asimetria': 'asimetría', 'categoria': 'categoría',
    'Turquia': 'Turquía', 'autonomia': 'autonomía', 'via': 'vía', 'ecologica': 'ecológica',
}
PALABRAS_RE = re.compile(r'\b(' + '|'.join(re.escape(k) for k in PALABRAS_OCR) + r')\b')

# Líneas sueltas omitidas por el detector de bloques OCR (verificadas en las imágenes de alta resolución)
LINEAS_FALTANTES = {
    5: [(0, 1534.0, 96.9, 'a políticos "amortizados" o a jóvenes para que obtengan')],
    7: [(1, 2178.0, 1077.5, 'más autonomía e independencia al organismo encargado')],
    8: [(1, 2402.0, 1077.5, 'aditivos y nuevos envases se hace necesario un control de')],
    9: [(1, 1815.0, 1077.5, 'reglamentación europea que defina un marco jurídico para')],
    11: [(0, 1605.0, 98.4, 'formación profesional. Es necesario potenciar y crear')],
    12: [
        (0, 2555.0, 96.9, 'Fomentaremos la cooperación entre Estados Miembros'),
        (1, 1562.0, 1077.5, 'mejora eficiencia energética, y 20% energía procedente de'),
    ],
}


def limpiar_ocr(texto):
    t = texto.replace('[', '(').replace(']', ')')
    for mal, bien in SPLITS_OCR:
        t = t.replace(mal, bien)
    t = t.replace('medianas 0 pequenas', 'medianas o pequeñas')
    t = t.replace('países O', 'países o').replace('paises O', 'países o')
    t = t.replace('los O a los 6', 'los 0 a los 6')
    t = PALABRAS_RE.sub(lambda m: PALABRAS_OCR[m.group(0)], t)
    # Casos contextuales de «mas» / «esta» / «seria»
    t = re.sub(r'\b([Mm])as\b', lambda m: 'Más' if m.group(1) == 'M' else 'más', t)
    t = re.sub(r'\besta haciendo\b', 'está haciendo', t)
    t = re.sub(r'\besta sufriendo\b', 'está sufriendo', t)
    t = re.sub(r'\bse esta\b', 'se está', t)
    t = re.sub(r'\blo que esta\b', 'lo que está', t)
    t = re.sub(r'\besta comprometido\b', 'está comprometido', t)
    t = re.sub(r'\besto comprometido\b', 'está comprometido', t)
    t = re.sub(r'\bse estan\b', 'se están', t)
    t = re.sub(r'\bestan surgiendo\b', 'están surgiendo', t)
    t = re.sub(r'\bestan ligadas\b', 'están ligadas', t)
    t = re.sub(r'\bpara mejorar su\b', 'para mejorar su', t)
    t = t.replace('aun sufrimos', 'aún sufrimos').replace('aún no', 'aún no')
    t = t.replace('los años', 'los años').replace('30 años', '30 años').replace('40 años', '40 años')
    t = t.replace('el año', 'el año').replace('siete años', 'siete años').replace('algunos años', 'algunos años')
    t = t.replace('cincuenta años', 'cincuenta años')
    t = re.sub(r'([a-záéíóúñ]),([A-Za-záéíóúñÁÉÍÓÚÑ])', r'\1, \2', t)
    t = re.sub(r'([a-záéíóúñ])\.([A-ZÁÉÍÓÚÑ][a-záéíóúñ])', r'\1. \2', t)
    t = re.sub(r'([a-záéíóúñ])\(([a-záéíóúñ])', r'\1 (\2', t)
    t = t.replace('· ', '— ')
    return limpiar(t)


def ocr_paginas(doc, pag_ini, pag_fin):
    ocr = RapidOCR()
    paginas = {}
    for pno in range(pag_ini, pag_fin + 1):
        pix = doc[pno - 1].get_pixmap(dpi=250)
        img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
        if pix.n == 4:
            img = img[:, :, :3]
        res, _ = ocr(img)
        items = []
        if res:
            for box, text, _score in res:
                x0 = min(p[0] for p in box)
                y0 = min(p[1] for p in box)
                items.append((0 if x0 < 900 else 1, y0, x0, text.strip()))
        items.extend(LINEAS_FALTANTES.get(pno, []))
        items.sort(key=lambda r: (r[0], r[1]))
        paginas[pno] = items
    return paginas


def presentacion(doc):
    pags = ocr_paginas(doc, 4, 4)
    piezas = []
    for _, _, _, t in pags[4]:
        if t in ('La Union Europea', 'una necesidad'):
            continue
        piezas.append(limpiar_ocr(t))
    return limpiar_ocr(unir(piezas))


def parse(doc):
    pags = ocr_paginas(doc, 5, 13)
    apartados, puntos = [], []
    actual_bloque = None
    actual_medida = None

    cuenta_en_bloque = 0
    for pno in range(5, 14):
        for col, y, x, raw_t in pags[pno]:
            t = limpiar_ocr(raw_t)
            if not t:
                continue
            m_b = BLOQUE_RE.match(t)
            es_cabecera_bloque = (
                m_b
                and y < (1450 if pno == 7 else 500)
                and col == 0
                and (
                    (pno == 5 and m_b.group(1) == 'I')
                    or (pno == 7 and m_b.group(1) == '2' and y > 1200)
                    or (pno == 10 and m_b.group(1) == '3' and y < 250)
                    or (pno == 11 and m_b.group(1) == '4' and y < 250)
                    or (pno == 12 and m_b.group(1) == '5' and y < 400)
                    or (pno == 13 and m_b.group(1) == '6' and y < 250)
                )
            )
            if es_cabecera_bloque:
                apartados.append({'titulo': m_b.group(2), 'pagina': pno, '_piezas_tit': [m_b.group(2)], '_y_blk': y})
                actual_bloque = apartados[-1]
                actual_medida = None
                cuenta_en_bloque = 0
                continue

            m_m = MEDIDA_RE.match(t)
            if m_m and int(m_m.group(1)) == cuenta_en_bloque + 1 and len(t) < 95:
                actual_bloque = None
                cuenta_en_bloque += 1
                actual_medida = {
                    'apartado': len(apartados),
                    'pagina': pno,
                    '_tit_piezas': [m_m.group(2)],
                    '_y_tit': y,
                    'piezas': [],
                }
                puntos.append(actual_medida)
                continue

            if actual_bloque is not None:
                actual_bloque['_piezas_tit'].append(t)
                actual_bloque['titulo'] = unir(actual_bloque['_piezas_tit'])
            elif actual_medida is not None:
                if not actual_medida['piezas'] and 0 < y - actual_medida['_y_tit'] < 65:
                    actual_medida['_tit_piezas'].append(t)
                    actual_medida['_y_tit'] = y
                else:
                    actual_medida['piezas'].append(t)

    for a in apartados:
        a.pop('_piezas_tit', None)
        a.pop('_y_blk', None)
        a['titulo'] = limpiar_ocr(a['titulo'])
    limpios = []
    for p in puntos:
        tit = limpiar_ocr(unir(p['_tit_piezas'])).rstrip('.')
        txt = limpiar_ocr(unir(p['piezas']))
        limpios.append({'apartado': p['apartado'], 'pagina': p['pagina'], 'titulo': tit, 'texto': txt})
    return apartados, limpios


CFG = {
    'id': 'cs',
    'partido': 'Ciudadanos',
    'siglas': 'Cs',
    'color': '#eb6109',
    'claro': '#fbd5bc',
    'programa': 'La fuerza de la unión',
    'subtitulo': 'Ciudadanos al Parlamento Europeo · Programa electoral del 25 de mayo de 2014',
    'elecciones': 'Elecciones al Parlamento Europeo · 25 de mayo de 2014',
    'pdf': '/programas/cs-europeas-2014.pdf',
    'fuente': 'https://biblioesp.gva.es/publicos/tpres/documentos/mig/progrelectorales/parlamento_europeo/2014/ciudadanos_europeas2014.pdf',
    'fuenteNoOficial': True,
    'paginas': 14,
    'fecha': '2014-05-01',
    'total': TOTAL,
    'unidad': 'medida',
    'presentacion': presentacion,
    'presentacion_titulo': 'La Unión Europea, una necesidad',
    'observaciones': [
        'Copia conservada en el archivo electoral de la Generalitat Valenciana (Argos).',
        'El PDF original es una edición maquetada en imagen sin capa de texto; el texto se extrae mediante OCR y revisión ortográfica.',
        'Recoge las 40 medidas numeradas dentro de los 6 bloques temáticos (páginas 5 a 13 del PDF).',
    ],
    'notaMetodo': (
        'El texto se extrae mediante OCR del PDF escaneado conservado en el archivo electoral de la Generalitat Valenciana '
        '(Argos, {pdf}): {n} medidas numeradas en 6 bloques temáticos. La categoría principal es una asignación editorial.'
    ),
    'categorias': {
        1: 'democracia',
        2: 'innovacion',
        3: 'seguridad',
        4: 'educacion',
        5: 'energia',
        6: 'exterior',
    },
    'excepciones': {
        'exterior': [8],
        'administracion': [14, 15, 22],
        'fiscalidad': [12, 18],
        'rural': [16, 17],
        'empleo': [20, 21],
        'justicia': [25],
        'inmigracion': [26, 27],
        'innovacion': [29],
        'familia': [31],
        'identidad': [32, 33],
        'infraestructuras': [36, 37],
        'vivienda': [38],
    },
    'cifras': [
        {
            'valor': '15',
            'unidad': 'comisarios en la Comisión Europea (desde los 28 actuales)',
            'texto': 'Reducción del número de comisarios europeos',
            'contexto': 'alrededor de 15',
        },
        {
            'valor': '25 %',
            'unidad': 'tasa de desempleo juvenil umbral para la iniciativa de empleo juvenil',
            'texto': 'Cumplimiento de la iniciativa europea de empleo juvenil (2014-2020)',
            'contexto': 'supera el 25%',
        },
        {
            'valor': '17 %',
            'unidad': 'brecha salarial media entre mujeres y hombres en la UE',
            'texto': 'Eliminación de la brecha salarial de género',
            'contexto': '17% menos que los hombres',
        },
        {
            'valor': '20-20-20',
            'unidad': 'objetivos climáticos y energéticos de la UE',
            'texto': 'Recorte del 20 % en CO2, 20 % en eficiencia energética y 20 % en renovables',
            'contexto': 'objetivos 20, 20, 20',
        },
    ],
    'plazos': [
        {
            'plazo': '2014-2020',
            'texto': 'Cumplimiento de la iniciativa sobre empleo juvenil (2014-2020) y Horizonte 2020',
            'prueba': 'iniciativa sobre empleo juvenil (2014-2020)',
        },
    ],
    'orden_plazos': ['2014-2020'],
    'deroga': {},
}

if __name__ == '__main__':
    ejecutar(CFG, parse)
