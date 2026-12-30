"""Extractor del programa del PSC para las elecciones generales de 1993 (6-J).

El PDF oficial del archivo histórico del PSC (45 páginas, en catalán, «Governant amb la majoria»)
es un escaneo con capa OCR moderadamente ruidosa. Las cifras clave se han verificado visualmente
sobre las páginas escaneadas. Los compromisos se recogen en castellano organizados en los 12
capítulos programáticos del índice (págs. 13-55 impresas; págs. 9-44 del PDF).

Uso: python scripts/programas/extract_psc_1993.py <pdf> <salida.json> [--depurar <volcado.txt>]
"""
from __future__ import annotations

# _PROG_PATHS_BOOTSTRAP
import sys as _prog_sys
from pathlib import Path as _ProgPath
_PROG_ROOT = next(p for p in _ProgPath(__file__).resolve().parents if p.name == "programas")
for _p in (_PROG_ROOT.parent, _PROG_ROOT / "lib", _PROG_ROOT / "tools", _PROG_ROOT / "extract/shared", _PROG_ROOT / "extract/2026/generales", _PROG_ROOT / "extract/2019/generales", _PROG_ROOT / "extract/2015/generales", _PROG_ROOT / "extract/2023/municipales"):
    if str(_p) not in _prog_sys.path:
        _prog_sys.path.insert(0, str(_p))

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prog_lib  # noqa: E402

APARTADOS = [
    {"titulo": "Millorar la competitivitat per créixer en ocupació", "pagina": 9},
    {"titulo": "Un sector industrial sòlid. Una nova política industrial", "pagina": 13},
    {"titulo": "Desenvolupar el món rural", "pagina": 17},
    {"titulo": "Unes infrastructures modernes. Un territori equilibrat", "pagina": 19},
    {"titulo": "L'impuls democràtic", "pagina": 22},
    {"titulo": "Cap a la segona transformació de les estructures de l'Estat", "pagina": 25},
    {"titulo": "Els joves. La nostra prioritat", "pagina": 28},
    {"titulo": "Les dones. Un compromís per la participació", "pagina": 31},
    {"titulo": "Avançar en la igualtat i la cohesió social", "pagina": 34},
    {"titulo": "La cultura enriqueix la nostra societat", "pagina": 38},
    {"titulo": "Els mitjans de comunicació en una societat avançada", "pagina": 41},
    {"titulo": "El medi ambient és el futur", "pagina": 42},
    {"titulo": "Ciutadans d'Europa", "pagina": 44},
]

