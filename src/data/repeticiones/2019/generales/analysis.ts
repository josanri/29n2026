import type { KeyFinding } from '@/lib/election-data';

/**
 * Key findings of the programs of 10N 2019, by program id. They come from the working analysis of
 * `.cache/2019-11/analisis-10n-pp-psoe-podemos.md`; each measure number was checked in the program file.
 */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'iu': [
    {
      title: '338 propuestas en 17 partes, con la educación y el buen gobierno a la cabeza',
      text:
        'La síntesis recorta el programa de IU a viñetas y mantiene sus 17 partes. Las que reúnen más propuestas son la educación (59), «Gobernar obedeciendo», contra la corrupción y por la transparencia (49), la sanidad (43) y la protección social (39). La economía productiva (12) y los derechos de los animales (3) quedan reducidos a lo esencial.',
      measureNumbers: [34, 124, 128, 166, 182],
    },
    {
      title: 'Seis propuestas derogan una norma concreta',
      text:
        'La síntesis pide derogar la ley del factor de sostenibilidad de las pensiones, la LOMCE, la Ley de Seguridad Ciudadana, la Ley de Propiedad Intelectual, el voto rogado de los emigrantes y los tratados de libre comercio ya aprobados, como el CETA y el JEFTA.',
      measureNumbers: [91, 124, 267, 278, 320, 329],
    },
    {
      title: 'Jornada de 35 horas, SMI al 60 % del salario medio y un millón de empleos',
      text:
        'En empleo recoge el reparto del trabajo con jornada de 35 horas semanales, la subida del salario mínimo hasta el 60 % del salario medio, indemnizaciones por despido improcedente de hasta 45 días y un plan para crear de forma directa un millón de puestos de trabajo digno.',
      measureNumbers: [71, 72, 82, 94],
    },
    {
      title: 'Metas de gasto como porcentaje del PIB',
      text:
        'Fija objetivos de inversión: el 3 % del PIB en I+D, el 7 % en educación pública (la media de la UE), el 2 % en universidades públicas, hasta el 7,5 % en financiación sanitaria y hasta el 7 % en gasto público social. En el Impuesto sobre Sociedades propone cinco puntos más de tipo para las bases superiores al millón de euros.',
      measureNumbers: [98, 115, 128, 166, 182, 224],
    },
  ],
  'bng': [
    {
      title: 'Soberanía gallega, concierto económico y tarifa eléctrica propia',
      text:
        'Abre reclamando el derecho de autodeterminación y la República de Galicia, una Agencia Tributaria Gallega con plena responsabilidad fiscal, una banca pública gallega y una tarifa eléctrica gallega que compense la producción energética del territorio.',
      measureNumbers: [1, 29, 41, 53, 56],
    },
    {
      title: 'Catorce derogaciones explícitas de leyes laborales, sociales y penales',
      text:
        'Pide derogar de inmediato las reformas laborales y la Ley Mordaza, además de la LOMCE, el RDL 16/2012 sanitario, las reformas de pensiones de 2011 y 2013, la Ley de Amnistía para crímenes de lesa humanidad y la prisión permanente revisable.',
      measureNumbers: [21, 87, 103, 129, 196, 197],
    },
    {
      title: 'Jornada de 35 horas, jubilación a los 65 y SMI en el 60 % del salario medio',
      text:
        'Propone reducir la jornada laboral a 35 horas sin bajar salarios, equiparar el SMI y la pensión mínima al 60 % del salario medio con revalorización según el IPC, devolver la jubilación ordinaria a los 65 años (61 parcial) y reclamar 188 millones de deuda estatal en dependencia.',
      measureNumbers: [68, 76, 90, 91],
    },
    {
      title: 'Defensa del naval, los sectores primarios y la industria gallega',
      text:
        'Dedica 37 medidas a economía y empleo, con precios justos para el sector lácteo, pesca artesanal exenta de cuotas, reindustrialización de sectores en crisis, construcción civil naval y un estatuto para empresas electrointensivas.',
      measureNumbers: [33, 35, 38, 40, 46],
    },
    {
      title: 'Servicios públicos reforzados, voto a los 16 años y derechos feministas y LGBT',
      text:
        'Incluye 35 medidas en educación y sanidad —1,5 % del PIB para universidades públicas, odontología gratuita hasta los 18 años y regulación de la muerte digna—, el voto desde los 16 años y bloques propios de feminismo y derechos LGBT.',
      measureNumbers: [116, 125, 132, 147, 159],
    },
    {
      title: 'Anexo de propuestas de colectivos sociales gallegos',
      text:
        'El programa cierra con un anexo que incorpora trece propuestas con viñeta procedentes de la Asociación Mutua Motera sobre seguridad vial y del Colexio de Xornalistas de Galicia sobre estatuto profesional y formación mediática.',
      measureNumbers: [231, 232, 239, 240, 242],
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
  'cc': [
    {
      title: 'Defender los derechos de Canarias en Madrid',
      text:
        'Se compromete a ser garante en el Congreso y el Senado del nuevo Estatuto y del Régimen Económico y Fiscal, y a pedir un gran acuerdo para respetar los fueros canarios y desarrollar la Agenda Canaria.',
      measureNumbers: [1, 2, 3, 4],
    },
    {
      title: 'Educación: 42 millones al año y primer ciclo infantil gratuito',
      text:
        'Exige la continuidad del convenio de infraestructura educativa, dotado con 42 millones de euros al año, y una reforma para que el primer ciclo de Educación Infantil (0-3 años) sea gratuito.',
      measureNumbers: [9, 10, 11],
    },
    {
      title: 'Pensiones: Pacto de Estado y fin de los coeficientes reductores',
      text:
        'Apoya un Pacto de Estado de pensiones y la derogación total e inmediata de los coeficientes reductores de las jubilaciones anticipadas, y propone igualar las pensiones no contributivas al salario mínimo.',
      measureNumbers: [14, 16, 17],
    },
    {
      title: 'Atún rojo, agricultura y agua con compensación del Estado',
      text:
        'Pide al Estado que cumpla el «REF agrario», una compensación para el precio del agua desalinizada y al menos el 10 % de la cuota nacional de atún rojo para la flota canaria.',
      measureNumbers: [31, 32, 33],
    },
    {
      title: 'Transporte: descuento del 75 % y servicio público marítimo',
      text:
        'Defiende el descuento del 75 % en el transporte aéreo y marítimo de residentes, un servicio público marítimo con precio máximo entre La Palma, El Hierro y La Gomera y recuperar los aeropuertos canarios para el interés público.',
      measureNumbers: [38, 39, 41],
    },
    {
      title: 'Las regiones ultraperiféricas en la UE',
      text:
        'Dedica un apartado a la defensa de Canarias como región ultraperiférica: mantener su financiación en el marco comunitario 2021-2027, no recortar un 3,9 % el POSEI y consolidar las medidas que compensan los sobrecostes.',
      measureNumbers: [51, 53, 54, 56],
    },
  ],
  erc: [
    {
      title: '496 propuestas para un nuevo inicio independentista',
      text:
        'El programa de ERC para el 10N mantiene 496 propuestas: 9 en el compromiso inicial, 11 en «Tornarem més forts» y 476 en «Enfortim-nos per guanyar la República».',
      measureNumbers: [1, 9, 20, 200, 496],
    },
    {
      title: 'El amnistía sustituye las demandas anteriores',
      text:
        'La presentación añade la amnistía ante la sentencia contra el independentismo y mantiene la defensa del referéndum, la desobediencia democrática y la República catalana.',
      measureNumbers: [1, 11, 28, 57],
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
  pp: [
    {
      title: 'Abre con Cataluña y la Constitución',
      text:
        'Las dos primeras medidas tratan del proceso independentista: promover la «legalidad constitucional» en el ejercicio de la autonomía y enviar un requerimiento al president de la Generalitat. El bloque de la Constitución reúne 15 medidas.',
      measureNumbers: [1, 2],
    },
    {
      title: 'Una «revolución fiscal» a la baja',
      text:
        'El PP propone una rebaja del IRPF para todos los contribuyentes, un Impuesto de Sociedades con un tipo máximo por debajo del 20 % y suprimir los impuestos de Patrimonio y de Sucesiones y Donaciones entre padres e hijos.',
      measureNumbers: [16, 17, 18],
    },
    {
      title: 'Alquiler: incentivos al propietario',
      text:
        'Seguros que cubren el impago del alquiler, más deducción fiscal para los arrendadores y 100.000 viviendas de alquiler asequible sobre suelo público. No propone limitar el precio del alquiler.',
      measureNumbers: [129, 130, 131],
    },
    {
      title: 'Más pena para la ocupación y más prisión permanente',
      text:
        'La usurpación de viviendas pasa de multa a pena de prisión y los desalojos son más rápidos. El programa amplía también los supuestos de la prisión permanente revisable.',
      measureNumbers: [133, 134, 118, 165],
    },
  ],
  psoe: [
    {
      title: 'Feminismo e igualdad, más de la mitad del programa',
      text:
        'El bloque «Feminismo, lucha contra la desigualdad y calidad democrática» reúne 91 de los 158 apartados. Es el bloque de la educación, la sanidad, la vivienda y la violencia de género.',
      measureNumbers: [15, 37, 56],
    },
    {
      title: 'Emergencia climática con ley propia',
      text:
        'El PSOE promete aprobar «con carácter inmediato» la Ley de Cambio Climático y Transición Energética, presupuestos de carbono cada cinco años, un Pacto Verde y la reforma del mercado eléctrico. El bloque tiene 26 apartados.',
      measureNumbers: [101, 102, 103, 108, 112],
    },
    {
      title: 'Empleo: un nuevo Estatuto de los Trabajadores',
      text:
        'El programa empieza por la precariedad: un nuevo Estatuto de los Trabajadores, la subida del Salario Mínimo Interprofesional y un nuevo Pacto de Toledo para las pensiones. De la reforma laboral de 2012 promete derogar «los aspectos más lesivos», no toda la reforma.',
      measureNumbers: [1, 2, 3, 9],
    },
    {
      title: 'Impuestos: que paguen las grandes empresas',
      text:
        'La reforma fiscal quiere acabar con la «escasa tributación» de las grandes corporaciones. El programa no da tipos ni cifras de recaudación.',
      measureNumbers: [53],
    },
  ],
  podemos: [
    {
      title: 'Un impuesto a las grandes fortunas',
      text:
        'Unidas Podemos propone un impuesto para los patrimonios de más de un millón de euros, que recaude un 1 % del PIB. Las «garantías fiscales» reúnen 18 medidas, y la fiscalidad sale en 20 medidas.',
      measureNumbers: [261],
    },
    {
      title: 'Control de precios del alquiler',
      text:
        'Es el único de los tres partidos que propone intervenir el mercado del alquiler con control de precios. Pide también contratos de alquiler estables y prohibir los desalojos sin alternativa habitacional.',
      measureNumbers: [203, 204, 208],
    },
    {
      title: 'Derogar las dos reformas laborales',
      text:
        'Unidas Podemos quiere derogar la reforma laboral de Zapatero de 2010 y la de Rajoy de 2012, y devolver la fuerza a la negociación colectiva. El empleo es la categoría con más medidas (33).',
      measureNumbers: [161, 165, 177],
    },
    {
      title: 'La Corona y las instituciones',
      text:
        'Suprimir los aforamientos y «acabar con la irresponsabilidad del Rey», derogar el voto rogado y cambiar los nombramientos del Tribunal Constitucional. PP y PSOE no tienen medidas sobre la Corona.',
      measureNumbers: [124, 129, 156],
    },
    {
      title: 'Horizonte verde: el primer bloque',
      text:
        'El programa empieza con la transición ecológica: reducir a la mitad la energía de combustibles fósiles en una década, cerrar las centrales de carbón antes de 2025 y recuperar la gestión pública de las hidroeléctricas.',
      measureNumbers: [1, 4, 6],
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
  'mas-pais': [
    {
      title: 'El Acuerdo Verde, columna vertebral',
      text:
        'El programa lo presenta como la columna vertebral de un nuevo modelo de país y abre con él: 23 propuestas, con un 55 % menos de emisiones de CO2 en 2030, todo el consumo de energía renovable en 2040 y 700.000 viviendas rehabilitadas al año.',
      measureNumbers: [1, 6, 8, 21],
    },
    {
      title: 'Menos horas y un suelo de ingresos',
      text:
        'Propone la semana de 32 horas o cuatro días, un salario mínimo de 1.200 euros al final de la legislatura, un proyecto piloto de renta básica universal, una renta garantizada desde 600 euros y una prestación por hijo de 1.200 euros al año.',
      measureNumbers: [3, 54, 69, 70, 118],
    },
    {
      title: 'Más impuestos a las grandes fortunas y empresas',
      text:
        'El bloque «Un país más justo» es el más largo, con 63 de las 340 propuestas. Pide un impuesto a los ricos, nuevos tramos del IRPF, un tipo efectivo mínimo del 15 % en Sociedades, 10 puntos más para la banca y perseguir el fraude.',
      measureNumbers: [77, 80, 84, 87, 88],
    },
    {
      title: 'Derogaciones con nombre',
      text:
        'Pide derogar la reforma laboral de 2012, la reforma de las pensiones de 2013, la LOMCE, la Ley 15/1997 de gestión sanitaria, la «Ley Mordaza» y la ley que protege la tauromaquia.',
      measureNumbers: [52, 64, 156, 172, 253, 260],
    },
    {
      title: 'Cuidados y violencia contra las mujeres',
      text:
        'El bloque feminista tiene 29 propuestas: prestación por hijo, permisos, escuelas de 0 a 3 años para el 80 % de los menores, un plan contra la violencia de género y 120 centros contra la violencia sexual.',
      measureNumbers: [118, 119, 121, 133, 139],
    },
    {
      title: 'Más PIB para ciencia y educación',
      text:
        'Fija el 2 % del PIB para I+D al final de la legislatura, con 10.000 puestos de trabajo, y el 5,5 % para la educación hasta 2023.',
      measureNumbers: [18, 109, 170],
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
  'eaj-pnv': [
    {
      title: 'El programa de abril, con una propuesta menos',
      text:
        'Repite 131 de las 132 propuestas del 28 de abril. La que falta es la transferencia de la autopista AP-68 en régimen de concesión; el capítulo de infraestructuras pasa de 10 propuestas a 9.',
      measureNumbers: [117, 118, 120],
    },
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
      measureNumbers: [5, 28, 32, 120],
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
      measureNumbers: [127, 129, 130, 131],
    },
  ],
  'cup': [
    {
      title: 'Presencia en el Congreso solo para denunciar, sin dinámica parlamentaria regular',
      text:
        'La CUP–PR dice que no presenta un programa exhaustivo y que no pretende gobernar ni reformar el Estado. Participaría solo en el debate de investidura, en el de política general y en el de presupuestos, y bloquearía las iniciativas regresivas.',
      measureNumbers: [1, 2, 3, 4],
    },
    {
      title: 'Independencia de los Països Catalans, abolición de la Monarquía y amnistía total',
      text:
        'Defiende la plena soberanía e independencia de los Països Catalans, la abolición de la Monarquía, la amnistía total para las personas represaliadas y combatir la legislación de excepción que niega derechos civiles, políticos y digitales.',
      measureNumbers: [5, 6, 7, 8],
    },
    {
      title: 'Contra la deuda, el IBEX 35, la OTAN, la Unión Europea y el FMI',
      text:
        'Plantea combatir la «dictadura de la deuda», las privatizaciones y los recortes, plantar cara al IBEX 35 y a las multinacionales, y defender una Europa de los pueblos y los trabajadores, con la disolución de la OTAN y rechazo a la UE y al FMI.',
      measureNumbers: [9, 10, 11, 12],
    },
    {
      title: 'Modelo ecológico y socialista frente a la emergencia climática',
      text:
        'Propone hacer frente a la emergencia climática, recuperar la decisión del pueblo sobre la alimentación, el territorio y la energía, y apostar por un modelo económico ecológico y socialista.',
      measureNumbers: [13, 14, 15, 16],
    },
    {
      title: 'Feminismo y lucha contra la corrupción',
      text:
        'Quiere poner la vida en el centro y defender el sistema público, acabar con la violencia machista, repartir el trabajo y garantizar el aborto libre. Contra la corrupción propone democracia directa, auditar el fraude fiscal y señalar a la monarquía y a los lobbies.',
      measureNumbers: [17, 18, 19, 20, 21, 22, 23, 24],
    },
  ],
};
