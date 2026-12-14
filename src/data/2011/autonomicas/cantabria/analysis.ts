import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the Cantabria regional election of 22 de mayo de 2011. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'prc': [
    {
      title: 'Reformar el Estatuto para mejorar la financiación',
      text:
        'Quiere reformar el Estatuto de Autonomía para garantizar la suficiencia de la financiación y poner a Cantabria en igualdad con las comunidades que ya lo han hecho.',
      measureNumbers: [66, 728],
    },
    {
      title: 'Pediatría hasta los 18 años',
      text:
        'Propone ampliar la edad de atención pediátrica de los 16 a los 18 años, también en la atención hospitalaria.',
      measureNumbers: [368],
    },
    {
      title: 'Carnet Joven con descuentos culturales y deportivos',
      text:
        'Plantea una bonificación de al menos el 50 % en la entrada a museos, conciertos, exposiciones y actividades deportivas dentro del Carnet Joven.',
      measureNumbers: [196],
    },
    {
      title: 'Ley del Área Metropolitana de la Bahía de Santander',
      text:
        'Se compromete a elaborar y aprobar la ley que constituya el Área Metropolitana de la Bahía de Santander.',
      measureNumbers: [744],
    },
    {
      title: 'Las renovables como motor industrial',
      text:
        'Presenta las energías renovables como motor del nuevo modelo de desarrollo industrial y quiere impulsar la industria del medio ambiente y las energías alternativas.',
      measureNumbers: [76, 116],
    },
  ],
};
