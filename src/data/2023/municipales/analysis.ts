import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the municipal elections of 28 May 2023. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'psoe-zamora': [
    {
      title: 'Igualdad e inclusión reúne 35 de las 94 propuestas (37 %)',
      text:
        'El quinto tema es el más largo con diferencia: 35 propuestas sobre personas LGTBIQ+, mayores, igualdad, discapacidad, educación e infancia. El siguiente, el de participación y deporte, tiene 13.',
      measureNumbers: [32, 35, 41, 47, 53],
    },
    {
      title: 'Mayores: una concejalía, un consejo local y un estatuto',
      text:
        'Cinco propuestas se dirigen a las personas mayores: crear una concejalía y un consejo local de los mayores, aprobar un Estatuto del Mayor, nuevos programas de autonomía con centros de día municipales en estudio, un programa contra la soledad no deseada y campañas sobre otras formas de vivir, como las viviendas compartidas.',
      measureNumbers: [35, 36, 37, 38, 39],
    },
    {
      title: 'Accesibilidad y lectura fácil como propuestas concretas',
      text:
        'Además de la accesibilidad universal, propone adaptar a lectura fácil la información del Ayuntamiento, una guía de turismo en lectura fácil, un mapa turístico en braille e intérpretes de lengua de signos y carteles en braille en los actos municipales.',
      measureNumbers: [9, 44, 45, 46, 65],
    },
    {
      title: 'Agua, residuos y energía: 14 propuestas de recursos y medio ambiente',
      text:
        'Los temas de medio ambiente y de gestión de recursos suman 14 propuestas: un plan de economía circular y contratación pública verde, una planta que convierta los biorresiduos en energía para el Ayuntamiento, contenedores marrones y un posible descuento en la tasa de basuras a quien más recicle.',
      measureNumbers: [15, 21, 22, 23, 14],
    },
    {
      title: 'Movilidad: autobuses sostenibles, carriles bici y aparcamientos disuasorios',
      text:
        'Seis propuestas tratan la movilidad: un plan de movilidad, autobuses más sostenibles con mejor recorrido y paradas, más carriles bici hacia los barrios y pueblos lejanos y aparcamientos disuasorios para que no se use el coche en el centro.',
      measureNumbers: [27, 28, 29, 30],
    },
    {
      title: 'Solo dos propuestas llevan cifra y una lleva plazo',
      text:
        'Las cifras son las 11 casas vacías de la avenida de Galicia que se dejarían a personas sin trabajo y las bibliotecas abiertas 24 horas en época de exámenes. El único plazo es la Estrategia de Adaptación al Cambio Climático 2030.',
      measureNumbers: [5, 61, 14],
    },
  ],
  'podemos-ssreyes': [
    {
      title: 'Tres de las diez propuestas son servicios gratuitos',
      text:
        'El resumen promete transporte público gratuito (minibuses, bicicletas eléctricas y patinetes), internet gratis en las zonas comunes de Sanse y atención psicológica y psiquiátrica gratuita.',
      measureNumbers: [5, 8, 9],
    },
    {
      title: 'Placas solares, reciclaje y arbolado: tres propuestas de ciudad verde',
      text:
        'Quiere que las casas, las pequeñas empresas y el Ayuntamiento usen energía de placas solares, dar ayudas económicas a quien recicle bien y plantar árboles y jardines en el centro, en el parque de La Marina, para evitar las altas temperaturas.',
      measureNumbers: [2, 4, 6],
    },
    {
      title: 'Vivienda y empleo, en dos frases cada una',
      text:
        'Para la vivienda propone nuevas casas baratas de alquiler y para el empleo crear puestos de trabajo y lograr que muchas empresas ofrezcan trabajo de calidad. Ninguna de las dos concreta cuántas viviendas, cuántos empleos ni en qué plazo.',
      measureNumbers: [1, 3],
    },
    {
      title: 'Dos propuestas hablan de la propia comunicación y de Apadis',
      text:
        'Una pide hacer neutral la revista La Plaza y adaptar un apartado a lectura fácil. La última propone reunirse con Apadis, la entidad que adaptó el documento, para buscar una solución a un problema que el texto no detalla.',
      measureNumbers: [7, 10],
    },
  ],
  'compromis-valencia': [
    {
      title: 'El capítulo de las personas reúne 196 de las 648 propuestas (30 %)',
      text:
        'El primer capítulo, «València, ciudad de las personas», agrupa seis apartados: servicios sociales (11 propuestas), educación (18), igualdad y diversidad (29), juventud (82), ciudad saludable (42) y deporte (14). Es el capítulo más largo; el siguiente, el de cultura, tiene 120.',
      measureNumbers: [1, 12, 59, 141, 183],
    },
    {
      title: 'La cultura festiva tiene 66 propuestas, el segundo apartado más largo',
      text:
        'Solo juventud (82) supera a la cultura festiva (66 propuestas, el 10 % del programa), por delante de ciudad saludable (42) y cultura (38). Va de las Fallas, con su bando, una ordenanza específica, ayudas y una delegación de medio ambiente en la Junta Central Fallera, a la reducción del impacto ambiental de las fiestas.',
      measureNumbers: [241, 242, 248, 253, 258],
    },
    {
      title: 'Vivienda: regular el alquiler, comprar a fondos y construir 200 pisos públicos',
      text:
        'El apartado de derecho a la vivienda tiene 16 propuestas. Entre ellas, aplicar la regulación del alquiler declarando València zona tensada, comprar con tanteo y retracto viviendas que vendan los fondos, construir 200 viviendas públicas en tres parcelas municipales, adquirir las de la SAREB, paralizar nuevas licencias de apartamentos turísticos y penalizar en el IBI las viviendas vacías.',
      measureNumbers: [611, 613, 614, 619, 623, 624],
    },
    {
      title: 'Energía: empresa municipal, alumbrado LED al 100 % y flota eléctrica',
      text:
        'La transición energética (14 propuestas) propone una empresa municipal de energía, comunidades energéticas, alcanzar el 100 % de alumbrado público en LED y de la flota municipal en vehículos eléctricos, y «pobreza energética cero». A ello se suman 20.000 árboles nuevos y placas solares en todas las escuelas infantiles y colegios públicos.',
      measureNumbers: [412, 418, 420, 421, 422, 320],
    },
    {
      title: '23 propuestas con cifra, 11 con plazo y cuatro que miran a 2030',
      text:
        'Entre 648 propuestas, 23 fijan una cifra y 11 un plazo. Cuatro apuntan a 2030: una València 100 % accesible, 28 millones de euros para jardines de barrio, un nuevo plan de vivienda y unas Fallas climáticamente neutras. Las demás cifras van de los 20.000 árboles al 0,7 % del presupuesto en cooperación.',
      measureNumbers: [169, 318, 609, 257, 320, 645],
    },
    {
      title: 'Cinco propuestas piden o exigen algo a otra administración',
      text:
        'Hay compromisos que dependen de la Generalitat o del Estado: el cierre de los CIE, un metro 24 horas los fines de semana, más dotación de la Conselleria de Sanidad en los pueblos, la derogación de la Ley Mordaza y una nueva ley de puertos. Además, 55 propuestas empiezan con «continuar», «seguir» o «mantener», porque el programa se presenta como continuación del gobierno actual.',
      measureNumbers: [35, 121, 458, 525, 558],
    },
  ],
  'teruel-existe-teruel': [
    {
      title: 'Ocho capítulos de dos o tres frases cada uno',
      text:
        'El programa en pictogramas tiene ocho capítulos (ciudadanía y servicios sociales, urbanismo y movilidad, economía, educación, promoción de la ciudad, gobierno abierto, deportes y salud, transición energética) y 17 propuestas.',
      measureNumbers: [1, 3, 5, 8, 10, 12, 15, 16],
    },
    {
      title: 'Un servicio de urgencias sociales abierto 24 horas, 7 días',
      text:
        'La única cifra del programa es el Servicio de atención continua de urgencias sociales, 24 horas, 7 días, con ayudas de alojamiento adecuadas.',
      measureNumbers: [1, 2],
    },
    {
      title: 'Un tranvía desde la estación al polígono Platea',
      text:
        'En movilidad pide mejor transporte urbano, buena conexión entre barrios y con el exterior, y conectar Teruel con el polígono Platea con un tranvía desde la estación.',
      measureNumbers: [3, 4],
    },
    {
      title: 'Escuelas infantiles y universidad para que la población se quede',
      text:
        'Propone una red de escuelas infantiles en la ciudad y sus barrios para fijar población y aumentar el alumnado, y dar importancia al Patronato de Estudios Universitarios para traer más títulos y másteres a la Universidad de Teruel.',
      measureNumbers: [8, 9],
    },
    {
      title: 'Concejalía de barrios, sociedad municipal y comunidades de energía',
      text:
        'En gestión pide una concejalía fuerte de barrios y una sociedad municipal con trabajadores del ayuntamiento para limpieza, jardines y pequeñas obras; en energía, un proyecto municipal de transición energética justa con comunidades de energía locales y movilidad eléctrica.',
      measureNumbers: [12, 13, 16, 17],
    },
  ],
  'teruel-existe-terriente': [
    {
      title: 'Siete propuestas en una página, con dos que recuerdan lo ya hecho',
      text:
        'El programa es una página con siete propuestas numeradas. Las cuatro primeras son compromisos (atención directa a los vecinos, recuperar el autobús, ayuda a domicilio y apoyo a jóvenes ganaderos y agricultores); las propuestas 6 y 7 presentan lo conseguido, no promesas nuevas.',
      measureNumbers: [1, 2, 3, 4, 6, 7],
    },
    {
      title: 'Contra la despoblación: vivienda, empleo, consultorio y colegio',
      text:
        'La propuesta 5 quiere atraer nuevos vecinos mejorando servicios básicos, vivienda digna, empleo, el consultorio médico y la posibilidad de tener colegio.',
      measureNumbers: [5, 6, 7],
    },
    {
      title: 'Cifras de obras ya hechas, no de compromisos futuros',
      text:
        'Las cifras del programa son logros: una residencia de mayores con 2 millones de euros y 18 puestos de trabajo, un colegio de 1,8 millones y 20 puestos, y unos 45 habitantes más en seis años. Ninguna propuesta lleva un plazo ni una cifra de compromiso.',
      measureNumbers: [6, 7],
    },
  ],
  'psc-vilassar': [
    {
      title: 'Casi un tercio de las medidas son de cultura, deporte y promoción de la vila',
      text:
        'De las 178 medidas, 61 están en el capítulo «Promoció personal, educació, cultura, salut i esports»: 40 de ellas se clasifican en «Lengua, cultura y memoria». Incluyen un nuevo teatro auditorio, la rehabilitación urgente del museo de la Marina y repensar los usos de Can Bisa y del Ateneu.',
      measureNumbers: [86, 87, 90, 91, 92],
    },
    {
      title: 'Vivienda: pacto local, vivienda pública en La Muralla y pisos vacíos',
      text:
        'El programa propone un pacto local por la vivienda con todas las fuerzas políticas y duración superior a una legislatura, promoción de vivienda pública en La Muralla, acuerdos con propietarios para alquilar pisos vacíos a precio asequible y prevenir la ocupación ilegal.',
      measureNumbers: [48, 127, 128, 129, 130],
    },
    {
      title: 'Participación: síndico municipal, regidor de barrio y presupuestos participativos',
      text:
        'El capítulo de atención al ciudadano y buen gobierno (20 medidas) se centra en desarrollar el Reglamento de Participación: poner en marcha sus órganos, el síndic de greuges municipal, el Registro de participación y un nuevo impulso a los presupuestos participativos, además de un regidor de barrio y una oficina de atención itinerante.',
      measureNumbers: [50, 51, 62, 63, 65, 69],
    },
    {
      title: 'Mayores: residencia pública, más plazas y Consejo de la experiencia',
      text:
        'El primer capítulo abre con la gent gran: una residencia pública en Vilassar, más plazas públicas en las residencias del pueblo, que los mayores vivan en su entorno, alquiler de habitaciones a jóvenes y estudiantes y un «Consell de l’experiència».',
      measureNumbers: [3, 4, 5, 6, 7],
    },
    {
      title: 'Seguridad: policía de proximidad y cámaras inteligentes',
      text:
        'Son ocho medidas: acercar la policía local, potenciar la policía de proximidad con mejor movilidad, formación y especialización, voluntarios de Protección Civil, agentes cívicos y cámaras inteligentes para controlar el incumplimiento de la ordenanza de vehículos.',
      measureNumbers: [42, 43, 44, 45, 47, 49],
    },
    {
      title: 'Sin cifras ni plazos, y con el compromiso de no subir impuestos',
      text:
        'Ninguna medida lleva una cifra o un plazo concretos. La única referencia fiscal es el control riguroso del gasto y la captación de nuevos recursos «para evitar incrementos impositivos».',
      measureNumbers: [52, 53],
    },
  ],
  'iu-municipios-pequenos': [
    {
      title: 'Seis de cada diez medidas son para asentar población',
      text:
        'De las 57 medidas del programa marco, 34 están en el bloque «Políticas para asentar población» (sanidad, empleo, fiscalidad, vivienda, cuidados y ocio). Los bloques de estatuto básico (9 medidas), infraestructuras (4) y patrimonio y turismo (8) y el de modelo territorial (2) son mucho más cortos.',
      measureNumbers: [12, 16, 22, 24, 35, 39],
    },
    {
      title: 'Un estatuto propio para los municipios pequeños y las entidades locales menores',
      text:
        'El primer bloque pide reformar el artículo 138 de la Constitución para incluir la despoblación, aprobar un Estatuto de Municipios de Reducida Dimensión con al menos un 1 % del PIB anual contra la despoblación, reformar el artículo 24 bis de la ley de régimen local y crear un fondo incondicionado para las entidades de ámbito territorial inferior al municipio.',
      measureNumbers: [1, 2, 3, 4, 5],
    },
    {
      title: 'Vivienda: diez medidas, con compra forzosa, expropiación y más IBI a las vacías',
      text:
        'Es el apartado con más medidas del bloque 3 (10 de 34). Combina un fondo autonómico de vivienda, alquiler público que no supere el 30 % de los ingresos, venta forzosa y expropiación de viviendas abandonadas, incremento del IBI a las vacías y cesión gratuita entre particulares a cambio de mantenimiento.',
      measureNumbers: [24, 25, 26, 27, 28, 31],
    },
    {
      title: 'Fiscalidad diferenciada para el medio rural',
      text:
        'Propone tributos ambientales sobre grandes proyectos en zonas rurales (minería, megaparques fotovoltaicos y eólicos, ganadería intensiva, plantas de residuos) y una fiscalidad de discriminación positiva en IRPF, Sociedades y cotizaciones para atraer autónomos y empresas.',
      measureNumbers: [22, 23],
    },
    {
      title: 'Cuidados como empleo público y alternativa a la residencia',
      text:
        'Cinco medidas tratan de los cuidados: bolsas de cuidado a domicilio, empleo público en los sectores de cuidados, servicios de autonomía personal y dependencia, y cuidado en el hogar y en pequeños centros locales como alternativa al modelo de residencia, para fijar población.',
      measureNumbers: [35, 36, 37, 38, 40],
    },
    {
      title: 'Compromisos medibles: 1 % del PIB, 30 % de los ingresos, 30 minutos y 100 megas',
      text:
        'Solo cuatro medidas llevan una cifra: el 1 % del PIB anual contra la despoblación, el tope del 30 % de los ingresos en el alquiler público, el acceso a los servicios básicos en 30 minutos como máximo y 100 megabytes de conexión en todas las zonas. Ninguna lleva un plazo ni deroga una ley.',
      measureNumbers: [2, 25, 47, 49],
    },
  ],
  'cs': [
    {
      title: 'Un manifiesto en prosa: 16 compromisos sin cifras, plazos ni leyes a derogar',
      text:
        'El Programa Marco de Ciudadanos para el 28M son 14 páginas de texto corrido, en seis apartados. Los compromisos se formulan casi siempre como «allí donde gobernemos» y ninguno fija una cifra, un plazo o una ley que derogar: son orientaciones, no medidas concretas.',
      measureNumbers: [1, 2, 6, 8, 12],
    },
    {
      title: 'Las familias y la conciliación, primero',
      text:
        'El segundo apartado asegura que nadie tenga que elegir entre avanzar profesionalmente y formar una familia, y promete ampliar la cobertura de la sanidad pública para la reproducción asistida y acercar a todos los municipios los servicios sanitarios y asistenciales para la infancia y los mayores.',
      measureNumbers: [2, 3, 4],
    },
    {
      title: 'Una administración que concede permisos y licencias de forma automática',
      text:
        'El compromiso más concreto del documento es dar la vuelta al modelo administrativo para que la mayoría de permisos, licencias o prestaciones se concedan automáticamente y la administración los verifique después. Lo acompaña de más administración digital, auditorías internas, la supresión de organismos inútiles y menos cargos designados a dedo.',
      measureNumbers: [14, 15, 16],
    },
    {
      title: 'Sanidad, educación y empleabilidad joven, sin medidas concretas',
      text:
        'Promete fortalecer la sanidad pública, impulsar reformas educativas con «más espacios de libertad» y más ayudas para quien más las necesite, y reforzar la formación para la empleabilidad de los jóvenes, pero sin concretar medidas, importes ni calendarios.',
      measureNumbers: [7, 8, 9],
    },
    {
      title: 'Europeísmo y apoyo a pymes y autónomos',
      text:
        'En economía defiende la Unión Europea y su Mercado Único, promete una contratación más ágil y transparente de autónomos y pequeñas empresas por parte de los entes locales y la colaboración público-privada con las pymes.',
      measureNumbers: [10, 11, 12],
    },
  ],
  'pspv-valencia': [
    {
      title: 'La ciudad de los 15 minutos y la movilidad suman un cuarto de las propuestas',
      text:
        'Los dos temas de ciudad y movilidad tienen 7 de las 28 propuestas (25 %): renovar la Plaza del Ayuntamiento y crear supermanzanas, dos corredores verdes, una red de autobuses exprés y ampliar tres líneas de MetroValencia.',
      measureNumbers: [6, 9, 10, 12, 11],
    },
    {
      title: 'Vivienda: 2.500 pisos de alquiler accesible y el 20 % para jóvenes',
      text:
        'El tema del hogar promete 2.500 nuevas viviendas de alquiler accesible, el 20 % de ellas para jóvenes, y poner en alquiler las de la SAREB en València. Añade regular los precios del alquiler, frenar los apartamentos turísticos con un impuesto a Airbnb y evitar que organizaciones compren barato para alquilar caro y expulsar a vecinos.',
      measureNumbers: [13, 14, 15, 16],
    },
    {
      title: 'Cuatro propuestas son medidas fiscales',
      text:
        'Cuatro de las 28 propuestas tocan los impuestos: una tasa turística, pagar más Impuesto de Bienes Inmuebles a quien tiene muchas viviendas vacías, un impuesto a la empresa Airbnb y un descuento del IBI en viviendas de personas con discapacidad.',
      measureNumbers: [5, 13, 15, 27],
    },
    {
      title: 'Cinco cifras concretas: cierre a las 8 de la tarde, jornada de 4 días y un centro social por cada 50.000 habitantes',
      text:
        'Las cifras son pocas y de naturaleza distinta: 2.500 viviendas, 20 de cada 100 para jóvenes, el cierre de los grandes centros comerciales a las 8 de la tarde, la jornada laboral de 4 días y un centro municipal de servicios sociales por cada 50.000 habitantes.',
      measureNumbers: [14, 4, 25],
    },
    {
      title: 'Mayores y cuidados: bancos con atención presencial, residencias y ayudas para cuidadores',
      text:
        'Obligar a los bancos que trabajan con el Ayuntamiento a mantener oficinas con atención presencial, construir residencias y centros de día y programas de ocio y ayudas de comedor para quienes cuidan a familiares dependientes. También extiende los derechos de las familias numerosas a las monomarentales y monoparentales.',
      measureNumbers: [23, 24, 26, 28],
    },
  ],
  'compromis-calp': [
    {
      title: 'Cuarenta y ocho propuestas en once apartados, con tres de seis propuestas',
      text:
        'El programa de Calp es un folleto de seis páginas con 48 propuestas de una sola frase. Los apartados más largos tienen seis cada uno: urbanismo, medio ambiente y vivienda; servicios sociales, mayores e igualdad; y «Més propostes». Esports solo tiene dos.',
      measureNumbers: [13, 19, 43, 37, 38],
    },
    {
      title: 'Turismo: tasa turística, renovación de hoteles y límites al alquiler',
      text:
        'El programa combina la defensa de un turismo sostenible con una tasa turística para financiar infraestructuras y servicios, el «Pla Renove» de los hoteles frente a nueva construcción y declarar Calp «zona tensionada» para limitar el precio del alquiler.',
      measureNumbers: [9, 11, 25, 26, 28],
    },
    {
      title: 'Más centros de salud y escuelas',
      text:
        'Los apartados de sanidad y educación suman ocho propuestas: un segundo centro de salud con todas las especialidades, un plan de salud mental con psicólogo municipal, apoyo a la reversión pública del departamento de salud de Dénia, acelerar la construcción del segundo IES y del colegio Gargasindi, un nuevo colegio de infantil y primaria y la rehabilitación del IES Ifach.',
      measureNumbers: [1, 2, 4, 5, 6, 8],
    },
    {
      title: 'Transporte público gratuito para menores de 30 años y placas solares municipales',
      text:
        'En movilidad pide más líneas y frecuencias de transporte público, transporte gratuito para menores de 30 años con bonificaciones para el resto, solicitar la cesión de la N332 para mejorar los accesos y placas solares en todos los tejados municipales.',
      measureNumbers: [29, 30, 31, 32],
    },
    {
      title: 'Jóvenes: cine, punto joven y becas hasta los 35 años',
      text:
        'Joventut tiene cuatro propuestas: reabrir el antiguo cine Victoria como espacio público, actividades semanales de ocio, un punto joven con becas, alquiler y formación, y becas para el carnet de conducir y otros títulos para menores de 35 años.',
      measureNumbers: [39, 40, 41, 42],
    },
    {
      title: 'Ni plazos ni cifras de gasto',
      text:
        'Ninguna de las 48 propuestas fija un plazo ni una cantidad de dinero. Los únicos números son los límites de edad de dos ayudas (menores de 30 años en el transporte y de 35 en las becas) y la numeración de las propuestas.',
      measureNumbers: [30, 42, 12],
    },
  ],
  'compromis-alacant': [
    {
      title: 'La cultura y el patrimonio son el apartado más largo',
      text:
        'El apartado de patrimonio y cultura reúne 19 de las 163 propuestas (el 12 %), más que servicios sociales (16), buen gobierno (14) o movilidad (13). Incluye ampliar el Museo de la Ciudad, buscar la declaración de Patrimonio de la Humanidad para las fortalezas de la huerta, recuperar los depósitos de la Británica y comprar los cines Astoria e Ideal junto con la Diputación.',
      measureNumbers: [145, 148, 153, 155, 157],
    },
    {
      title: 'Diez propuestas de vivienda, con impuesto a los grandes tenedores y mesa antidesahucios',
      text:
        'El apartado de vivienda tiene diez propuestas: más vivienda social con alquileres según la renta, el proyecto «alquiler seguro» con una bolsa de pisos privados, el modelo Housing First para personas sin hogar y gravámenes fiscales a los grandes tenedores de viviendas vacías. El apartado cierra con la constitución de una mesa antidesahucios.',
      measureNumbers: [31, 34, 36, 39, 40],
    },
    {
      title: 'Movilidad: peatonalizar, pacificar y pedir a la Generalitat el TRAM',
      text:
        'Movilidad suma 13 propuestas. Combina un plan de peatonalización del centro, más carriles bici, zonas de bajas emisiones y una tarjeta de transporte unitaria metropolitana con peticiones a otras administraciones: ampliar la red del TRAM y crear una agencia metropolitana de la movilidad.',
      measureNumbers: [91, 92, 95, 96, 98, 102],
    },
    {
      title: 'Bienestar animal tiene su propio apartado, con un municipio libre de caza',
      text:
        'Siete propuestas de bienestar animal, el 4 % del total: avanzar hacia el sacrificio cero, esterilizar las colonias de gatos, mejorar la ordenanza de tenencia y protección, prohibir la caza en los espacios por donde transitan personas y declarar Alicante municipio libre de caza. La taxonomía común no tiene una categoría propia para esto y estas propuestas van a «Campo, mar y mundo rural».',
      measureNumbers: [124, 126, 128, 129, 130],
    },
    {
      title: 'Apenas cifras y plazos: 10 %, 0,7 % y un plan 2023-2027',
      text:
        'De 163 propuestas, solo dos fijan una cifra: llevar hasta el 10 % de las inversiones a decisión de las juntas de distrito y acercarse al 0,7 % del presupuesto en cooperación al desarrollo. Dos planes llevan el periodo 2023-2027 (turismo y dinamización comercial), y una propuesta deroga expresamente la «ordenanza de la vergüenza».',
      measureNumbers: [8, 27, 28, 140, 144],
    },
    {
      title: 'Muchas propuestas dependen de otras administraciones',
      text:
        'Trece propuestas citan a la Generalitat, a una de sus Consellerias o al servicio autonómico de empleo (Labora): desde desbloquear el Plan Convivint hasta pedir la ampliación del TRAM o declarar Tabarca reserva de la biosfera. Además, el programa propone un pacto por Alicante con una agenda de reivindicaciones ante el Estado y la Generalitat.',
      measureNumbers: [14, 24, 96, 121, 132],
    },
  ],
  'bng': [
    {
      title: 'Gran parte del programa se dirige a la Xunta',
      text:
        'Siete de las 85 medidas piden o exigen algo a la Xunta de Galicia: inversiones en centros de enseñanza y ciclos formativos, apoyo financiero para un centro de día, competencias en dependencia, mejoras sanitarias en el Val Miñor, una residencia pública mancomunada y un conservatorio de grado profesional.',
      measureNumbers: [21, 38, 40, 79, 80, 81],
    },
    {
      title: 'Gestión pública directa y fiscalidad progresiva',
      text:
        'El primer capítulo defiende la gestión pública y directa de los servicios municipales, convocar nuevos concursos de las concesiones terminadas que siguen prestándose en precario y aplicar una política de impuestos justa y progresiva, además de captar fondos de otras administraciones, incluidos los Next Generation.',
      measureNumbers: [3, 5, 6],
    },
    {
      title: 'Cooperación con los concellos del Val Miñor',
      text:
        'El último capítulo (9 medidas) apuesta por una visión supramunicipal con los tres concellos: reforzar la Mancomunidad, ampliar los servicios de gestión mancomunada, modificar sus estatutos, un conservatorio, una piscina y un centro de animales abandonados.',
      measureNumbers: [77, 78, 80, 81, 83],
    },
    {
      title: 'Regeneración de la foz del Miñor, el río Muíños y los montes',
      text:
        'Las medidas ambientales nombran lugares concretos: un plan de regeneración integral de la foz del Miñor y su marisma, el saneamiento del río Muíños, la ampliación del espacio dunar de Lourido-Panxón y la sustitución del monocultivo de eucalipto por especies autóctonas.',
      measureNumbers: [57, 58, 59, 60],
    },
    {
      title: 'Urbanismo: nuevo plan general, vivienda protegida y alquiler',
      text:
        'El BNG pide aprobar un Plan Xeral de Ordenación Municipal y exigir una nueva exposición pública diez años después de la anterior, además de promover vivienda protegida y estimular el mercado de alquiler sobre el patrimonio inmobiliario existente.',
      measureNumbers: [66, 67, 68, 69],
    },
    {
      title: 'Sin cifras ni calendario',
      text:
        'Ninguna de las 85 medidas fija un importe, un porcentaje ni una fecha de cumplimiento. Los compromisos son de dirección (reforzar, promover, demandar, estudiar) y lo más cercano a un calendario es el plan económico para el mandato completo que propone la medida 3.',
      measureNumbers: [3, 5, 6, 66],
    },
  ],
  'mas-madrid': [
    {
      title: 'Diez de las 24 propuestas son de deporte',
      text:
        'El capítulo trata la salud y el deporte municipal: bono deporte para todos los espacios deportivos municipales, actividad al aire libre, accesibilidad de los centros deportivos, plan de inversiones en instalaciones básicas, nuevos equipamientos en los barrios con más carencias, una piscina de verano por distrito, pistas para el deporte asociativo, fisioterapia deportiva en cada distrito y deporte inclusivo.',
      measureNumbers: [12, 15, 16, 17, 24],
    },
    {
      title: 'Reforzar Madrid Salud y extender los centros de salud comunitaria',
      text:
        'Varias propuestas redimensionan el organismo autónomo Madrid Salud: pedir una OPE extraordinaria y una tasa de reposición del 100 %, integrarlo en el Área de Servicios Sociales y extender los Centros Municipales de Salud Comunitaria hasta uno por distrito y luego uno por cada 100.000 habitantes en cuatro años.',
      measureNumbers: [6, 7, 8, 10],
    },
    {
      title: 'Un consorcio de salud con la Comunidad de Madrid',
      text:
        'El programa propone crear un consorcio entre Ayuntamiento y Comunidad, con presencia de la sociedad civil organizada, para redefinir funciones, eliminar duplicidades y vigilar los espacios compartidos (salud pública, emergencia extrahospitalaria, adicciones). La propuesta aparece en la 5 y se repite dentro de la 6, y la 22 plantea colaborar con la Comunidad en la lucha contra el VIH.',
      measureNumbers: [5, 6, 22],
    },
    {
      title: 'Cuatro cifras y tres plazos',
      text:
        'Las propuestas con cifra son 150 km de carriles bici protegidos en un año, un Centro de Salud Comunitaria por cada 100.000 habitantes, la apertura del 50 % de las bases del SAMUR PC en horario nocturno y fines de semana, y una tasa de reposición del 100 % para Madrid Salud. Los plazos son el primer año, la inmediatez de la OPE extraordinaria y los cuatro años del plan de centros de salud.',
      measureNumbers: [2, 6, 8, 9],
    },
    {
      title: 'Alimentación, apuestas y suicidio: salud pública fuera del hospital',
      text:
        'Más allá del deporte y de los servicios sanitarios, el capítulo regula la alimentación en comedores escolares y centros municipales (con huevos 100 % libres de jaulas), plantea una moratoria de licencias de casas de apuestas y un plan municipal de prevención del suicidio.',
      measureNumbers: [3, 20, 21, 23],
    },
  ],
  'adelante': [
    {
      title: 'Casi una de cada cinco medidas va a clima, movilidad y energía',
      text:
        'El capítulo «Municipios saludables y comprometidos con el cambio climático» reúne 59 de las 307 medidas (19 %), el mayor del programa, por delante de la economía social (43) y de educación, cultura y deporte (39). Mezcla arbolado y parques con energía renovable, movilidad y residuos: autoabastecimiento energético con renovables locales, una empresa eléctrica municipal, una red de carriles bici y la zona azul de gestión pública.',
      measureNumbers: [31, 44, 52, 59, 63],
    },
    {
      title: 'Vivienda: declarar Málaga zona tensionada y ampliar el parque público',
      text:
        'El capítulo de vivienda (24 medidas) propone declarar Málaga «zona tensionada» por el aumento de precios, destinar al menos el 50 % de la promoción pública de vivienda al alquiler público, dedicar todo el Patrimonio Municipal de Suelo a vivienda pública y adquirir el derecho de uso de viviendas vacías para alquilarlas. Añade una moratoria en nuevas viviendas y apartamentos turísticos.',
      measureNumbers: [131, 140, 142, 144, 147],
    },
    {
      title: 'El turismo se grava y se limita',
      text:
        'Cuatro medidas concretan un freno a la vivienda turística: una tasa turística proporcionada al impacto, la moratoria de viviendas turísticas que operen de forma ilegal, una tasa anual especial para las viviendas de uso turístico y la moratoria de nuevas autorizaciones de viviendas y apartamentos turísticos.',
      measureNumbers: [115, 119, 120, 147],
    },
    {
      title: 'Economía social, banca municipal y moneda local',
      text:
        'El capítulo económico (43 medidas, el segundo del programa) apuesta por la economía social y solidaria: una lanzadera de cooperativas, contratos reservados a empresas de la economía social, un banco o caja de ahorros municipal o cooperativa de crédito, una moneda complementaria local y un banco de tiempo municipal.',
      measureNumbers: [100, 102, 126, 127, 128],
    },
    {
      title: 'Participación y transparencia abren el programa',
      text:
        'Las 20 medidas del primer capítulo cubren consultas populares, una mesa ciudadana permanente, urbanismo participativo, un registro obligatorio de lobbies y presupuestos participativos con el 3 % del presupuesto municipal.',
      measureNumbers: [7, 9, 12, 13, 17],
    },
    {
      title: 'Pocas cifras y casi ningún plazo',
      text:
        'Solo siete medidas fijan un objetivo cuantificado (3 % del presupuesto para presupuestos participativos, 2 % para la juventud, 10 % para servicios sociales, 1 trabajador social por 1.700 habitantes, 80 km de carriles bici, 50 % de la promoción pública al alquiler y 95 % de bonificación del IBI a las viviendas protegidas de alquiler) y solo dos tienen plazo, de modo que casi todo el programa queda sin calendario.',
      measureNumbers: [17, 140, 182, 212, 213, 291],
    },
  ],
  'pnv': [
    {
      title: 'Competitividad industrial, talento y gestión pública concentran la mitad del programa',
      text:
        'Los bloques de pueblos y territorios competitivos (13 de los 48 compromisos) y gestión abierta y eficiente (10) encabezan el programa marco municipal y foral 2023-2027, seguidos por cohesión y solidaridad (9).',
      measureNumbers: [1, 2, 3, 40],
    },
    {
      title: 'Arraigo industrial, atracción de talento y cooperación interinstitucional vasca',
      text:
        'Propone revitalizar el tejido empresarial e industrial desde ayuntamientos y diputaciones forales, retener y atraer talento investigador y técnico y ampliar la escala del espacio económico vasco mediante el trabajo en red.',
      measureNumbers: [1, 3, 6, 8],
    },
    {
      title: 'Nuevo modelo de cuidados, transición sostenible y cohesión social',
      text:
        'Dedica nueve compromisos a cohesión y solidaridad —nuevo modelo de cuidados, atención a la soledad e integración de migraciones— junto con transición energético-ecológica y sostenibilidad en pueblos y ciudades.',
      measureNumbers: [14, 19, 26],
    },
    {
      title: 'Euskera, seguridad coordinada, escucha activa y fiscalidad foral',
      text:
        'Combina la promoción del euskera y la cultura local con un sistema de seguridad coordinado entre instituciones, escucha activa ciudadana, empleo público profesional y política fiscal orientada al desarrollo humano sostenible.',
      measureNumbers: [31, 32, 36, 42],
    },
  ],
  'podemos': [
    {
      title: 'Atención Primaria al 25 % (400 €/hab) y moratoria a nuevos conciertos sanitarios',
      text:
        'Fija en el 25 % del gasto sanitario y al menos 400 euros por habitante y año la financiación de Atención Primaria, propone una moratoria absoluta a conciertos y externalizaciones sanitarias y exige desprivatizar comedores escolares y servicios públicos.',
      measureNumbers: [1, 3, 6, 12],
    },
    {
      title: 'Renta Garantizada de 700 € individuales y 1.400 € para familias con dos menores',
      text:
        'Plantea una Renta Garantizada autonómica de 700 euros mensuales para una persona sola, 1.400 euros para dos adultos y dos menores y un complemento de 100 euros por cada menor de 0 a 18 años compatible con el empleo.',
      measureNumbers: [16, 18, 19],
    },
    {
      title: 'Inmobiliarias públicas, tope a pisos turísticos y transporte público gratuito',
      text:
        'Propone crear inmobiliarias públicas y un parque de alquiler social, limitar los alojamientos turísticos por distrito y hacer permanente la gratuidad del transporte público autonómico y municipal con al menos dos viajes diarios en la España vaciada.',
      measureNumbers: [26, 31, 32, 66],
    },
    {
      title: 'Igualdad, derechos LGTBI y fiscalidad progresiva lideran las 94 propuestas',
      text:
        'Los bloques de igualdad y cuidados (15 propuestas), fiscalidad progresiva y verde (10), derechos LGTBI (9) e intervención de mercados y empresas públicas (9) concentran casi la mitad del programa marco 28M.',
      measureNumbers: [36, 40, 75, 85],
    },
  ],
  'iu': [
    {
      title: 'Dos derogaciones estructurales: LRSAL y Ley de Estabilidad Presupuestaria',
      text:
        'Abre pidiendo derogar la Ley de Racionalización y Sostenibilidad de la Administración Local (LRSAL) y la LOEPSF para recuperar autonomía municipal y poder invertir los superávits locales en servicios públicos.',
      measureNumbers: [1, 2, 4],
    },
    {
      title: '2,5 % del PIB para financiación municipal, IBI progresivo y «tasa Amazon»',
      text:
        'Propone elevar la participación municipal en los ingresos del Estado al 2,5 % del PIB (+8.000 M€ anuales), las participaciones autonómicas al 1 % del PIB, un IBI progresivo con recargo a viviendas vacías y una tasa a entregas online de operadores que facturen más de un millón.',
      measureNumbers: [5, 6, 8, 12],
    },
    {
      title: 'Residuos, agua, movilidad y remunicipalización de servicios esenciales',
      text:
        'El bloque de residuos, agua y movilidad reúne 49 de las 232 medidas, seguido por cultura democrática y laica (27) y servicios públicos esenciales (23), con estrategia para estudiar la municipalización de servicios básicos.',
      measureNumbers: [32, 42, 48, 85],
    },
    {
      title: 'Democracia participativa, vivienda pública, derechos feministas y LGTBIQA+',
      text:
        'Incluye una Carta de Derechos de Participación ciudadana con consultas populares, planes de empleo local directo, Zonas de Bajas Emisiones y Puntos Violeta junto a medidas de igualdad, juventud y derechos de los animales.',
      measureNumbers: [14, 19, 85, 120],
    },
  ],
  'psoe': [
    {
      title: 'Ciudad de los 15 minutos, flotas cero emisiones y 100 litros de mínimo vital hídrico',
      text:
        'Abre con el modelo de ciudad de los 15 minutos a pie o en bicicleta hasta los servicios básicos, zonas de bajas emisiones desde 20.000 habitantes, flotas municipales de transporte público de cero emisiones y un mínimo vital de 100 litros de agua diarios por habitante.',
      measureNumbers: [1, 31, 32, 36],
    },
    {
      title: '550 medidas centradas en urbanismo, diversidad, vivienda y empleo local',
      text:
        'Los apartados más extensos son urbanismo («Una manera diferente de hacer ciudad», 32 medidas), Diversidad e Igualdad de Trato (29), Vivienda (26) y Empleo (24), acompañados de un anexo específico para diputaciones, cabildos y consejos insulares.',
      measureNumbers: [1, 75, 120, 545],
    },
    {
      title: 'Regeneración de barrios, vivienda asequible y envejecimiento activo',
      text:
        'Combina la rehabilitación de barrios vulnerables y vivienda asequible con planes locales de empleo, políticas contra la soledad no deseada y programas municipales de envejecimiento activo.',
      measureNumbers: [6, 75, 120, 250],
    },
    {
      title: 'Gestión preferentemente municipal del agua y transición climática local',
      text:
        'Defiende la gestión preferentemente municipal del ciclo urbano del agua, la renaturalización urbana y la adaptación climática de pueblos y ciudades en coordinación con las diputaciones y cabildos.',
      measureNumbers: [36, 40, 440, 545],
    },
  ],
  erc: [
    {
      title: 'El mundo rural abre el programa',
      text: 'El primer tema, «El país sencer», trata el equilibrio entre ciudades y pueblos y reúne 169 de las 1.215 propuestas (14 %), más que ningún otro tema. Repite la idea de mancomunar servicios y de trabajar a escala comarcal.',
      measureNumbers: [1, 2, 7],
    },
    {
      title: 'Energía y agua en manos de los municipios',
      text: 'Propone municipalizar la producción y la gestión de la energía renovable y la gestión del agua, crear agencias locales de energía y comunidades energéticas, y avanzar con cooperativas de consumo hacia un modelo 100 % renovable.',
      measureNumbers: [161, 162, 163, 524],
    },
    {
      title: 'Vivienda: censo de pisos vacíos y reserva para jóvenes',
      text: 'Pide un censo municipal de viviendas vacías, destinar a jóvenes el 30 % de la vivienda protegida pública, una oficina de vivienda en los municipios de más de 20.000 habitantes y convertir oficinas en vivienda de alquiler asequible.',
      measureNumbers: [761, 785, 769, 772, 753],
    },
    {
      title: 'El ayuntamiento como actor de la política lingüística',
      text: 'Un tema entero sobre el catalán plantea una concejalía de Política Lingüística, programas para quienes no lo entienden o no se atreven a hablarlo y apoyo a los comercios que atienden en catalán.',
      measureNumbers: [958, 952, 983],
    },
    {
      title: 'Más dinero y más autonomía frente al Estado',
      text: 'Reclama derogar la ley de racionalización y sostenibilidad de la Administración local (LRSAL), más autonomía fiscal, que los ayuntamientos gestionen más del 20 % del gasto público y suprimir el artículo 71 de la ley de bases de régimen local, que limita las consultas.',
      measureNumbers: [201, 208, 209, 174],
    },
    {
      title: 'Muchas intenciones y muy pocas cifras',
      text: '289 de las 1.215 propuestas (24 %) empiezan por «Promoure», «Impulsar» o «Fomentar», y solo 6 fijan un compromiso con una cifra, como una recogida selectiva de más del 60 % de los residuos o el 0,7 % de los recursos propios para cooperación.',
      measureNumbers: [145, 938, 785, 228],
    },
  ],
  upn: [
    {
      title: 'Sanidad y servicios sociales concentran un tercio del programa',
      text: 'Sanidad (148 medidas) y servicios sociales, dependencia y discapacidad (115) suman 263 de las 803 medidas (33 %). Promete recortar un 65 % la lista de espera de primera consulta sanitaria, de 60.000 a 20.000 personas.',
      measureNumbers: [369, 583, 585, 668],
    },
    {
      title: 'Derogar el Mapa Local y dar Carta de Capitalidad a Pamplona y Tudela',
      text: 'El apartado de desarrollo local plantea derogar la Ley Foral 4/2019 de Reforma de la Administración Local, aprobar un nuevo Plan de Inversiones Locales y dotar de Carta de Capitalidad con presupuesto propio a Pamplona y Tudela.',
      measureNumbers: [234, 239, 241],
    },
    {
      title: 'Rebajas fiscales: Patrimonio al 100 % y Sociedades al 24 %',
      text: 'Propone deflactar el IRPF, bonificar al 100 % el Impuesto de Patrimonio, bajar Sociedades al 24 % (22 % para pequeñas empresas) y crear deducciones directas para familias con hijos y una ayuda de 1.000 euros por nacimiento.',
      measureNumbers: [93, 104, 105, 743],
    },
    {
      title: 'TAV por Ezkio, Canal de Navarra y 6.000 viviendas protegidas',
      text: 'Prioriza la conexión del TAV con la Y Vasca por Ezkio y la eliminación del bucle ferroviario de Pamplona, acelerar la 2ª fase del Canal de Navarra y construir 6.000 viviendas protegidas movilizando suelo como Donapea y el PSIS del TAV.',
      measureNumbers: [152, 153, 163, 764, 765],
    },
    {
      title: 'Más Policía Foral y defensa del Régimen Foral',
      text: 'Plantea ampliar la Policía Foral hasta 1.500 efectivos manteniendo la colaboración con Guardia Civil y Policía Nacional, reformar la Ley Foral de Símbolos y revisar la normativa del euskera en la Administración.',
      measureNumbers: [334, 1, 312],
    },
  ],
};