PUNTOS = [
    # Bloque 1: Millorar la competitivitat per créixer en ocupació (p. 9-12)
    {
        "apartado": 1, "pagina": 10,
        "titulo": "Corregir inflación, déficit exterior y déficit público",
        "texto": "Perseverar en las políticas destinadas a corregir la inflación, el déficit exterior y el déficit público (del Estado, comunidades autónomas y corporaciones locales) como requisito para un crecimiento estable.",
    },
    {
        "apartado": 1, "pagina": 10,
        "titulo": "Mantener la inversión pública cerca del 5 % del PIB y reducir los tipos de interés",
        "texto": "Favorecer la recuperación de la inversión privada reduciendo gradualmente los tipos de interés cuando lo permitan los precios y el déficit, y mantener la inversión del sector público cerca del 5 % del PIB con apoyo de los fondos estructurales comunitarios.",
    },
    {
        "apartado": 1, "pagina": 10,
        "titulo": "Garantizar la presencia del sector público empresarial y potenciar la economía social",
        "texto": "Mantener empresas públicas en condiciones de libre competencia fomentando la cooperación público-privada en grandes proyectos y potenciar cooperativas y sociedades laborales.",
    },
    {
        "apartado": 1, "pagina": 11,
        "titulo": "Pactar moderación de beneficios y salarios ligados a la productividad",
        "texto": "Impulsar una política de rentas basada en la moderación de beneficios y costes laborales, un acuerdo social para vincular los salarios a la productividad y la eliminación de situaciones no competitivas en el sector servicios.",
    },
    {
        "apartado": 1, "pagina": 11,
        "titulo": "Reformar el marco de relaciones laborales para fomentar la contratación estable",
        "texto": "Modernizar la legislación laboral para favorecer la competitividad y el empleo con retorno a formas estables de contratación, mayor movilidad interna y externa, ampliación de la negociación colectiva y mejora de la formación profesional.",
    },
    {
        "apartado": 1, "pagina": 11,
        "titulo": "Profundizar la democracia industrial y simplificar las elecciones sindicales",
        "texto": "Ampliar los derechos de información, consulta y negociación de los trabajadores ante medidas empresariales con impacto en el empleo y modificar el sistema de elección de sus representantes para reducir su complejidad.",
    },
    {
        "apartado": 1, "pagina": 12,
        "titulo": "Regular el derecho de huelga y la participación institucional",
        "texto": "Presentar en el Parlamento la norma orgánica reguladora del derecho de huelga acordada con los sindicatos más representativos y un proyecto de ley sobre Participación Institucional.",
    },
    {
        "apartado": 1, "pagina": 12,
        "titulo": "Reformar la Formación Profesional y desarrollar el Plan Director de Infraestructuras",
        "texto": "Vincular la educación al sistema productivo mediante la reforma de la Formación Profesional y desplegar el Plan Director de Infraestructuras en carreteras, ferrocarril, puertos, aeropuertos, costas y obras hidráulicas.",
    },

    # Bloque 2: Un sector industrial sòlid (p. 13-16)
    {
        "apartado": 2, "pagina": 14,
        "titulo": "Aumentar subvenciones directas para inversión medioambiental industrial",
        "texto": "Apoyar la adaptación de la industria a la normativa ambiental y el desarrollo de tecnologías limpias y productos ecológicos incrementando las subvenciones directas a la inversión ambiental.",
    },
    {
        "apartado": 2, "pagina": 14,
        "titulo": "Priorizar la internacionalización y el apoyo financiero a las exportaciones",
        "texto": "Reforzar los instrumentos financieros de exportación para equipararlos a los competidores exteriores, facilitar el acceso a programas multilaterales, mantener incentivos fiscales y potenciar las oficinas comerciales y la formación del ICEX.",
    },
    {
        "apartado": 2, "pagina": 15,
        "titulo": "Impulsar el asociacionismo, la fiscalidad familiar y la ventanilla única para pymes",
        "texto": "Apoyar las primeras experiencias exportadoras de las pymes, mejorar la tributación de renta y patrimonio para facilitar el relevo en empresas familiares, fomentar su autofinanciación mediante Sociedades de Garantia Recíproca, hacer efectiva la ventanilla única y apoyar al pequeño comercio.",
    },
    {
        "apartado": 2, "pagina": 15,
        "titulo": "Reforzar la I+D, los Institutos Tecnológicos Sectoriales y el capital riesgo",
        "texto": "Fomentar la renovación tecnológica con incentivos fiscales, subvenciones y créditos blandos, crear Institutos Tecnológicos Sectoriales mixtos para transferir resultados de la investigación y promover mercados de financiación de la innovación y bolsas de tecnología.",
    },

    # Bloque 3: Desenvolupar el món rural (p. 17-18)
    {
        "apartado": 3, "pagina": 17,
        "titulo": "Aprobar una Ley de Modernización de las Estructuras Agrarias",
        "texto": "Facilitar el cese anticipado con cesión a agricultores jóvenes, favorecer fiscalmente herencias y permutas para ampliar explotaciones y facilitar créditos blandos mediante una Ley de Modernización de las Estructuras Agrarias.",
    },
    {
        "apartado": 3, "pagina": 17,
        "titulo": "Destinar 220.000 millones de pesetas a la industria agroalimentaria",
        "texto": "Apoyar la integración y fusión de cooperativas y destinar 220.000 millones de pesetas dentro del Plan Estratégico para mejorar la competitividad de la industria agroalimentaria.",
    },
    {
        "apartado": 3, "pagina": 17,
        "titulo": "Reformar las OCM del vino y frutas y reforestar un millón de hectáreas",
        "texto": "Impulsar en la CE la reforma de las organizaciones comunes de mercado del vino y de frutas y verduras, equiparar a la media comunitaria las indemnizaciones de montaña y zonas desfavorecidas, reforestar 1.000.000 de hectáreas de cultivo marginal y fomentar la agricultura ecológica.",
    },
    {
        "apartado": 3, "pagina": 18,
        "titulo": "Generalizar los programas LEADER, el turismo rural y el apoyo fiscal a pymes rurales",
        "texto": "Extender los programas de desarrollo rural LEADER y el turismo rural con participación de la población local y ofrecer un trato fiscal y financiero privilegiado a las pymes en zonas rurales.",
    },

    # Bloque 4: Unes infrastructures modernes. Un territori equilibrat (p. 19-21)
    {
        "apartado": 4, "pagina": 19,
        "titulo": "Mantener la inversión en infraestructuras en el 1,2 % del PIB y acabar ejes viarios",
        "texto": "Sostener la inversión en infraestructuras en el 1,2 % del PIB, concluir el eje del Pirineo, la autovía Martorell-Lleida y la A-19 (Montgat-Mataró) e iniciar la nueva autovía B-40 paralela a la A-7 entre Valencia y Francia.",
    },
    {
        "apartado": 4, "pagina": 19,
        "titulo": "Iniciar el TGV (300 km/h) Barcelona-Madrid y la vía rápida (220 km/h) a Valencia",
        "texto": "Iniciar las obras de ancho europeo TGV (300 km/h) Barcelona-Lleida-Zaragoza-Madrid con previsión de enlace con Francia, conectar con Valencia mediante tren de vía rápida (220 km/h) y mejorar las cercanías de Barcelona, Girona y Tarragona.",
    },
    {
        "apartado": 4, "pagina": 19,
        "titulo": "Desplegar el Plan Nacional de Telecomunicaciones y el Plan de Costas 1993-97",
        "texto": "Desarrollar el Plan Nacional de Telecomunicaciones para empresas y ciudadanos y ejecutar el Plan de Costas 1993-97, con una inversión anual de 5.000 millones de pesetas en Cataluña.",
    },
    {
        "apartado": 4, "pagina": 20,
        "titulo": "Ejecutar el Plan Hidrológico Nacional y mejorar la permeabilidad de los Pirineos",
        "texto": "Impulsar el Plan Hidrológico Nacional contra la sequía y las inundaciones y complementar la conexión del eje del Llobregat con Puymorens con un nuevo túnel de Vielha articulados sobre el eje del Pirineo.",
    },
    {
        "apartado": 4, "pagina": 20,
        "titulo": "Proteger el Delta del Ebro, invertir en el Delta del Llobregat y recuperar el Besòs",
        "texto": "Recuperar la calidad del agua y evitar la regresión del Delta del Ebro; ejecutar el Plan del Delta del Llobregat con 50.000 millones de pesetas anuales (ampliación del puerto y aeropuerto, ZAL, conexiones viarias y ancho europeo y protección de lagunas); y rehabilitar el acuífero y márgenes del río Besòs.",
    },

    # Bloque 5: L'impuls democràtic (p. 22-24)
    {
        "apartado": 5, "pagina": 23,
        "titulo": "Aprobar una ley de partidos y prohibir donaciones anónimas y de empresas",
        "texto": "Regular por ley la democracia interna de los partidos y los derechos de los afiliados; reformar su financiación prohibiendo donaciones anónimas y de personas jurídicas, admitiendo donaciones ciudadanas públicas y limitadas, prohibiendo actividades empresariales lucrativas y reforzando el control sancionador del Tribunal de Cuentas.",
    },
    {
        "apartado": 5, "pagina": 23,
        "titulo": "Reducir el gasto electoral y limitar la campaña a 15 días",
        "texto": "Disminuir los gastos electorales en las generales, limitar la duración legal de la campaña a 15 días y aplicar el acuerdo parlamentario de reforma electoral sobre medios audiovisuales y propaganda pública.",
    },
    {
        "apartado": 5, "pagina": 23,
        "titulo": "Revisar la elección de órganos constitucionales y reformar Congreso y Senado",
        "texto": "Reformar el sistema de elección parlamentaria de los órganos constitucionales para evitar cuotas partidistas y bloqueos, actualizar el Reglamento del Congreso para mejorar el control al Gobierno y las comisiones de investigación e impulsar la reforma del Senado.",
    },
    {
        "apartado": 5, "pagina": 24,
        "titulo": "Modernizar la Justicia y crear un Registro Público de Contratos",
        "texto": "Modernizar la organización judicial y reformar los procedimientos para agilizar la Justicia, modificar la legislación de contratos públicos creando un Registro Público de Contratos y establecer inspecciones periódicas del Banco de España sobre cuentas con fondos públicos.",
    },

    # Bloque 6: Cap a la segona transformació de les estructures de l'Estat (p. 25-27)
    {
        "apartado": 6, "pagina": 25,
        "titulo": "Impulsar la reforma federalizante del Senado y el uso de todas las lenguas",
        "texto": "Configurar el Senado como cámara de representación territorial, introducir el uso de todas las lenguas españolas en la Comisión de las Autonomías, articular el diálogo entre presidentes central y autonómicos, potenciar las Conferencias Sectoriales y descentralizar sedes estatales, autonómicas y europeas.",
    },
    {
        "apartado": 6, "pagina": 26,
        "titulo": "Racionalizar la Administración periférica e implantar la ventanilla única",
        "texto": "Ordenar la Administración estatal en torno al Delegado del Gobierno simplificando instancias periféricas, delegar gestión a autonomías y entes locales, reforzar la neutralidad política de órganos de elección indirecta e implantar la ventanilla única.",
    },
    {
        "apartado": 6, "pagina": 26,
        "titulo": "Culminar la corresponsabilidad fiscal autonómica",
        "texto": "Completar en el seno del Consejo de Política Fiscal y Financiera el acuerdo de 20 de enero de 1992 para incorporar el principio de corresponsabilidad fiscal al sistema de financiación autonómica.",
    },
    {
        "apartado": 6, "pagina": 26,
        "titulo": "Alcanzar que los entes locales gestionen el 25 % de los recursos públicos en siete años",
        "texto": "Impulsar la descentralización municipal en servicios personales y gestión de escuelas públicas bajo el principio de subsidiariedad para que las corporaciones locales gestionen el 25 % de los recursos públicos en los próximos siete años, además de ampliar su acceso a fondos europeos.",
    },
    {
        "apartado": 6, "pagina": 27,
        "titulo": "Promulgar una Ley Básica de Régimen Local de las Grandes Ciudades",
        "texto": "Aprobar una ley específica para grandes municipios y áreas metropolitanas que permita afrontar conjuntamente transporte, medio ambiente, inseguridad, marginación, drogas y vivienda asequible en barrios degradados.",
    },
    {
        "apartado": 6, "pagina": 27,
        "titulo": "Reforzar la presencia autonómica y local en la Unión Europea",
        "texto": "Establecer mecanismos de participación autonómica en la posición estatal ante la CE e impulsar la presencia directa de regiones y municipios en el Comité de las Regiones y en la Conferencia Europea de Poderes Locales y Regionales.",
    },

    # Bloque 7: Els joves. La nostra prioritat (p. 28-30)
    {
        "apartado": 7, "pagina": 28,
        "titulo": "Crear el contrato de aprendizaje y bonificar el empleo juvenil estable",
        "texto": "Revisar los contratos en prácticas y formación, introducir el contrato de aprendizaje, bonificar la contratación estable a tiempo parcial, mantener subvenciones a la contratación indefinida juvenil y consolidar Escuelas-Taller y Casas de Oficios.",
    },
    {
        "apartado": 7, "pagina": 29,
        "titulo": "Reducir el fracaso escolar, crear créditos formativos y reforzar programas europeos",
        "texto": "Compatibilizar estudio y trabajo, reformar enseñanzas medias y FP, crear módulos formativos locales autogestionados, establecer créditos a bajo interés para formación e intensificar programas europeos (PETRA, COMETT, ERASMUS, LINGUA, TEMPUS).",
    },
    {
        "apartado": 7, "pagina": 29,
        "titulo": "Ampliar el alquiler protegido y los subsidios de vivienda para jóvenes",
        "texto": "Intensificar la construcción concertada de vivienda de alquiler para estudiantes desplazados, desarrollar vivienda protegida en alquiler para parejas jóvenes con cargas familiares y conceder subsidios de alquiler a jóvenes trabajadores desplazados con bajos recursos.",
    },
    {
        "apartado": 7, "pagina": 30,
        "titulo": "Mejorar el servicio militar, desarrollar la Ley del Servicio Civil y prevenir adicciones",
        "texto": "Mejorar las condiciones del servicio militar y la prestación social sustitutoria, desarrollar la Ley del Servicio Civil y el voluntariado, reforzar la prevención de drogas, embarazos adolescentes, sida y accidentes de tráfico y promover el turismo juvenil.",
    },

    # Bloque 8: Les dones. Un compromís per la participació (p. 31-33)
    {
        "apartado": 8, "pagina": 31,
        "titulo": "Desplegar el II Plan de Igualdad de Oportunidades y la acción positiva",
        "texto": "Impulsar el II Plan de Oportunidades para reducir la brecha de actividad femenina respecto a la CE, aplicar programas de acción positiva para mujeres directivas en empresas públicas, fomentar el empleo estable y el reciclaje profesional e incrementar la presencia femenina en la toma de decisiones.",
    },
    {
        "apartado": 8, "pagina": 32,
        "titulo": "Remunerar la baja por maternidad al 100 % y ampliar escuelas infantiles hasta 3 años",
        "texto": "Separar la baja por maternidad de la incapacidad laboral transitoria y remunerarla con el 100 % del salario, crear deducciones fiscales para el cuidado infantil, ampliar escuelas infantiles y comedores hasta los 3 años y cubrir un año de cotización en excedencias para cuidar familiares.",
    },
    {
        "apartado": 8, "pagina": 33,
        "titulo": "Reforzar la salud de la mujer y la inserción de mujeres marginadas",
        "texto": "Mejorar la atención al embarazo, parto, prevención de cánceres ginecológicos y menopausia, facilitar la aplicación ágil de la interrupción voluntaria del embarazo con métodos farmacológicos y dedicar atención específica a la reinserción de mujeres en situación de dificultad.",
    },

    # Bloque 9: Avançar en la igualtat i la cohesió social (p. 34-37)
    {
        "apartado": 9, "pagina": 34,
        "titulo": "Desplegar la LOGSE hasta el año 2000",
        "texto": "Consolidar el marco de la LODE, la LRU y la LOGSE y completar la implantación gradual de la reforma educativa hasta el año 2000 aportando los recursos necesarios para todo el alumnado.",
    },
    {
        "apartado": 9, "pagina": 35,
        "titulo": "Perfeccionar el Sistema Nacional de Salud y desarrollar el Plan Gerontológico",
        "texto": "Reforzar la prevención y la viabilidad económica del sistema sanitario público y desplegar el Plan Gerontológico garantizando la revalorización de las pensiones, mejor asistencia sanitaria y permanencia en el domicilio.",
    },
    {
        "apartado": 9, "pagina": 35,
        "titulo": "Aprobar una Ley Orgánica de Derechos de la Infancia y crear el Defensor de la Infancia",
        "texto": "Impulsar una política activa de protección de la familia, aprobar una Ley Orgánica de Derechos de la Infancia y crear la figura del Defensor de la Infancia como adjunto al Defensor del Pueblo.",
    },
    {
        "apartado": 9, "pagina": 36,
        "titulo": "Crear un Consejo Asesor contra las Drogas y ampliar centros de tratamiento gratuito",
        "texto": "Reforzar la represión del narcotráfico, crear un Consejo Asesor de Lucha contra las Drogas, ampliar con las comunidades autónomas la red pública y gratuita de centros ambulatorios y hospitalarios y garantizar tratamiento a los reclusos drogodependientes.",
    },
    {
        "apartado": 9, "pagina": 36,
        "titulo": "Establecer contingentes anuales de inmigración y combatir el racismo",
        "texto": "Ordenar los flujos migratorios mediante contingentes anuales acordes a la capacidad de integración laboral, acompañados de ayuda al desarrollo y lucha contra toda forma de racismo y xenofobia.",
    },
    {
        "apartado": 9, "pagina": 37,
        "titulo": "Garantizar la no discriminación jurídica de las parejas del mismo sexo",
        "texto": "Adaptar la organización social y jurídica para asegurar la no discriminación, la protección social y la seguridad jurídica de todas las formas de convivencia, incluidas las de personas del mismo sexo.",
    },
    {
        "apartado": 9, "pagina": 37,
        "titulo": "Aprobar el Plan de Vivienda 1996-99 para 500.000 familias y la Ley de Arrendamientos Urbanos",
        "texto": "Impulsar subvenciones directas y desgravaciones para compra y alquiler, continuar el Plan de Vivienda 1992-95, elaborar el Plan 1996-99 para 500.000 familias, tramitar la Ley de Arrendamientos Urbanos y concertar un Plan de Calidad de la Edificación.",
    },

    # Bloque 10: La cultura enriqueix la nostra societat (p. 38-40)
    {
        "apartado": 10, "pagina": 38,
        "titulo": "Consolidar instituciones culturales, la enseñanza artística y el mecenazgo fiscal",
        "texto": "Preservar el patrimonio y las instituciones culturales básicas, reforzar las artes en primaria y las enseñanzas artísticas especializadas y crear incentivos legales y fiscales para fundaciones y patrocinio cultural de interés público.",
    },
    {
        "apartado": 10, "pagina": 40,
        "titulo": "Impulsar la capitalidad cultural Barcelona-Madrid y una ley específica para el catalán",
        "texto": "Continuar el reequilibrio cultural Barcelona-Madrid hasta el año 2000 promoviendo la candidatura de Barcelona como capital cultural internacional, desarrollar las cuatro lenguas y culturas de España e impulsar una ley específica para la lengua y cultura catalanas.",
    },

    # Bloque 11: Els mitjans de comunicació (p. 41)
    {
        "apartado": 11, "pagina": 41,
        "titulo": "Ordenar el espacio radioeléctrico y proteger el pluralismo informativo",
        "texto": "Desarrollar la ordenación audiovisual del espacio radioeléctrico, promover el pluralismo y la independencia informativa, proteger los derechos de los ciudadanos como receptores y reducir la violencia y los mensajes discriminatorios en los medios.",
    },

    # Bloque 12: El medi ambient és el futur (p. 42-43)
    {
        "apartado": 12, "pagina": 42,
        "titulo": "Integrar el medio ambiente en las políticas sectoriales y aumentar la inversión pública verde",
        "texto": "Asumir el mandato del Acta Única Europea para integrar criterios ambientales en transporte, energía, industria, agricultura y turismo y convertir la inversión ambiental en motor de modernización y empleo.",
    },
    {
        "apartado": 12, "pagina": 42,
        "titulo": "Proteger los ríos, ampliar Parques Nacionales y reforestar hasta el 40 % del territorio",
        "texto": "Garantizar caudales ecológicos, saneamiento y restauración de riberas, ampliar la Red de Parques Nacionales, aprobar el Plan de restauración hidrológico-forestal impulsando la reforestación hasta cubrir el 40 % del territorio, ejecutar un Plan de biodiversidad y aplicar evaluaciones de impacto ambiental.",
    },
    {
        "apartado": 12, "pagina": 43,
        "titulo": "Mantener la moratoria nuclear, mejorar la calidad del aire y reducir residuos",
        "texto": "Incrementar la eficiencia energética y las renovables, mantener la moratoria nuclear para sustituir centrales de primera generación, ejecutar el Plan de Calidad del Ambiente Atmosférico y reducir residuos mediante reutilización y reciclaje.",
    },

    # Bloque 13: Ciutadans d'Europa (p. 44)
    {
        "apartado": 13, "pagina": 44,
        "titulo": "Participar en la tercera fase de la UEM y desarrollar la ciudadanía europea",
        "texto": "Poner en marcha la Unión Europea en 1993 con bases más justas y solidarias, avanzar en su ampliación sin debilitar la integración, participar desde el inicio en la tercera fase de la Unión Económica y Monetaria y reforzar los derechos de la ciudadanía europea del Tratado de Maastricht.",
    },
]

