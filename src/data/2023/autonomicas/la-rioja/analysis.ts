import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the La Rioja regional election of 28 de mayo de 2023. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'pp': [
    {
      title: 'Rebaja de todos los tramos del IRPF y de impuestos autonómicos',
      text:
        'Promete reducir todos los tramos del IRPF para convertir a La Rioja en la comunidad con el impuesto sobre la renta más bajo de España, junto con nuevas rebajas fiscales.',
      measureNumbers: [98],
    },
    {
      title: 'Cuota cero para autónomos jóvenes y mayores de 60 años',
      text:
        'Propone implantar la cuota cero a la Seguridad Social durante dos años para autónomos menores de 30 y mayores de 60 años, y asumir el 50 % de la cotización de su primer trabajador.',
      measureNumbers: [61, 63],
    },
    {
      title: '32 millones de euros en dos años para el sector vitivinícola',
      text:
        'Plantea una inversión de 32 millones de euros en dos años en apoyo al sector del vino y complementar con 8 millones propios la reducción del presupuesto del ISV.',
      measureNumbers: [325, 326],
    },
    {
      title: 'Atención Primaria al 20 % y gasto sanitario por encima del 7,5 % del PIB',
      text:
        'Se compromete a elevar el peso de la Atención Primaria hasta el 20 % del gasto al final de la legislatura y mantener la inversión sanitaria anual por encima del 7,5 % del PIB regional.',
      measureNumbers: [493, 525],
    },
    {
      title: 'Bajada de ratios escolares en 2024-2025 y nuevo Decreto de Convivencia',
      text:
        'Fija una reducción de ratios a 30 alumnos en Bachillerato y 28 en la ESO para el curso 2024-2025, y promete derogar el Decreto de Convivencia vigente.',
      measureNumbers: [706, 684],
    },
  ],
  'psoe': [
    {
      title: 'Ampliar el Hospital de Calahorra y los centros de salud',
      text:
        'Propone un nuevo edificio anexo de cuatro plantas en el Hospital de Calahorra. También promete ampliar y mejorar los centros de salud y los consultorios médicos.',
      measureNumbers: [6, 7],
    },
    {
      title: 'Avales públicos para comprar la primera vivienda',
      text:
        'Promete avales públicos del Gobierno de La Rioja para comprar la primera vivienda. Añade más vivienda pública en alquiler social y ayudas al alquiler abiertas todo el año.',
      measureNumbers: [311, 312, 313],
    },
    {
      title: 'Bonificar la cuota de autónomos el primer año',
      text:
        'Incluye un programa que bonifica la cuota de autónomos durante el primer año de actividad.',
      measureNumbers: [229],
    },
    {
      title: 'Financiación plurianual para la Universidad de La Rioja',
      text:
        'Propone un convenio de financiación plurianual que dote a la Universidad de La Rioja de recursos suficientes.',
      measureNumbers: [292],
    },
    {
      title: 'Nueva financiación autonómica y fondo local',
      text:
        'Reclama un nuevo sistema de financiación autonómica. Promete consolidar el Fondo de cooperación local para las entidades locales.',
      measureNumbers: [405, 420],
    },
  ],
};
