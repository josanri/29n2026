import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the galicia regional election of 2024-02-18. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  psoe: [
    {
      title: 'Campo, escuela y servicios sociales',
      text: 'De sus 212 medidas, 33 tratan de educación, 31 del campo y el mar y 26 de políticas sociales.',
      measureNumbers: [47, 105, 120],
    },
    {
      title: 'Plazos inmediatos en sanidad y violencia',
      text: 'Anuncia de forma inmediata un plan contra las esperas y centros de crisis de 24 horas en las cuatro provincias.',
      measureNumbers: [71, 124],
    },
    {
      title: 'Renovables con participación pública',
      text: 'Plantea una sociedad 100 % pública que gestione las energías renovables de Galicia.',
      measureNumbers: [35],
    },
    {
      title: 'Alquiler y vivienda joven',
      text: 'Busca que la juventud no dedique más del 30 % del sueldo a pagar su casa.',
      measureNumbers: [160],
    },
  ],
  bng: [
    {
      title: 'Autodeterminación y más autogobierno',
      text: 'El primer eje pide reconocer el derecho de autodeterminación de Galicia.',
      measureNumbers: [9],
    },
    {
      title: 'El bienestar social, el eje mayor',
      text: 'El eje 4 reúne 217 de las 645 propuestas.',
      measureNumbers: [109, 137, 222],
    },
    {
      title: 'Porcentajes de gasto',
      text: 'Plantea un 25 % del gasto sanitario para la atención primaria y llegar al 7 % del PIB en educación.',
      measureNumbers: [109, 137, 185],
    },
  ],
};
