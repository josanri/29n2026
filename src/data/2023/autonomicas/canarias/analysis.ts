import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the Canarias regional election of 28 de mayo de 2023. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'cc': [
    {
      title: 'Tarifa plana de 30 euros para autónomos y bonificación del 75 % a jóvenes',
      text:
        'Propone una tarifa plana de 30 euros al mes durante 36 meses para autónomos (con reducción del 80 % hasta el mes 48) y una bonificación del 75 % de la cuota empresarial por contratos indefinidos a jóvenes.',
      measureNumbers: [25, 26],
    },
    {
      title: 'Plan 5.0 para poner 7.000 viviendas en el mercado',
      text:
        'Se compromete a activar un Plan 5.0 estructurado en cinco programas para movilizar 7.000 viviendas en Canarias.',
      measureNumbers: [277],
    },
    {
      title: 'Cumplimiento del REF, el Estatuto y estrategia con África',
      text:
        'Exige presupuestos generales que cumplan con el Régimen Económico y Fiscal y el Estatuto de Autonomía, y plantea reforzar las relaciones institucionales, empresariales y culturales con los países africanos vecinos.',
      measureNumbers: [170, 193],
    },
    {
      title: 'Educación infantil de 0 a 3 años y bilingüismo en centros públicos',
      text:
        'Promete ampliar la oferta de Educación Infantil de 0 a 3 años e impulsar la inmersión en lenguas extranjeras para acreditar como bilingües los centros sostenidos con fondos públicos.',
      measureNumbers: [1, 9],
    },
    {
      title: 'Plan Integral de Atención a la Discapacidad y reto demográfico',
      text:
        'Incluye aprobar el Plan Integral de Atención a la Discapacidad de Canarias y poner en marcha medidas sobre el reto demográfico y el equilibrio poblacional.',
      measureNumbers: [197, 257],
    },
  ],
  'nc-bc': [
    {
      title: 'Crear 5.000 viviendas nuevas y más ayudas al alquiler',
      text:
        'Propone construir 5.000 viviendas nuevas, ampliar las ayudas al alquiler y agilizar la resolución de solicitudes en materia de vivienda.',
      measureNumbers: [8, 9, 10],
    },
    {
      title: '1.100.000 empleos en cuatro años y subida del SMI',
      text:
        'Fija el objetivo de alcanzar 1.100.000 empleos antes de cuatro años, subir el Salario Mínimo Interprofesional y mantener la Renta Canaria de Ciudadanía y el Ingreso Mínimo Vital.',
      measureNumbers: [11, 12, 13, 39],
    },
    {
      title: 'Neutralidad climática en 2040 y soberanía energética',
      text:
        'Plantea alcanzar la neutralidad climática en el año 2040 y avanzar hacia la soberanía energética y alimentaria del archipiélago.',
      measureNumbers: [44, 45],
    },
    {
      title: 'Policía única canaria y 300 nuevos puestos de policía',
      text:
        'Propone crear una policía única que integre la Policía Canaria y la Policía Local, y convocar 300 puestos de trabajo de policía.',
      measureNumbers: [15, 16],
    },
    {
      title: 'Educación de 0 a 3 años y nueva Ley de Ordenación Sanitaria',
      text:
        'Defiende escolarizar a niños y niñas de 0 a 3 años, ampliar la Formación Profesional Dual, renovar la Ley de Ordenación Sanitaria y aprobar un nuevo Plan de Salud.',
      measureNumbers: [2, 3, 4, 5],
    },
  ],
};
