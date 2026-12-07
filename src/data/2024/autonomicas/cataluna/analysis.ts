import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the cataluna regional election of 2024-05-12. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  erc: [
    {
      title: 'Un referéndum acordado encabeza el programa',
      text: 'La primera sección trata del referéndum: más apoyo social e internacional para pactarlo.',
      measureNumbers: [1, 2, 3],
    },
    {
      title: 'Vivienda con cifras',
      text: 'Fija un mínimo de 1.000 millones al año, 10.000 viviendas de alquiler asequible cada año y desplegar el límite de precios del alquiler.',
      measureNumbers: [214, 215, 216, 222],
    },
    {
      title: 'Traspaso de Rodalies',
      text: 'Propone consolidar y ampliar el traspaso integral de Rodalies y un plan de choque para el servicio.',
      measureNumbers: [515, 516, 530],
    },
    {
      title: 'Cambios fiscales en dos sentidos',
      text: 'Rebaja el IRPF a las rentas de menos de 35.000 euros y quiere hacer permanentes los impuestos a la banca y a las energéticas.',
      measureNumbers: [326, 338, 342],
    },
  ],
  psc: [
    {
      title: 'Cohesión social y economía, los bloques mayores',
      text: 'De 973 propuestas, el bloque de cohesión social reúne 279 y el de prosperidad económica, 193.',
      measureNumbers: [167, 617],
    },
    {
      title: 'Más vivienda pública',
      text: 'Plantea ampliar el parque público en 4.000 viviendas al año e incorporar entre 140.000 y 200.000 a la vivienda protegida.',
      measureNumbers: [292, 294],
    },
    {
      title: 'Refuerzo de policías y bomberos',
      text: 'Quiere sumar 5.000 mossos hasta llegar a 22.000 y alcanzar 3.500 bomberos.',
      measureNumbers: [710, 716],
    },
    {
      title: 'Sanidad al 7 % del PIB',
      text: 'Fija un objetivo de inversión sanitaria del 7 % del PIB.',
      measureNumbers: [617],
    },
  ],
  junts: [
    {
      title: 'La economía es el bloque mayor',
      text: 'El bloque «Un país en transformació» reúne 534 de las 1013 propuestas.',
      measureNumbers: [192, 204, 206],
    },
    {
      title: 'El déficit fiscal como argumento',
      text: 'Varias propuestas se justifican con el déficit fiscal de Cataluña con el Estado.',
      measureNumbers: [192, 206],
    },
    {
      title: 'Sanidad al 8 % del PIB',
      text: 'Fija el gasto sanitario en los estándares europeos, con una cuarta parte para la atención primaria.',
      measureNumbers: [819],
    },
  ],
  comuns: [
    {
      title: 'El programa más extenso de Cataluña hasta ahora',
      text: 'Suma 1989 propuestas; las mayores partes son la transición económica y ecológica y el nuevo modelo social.',
      measureNumbers: [526, 795],
    },
    {
      title: 'Vivienda con cifras detalladas',
      text: 'Plantea 15.000 viviendas más de alquiler social y entre el 1 % y el 1,5 % del PIB para vivienda.',
      measureNumbers: [623, 625, 627],
    },
    {
      title: 'Suelos de gasto en salud, educación e investigación',
      text: 'Pide al menos un 7 % del PIB para sanidad, llegar al 7 % en educación y al 3 % en I+D+I.',
      measureNumbers: [526, 795, 823],
    },
    {
      title: 'Un referéndum con procedimiento pactado',
      text: 'Propone acordar un procedimiento para consultar a la ciudadanía sobre el futuro político.',
      measureNumbers: [1383],
    },
  ],
  vox: [
    {
      title: 'Derogaciones de normas catalanas',
      text: 'Anuncia derogar leyes de género, la Ley 11/2014 y la Ley de Educación de Cataluña, entre otras.',
      measureNumbers: [3, 5, 7, 14],
    },
    {
      title: 'El español en la escuela',
      text: 'Garantiza la enseñanza en español y retira ayudas a quienes quieran imponer el catalán como lengua única.',
      measureNumbers: [14, 15],
    },
    {
      title: 'Inmigración y seguridad',
      text: 'Pide expulsar a quienes entren de forma ilegal y a los imanes que propaguen el radicalismo.',
      measureNumbers: [24, 31, 112],
    },
    {
      title: 'Vivienda y ocupación',
      text: 'Quiere derogar la Ley por el Derecho a la Vivienda y las normas que, según el partido, protegen la ocupación.',
      measureNumbers: [95, 97],
    },
  ],
  cs: [
    {
      title: 'Contra la amnistía y por el bilingüismo',
      text: 'La primera parte trata de la convivencia, la lengua y el rechazo a la amnistía.',
      measureNumbers: [22],
    },
    {
      title: 'Desalojo en 24 horas',
      text: 'Propone una ley contra la ocupación con desalojo en un día.',
      measureNumbers: [96],
    },
    {
      title: 'Gratuidad en la escuela',
      text: 'Educación infantil de 0 a 3 años y libros de texto gratuitos.',
      measureNumbers: [70, 74],
    },
    {
      title: 'I+D+i al 2 % del PIB',
      text: 'Fija el objetivo europeo de inversión en investigación.',
      measureNumbers: [44],
    },
  ],
  cup: [
    {
      title: 'Dos tercios, en derechos sociales',
      text: 'El bloque «Dels privilegis als drets» reúne 611 de las 911 propuestas.',
      measureNumbers: [259, 456],
    },
    {
      title: 'Nacionalizaciones',
      text: 'Propone nacionalizar peajes, consorcios sanitarios y mutuas.',
      measureNumbers: [221, 364],
    },
    {
      title: 'Vivienda y ciencia con porcentajes',
      text: 'Un 1,5 % del PIB para vivienda y un 3 % para I+D.',
      measureNumbers: [179, 259],
    },
    {
      title: 'Autodeterminación',
      text: 'El último bloque trata de la independencia como medio para el cambio social.',
      measureNumbers: [864, 910],
    },
  ],
  alianca: [
    {
      title: 'La independencia, primer punto',
      text: 'Declara que quiere defender y declarar la independencia de Cataluña.',
      measureNumbers: [1, 12],
    },
    {
      title: 'Inmigración',
      text: 'El segundo tema trata de inmigración, integración y asilo, con repatriación en los casos que indica.',
      measureNumbers: [2, 10],
    },
    {
      title: 'Supresión de impuestos',
      text: 'Eliminar sucesiones y donaciones, y transmisiones en la primera vivienda de los jóvenes.',
      measureNumbers: [6, 14],
    },
    {
      title: 'Prosa, no lista de medidas',
      text: 'El documento desarrolla 31 temas en texto corrido.',
      measureNumbers: [1, 31],
    },
  ],
};
