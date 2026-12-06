import type { KeyFinding } from '@/lib/election-data';

/**
 * Key findings of the programs of 10N 2019, by program id. They come from the working analysis of
 * `.cache/2019-11/analisis-10n-pp-psoe-podemos.md`; each measure number was checked in the program file.
 */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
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
};
