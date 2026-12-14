import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the Andalucía regional election of 2 de diciembre de 2018. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'alter': [
    {
      title: 'Referéndum sobre la monarquía y una república',
      text:
        'Propondrá en el Parlamento de Andalucía derogar la monarquía y abrir un proceso hacia la república, e ilegalizar las asociaciones que hagan apología del franquismo o del fascismo.',
      measureNumbers: [55, 56],
    },
    {
      title: 'Banca pública andaluza y reforma agraria',
      text:
        'Plantea crear una banca pública andaluza al servicio de la creación de riqueza y empleo, una reforma agraria contra el paro de los jornaleros y un plan especial contra la pobreza energética que prohíba los cortes de luz y agua.',
      measureNumbers: [21, 24, 26],
    },
    {
      title: 'Más sanidad pública: sin copago y recuperar lo privatizado',
      text:
        'Quiere suprimir el copago farmacéutico y hospitalario, recuperar los servicios privatizados, elevar la ratio de camas hasta la media estatal y fijar un nuevo mapa sanitario de Andalucía.',
      measureNumbers: [14, 15, 18, 17],
    },
    {
      title: 'Desahucios, alquiler social y parque público',
      text:
        'Pide paralizar de inmediato los desahucios en viviendas de personas jurídicas, una ley de vivienda con dación en pago y un parque público de alquiler social con las viviendas vacías de la banca rescatada.',
      measureNumbers: [32, 33, 34],
    },
    {
      title: 'Comarcas en lugar de diputaciones y circunscripción única',
      text:
        'Propone comarcalizar Andalucía, suprimir las diputaciones provinciales, establecer una circunscripción única, una nueva ley electoral y la eliminación de los aforamientos.',
      measureNumbers: [57, 59, 61, 72],
    },
  ],
  'equo-iniciativa': [
    {
      title: 'Salario mínimo de 1.000 euros y derogación de las reformas laborales',
      text:
        'Propone subir el Salario Mínimo Interprofesional hasta los 1.000 euros, derogar las reformas laborales de 2010 y 2012 e impulsar el reparto del empleo con reducción de jornada.',
      measureNumbers: [4, 7, 9],
    },
    {
      title: '70 % de electricidad renovable en 2030 y tasa al CO2',
      text:
        'Fija alcanzar el 70 % de consumo eléctrico renovable en 2030, rechaza nuevos proyectos de combustibles fósiles y plantea una tasa sobre las emisiones de CO2.',
      measureNumbers: [104, 107, 144],
    },
    {
      title: 'Sanidad al 7,5 % del PIB y 500 millones más para dependencia',
      text:
        'Propone una financiación básica del Servicio Sanitario Público Andaluz del 7 % del PIB con objetivo del 7,5 %, además de 500 millones adicionales para la Ley de Dependencia.',
      measureNumbers: [395, 439],
    },
    {
      title: 'Jubilación a los 65 años y derecho al voto a los 16',
      text:
        'Incluye restablecer la edad de jubilación ordinaria a los 65 años y reconocer el derecho al voto a partir de los 16 años.',
      measureNumbers: [426, 544],
    },
    {
      title: 'Fin de los aforamientos y condonación del FLA',
      text:
        'Defiende eliminar los aforamientos, derogar la Ley de Unidad de Mercado y la ley de reforma local, y reclamar la condonación del Fondo de Liquidez Autonómica.',
      measureNumbers: [674, 723, 730, 740],
    },
  ],
};
