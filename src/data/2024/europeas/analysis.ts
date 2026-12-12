import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the European Parliament election of 9 June 2024. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'erc': [
    {
      title: 'Reconocimiento del derecho a la autodeterminación y reforma institucional',
      text:
        'Defiende reconocer el derecho democrático de autodeterminación de los pueblos de Europa, dotar de mayor poder al Parlamento Europeo y hacer a la Comisión más responsable ante la ciudadanía.',
      measureNumbers: [1, 2],
    },
    {
      title: 'Estatuto especial para las islas y reconocimiento de lenguas europeas',
      text:
        'Plantea un estatuto específico para los territorios insulares en la legislación comunitaria, la representación plena de las lenguas europeas y la igualdad de género en las instituciones.',
      measureNumbers: [3, 4],
    },
    {
      title: 'Transición ecológica justa, patrimonio paisajístico y renovables locales',
      text:
        'Propone una normativa ambiental flexible adaptada a cada territorio, una transición ecológica justa sin dejar a nadie atrás, el reconocimiento del paisaje y energías renovables en armonía local.',
      measureNumbers: [5, 6, 7, 8],
    },
    {
      title: 'Derechos de las minorías, paz en Ucrania y descentralización financiera',
      text:
        'Reclama defensa activa de las minorías y los derechos humanos, solidaridad y respuesta diplomática ante Ucrania y descentralizar la inversión y el reparto de fondos europeos hacia las regiones.',
      measureNumbers: [9, 10, 11, 13, 15],
    },
  ],
  'pacma': [
    {
      title: 'Reforma del artículo 13 del TFUE y abolición de tauromaquia y caza',
      text:
        'Propone suprimir las excepciones culturales y tradicionales del artículo 13 del TFUE para prohibir la tauromaquia, los espectáculos con animales, la caza, la pesca deportiva y proteger al lobo y al zorro.',
      measureNumbers: [1, 8, 9, 11],
    },
    {
      title: 'Sacrificio cero, método CER y fin de zoológicos y jaulas',
      text:
        'Plantea prohibir la compraventa de animales de compañía, implantar esterilización obligatoria y sacrificio cero, extender el método CER en colonias felinas, cerrar zoológicos y delfinarios y eliminar las jaulas.',
      measureNumbers: [2, 4, 6, 7, 24],
    },
    {
      title: 'Fin de las macrogranjas, reforma de la PAC y límites al transporte animal',
      text:
        'Reclama limitar el transporte de animales vivos, mejorar el etiquetado y los controles de sacrificio, frenar las macrogranjas y redirigir las ayudas de la PAC desde la ganadería hacia una agricultura sostenible.',
      measureNumbers: [30, 31, 36, 41],
    },
    {
      title: 'Sanidad sin copago, democracia participativa y menús vegetales',
      text:
        'Rechaza el copago farmacéutico, defiende la educación pública y accesible, propone reformar la Iniciativa Ciudadana Europea y pide garantizar opciones de menús sin productos animales en centros públicos y hostelería.',
      measureNumbers: [51, 56, 76, 86],
    },
  ],
  'bng': [
    {
      title: 'Reconocimiento de Galiza como nación y oficialidad del gallego en la UE',
      text:
        'Reivindica el derecho a decidir de los pueblos y el reconocimiento institucional de Galiza en Europa, además de garantizar el cumplimiento de la Carta Europea de Lenguas Regionales y Minoritarias para el gallego.',
      measureNumbers: [1, 9, 23],
    },
    {
      title: 'Defensa de la pesca, nueva PAC y soberanía alimentaria',
      text:
        'Exige un estatus institucional para Galiza como zona altamente dependiente de la pesca y una reforma profunda de la PAC orientada a la soberanía alimentaria y a los sectores productivos gallegos.',
      measureNumbers: [3, 11, 13],
    },
    {
      title: 'Jornada de 35 horas, fiscalidad a la especulación y defensa de servicios públicos',
      text:
        'Propone derogar las condiciones restrictivas ligadas al artículo 135 y frenar privatizaciones, gravar las transacciones especulativas, erradicar los paraísos fiscales e implantar la jornada laboral de 35 horas semanales.',
      measureNumbers: [4, 15, 17, 19],
    },
    {
      title: 'Soberanía energética, saneamiento de las rías y política exterior de paz',
      text:
        'Demanda una transición energética justa, el saneamiento integral de las rías gallegas, el impulso al ferrocarril público y una política exterior antiimperialista con reconocimiento del Estado palestino y alto el fuego en Gaza.',
      measureNumbers: [5, 7, 33, 35, 37, 39],
    },
  ],
  'cs': [
    {
      title: 'Impuesto de Sociedades uniforme y fondo de reindustrialización',
      text:
        'Propone un sistema uniforme del Impuesto de Sociedades en la UE, un fondo de inversión para reindustrialización y transición ecológica y digital, programas de IA para emprendedores y la eliminación de trabas al mercado interior.',
      measureNumbers: [1, 2, 7, 10, 13],
    },
    {
      title: 'Ejército Europeo en la OTAN y Policía Europea común',
      text:
        'Defiende construir una política común de defensa con un Ejército Europeo en el marco de la OTAN, crear gradualmente una Policía Europea, reforzar la seguridad frente a la desinformación y respaldar a Ucrania.',
      measureNumbers: [46, 47, 49, 50, 53],
    },
    {
      title: 'Más integración: Tribunal Constitucional Europeo y Cátedra Europa',
      text:
        'Apuesta por un Tribunal Constitucional Europeo, una Cátedra Europa obligatoria en secundaria y universidad, el refuerzo de Erasmus+, el reconocimiento pleno de todo tipo de familias y consolidar la conexión europea con Iberoamérica.',
      measureNumbers: [17, 21, 57, 61, 65],
    },
    {
      title: 'Modernización rural, lucha contra la sequía e innovación verde',
      text:
        'Plantea mejorar la PAC y la ordenación territorial rural, desplegar redes de alta capacidad, lanzar planes europeos contra la sequía y los incendios y fomentar la I+D+i en la transición ecológica.',
      measureNumbers: [36, 37, 40, 41, 45],
    },
  ],
  'podemos': [
    {
      title: 'Refundación democrática de la UE y democratización del BCE',
      text:
        'Plantea superar el Tratado de Lisboa, elegir directamente altos cargos europeos, situar el empleo en el mandato del BCE y convertir al banco central en prestamista en última instancia de los Estados.',
      measureNumbers: [1, 4, 139, 141],
    },
    {
      title: 'Jornada de 30 horas, salario mínimo europeo y vivienda frente a fondos buitre',
      text:
        'Propone una jornada laboral de 30 horas semanales, salario mínimo digno europeo, mayor protección contra el despido, parques públicos de alquiler, prohibición de desalojos sin alternativa y freno a los fondos buitre.',
      measureNumbers: [83, 84, 88, 91, 93],
    },
    {
      title: 'Transición ecológica con participación pública y cesta básica europea',
      text:
        'Defiende reducir a la mitad los combustibles fósiles en 2030, crear un Fondo Europeo de Transición Energética, incorporar participación pública en plantas renovables, proteger al lobo e intervenir precios en una cesta básica europea.',
      measureNumbers: [157, 160, 162, 181, 241],
    },
    {
      title: 'Fiscalidad verde, fin de paraísos fiscales y paz fuera del mando de la OTAN',
      text:
        'Plantea erradicar los paraísos fiscales en la UE, exigir el fin del genocidio y la ocupación en Palestina, promover un acuerdo de paz en Ucrania y sacar los ejércitos europeos del mando de la OTAN.',
      measureNumbers: [146, 149, 284, 285, 297],
    },
  ],
  'vox': [
    {
      title: 'Derogación del Pacto Verde Europeo y oposición a la Agenda 2030',
      text:
        'Propone frenar y derogar las normas del Pacto Verde Europeo y la Agenda 2030, eliminar los impuestos y cargas verdes y aprovechar todas las fuentes energéticas para abaratar la energía y garantizar la soberanía energética.',
      measureNumbers: [2, 5],
    },
    {
      title: 'Fronteras fuertes y expulsión inmediata de inmigrantes irregulares',
      text:
        'Exige persecución de mafias, expulsión inmediata de inmigrantes en situación irregular, mayor despliegue de Frontex en la frontera sur y acuerdos con países de tránsito para ejecutar las devoluciones.',
      measureNumbers: [3, 10],
    },
    {
      title: 'Preferencia comunitaria y reforma de la PAC sin condiciones verdes',
      text:
        'Pide revisar los acuerdos comerciales con terceros países para exigir las mismas normas a las importaciones, recuperar la preferencia comunitaria y aumentar los fondos de la PAC eliminando los requisitos ecológicos.',
      measureNumbers: [4, 8],
    },
    {
      title: 'Europa de naciones soberanas y agenda política en Iberoamérica',
      text:
        'Reivindica una Unión de Estados soberanos frente al centralismo de Bruselas, rechaza la agenda progresista europea en familia y cultura y propone liderar las relaciones de Europa con la Iberosfera.',
      measureNumbers: [1, 6, 7, 9],
    },
  ],
  'pp': [
    {
      title: 'Defensa del Estado de Derecho y nuevo delito europeo de traición',
      text:
        'Sitúa la defensa del Estado de Derecho frente a la Ley de Amnistía en el centro del desafío democrático, propone un delito europeo de traición, refuerza la Fiscalía Europea y pide que el español sea lengua de trabajo en la Comisión.',
      measureNumbers: [1, 2, 4, 6, 11],
    },
    {
      title: 'Competitividad, menos burocracia y apoyo al campo y la pesca',
      text:
        'Plantea una nueva agenda de competitividad con reducción de cargas administrativas, remuneración de sumideros de CO2 para agricultores y propietarios forestales y la creación de un Comisario específico de Pesca y Océanos.',
      measureNumbers: [37, 38, 46, 56],
    },
    {
      title: 'Acceso a la vivienda, salud mental juvenil y Bachillerato Schuman',
      text:
        'Incluye incentivos fiscales a la vivienda social, auditoría regulatoria de la construcción, autorización parental en redes sociales para menores de 16 años, un Bachillerato Schuman y un Imserso europeo.',
      measureNumbers: [21, 22, 23, 26, 34],
    },
    {
      title: 'Control de fronteras, migración regular y ampliación de la UE',
      text:
        'Defiende reforzar el control efectivo de fronteras, agilizar la expulsión de extranjeros condenados por delitos, encauzar la migración regular, respaldar la ampliación europea y estrechar lazos con Estados Unidos y el Magreb.',
      measureNumbers: [61, 63, 71, 73, 76],
    },
  ],
  'psoe': [
    {
      title: 'Plan Europeo de Vivienda Asequible y control del alquiler turístico',
      text:
        'Propone crear un Plan Europeo de Vivienda Asequible financiado por la Comisión, fijar objetivos vinculantes del 30 % y reforzar el control sobre las plataformas de alquiler turístico y el acceso juvenil.',
      measureNumbers: [126, 127, 129, 131, 132],
    },
    {
      title: 'Fiscalidad sobre multinacionales, unión bancaria y euro digital',
      text:
        'Plantea nuevos recursos propios europeos, mayor tributación a grandes multinacionales y fiscalidad verde, culminar la unión bancaria con un seguro europeo de depósitos y permitir al BCE emitir euros digitales.',
      measureNumbers: [24, 25, 28, 32, 34],
    },
    {
      title: 'Pacto Social Verde y neutralidad climática en 2050',
      text:
        'Defiende una transición ecológica socialmente justa con neutralidad climática en 2050, despliegue renovable, revisión del mercado eléctrico, nuevos objetivos de emisiones y una Estrategia de Resiliencia Hídrica.',
      measureNumbers: [60, 73, 74, 77, 103],
    },
    {
      title: 'Regulación de la inteligencia artificial y protección de menores en línea',
      text:
        'Propone una directiva sobre inteligencia artificial y algoritmos en el trabajo, una regulación europea integral para proteger a los menores en internet y normas más estrictas frente a la publicidad digital y los precios dinámicos.',
      measureNumbers: [47, 177, 178, 181, 217],
    },
    {
      title: 'Defensa común, apoyo a Ucrania y ampliación de la Unión',
      text:
        'Respalda una política europea común de seguridad y defensa más avanzada, el apoyo sostenido a Ucrania, la ayuda a la UNRWA en Palestina y una ampliación consistente junto a una Europa más federal.',
      measureNumbers: [339, 346, 350, 353, 385],
    },
  ],
};
