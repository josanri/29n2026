import type { KeyFinding } from '@/lib/election-data';

/** Key findings of the programs of the 28 de abril de 2019, by program id. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'iu': [
    {
      title: '1.523 propuestas en 17 partes, con el empleo, los servicios públicos y la educación a la cabeza',
      text:
        'Es un programa extenso y detallado: sus propuestas son las viñetas de cada apartado. Las partes con más propuestas son «Servicios públicos de calidad que protejan derechos» (177), «Las personas y el empleo en el centro de la economía» (157) y «Educación pública, gratuita, inclusiva y democrática» (146). Solo la cultura suma 104 propuestas, más que todo el modelo productivo (59). La parte de derechos LGTBI (113) tiene más propuestas que la de sanidad (111).',
      measureNumbers: [232, 406, 764, 818, 819],
    },
    {
      title: '19 propuestas derogan una norma concreta',
      text:
        'Entre ellas, las reformas laborales del PP y del PSOE, la LOMCE, la Ley de Seguridad Ciudadana 4/2015, la Ley de Extranjería, la Ley 23/2013 del factor de sostenibilidad de las pensiones y la Ley 27/2013 de racionalización de la Administración local. También pide derogar los acuerdos con el Vaticano y otras confesiones religiosas para dejar la religión fuera del currículo escolar.',
      measureNumbers: [215, 406, 415, 764, 1090, 1277, 1383],
    },
    {
      title: 'Menos horas, un salario mínimo del 60 % del medio y un millón de empleos directos',
      text:
        'El programa propone una jornada normal de 35 horas semanales, un salario mínimo de al menos el 60 % del salario medio (1.176 euros al mes en 14 pagas), un salario máximo de diez veces el más bajo de la empresa, indemnizaciones por despido de hasta 45 días y la creación directa de un millón de puestos de trabajo en el primer año.',
      measureNumbers: [119, 121, 125, 134, 232],
    },
    {
      title: 'Impuestos más altos arriba y un fraude fiscal limitado a 3 puntos del PIB',
      text:
        'En fiscalidad plantea un tipo del 35 % para las bases imponibles de más de un millón de euros, un impuesto del 0,3 % sobre las transacciones financieras, otro del 3 % sobre determinados servicios digitales, reformar las SICAV y reducir el fraude fiscal a un máximo de 3 puntos del PIB como primer paso para erradicarlo.',
      measureNumbers: [280, 285, 288, 289, 296],
    },
    {
      title: 'Lo público como eje: banca, energía y sectores estratégicos',
      text:
        'Propone nacionalizar las entidades financieras intervenidas por el FROB, recuperar una banca pública, crear una Compañía de Ahorro Energético de titularidad pública y desarrollar un polo público en los sectores estratégicos (energía, transporte, alimentación, comunicaciones y nuevas tecnologías). Fija además un suelo de financiación del 6,7 % del PIB para la sanidad y del 2 % para las universidades públicas.',
      measureNumbers: [325, 330, 343, 345, 508, 549],
    },
    {
      title: 'Voto a los 16, Estado federal y salida de la OTAN',
      text:
        'Pide reconocer el voto a partir de los 16 años, también a inmigrantes con dos años de residencia, y dedica 23 propuestas a las características de un Estado federal y republicano de soberanía compartida. En política exterior exige la retirada de las bases de la OTAN y trabajar por la disolución de la alianza.',
      measureNumbers: [2, 7, 23, 1413],
    },
  ],
  'pum-j': [
    {
      title: 'Vías seguras de migración, visados en embajadas y permiso a los seis meses',
      text:
        'Dedica 6 medidas a migración y asilo: reducir de 3 años a 6 meses el plazo para pedir permiso de residencia por trabajo, reabrir visados humanitarios y solicitudes de asilo en embajadas y permitir operar a las ONG de rescate en el Mediterráneo.',
      measureNumbers: [3, 4, 5, 6, 8],
    },
    {
      title: 'Contabilidad pública en tiempo real y retirada de billetes mayores de 50 euros',
      text:
        'Abre el programa exigiendo publicar a diario movimientos bancarios, recibos y facturas de toda entidad que gestione dinero público y retirar de la circulación los billetes superiores a 50 euros contra el mercado negro.',
      measureNumbers: [1, 2],
    },
    {
      title: 'Jornada de 30 horas, 0,7 % del PIB a cooperación y renta básica infantil',
      text:
        'Propone avanzar hacia la jornada de 30 horas semanales, blindar las pensiones en la Constitución, iniciar una garantía de ingresos universal por la infancia y destinar el 0,7 % del PIB anual a Ayuda Oficial al Desarrollo.',
      measureNumbers: [13, 18, 23, 25],
    },
    {
      title: 'Dación en pago, IBI del 300 % a pisos vacíos y 300 euros al alquiler joven',
      text:
        'Plantea limitar la deuda hipotecaria al valor del inmueble, crear un impuesto del 300 % del IBI desde la cuarta vivienda vacía, bonificar el 100 % del IBI por alquilar, dar 300 euros mensuales a estudiantes y rebajar un 30 % las tasas universitarias.',
      measureNumbers: [26, 27, 28, 29, 30],
    },
    {
      title: 'Duplicar jueces y recursos de Hacienda y acabar con los paraísos fiscales',
      text:
        'Propone igualar la tributación de capitales repatriados para cerrar paraísos fiscales, subir impuestos a las SICAV, duplicar los medios contra el fraude fiscal y doblar el número de jueces hasta 20 por cada 100.000 habitantes.',
      measureNumbers: [14, 15, 16, 17],
    },
    {
      title: 'IVA cero a reparaciones y formación obligatoria contra la violencia machista',
      text:
        'Incluye eliminar el IVA a toda reparación de bienes de consumo para frenar residuos, recuperar la cobertura sanitaria previa a la crisis y exigir formación obligatoria en violencia de género a policías, jueces, abogados y sanitarios.',
      measureNumbers: [35, 38, 43, 44],
    },
  ],
  'eh-bildu': [
    {
      title: 'Tres volúmenes temáticos con 212 medidas de alcance territorial y municipal',
      text:
        'La propuesta reúne tres cuadernos («Un País avanzado», «Un País democrático» y «Un País de futuro») publicados en octubre de 2018 para el ciclo electoral de 2019, divididos en 13 capítulos que abarcan economía, gobernanza, derechos y lengua.',
      measureNumbers: [1, 12, 80, 108, 192],
    },
    {
      title: 'Diversidad cultural y migraciones es el bloque más extenso',
      text:
        'El capítulo de «Diversidad cultural y migraciones» concentra 47 medidas (más de una quinta parte del total), con redes de acogida, servicios de traducción, oficinas contra el racismo y programas de convivencia.',
      measureNumbers: [127, 133, 153, 164, 165],
    },
    {
      title: 'Soberanía alimentaria y modelo industrial arraigado en el territorio',
      text:
        '«Soberanía alimentaria» reúne 28 medidas sobre gestión pública de tierra y semillas, agroecología y comedores locales; «Industria» y «Comercio» suman 24 medidas de reconversión industrial, fondos de emergencia y apoyo al comercio local.',
      measureNumbers: [1, 2, 12, 24, 30],
    },
    {
      title: 'Reforma policial, auditorías de deuda foral y derogación de tasas judiciales',
      text:
        'El volumen «Un País democrático» incluye 14 medidas sobre el modelo policial, auditorías ciudadanas de deudas forales y municipales, reivindicación de una justicia propia vasca y la derogación de las tasas judiciales.',
      measureNumbers: [94, 109, 114, 118, 119],
    },
    {
      title: 'Vivienda como derecho subjetivo desde los 18 años para la juventud',
      text:
        'El bloque de «Juventud» (21 medidas) propone reconocer el acceso al alquiler protegido desde los 18 años sin requisitos de ingresos mínimos, bolsas de alquiler social, transporte adaptado y ayudas al emprendimiento cooperativo.',
      measureNumbers: [172, 173, 174, 176, 178],
    },
    {
      title: 'Euskaldunización de la administración, el comercio y los medios',
      text:
        'Dedica 21 medidas a políticas lingüísticas —priorizar el euskera en las relaciones con menores de 16 años y en el ámbito socioeconómico— y 8 a exigir cuota en euskera a los medios subvencionados con dinero público.',
      measureNumbers: [72, 192, 194, 200, 205],
    },
  ],
  'recortes-cero': [
    {
      title: 'Topes salariales y pensiones mínimas de 1.000 euros blindadas en la Constitución',
      text:
        'Propone fijar un salario mínimo de 1.000 euros y un máximo de 10.000 (5.000 para altos cargos públicos), blindar las pensiones en la Constitución mediante referéndum y garantizar que ninguna baje de 1.000 euros al mes.',
      measureNumbers: [1, 2, 7, 8],
    },
    {
      title: 'Sociedades al 50 % para bancos y monopolios e IRPF hasta el 75 %',
      text:
        'Plantea una reforma fiscal con Sociedades al 50 % para bancos, monopolios, multinacionales y SICAV, y una escala de IRPF del 0 % al 75 % a partir de 500.000 euros anuales, además de una moratoria y auditoría ciudadana de la deuda.',
      measureNumbers: [9, 10, 11, 15, 16],
    },
    {
      title: 'Bankia Pública y un fondo de empleo de 100.000 millones',
      text:
        'Reclama detener la privatización de Bankia para fusionarla con Mare Nostrum en un banco público, revertir la venta de cajas rescatadas y dotar un Fondo Especial de Fomento del Empleo con 100.000 millones de euros.',
      measureNumbers: [12, 13, 14],
    },
    {
      title: 'Renta básica de 665 euros, fin a los cortes y parque público de alquiler',
      text:
        'Incluye un Plan de Urgencia con una renta básica de 665 euros (+200 euros con menores en riesgo de pobreza) con contrapartidas de reintegración, prohibición de cortes de luz y agua, moratoria hipotecaria contra desahucios y alquiler social con pisos de la banca.',
      measureNumbers: [18, 19, 20, 21, 22],
    },
    {
      title: 'Salida de la OTAN, asambleas revocatorias y corrupción como crimen organizado',
      text:
        'Defiende salir de la OTAN, cerrar las bases de Rota y Morón, anular la reforma constitucional de la deuda, crear Asambleas de Electores con capacidad revocatoria, derogar las «leyes mordaza» y juzgar la corrupción como crimen organizado.',
      measureNumbers: [27, 29, 30, 31, 34, 37],
    },
    {
      title: 'Bloques propios para la cultura y un Decálogo Verde',
      text:
        'Dedica 6 medidas a cultura —IVA cultural previo a la crisis, nueva Ley General de Comunicación y acceso libre a museos públicos— y un Decálogo Verde de 10 puntos con cierre nuclear, fin del fracking y prohibición de la obsolescencia programada.',
      measureNumbers: [42, 44, 46, 47, 52],
    },
  ],
  'compromis': [
    {
      title: 'Un programa de 150 medidas con una parte valenciana muy grande',
      text:
        'El programa tiene 150 medidas en 13 temas. 44 medidas nombran la palabra «valenciano» o «valenciana» y nueve nombran a la Generalitat. Muchas piden desarrollar leyes de la Comunidad Valenciana.',
      measureNumbers: [7, 13, 40, 57, 99],
    },
    {
      title: 'Derechos de la ciudadanía es el tema más largo',
      text:
        'El tema «Derechos de la ciudadanía» reúne 24 medidas. Es el tema con más medidas, por delante de «Modelo económico» (17) y «Territorio» (14). Mezcla transparencia, justicia, igualdad y migración.',
      measureNumbers: [111, 117, 123, 128, 134],
    },
    {
      title: 'Dos derogaciones explícitas',
      text:
        'El programa deroga dos normas: las reformas laborales del PP y del PSOE, y la Ley de Protección de la Seguridad Ciudadana, conocida como Ley Mordaza.',
      measureNumbers: [54, 125],
    },
    {
      title: 'La financiación autonómica abre el programa',
      text:
        'El primer tema trata solo de financiación. Seis medidas piden reformar el sistema, reconocer la deuda histórica y dar más espacio fiscal a las entidades locales.',
      measureNumbers: [1, 2, 3, 4, 6],
    },
    {
      title: 'Pocas cifras y pocos plazos',
      text:
        'Solo tres medidas dan una cifra: la jornada de 32 horas, los permisos de 24 semanas y el voto a los 16 años. Tres medidas dan un plazo: los CIE, los comedores escolares y los permisos de nacimiento.',
      measureNumbers: [49, 141, 148, 129, 32],
    },
    {
      title: 'Medidas para jóvenes y para la igualdad',
      text:
        'Los temas «Juventud» y «Feminismos» suman 16 medidas. Incluyen el voto a los 16 años, un abono único de transporte joven y la educación afectivo-sexual desde los 6 años.',
      measureNumbers: [137, 141, 144, 148, 149],
    },
  ],
  'pcte': [
    {
      title: 'Nacionalizar la energía, la banca y las empresas que deslocalicen',
      text:
        'Pide la nacionalización inmediata del sector energético, de la banca y los seguros y de las instalaciones de toda empresa que quiera deslocalizar, además de recuperar sectores industriales estratégicos.',
      measureNumbers: [4, 5, 7, 10],
    },
    {
      title: 'Romper con la UE, el euro y la OTAN',
      text:
        'Exige la salida unilateral de la UE y del euro, la salida de la OTAN, el cierre inmediato de las bases militares extranjeras, la ruptura del concordato con el Vaticano y la declaración de España como país neutral.',
      measureNumbers: [55, 57, 58, 59, 65],
    },
    {
      title: 'Tres derogaciones explícitas',
      text:
        'Deroga todas las contrarreformas laborales, con carácter inmediato las de 2011 y 2012, todos los conciertos sanitarios y la Ley Mordaza.',
      measureNumbers: [1, 15, 54],
    },
    {
      title: 'Sanidad y educación exclusivamente públicas',
      text:
        'Elimina los conciertos educativos, nacionaliza los centros privados, quiere una universidad exclusivamente pública y una sanidad pública y única con incompatibilidad del personal sanitario con la privada.',
      measureNumbers: [15, 18, 24, 25, 29],
    },
    {
      title: 'Vivienda: expropiar a bancos y fondos y cero desahucios',
      text:
        'Propone expropiar las viviendas de bancos y fondos buitre, crear una bolsa pública de alquiler con precios regulados y tolerancia cero con los desahucios y los cortes de suministros.',
      measureNumbers: [36, 37, 38, 39],
    },
    {
      title: 'Abolir la prostitución y prohibir las casas de apuestas',
      text:
        'Plantea abolir la prostitución con un plan de reinserción laboral, prohibir las casas de apuestas, garantizar el aborto libre y gratuito en el sistema público y clausurar los CIE.',
      measureNumbers: [19, 23, 34, 53],
    },
  ],
  erc: [
    {
      title: 'Una gran mayoría de propuestas construye la República',
      text:
        'El bloque «República és llibertat» reúne 463 de las 490 propuestas. Los apartados más amplios son prosperidad y trabajo, con 168 propuestas, y cultura, lengua y diversidad, con 68.',
      measureNumbers: [28, 203, 371, 423, 463],
    },
    {
      title: 'El trabajo digno ocupa el núcleo económico',
      text:
        'La sección «Construïm una República emprenedora i amb treball digne» contiene 168 propuestas, desde empresas y fiscalidad hasta salarios, relaciones laborales y formación universitaria.',
      measureNumbers: [203, 210, 250, 300, 370],
    },
    {
      title: 'La propuesta combina democracia y soberanía',
      text:
        'Las propuestas sobre República catalana, derechos, represión, autodeterminación y reforma institucional aparecen desde las primeras medidas y ocupan tanto el bloque estratégico como el parlamentario.',
      measureNumbers: [1, 11, 28, 57, 117],
    },
    {
      title: 'La desigualdad y la sostenibilidad tienen apartados propios',
      text:
        'ERC dedica 50 propuestas a bienestar y pensiones, 52 a sostenibilidad y territorio y 36 a feminismo y emancipación. También reserva 60 propuestas a derechos y libertades.',
      measureNumbers: [153, 371, 423, 117, 57],
    },
  ],
  eb: [
    {
      title: 'Un programa de artículo único para dejar escaños vacíos',
      text:
        'La única propuesta es no adquirir la condición plena de diputado, no percibir sueldo, dietas ni complementos y no solicitar ni aceptar subvenciones públicas.',
      measureNumbers: [1],
    },
    {
      title: 'Dirigido a quien quiere votar y no se ve representado',
      text:
        'El programa quiere hacer eficaz, con escaños vacíos, la voluntad de los electores que, deseando participar, no se encuentran representados por ninguna de las candidaturas.',
      measureNumbers: [1],
    },
  ],
  pacma: [
    {
      title: 'Los animales están en casi todo el programa',
      text:
        'El primer compromiso, el de los animales, reúne 42 de las 119 propuestas, y la palabra «animal» aparece en 71. Pide el sacrificio cero, abolir los festejos con animales, oponerse a la caza y un sistema público de sanidad para los animales.',
      measureNumbers: [1, 3, 7, 8, 38],
    },
    {
      title: 'Muchas prohibiciones desde el título',
      text:
        'Doce títulos anuncian una prohibición: entre otras, la compraventa de animales de compañía, la pesca deportiva, el foie gras, los sacrificios halal y kosher y el fracking.',
      measureNumbers: [1, 11, 33, 34, 51],
    },
    {
      title: 'Tres derogaciones en el título',
      text:
        'Propone derogar las normas sobre animales potencialmente peligrosos, los acuerdos con la Santa Sede y otras religiones, y la Ley de Seguridad Ciudadana de 2015.',
      measureNumbers: [37, 111, 112],
    },
    {
      title: 'El clima, con fechas',
      text:
        'Quiere un sistema eléctrico 100 % renovable en menos de una década y reducir al menos a la mitad las emisiones del transporte en 2030. Pide también reducir el consumo de alimentos de origen animal y frenar las macrogranjas.',
      measureNumbers: [45, 49, 55, 60],
    },
    {
      title: 'El bloque más largo habla de las personas',
      text:
        'El compromiso con la justicia social suma 52 propuestas, más que el de los animales: planes contra los desahucios, sanidad sin copago, eutanasia, una nueva ley electoral y el blindaje constitucional de las pensiones.',
      measureNumbers: [70, 78, 97, 106, 110],
    },
  ],
  vox: [
    {
      title: 'Los impuestos, el bloque más largo',
      text:
        'El nuevo sistema impositivo reúne 16 de las 100 medidas: un tipo único del 22 % en el IRPF hasta 60.000 euros, Sociedades al 22 % y después al 12,5 %, IVA del 4 % en productos infantiles y geriátricos y la supresión de Patrimonio y Sucesiones.',
      measureNumbers: [39, 40, 41, 46, 48],
    },
    {
      title: 'Un Estado unitario',
      text:
        'Abre con la suspensión de la autonomía catalana y quiere un solo gobierno y un solo parlamento para toda España, suprimir las policías autonómicas y acabar con el Concierto vasco y el Convenio navarro.',
      measureNumbers: [1, 5, 6, 10],
    },
    {
      title: 'Inmigración: deportar y cerrar',
      text:
        'Pide deportar a los inmigrantes ilegales y a los legales que delincan, impedir de por vida que quien entró ilegalmente se regularice, levantar un muro en Ceuta y Melilla y retirar la sanidad gratuita a los inmigrantes ilegales.',
      measureNumbers: [14, 15, 17, 26, 59],
    },
    {
      title: 'Suprimir y derogar',
      text:
        'Dos medidas derogan leyes concretas: la de Memoria Histórica y las basadas en la «perspectiva de género». Otras suprimen el arraigo, las cuotas en las listas, el Impuesto de Sucesiones o el Jurado.',
      measureNumbers: [9, 12, 19, 46, 70, 95],
    },
    {
      title: 'Familia y natalidad',
      text:
        'Propone un Ministerio de Familia, una prestación de al menos 100 euros al mes por hijo, un permiso de maternidad de 180 días, la prohibición de los vientres de alquiler y el PIN parental en la escuela.',
      measureNumbers: [63, 71, 73, 78, 80],
    },
  ],
  'p-lib': [
    {
      title: 'Ochenta propuestas con un calendario de cuatro fases',
      text:
        'Las 80 propuestas tienen una acción de aplicación inmediata; 73 continúan en la primera legislatura, 38 en las dos o tres siguientes y 11 llegan al largo plazo.',
      measureNumbers: [7, 19, 20],
    },
    {
      title: 'Impuestos a la baja hasta eliminar el IRPF y Sociedades',
      text:
        'Pide abolir de inmediato Sucesiones y Donaciones y Patrimonio, un tipo único del 10 % en el IRPF y en Sociedades en la primera legislatura, el 5 % en la segunda y eliminar ambos en la tercera. El IVA vuelve de inmediato al 15 %, baja al 10 % en la primera legislatura y busca el 5 % después.',
      measureNumbers: [48, 49, 50, 52, 53],
    },
    {
      title: 'De los servicios públicos a la sociedad civil',
      text:
        'Plantea cheque escolar y sanitario, privatizar escuelas y servicios en favor de pymes y cooperativas, pasar las pensiones a capitalización individual y cubrir el desempleo con la «mochila austriaca».',
      measureNumbers: [7, 19, 20, 21],
    },
    {
      title: 'Legalizar la eutanasia, las drogas y la prostitución',
      text:
        'El primer bloque, «Libertades personales», es el más largo, con 18 propuestas. Pide legalizar la eutanasia, la maternidad subrogada, el cannabis y la prostitución, y flexibilizar la tenencia de armas.',
      measureNumbers: [2, 4, 10, 11, 18],
    },
    {
      title: 'Sin salario mínimo y sin banca central',
      text:
        'Propone abolir el Salario Mínimo Interprofesional, el patrón oro para el euro, banca libre, reconocer las cibermonedas y anunciar la abolición de la banca central en diez años.',
      measureNumbers: [60, 61, 62, 73],
    },
  ],
  jxcat: [
    {
      title: 'El empleo, el apartado con más propuestas',
      text:
        'El apartado de ocupación tiene 75 de las 669 propuestas, y le sigue el de transporte y comunicaciones, con 70. Fija como objetivos un paro del 7 % y la mitad de temporalidad, pide un salario mínimo catalán y quiere el 1 % del PIB para políticas activas gestionadas por la Generalitat.',
      measureNumbers: [225, 226, 232, 240],
    },
    {
      title: 'La Generalitat, en 84 propuestas',
      text:
        'De las 669 propuestas, 84 nombran la Generalitat. Muchas piden para ella dinero o gestión: el coste completo de las prestaciones delegadas, las políticas activas de empleo o la inversión que el Estado no haga.',
      measureNumbers: [7, 40, 240, 307],
    },
    {
      title: 'Deudas e inversiones mientras se paguen impuestos al Estado',
      text:
        'Reclama el pago inmediato de 759 M€ y otros 3.052 M€ por la disposición adicional 3.ª del Estatuto, una inversión según el peso del PIB catalán (19 %) y, mientras tanto, el 20 % del presupuesto del ICEX para ACCIÓ.',
      measureNumbers: [210, 211, 212, 307, 421],
    },
    {
      title: 'Rodalies y autopistas, entre las reclamaciones de transporte',
      text:
        'Pide ejecutar en un máximo de tres años las inversiones previstas del Plan de Rodalies 2008-2015, cumplir el traspaso del servicio, traspasar las autopistas estatales de peaje y que la inversión del Estado se sitúe entre el 16 % y el 19 %.',
      measureNumbers: [449, 450, 455, 483],
    },
    {
      title: 'Derogaciones: de la LOMCE a la prisión permanente revisable',
      text:
        'Entre las normas que quiere derogar están la LOMCE, la LRSAL, la reforma de la Ley del Tribunal Constitucional, la prisión permanente revisable y la «ley mordaza».',
      measureNumbers: [134, 543, 551, 565, 580],
    },
    {
      title: 'Autodeterminación en pocas propuestas; la República, en ninguna',
      text:
        'La presentación habla de construir la República catalana, pero ninguna de las 669 propuestas usa la palabra «República». La autodeterminación aparece en tres: una pregunta a los catalanes y dos sobre la Unión Europea.',
      measureNumbers: [539, 599, 602],
    },
  ],
  'eaj-pnv': [
    {
      title: 'Energía y medio ambiente, el capítulo con más propuestas',
      text:
        'El capítulo de energía y medio ambiente tiene 27 propuestas, más que derechos y libertades, con 24. Apoya los objetivos europeos para 2030, el autoconsumo, el cierre paulatino de las centrales de carbón y nucleares y el gas como transición hasta 2050.',
      measureNumbers: [42, 50, 53, 54],
    },
    {
      title: 'Transferencias: prisiones, Seguridad Social, sanidad y aeropuertos',
      text:
        'Reclama la gestión de las prisiones, la del régimen económico de la Seguridad Social, las competencias sanitarias pendientes y los tres aeropuertos de la Comunidad Autónoma de Euskadi.',
      measureNumbers: [5, 28, 32, 121],
    },
    {
      title: 'Pensiones según el IPC y cambios en el Factor de Sostenibilidad',
      text:
        'Propone vincular las pensiones al IPC de forma definitiva, derogar los efectos indeseados de la Ley 23/2013, limitar con un tope del 3 % el uso del Fondo de Reserva y actuar contra la brecha de género.',
      measureNumbers: [33, 34, 35, 36],
    },
    {
      title: 'Eutanasia, memoria y fin de la prisión permanente revisable',
      text:
        'Pide una ley integral que despenalice la ayuda médica a morir y la eutanasia, aplicar del todo la Ley de Memoria Histórica, reformar el «rechazo en frontera» y derogar la prisión permanente revisable.',
      measureNumbers: [12, 13, 18, 21],
    },
    {
      title: 'Secretos oficiales, lobbies, aforamientos y corrupción',
      text:
        'En ética propone una nueva Ley de Secretos Oficiales, regular los lobbies, derogar la llamada «Ley Berlusconi» y suprimir los aforamientos y la inviolabilidad del Rey en actos no institucionales.',
      measureNumbers: [128, 130, 131, 132],
    },
  ],
  bng: [
    {
      title: 'Trece derogaciones explícitas en trabajo, pensiones, educación y justicia',
      text:
        'Incluye 13 derogaciones explícitas: las reformas laborales y de pensiones (Ley 27/2011 y RD 23/2013), la LOMCE, el RD 43/2015 universitario, el RDL 16/2012 sanitario, el RD 20/2012 de dependencia, las leyes de estabilidad financiera y unidad de mercado, la Ley de Amnistía de 1977 y la prisión permanente revisable.',
      measureNumbers: [21, 51, 88, 104, 130, 198],
    },
    {
      title: 'Economía, políticas sociales y servicios públicos reúnen el 45 % del programa',
      text:
        'Los bloques de economía (38 medidas), políticas sociales (36) y servicios públicos (35) suman 109 de las 243 medidas. Plantea jornada de 35 horas, equiparar SMI y pensión mínima al 60 % del salario medio, jubilación ordinaria a los 65 años y parcial a los 61, y 1,5 % del PIB para universidades públicas.',
      measureNumbers: [69, 77, 91, 92, 117],
    },
    {
      title: 'Soberanía nacional de Galiza y concierto económico propio',
      text:
        'Abre el programa con 14 medidas sobre el reconocimiento nacional y el derecho de autodeterminación y dedica el bloque 3 (10 medidas) a que Galiza gestione sus recursos públicos y fiscales frente al marco de estabilidad presupuestaria estatal.',
      measureNumbers: [1, 2, 50, 55, 56],
    },
    {
      title: 'Tarifa eléctrica galega, transición energética y defensa del medio rural',
      text:
        'En economía y medio ambiente (19 medidas) reclama un estatuto para empresas electrointensivas, la recuperación de concesiones hidroeléctricas, prohibir el fracking y medidas específicas para los sectores agroganadero, pesquero y forestal.',
      measureNumbers: [33, 45, 46, 47, 48, 174],
    },
    {
      title: 'Anexo propio con propuestas de colectivos sociales gallegos',
      text:
        'Cierra con un anexo de 13 medidas incorporadas directamente de colectivos sociales gallegos sobre movilidad segura, educación, empleo, lengua y cultura.',
      measureNumbers: [231, 233, 238, 240, 243],
    },
  ],
};
