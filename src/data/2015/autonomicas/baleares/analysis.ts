import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the Illes Balears regional election of 24 de mayo de 2015. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'mes-per-mallorca': [
    {
      title: 'Subir la inversión en educación al 4,4 % del PIB',
      text:
        'Promete aumentar un 10 % cada año el presupuesto de Educación hasta llegar al 4,4 % del PIB al final de la legislatura.',
      measureNumbers: [1],
    },
    {
      title: 'Derogar el TIL',
      text:
        'Quiere derogar el decreto del Tratamiento Integrado de Lenguas, que ha provocado el rechazo de la comunidad educativa, y dar autonomía pedagógica a los centros.',
      measureNumbers: [38],
    },
    {
      title: 'Estudiar una renta básica de ciudadanía',
      text:
        'Plantea estudiar su viabilidad y abrir el debate social, e incluir su posible financiación en el Plan Estratégico de Transición.',
      measureNumbers: [500],
    },
    {
      title: 'Frenar la importación de residuos a la incineradora',
      text:
        'Propone no importar residuos de fuera de Mallorca para incinerar, revisar la tasa y el contrato con TIRME y aprobar una ley balear de residuos.',
      measureNumbers: [576],
    },
    {
      title: 'Financiación justa para aplicar las competencias',
      text:
        'Sostiene que sin una financiación justa no se pueden aplicar las competencias del Estatuto, en especial la educación, la sanidad y los servicios sociales.',
      measureNumbers: [810],
    },
  ],
};
