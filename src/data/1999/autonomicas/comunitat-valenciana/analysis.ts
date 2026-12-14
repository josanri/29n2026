import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the Comunitat Valenciana regional election of 13 de junio de 1999. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'eupv': [
    {
      title: 'Las 35 horas por ley',
      text:
        'Pide que la Generalitat inste al Congreso a aprobar las 35 horas semanales por ley y que las empresas con convenios con la administración las apliquen.',
      measureNumbers: [111, 119],
    },
    {
      title: 'Cerrar la central nuclear de Cofrentes',
      text:
        'Propone un plan de ahorro energético que permita la parada inmediata de Cofrentes, un plan de emergencia nuclear para todo el País Valenciano y seguimiento de la salud de sus trabajadores.',
      measureNumbers: [598, 601, 600],
    },
    {
      title: 'Insumisión y fin de las ayudas al ejército',
      text:
        'Se compromete con la insumisión, rechaza toda ayuda de las administraciones locales y autonómicas al ejército y no admite material nuclear en el territorio.',
      measureNumbers: [149, 153, 154],
    },
    {
      title: 'Reducir los conciertos con la escuela privada',
      text:
        'Plantea reducir de forma progresiva los conciertos con la escuela privada al mismo ritmo que se amplía la oferta pública.',
      measureNumbers: [403],
    },
    {
      title: 'Consell Valencià de la Comunicació',
      text:
        'Crea un consejo con sindicatos, organizaciones empresariales y municipios que asuma las funciones del Consell Assessor de RTVE, y un consejo de la prensa con profesionales.',
      measureNumbers: [560, 561, 562],
    },
  ],
};
