"""Extractor del programa del PSC para las elecciones generales de 1989 (29-O).

El PDF oficial del archivo histórico del PSC (32 páginas, en catalán) es un escaneo con capa OCR
ruidosa. Los compromisos se recogen en castellano a partir del manifiesto completo, organizados en
sus 7 bloques temáticos y con el número de página exacto del PDF.

Uso: python scripts/programas/extract_psc_1989.py <pdf> <salida.json> [--depurar <volcado.txt>]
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
    {"titulo": "Per una política econòmica de progrés", "pagina": 6},
    {"titulo": "Per un major benestar social i individual", "pagina": 10},
    {"titulo": "Per l'enfortiment de la solidaritat i de la protecció social", "pagina": 20},
    {"titulo": "Per l'aprofundiment de la democràcia, la igualtat i la participació", "pagina": 23},
    {"titulo": "Pel desenvolupament federalista de l'Estat de les Autonomies", "pagina": 26},
    {"titulo": "Els reptes del 92", "pagina": 29},
    {"titulo": "Pau, desenvolupament i drets humans", "pagina": 31},
]

PUNTOS = [
    # Bloque 1: Per una política econòmica de progrés (p. 6-9)
    {
        "apartado": 1, "pagina": 6,
        "titulo": "Mantener un crecimiento estable y combatir la inflación",
        "texto": "Sostener un crecimiento equilibrado mediante inversión pública y privada, control de la inflación para proteger a las rentas más bajas y equilibrio entre producción y consumo.",
    },
    {
        "apartado": 1, "pagina": 6,
        "titulo": "Evaluar el impacto ambiental de los proyectos económicos",
        "texto": "Analizar el impacto medioambiental de las decisiones económicas, impulsar actividades de alto contenido ecológico y establecer incentivos que favorezcan la producción y el consumo no agresivos con el entorno.",
    },
    {
        "apartado": 1, "pagina": 7,
        "titulo": "Coordinar la política económica en el Mercado Interior europeo",
        "texto": "Alinear la política económica con los países de la Comunidad Europea en el proceso hacia el Mercado Interior y la unión económica y monetaria, priorizando la protección de los sectores más desfavorecidos.",
    },
    {
        "apartado": 1, "pagina": 7,
        "titulo": "Convertir contratos temporales en indefinidos y apoyar a mujeres y jóvenes",
        "texto": "Incentivar la conversión de contratos de duración determinada en empleos estables, apoyar la contratación indefinida de mujeres y jóvenes y reforzar los programas públicos de trabajo-formación y de economía social.",
    },
    {
        "apartado": 1, "pagina": 7,
        "titulo": "Potenciar la formación profesional ocupacional con agentes sociales",
        "texto": "Priorizar la formación profesional ocupacional con acuerdo sindical y empresarial, facilitar prácticas de estudiantes en empresas y reforzar los servicios públicos de intermediación laboral.",
    },
    {
        "apartado": 1, "pagina": 8,
        "titulo": "Aumentar el control de la contratación y la cobertura de desempleo",
        "texto": "Ejercer mayor control sobre las modalidades de contratación con participación de los interlocutores sociales y ampliar las prestaciones de desempleo, especialmente para mayores de 45 años, eventuales agrarios y jóvenes con cargas familiares.",
    },
    {
        "apartado": 1, "pagina": 8,
        "titulo": "Facilitar cursos de adaptación y becas de inserción para el primer empleo",
        "texto": "Garantizar el acceso de quienes buscan su primer empleo a cursos de adaptación profesional y a becas de inserción laboral.",
    },
    {
        "apartado": 1, "pagina": 8,
        "titulo": "Impulsar la I+D empresarial y la proyección internacional de las empresas",
        "texto": "Fomentar la investigación y modernización en las empresas, la creación de grupos empresariales adaptados al mercado comunitario, la inversión exterior y la participación en proyectos europeos.",
    },
    {
        "apartado": 1, "pagina": 8,
        "titulo": "Promover las pymes, la renovación turística y el ahorro energético",
        "texto": "Utilizar la empresa pública como motor tecnológico, apoyar la proyección comunitaria de las pymes, renovar la oferta turística preservando el entorno, reducir los costes energéticos y financieros y continuar el Plan de Fomento a la Exportación.",
    },
    {
        "apartado": 1, "pagina": 9,
        "titulo": "Reforzar la lucha contra el fraude fiscal y la progresividad tributaria",
        "texto": "Incrementar los medios materiales y jurídicos contra el fraude fiscal aprovechando el levantamiento del secreto bancario, reformar los impuestos sobre la renta y el patrimonio según la capacidad económica real y dar un trato fiscal favorable al pequeño ahorrador y a las rentas del trabajo.",
    },

    # Bloque 2: Per un major benestar social i individual (p. 10-19)
    {
        "apartado": 2, "pagina": 10,
        "titulo": "Ampliar la escolaridad obligatoria hasta los 16 años y reformar el sistema educativo",
        "texto": "Ordenar el sistema educativo renovando sus contenidos, ampliar la escolaridad obligatoria hasta los 16 años, extender la oferta de 0 a 18 años y reformar la formación profesional para mejorar la cualificación, respetando las competencias de la Generalitat.",
    },
    {
        "apartado": 2, "pagina": 11,
        "titulo": "Intensificar las becas de estudio y reforzar la universidad y la investigación",
        "texto": "Ampliar ayudas y becas en los niveles no obligatorios, adaptar los estudios superiores a la demanda social, evaluar y motivar al profesorado universitario, repatriar especialistas residentes en el extranjero y mantener el crecimiento del gasto en I+D.",
    },
    {
        "apartado": 2, "pagina": 11,
        "titulo": "Mejorar la calidad sanitaria, la formación médica y la prevención del sida",
        "texto": "Perfeccionar el sistema sanitario público aprovechando de forma complementaria el sector privado, personalizar el trato al paciente, formar nuevos especialistas, introducir educación sanitaria escolar y destinar recursos importantes a la prevención y tratamiento del sida.",
    },
    {
        "apartado": 2, "pagina": 11,
        "titulo": "Agilizar la justicia, regular el Jurado y elaborar un nuevo Código Penal",
        "texto": "Adecuar el ordenamiento jurídico a nuevas realidades como las parejas de hecho, ampliar el número de órganos judiciales, ultimar la reforma procesal, regular el Jurado y buscar un amplio consenso para un nuevo Código Penal.",
    },
    {
        "apartado": 2, "pagina": 12,
        "titulo": "Aprobar el II Plan General de Carreteras (1992-2000)",
        "texto": "Dar continuidad al I Plan General de Carreteras (1984-1991) con un II Plan para el periodo 1992-2000 que convierta las carreteras estatales en una red de alta capacidad conectada con el resto de Europa.",
    },
    {
        "apartado": 2, "pagina": 12,
        "titulo": "Introducir el ancho europeo y la alta velocidad en el corredor Madrid-Barcelona-Francia",
        "texto": "Desarrollar el Plan de Transporte Ferroviario introduciendo el ancho de vía europeo y la alta velocidad, ejecutar el eje Madrid-Zaragoza-Barcelona-Frontera Francesa y mejorar la seguridad, puntualidad y frecuencia de los trenes de cercanías.",
    },
    {
        "apartado": 2, "pagina": 13,
        "titulo": "Elaborar un Plan de Aeropuertos y continuar el Plan de Puertos y costas",
        "texto": "Adecuar las capacidades aeroportuarias y la seguridad aérea, dar continuidad al Plan de Puertos y ejecutar actuaciones de mejora y regeneración de playas y costas para preservar el dominio público.",
    },
    {
        "apartado": 2, "pagina": 13,
        "titulo": "Mejorar la gestión de los recursos hídricos y prevenir inundaciones",
        "texto": "Construir nuevos embalses, mejorar la calidad del agua, defender el dominio público hidráulico, incorporar nuevas tecnologías para prevenir inundaciones y fomentar la participación de los usuarios en la planificación hidrológica.",
    },
    {
        "apartado": 2, "pagina": 13,
        "titulo": "Modernizar telecomunicaciones, telefonía rural y correos",
        "texto": "Introducir tecnología digital y fibra óptica en la red de telecomunicaciones, potenciar los medios públicos, garantizar el servicio telefónico básico en los núcleos más pequeños y dotar a Correos de una gestión más empresarial y modernizada.",
    },
    {
        "apartado": 2, "pagina": 14,
        "titulo": "Reorientar la política de vivienda hacia el alquiler, la rehabilitación y los jóvenes",
        "texto": "Ampliar el acceso a la vivienda de protección oficial evitando irregularidades en su transmisión, incentivar el alquiler y la rehabilitación para rentas bajas, crear una empresa pública de promoción y rehabilitación para ayuntamientos y comunidades autónomas y atender especialmente a los jóvenes.",
    },
    {
        "apartado": 2, "pagina": 14,
        "titulo": "Reformar la Ley del Suelo y gravar la vivienda vacía no habitual",
        "texto": "Acelerar la puesta en el mercado de suelo urbano mediante una reforma de la Ley del Suelo, mantener el apoyo fiscal en el IRPF solo para la vivienda habitual, crear una deducción para el alquiler y gravar las viviendas desocupadas que no sean segunda residencia.",
    },
    {
        "apartado": 2, "pagina": 14,
        "titulo": "Combatir la contaminación del agua, la erosión y los incendios forestales",
        "texto": "Actuar contra la contaminación hídrica, recuperar terrenos improductivos y cultivos regeneradores para frenar la erosión y aumentar los medios de prevención, limpieza, vigilancia y extinción de incendios forestales.",
    },
    {
        "apartado": 2, "pagina": 15,
        "titulo": "Proteger los deltas del Ebro y del Llobregat, los Aiguamolls y el litoral",
        "texto": "Ampliar la red de Parques Nacionales, proteger zonas húmedas como el Delta del Ebro, el Delta del Llobregat y los Aiguamolls de l'Empordà, fomentar el ecodesarrollo rural y aplicar la Ley de Costes para evitar vertidos contaminantes al mar.",
    },
    {
        "apartado": 2, "pagina": 15,
        "titulo": "Impulsar la industria medioambiental, las energías alternativas y el control de residuos",
        "texto": "Apoyar inversiones industriales reductoras de contaminación, desarrollar una industria estratégica de equipos ambientales con presencia pública, fomentar energías alternativas y combustión más limpia y controlar la eliminación de residuos industriales.",
    },
    {
        "apartado": 2, "pagina": 15,
        "titulo": "Mejorar el transporte público urbano, la accesibilidad y la gestión ambiental de las ciudades",
        "texto": "Favorecer la intermodalidad y el transporte ferroviario de mercancías, mejorar la financiación del transporte público urbano, promover la gasolina sin plomo y el gas licuado, eliminar barreras urbanas, reducir el ruido, crear zonas verdes e impulsar planes de saneamiento de aguas y residuos sólidos.",
    },
    {
        "apartado": 2, "pagina": 16,
        "titulo": "Reforzar la prevención social y la formación policial contra la delincuencia",
        "texto": "Mantener el descenso de la criminalidad mediante acciones preventivas, asistenciales y educativas contra la marginalidad, junto con mayor formación general y especializada de la policía.",
    },
    {
        "apartado": 2, "pagina": 16,
        "titulo": "Equilibrar las inversiones culturales entre Madrid y Barcelona",
        "texto": "Reconocer la capitalidad cultural compartida entre Madrid y Barcelona, equilibrando las inversiones estatales en equipamientos e iniciativas culturales de proyección internacional en ambas ciudades.",
    },
    {
        "apartado": 2, "pagina": 16,
        "titulo": "Rejuvenecer el campo, mejorar el regadío y proteger las rentas rurales",
        "texto": "Profundizar las prejubilaciones agrarias coordinadas con ayudas a jóvenes agricultores, aplicar planes de sanidad animal y vegetal adaptados a la CEE, ampliar las zonas de regadío, compensar rentas en zonas de montaña y apoyar la industria agroalimentaria.",
    },
    {
        "apartado": 2, "pagina": 17,
        "titulo": "Renovar la flota pesquera, revisar la Seguridad Social y fomentar la acuicultura",
        "texto": "Mejorar la jubilación anticipada y la Seguridad Social de los pescadores, continuar la renovación de la flota, potenciar la investigación bio-oceánica para una explotación sostenible de caladeros e impulsar la acuicultura.",
    },
    {
        "apartado": 2, "pagina": 18,
        "titulo": "Ampliar los centros contra la drogodependencia y la lucha financiera contra el narcotráfico",
        "texto": "Reforzar las campañas preventivas sobre drogas, alcohol y tabaco —especialmente dirigidas a menores—, aumentar los centros públicos de desintoxicación y rehabilitación y ampliar los controles fiscales, financieros y patrimoniales contra el narcotráfico en cooperación internacional.",
    },
    {
        "apartado": 2, "pagina": 18,
        "titulo": "Fomentar la lectura, los equipamientos culturales y la presencia del catalán en el Senado y la CEE",
        "texto": "Potenciar la red de bibliotecas y equipamientos culturales, proteger las lenguas oficiales del artículo 3 de la Constitución, permitir el uso de las lenguas de las nacionalidades en el Senado y defender la presencia del catalán en el programa Lingua y en el Parlamento Europeo.",
    },
    {
        "apartado": 2, "pagina": 19,
        "titulo": "Aprobar una Ley del Deporte que separe deporte aficionado y profesional",
        "texto": "Garantizar la práctica deportiva, combatir la violencia y el dopaje, aprovechar el impulso de los Juegos Olímpicos de Barcelona y proponer una Ley del Deporte que diferencie nítidamente el deporte aficionado del profesional.",
    },

    # Bloque 3: Per l'enfortiment de la solidaritat i de la protecció social (p. 20-22)
    {
        "apartado": 3, "pagina": 20,
        "titulo": "Garantizar el subsidio hasta la jubilación a desempleados mayores de 45 años",
        "texto": "Asegurar que los parados mayores de 45 años no queden sin subsidio hasta la jubilación, rebajar la edad de acceso al subsidio agrario eventual (en los términos reconocidos para mayores de 55 años) y facilitar formación con subsidio, Escuelas-Taller, Casas de Oficios y becas de inserción para jóvenes.",
    },
    {
        "apartado": 3, "pagina": 21,
        "titulo": "Universalizar las pensiones, equiparar la mínima al salario mínimo y garantizar 14 pagas",
        "texto": "Universalizar el derecho a pensión, equiparar las pensiones mínimas al salario mínimo interprofesional, garantizar catorce pagas para todos los pensionistas y generalizar la revalorización automática para mantener el poder adquisitivo global.",
    },
    {
        "apartado": 3, "pagina": 21,
        "titulo": "Aprobar un Plan Gerontológico y ampliar residencias y vacaciones de mayores",
        "texto": "Incrementar las plazas sociosanitarias y residenciales temporales o definitivas, ampliar los programas de Vacaciones para la Tercera Edad y elaborar un Plan Gerontológico que coordine estas políticas.",
    },
    {
        "apartado": 3, "pagina": 21,
        "titulo": "Crear una pensión de invalidez de la Seguridad Social y reforzar la integración de minusválidos",
        "texto": "Ampliar servicios de rehabilitación, plazas para deficiencias graves y programas de inserción laboral, establecer una pensión de invalidez a partir de un determinado grado de minusvalía y cumplir la Ley de Integración Social de los Minusválidos.",
    },
    {
        "apartado": 3, "pagina": 22,
        "titulo": "Impulsar programas de reinserción social y un Plan Nacional de Desarrollo Gitano",
        "texto": "Combatir la precariedad extrema evitando conflictos competenciales entre administraciones, promover programas de reinserción con comunidades autónomas y corporaciones locales y elaborar un Plan Nacional de Desarrollo Gitano respetuoso con su cultura.",
    },

    # Bloque 4: Per l'aprofundiment de la democràcia, la igualtat i la participació (p. 23-25)
    {
        "apartado": 4, "pagina": 24,
        "titulo": "Regular el Consejo Económico y Social en 1990 y reforzar la participación laboral",
        "texto": "Proceder en 1990 a la regulación del Consejo Económico y Social, potenciar la negociación colectiva, fortalecer los derechos de información y consulta sobre empleo, tecnología y fusiones empresariales e impulsar fondos de inversión con participación de los trabajadores.",
    },
    {
        "apartado": 4, "pagina": 24,
        "titulo": "Regular el derecho de huelga y reforzar la inspección de seguridad e higiene",
        "texto": "Regular el derecho de huelga recogiendo los criterios del Tribunal Constitucional y compatibilizándolo con los servicios esenciales mediante acuerdos y códigos de conducta pactados, además de reforzar la inspección laboral y el marco de seguridad e higiene.",
    },
    {
        "apartado": 4, "pagina": 24,
        "titulo": "Aplicar medidas positivas de acceso al empleo y apoyar a mujeres maltratadas",
        "texto": "Fomentar la igualdad de oportunidades en la formación y en la inserción laboral de mujeres adultas con menor nivel de estudios, promover el reparto de responsabilidades familiares y mantener casas de acogida, programas de reinserción y atención policial especializada para víctimas de maltrato.",
    },
    {
        "apartado": 4, "pagina": 25,
        "titulo": "Fortalecer a los consumidores y aprobar una ley de asociaciones y fundaciones sociales",
        "texto": "Apoyar a las organizaciones de consumidores y al diálogo con los sectores productivos, impulsar el voluntariado social y las ONG y promover una nueva iniciativa legislativa sobre asociaciones y fundaciones de carácter social.",
    },

    # Bloque 5: Pel desenvolupament federalista de l'Estat de les Autonomies (p. 26-28)
    {
        "apartado": 5, "pagina": 26,
        "titulo": "Avanzar hacia un modelo federal con competencias claras y reforma de la Administración",
        "texto": "Establecer un reparto competencial claro y aceptado que permita ampliar las competencias estatutarias, reformar en profundidad la Administración central y periférica del Estado y articular la participación y corresponsabilidad autonómica en la política estatal.",
    },
    {
        "apartado": 5, "pagina": 27,
        "titulo": "Potenciar los municipios y consolidar la Ley de Haciendas Locales",
        "texto": "Transferir a los municipios aquellos servicios que puedan gestionar desde el nivel más cercano al ciudadano y consolidar su suficiencia financiera aplicando la Ley de Haciendas Locales y su participación estable en los ingresos del Estado.",
    },
    {
        "apartado": 5, "pagina": 27,
        "titulo": "Reformar el Senado como cámara de representación territorial con uso del catalán",
        "texto": "Reforzar el papel político de los senadores autonómicos y las competencias del Senado en la legislación sobre el modelo de Estado mediante la reforma de su Reglamento, haciendo realidad el uso del catalán en la próxima legislatura.",
    },
    {
        "apartado": 5, "pagina": 28,
        "titulo": "Aumentar la autonomía de gasto y la corresponsabilidad fiscal autonómica de cara a 1992",
        "texto": "Desplegar plenamente el acuerdo de financiación autonómica de noviembre de 1986 (vigente hasta 1991) y preparar el nuevo acuerdo de 1992 para ampliar significativamente la autonomía de gasto, avanzar en la corresponsabilidad fiscal y reforzar la solidaridad interregional.",
    },

    # Bloque 6: Els reptes del 92 (p. 29-30)
    {
        "apartado": 6, "pagina": 30,
        "titulo": "Elaborar un Plan Integral de Juventud y facilitar el acceso juvenil a la vivienda",
        "texto": "Coordinar la acción de gobierno en políticas juveniles mediante un Plan Integral que involucre a todas las administraciones y agentes sociales, incrementando los recursos para facilitar vivienda social a bajo precio y oferta adaptada a jóvenes.",
    },
    {
        "apartado": 6, "pagina": 30,
        "titulo": "Reducir el servicio militar a 9 meses y modernizar la prestación social sustitutoria",
        "texto": "Revisar la estructura de las Fuerzas Armadas para ganar eficacia con menos efectivos, reducir la duración del servicio militar de 12 a 9 meses con un Plan de Modernización y aplicar la misma reducción proporcional a la prestación social sustitutoria.",
    },
    {
        "apartado": 6, "pagina": 30,
        "titulo": "Impulsar el asociacionismo, la información juvenil y la regulación del artículo 22",
        "texto": "Ampliar la red de puntos de información juvenil, los programas de jóvenes creadores y turismo juvenil, homologar los estudios de animación sociocultural, apoyar a jóvenes del medio rural y regular el asociacionismo desarrollando el artículo 22 de la Constitución.",
    },

    # Bloque 7: Pau, desenvolupament i drets humans (p. 31)
    {
        "apartado": 7, "pagina": 31,
        "titulo": "Promover el desarme y el fin progresivo del riesgo nuclear",
        "texto": "Apoyar un modelo de seguridad colectiva que excluya la carrera de armamentos, facilite acuerdos efectivos de desarme y permita la desaparición progresiva del riesgo nuclear.",
    },
    {
        "apartado": 7, "pagina": 31,
        "titulo": "Reforzar la ONU para la paz en Oriente Medio y el Sáhara",
        "texto": "Colaborar en el fortalecimiento de las Naciones Unidas como órgano para la solución pacífica de los conflictos de Oriente Medio y del Sáhara, con total respeto al principio de autodeterminación de los pueblos.",
    },
    {
        "apartado": 7, "pagina": 31,
        "titulo": "Incrementar progresivamente la cooperación al desarrollo",
        "texto": "Aumentar de forma progresiva las asignaciones presupuestarias a la cooperación internacional para avanzar hacia los porcentajes reclamados por las organizaciones internacionales.",
    },
    {
        "apartado": 7, "pagina": 31,
        "titulo": "Reforzar la cooperación política europea y la ampliación gradual de la CE",
        "texto": "Impulsar la plena realización del Acta Única reforzando la cooperación política europea y apoyar la ampliación gradual de la Comunidad Europea a los países europeos que acepten sus funciones básicas.",
    },
]

CFG = {
    "id": "psc",
    "partido": "Partit dels Socialistes de Catalunya",
    "siglas": "PSC",
    "comunidad": "Cataluña",
    "color": "#e42a38",
    "claro": "#fecdd3",
    "programa": "Manifest electoral",
    "subtitulo": "Programa electoral del PSC para las elecciones generales del 29 de octubre de 1989",
    "elecciones": "Elecciones generales · 29 de octubre de 1989",
    "pdf": "/programas/psc-programa-29o-1989.pdf",
    "fuente": "https://www.socialistes.cat/wp-content/uploads/2022/03/1989_manifest_eleccions_generals_1989_cat.pdf",
    "paginas": 32,
    "unidad": "medida",
    "observaciones": [
        "El PDF oficial del archivo histórico del PSC (32 páginas, en catalán) es un documento escaneado con una capa OCR con erratas frecuentes.",
        "Se recogen los compromisos de los 7 bloques temáticos del manifiesto resumidos en castellano, con su número de página en el PDF (cubierta p. 2, presentación pp. 3-5, bloque 7 p. 31, contraportada en blanco p. 32).",
    ],
    "presentacion": (
        "El manifiesto electoral del PSC de 1989 se presenta tras siete años de gobierno socialista y la "
        "entrada de España en la Comunidad Europea, con el horizonte de 1992 (Mercado Único Europeo y Juegos "
        "Olímpicos de Barcelona). Propone consolidar el crecimiento económico con creación de empleo, mejorar "
        "los servicios públicos y las infraestructuras, ampliar la protección social, profundizar la democracia "
        "y avanzar en un desarrollo federalista del Estado de las Autonomías."
    ),
    "categorias": {
        1: "empleo",
        2: "infraestructuras",
        3: "social",
        4: "democracia",
        5: "territorio",
        6: "familia",
        7: "exterior",
    },
    "excepciones": {
        "innovacion": [2, 8, 9, 24],
        "exterior": [3],
        "fiscalidad": [10],
        "educacion": [11, 12],
        "sanidad": [13],
        "justicia": [14],
        "vivienda": [20, 21, 46],
        "energia": [22, 23],
        "seguridad": [26, 30],
        "identidad": [27, 31, 32],
        "rural": [28, 29],
        "empleo": [33, 38, 39],
        "defensa": [47],
        "administracion": [43, 45],
        "social": [34, 35, 36, 37, 40],
        "democracia": [41, 48],
    },
    "cifras": [
        {
            "valor": "16", "unidad": "años",
            "texto": "Edad hasta la que se amplía la escolaridad obligatoria",
            "contexto": "hasta los 16 años",
        },
        {
            "valor": "1992-2000", "unidad": "periodo",
            "texto": "Periodo del II Plan General de Carreteras",
            "contexto": "periodo 1992-2000",
        },
        {
            "valor": "45", "unidad": "años",
            "texto": "Edad a partir de la que se garantiza subsidio hasta la jubilación",
            "contexto": "mayores de 45 años no queden sin subsidio",
        },
        {
            "valor": "14", "unidad": "pagas",
            "texto": "Número de pagas anuales garantizadas para todos los pensionistas",
            "contexto": "catorce pagas",
        },
        {
            "valor": "9", "unidad": "meses",
            "texto": "Nueva duración del servicio militar (desde los 12 meses vigentes)",
            "contexto": "de 12 a 9 meses",
        },
    ],
    "plazos": [
        {"plazo": "1990", "texto": "Regulación del Consejo Económico y Social", "prueba": "en 1990"},
        {"plazo": "1992", "texto": "Nuevo acuerdo de financiación autonómica", "prueba": "de 1992"},
    ],
    "orden_plazos": ["1990", "1992"],
    "deroga": {},
}


def parse(_doc):
    return APARTADOS, PUNTOS


if __name__ == "__main__":
    prog_lib.ejecutar(CFG, parse)