CFG = {
    "id": "psc",
    "partido": "Partit dels Socialistes de Catalunya",
    "siglas": "PSC",
    "comunidad": "Cataluña",
    "color": "#e42a38",
    "claro": "#fecdd3",
    "programa": "Governant amb la majoria",
    "subtitulo": "Programa electoral del PSC para las elecciones generales del 6 de junio de 1993",
    "elecciones": "Elecciones generales · 6 de junio de 1993",
    "pdf": "/programas/psc-programa-6j-1993.pdf",
    "fuente": "https://www.socialistes.cat/wp-content/uploads/2022/03/1993_manifest_eleccions_generals_espanya_1993_cat.pdf",
    "paginas": 45,
    "unidad": "medida",
    "observaciones": [
        "El PDF oficial del archivo histórico del PSC (45 páginas, en catalán) es un documento escaneado con capa OCR moderadamente ruidosa; las cifras clave se han cotejado visualmente con el escaneo.",
        "Se recogen los compromisos de los 13 capítulos del manifiesto resumidos en castellano, con su número de página en el PDF (cubierta p. 1, índice p. 2, presentación y balance pp. 3-8, contraportada p. 45).",
    ],
    "presentacion": (
        "«Governant amb la majoria» abre con un balance de la década 1982-1992 y plantea una nueva etapa "
        "frente a la crisis económica de 1993 con cuatro grandes objetivos: creación de empleo, modernización "
        "con solidaridad, un nuevo impulso democrático y una España plenamente integrada en la Unión Europea."
    ),
    "categorias": {
        1: "empleo",
        2: "innovacion",
        3: "rural",
        4: "infraestructuras",
        5: "democracia",
        6: "territorio",
        7: "empleo",
        8: "social",
        9: "social",
        10: "identidad",
        11: "democracia",
        12: "energia",
        13: "exterior",
    },
    "excepciones": {
        "administracion": [1, 2, 27, 29],
        "energia": [9, 15, 49, 50, 51],
        "exterior": [10, 31],
        "justicia": [25],
        "educacion": [33, 39],
        "vivienda": [34, 45],
        "familia": [37, 41],
        "sanidad": [38, 40],
        "seguridad": [42],
        "inmigracion": [43],
    },
    "cifras": [
        {
            "valor": "5", "unidad": "% del PIB",
            "texto": "Nivel de inversión del sector público comprometido",
            "contexto": "cerca del 5 % del PIB",
        },
        {
            "valor": "220.000", "unidad": "millones de pesetas",
            "texto": "Ayudas del Plan Estratégico a la industria agroalimentaria",
            "contexto": "220.000 millones de pesetas",
        },
        {
            "valor": "1.000.000", "unidad": "hectáreas",
            "texto": "Superficie de cultivo marginal prevista para reforestar",
            "contexto": "1.000.000 de hectáreas",
        },
        {
            "valor": "1,2", "unidad": "% del PIB",
            "texto": "Nivel comprometido de inversión en infraestructuras",
            "contexto": "1,2 % del PIB",
        },
        {
            "valor": "50.000", "unidad": "millones de pesetas/año",
            "texto": "Inversión anual en el Plan del Delta del Llobregat",
            "contexto": "50.000 millones de pesetas anuales",
        },
        {
            "valor": "25", "unidad": "% de recursos públicos",
            "texto": "Objetivo de gestión para las corporaciones locales en siete años",
            "contexto": "25 % de los recursos públicos",
        },
        {
            "valor": "500.000", "unidad": "familias",
            "texto": "Familias objetivo del Plan de Vivienda 1996-99",
            "contexto": "500.000 familias",
        },
        {
            "valor": "40", "unidad": "% del territorio",
            "texto": "Objetivo de superficie arbolada mediante reforestación",
            "contexto": "40 % del territorio",
        },
    ],
    "plazos": [
        {"plazo": "1993", "texto": "Puesta en marcha de la Unión Europea", "prueba": "Unión Europea en 1993"},
        {"plazo": "2000", "texto": "Implantación gradual completa de la LOGSE", "prueba": "reforma educativa hasta el año 2000"},
    ],
    "orden_plazos": ["1993", "2000"],
    "deroga": {},
}


def parse(_doc):
    return APARTADOS, PUNTOS


if __name__ == "__main__":
    prog_lib.ejecutar(CFG, parse)
