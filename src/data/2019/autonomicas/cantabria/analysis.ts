import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the Cantabria regional election of 26 de mayo de 2019. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'pp': [
    {
      title: 'Eliminar el Impuesto sobre Sucesiones y Donaciones',
      text:
        'Se compromete a que desaparezca el Impuesto sobre Sucesiones y Donaciones en Cantabria.',
      measureNumbers: [62],
    },
    {
      title: 'Rebajar el IRPF autonómico a rentas bajas',
      text:
        'Propone rebajar el tramo autonómico del IRPF a las rentas inferiores a 20.000 euros.',
      measureNumbers: [52],
    },
    {
      title: 'Ayudas fiscales para la primera vivienda de los jóvenes',
      text:
        'Plantea una deducción del 15 % en el IRPF para jóvenes menores de 35 años que compren su vivienda, y quitar el impuesto de actos jurídicos documentados de las hipotecas de primera vivienda.',
      measureNumbers: [44, 63],
    },
    {
      title: 'Reactivar la vivienda social',
      text:
        'Quiere reactivar la promoción de vivienda social nueva para venta y alquiler, con diseño racional para reducir costes y un precio de venta que regule el mercado.',
      measureNumbers: [405],
    },
    {
      title: 'Negociar una nueva financiación autonómica',
      text:
        'Promete evitar el aislamiento institucional de Cantabria en la negociación de un nuevo modelo de financiación autonómica.',
      measureNumbers: [274],
    },
  ],
};
