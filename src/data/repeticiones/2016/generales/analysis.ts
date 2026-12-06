import type { KeyFinding } from '@/lib/election-data';

/** Key findings of the programs of the 26 de junio de 2016, by program id. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  erc: [
    {
      title: '175 compromisos concretos en el programa del 26J',
      text:
        'ERC combina diez propuestas resumidas bajo el lema «#noupaís» y 165 iniciativas en listas, organizadas en tres grandes bloques sobre el mandato del 27S, la República catalana y los intereses comunes.',
      measureNumbers: [1, 10, 73, 148, 175],
    },
    {
      title: 'La soberanía y el bienestar forman un mismo programa',
      text:
        'Las propuestas enlazan el proceso independentista con pensiones, sanidad, vivienda, trabajo, energía y transparencia administrativa.',
      measureNumbers: [74, 100, 130, 150, 165],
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
  vox: [
    {
      title: 'Un solo Gobierno y un solo Parlamento',
      text:
        'El programa empieza por el modelo de Estado: suprimir los parlamentos autonómicos y el Senado, devolver al Estado la educación, la sanidad y la justicia, y disolver las policías autonómicas.',
      measureNumbers: [1, 2, 3, 49, 78],
    },
    {
      title: 'La familia y los valores, el capítulo más largo',
      text:
        'El capítulo sobre la vida y los valores tiene 95 de las 506 medidas. Pide derogar la Ley Aído, reservar la equiparación a la «familia natural» entre hombre y mujer, eliminar las cuotas por sexo y sustituir el trato penal distinto por sexo.',
      measureNumbers: [86, 96, 137, 143, 151],
    },
    {
      title: 'Un tipo único y menos impuestos',
      text:
        'Propone un tipo único en el IRPF que acabe en el 21 %, un mínimo exento de 12.000 euros, 3.000 euros de exención por hijo, suprimir Patrimonio y Sucesiones y bajar las cotizaciones entre 5 y 15 puntos.',
      measureNumbers: [377, 378, 381, 382, 452],
    },
    {
      title: 'Terrorismo: 50 medidas',
      text:
        'Un capítulo entero trata del terrorismo: retirar la autorización para negociar con ETA, investigar los atentados del 11-M, garantizar el cumplimiento íntegro de las penas, cerrar las mezquitas fundamentalistas y aplicar la cadena perpetua a los yihadistas.',
      measureNumbers: [183, 191, 193, 224, 226],
    },
    {
      title: 'Educación estatal y cheque escolar',
      text:
        'El capítulo de educación, juventud y deporte pide competencias estatales, un cheque escolar para elegir centro, un máximo de 20 alumnos por aula, un examen nacional para acceder a la docencia y el reconocimiento de la educación en el hogar.',
      measureNumbers: [232, 235, 259, 270, 282],
    },
    {
      title: 'Pensiones con una parte de capitalización',
      text:
        'Plantea pasar a un sistema mixto de reparto y capitalización, con cuentas individuales desde el segundo año de legislatura, libertad para elegir la gestión y las pensiones contributivas exentas del IRPF.',
      measureNumbers: [446, 447, 448, 450],
    },
  ],
  pacma: [
    {
      title: 'La protección animal es el primer capítulo y el más largo',
      text:
        '«Defensa de los animales» tiene 29 de las 81 propuestas: una ley marco estatal, una fiscalía contra el maltrato, el fin de la caza y de los espectáculos con animales y el cierre de las granjas peleteras.',
      measureNumbers: [1, 2, 9, 10, 19],
    },
    {
      title: 'Tres propuestas nuevas respecto a diciembre de 2015',
      text:
        'El programa de junio añade el fin de la pesca deportiva, el rechazo inmediato al TTIP y el cierre inmediato de las centrales nucleares que superaron su vida útil, como Almaraz y Garoña.',
      measureNumbers: [29, 43, 45],
    },
    {
      title: 'De la sanidad pública animal a las ayudas veterinarias',
      text:
        'El programa de 2015 pedía un sistema público de salud para los animales y suprimir el 21 % de IVA veterinario. El de 2016 pide ayudas públicas para las familias sin recursos y reducir ese IVA.',
      measureNumbers: [17],
    },
    {
      title: 'Circunscripción única para el Congreso',
      text:
        'La reforma electoral de 2016 pide repartir los diputados en una circunscripción única, como en las elecciones europeas, en lugar de la ampliación hasta 400 diputados de 2015. La representación territorial pasa al Senado.',
      measureNumbers: [47, 48],
    },
    {
      title: 'Las pensiones entran en la Constitución',
      text:
        'La propuesta de empleo añade una reforma constitucional que prohíba recortar o privatizar las pensiones públicas y obligue a mantener su poder adquisitivo. Pide también un Plan Nacional de Empleo Verde en un año como máximo.',
      measureNumbers: [62],
    },
    {
      title: 'Derogaciones: ley mordaza, reforma laboral y LOMCE',
      text:
        'Ocho propuestas dicen «derogar». Entre ellas están la Ley de Seguridad Ciudadana, la reforma laboral, la LOMCE, los acuerdos con la Santa Sede, el real decreto del «impuesto al sol» y los cupos de caza del lobo.',
      measureNumbers: [25, 33, 53, 54, 57, 72],
    },
  ],
  upyd: [
    {
      title: 'Las 483 propuestas del 20D, casi sin cambios',
      text:
        'El programa del 26J repite las 483 propuestas de diciembre de 2015, en el mismo orden. Solo cambia la redacción de unas pocas, como la 197, la 336 o la 438.',
      measureNumbers: [197, 336, 438],
    },
    {
      title: 'La economía es el capítulo más largo',
      text:
        '«Economía» tiene 106 de las 483 propuestas, por delante de educación (66) y de políticas sociales (65). Va del recorte del gasto superfluo y una reforma fiscal a la reforma laboral y la creación de empresas.',
      measureNumbers: [33, 61, 85, 99],
    },
    {
      title: 'Estado federal con competencias devueltas',
      text:
        'Pide un Estado federal cooperativo por reforma constitucional: educación, sanidad y justicia vuelven al Estado, desaparecen los conciertos vasco y navarro, las diputaciones y el Senado, y se fusionan los municipios pequeños.',
      measureNumbers: [1, 3, 4, 5, 6],
    },
    {
      title: 'Regeneración y corrupción',
      text:
        'El capítulo de transparencia tiene 49 propuestas: impedir que los imputados por corrupción sean candidatos, limitar los indultos, penar la financiación ilegal y el enriquecimiento ilícito y eliminar los aforamientos.',
      measureNumbers: [157, 160, 162, 163, 166],
    },
    {
      title: 'Contrato único y mochila austriaca',
      text:
        'La reforma laboral propone un contrato único indefinido con indemnización creciente, la «mochila austriaca», una actualización del salario mínimo ligada al salario medio y una Ley de Huelga.',
      measureNumbers: [85, 86, 93, 96],
    },
    {
      title: 'Eutanasia, cannabis, aborto y gestación subrogada',
      text:
        'En sanidad propone legalizar la gestación subrogada, una ley de plazos para el aborto, una ley de eutanasia y despenalizar el consumo de cannabis con información sanitaria suficiente.',
      measureNumbers: [369, 374, 380, 381],
    },
  ],
  'eaj-pnv': [
    {
      title: 'Las mismas 94 propuestas que seis meses antes',
      text:
        'El texto de las 94 propuestas es el del programa del 20 de diciembre de 2015, incluidos el salario mínimo de 800 euros y la llegada de la Alta Velocidad en 2019.',
      measureNumbers: [1, 25, 49],
    },
    {
      title: 'Derechos y libertades, el apartado más largo',
      text:
        'De las 94 propuestas, 21 están en el apartado de derechos y libertades: justicia vasca, memoria histórica, jurisdicción universal, rechazo de la cadena perpetua y derechos de las personas migrantes. Le sigue el medio ambiente, con 12.',
      measureNumbers: [64, 70, 73, 74, 78],
    },
    {
      title: 'Transferencias pendientes hacia Euskadi',
      text:
        'Pide para Euskadi competencias sobre crédito, banca y seguros, las pensiones, la formación sanitaria especializada y otras áreas de Sanidad, los aeropuertos y las prisiones.',
      measureNumbers: [18, 30, 37, 46, 65],
    },
    {
      title: 'Marco vasco de relaciones laborales y salario mínimo de 800 euros',
      text:
        'Quiere un marco autónomo propio de relaciones laborales, cambiar en profundidad la reforma laboral de 2012, subir el salario mínimo hasta 800 euros al final de la legislatura y alargar la prestación por desempleo hasta 36 meses.',
      measureNumbers: [19, 21, 25, 26],
    },
    {
      title: 'Pensiones según el IPC y viudedad al 80 %',
      text:
        'Propone revalorizar las pensiones con el IPC sin que bajen en su valor nominal, elevar viudedad y orfandad hasta el 80 % de los ingresos del cónyuge fallecido e impulsar los planes de empresa.',
      measureNumbers: [31, 32, 33, 34],
    },
    {
      title: 'Nuevo estatus político con derecho a decidir',
      text:
        'El último apartado no da medidas numeradas, sino cinco compromisos: la sociedad vasca es un Pueblo con derecho y capacidad para decidir su futuro, y los conflictos se resuelven con diálogo y negociación.',
      measureNumbers: [90, 91, 92, 93, 94],
    },
  ],
};
