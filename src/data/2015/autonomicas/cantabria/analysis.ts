import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the Cantabria regional election of 24 de mayo de 2015. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'prc': [
    {
      title: 'Plan de reactivación para generar 25.000 empleos',
      text:
        'Propone un plan transversal consensuado con agentes económicos y sociales con el objetivo de crear al menos 25.000 puestos de trabajo y aprobar la Ley Cántabra de Emprendimiento.',
      measureNumbers: [1, 2],
    },
    {
      title: 'Fondo de Cooperación Municipal y 25 millones para obras locales',
      text:
        'Promete recuperar el Fondo de Cooperación Municipal con al menos 20 millones de euros, una ley de competencias impropias dotada con 17 millones y un plan de obras municipales de 25 millones.',
      measureNumbers: [47, 48, 51],
    },
    {
      title: 'Tren de Alta Velocidad e infraestructuras viarias ante el Estado',
      text:
        'Plantea recuperar el Protocolo de Integración Ferroviaria de 2010 para el AVE y reivindicar ante el Estado el Desfiladero de La Hermida, el tercer carril de la A-8 y la autovía A-73.',
      measureNumbers: [54, 58],
    },
    {
      title: '15 millones para Servicios Sociales y más inversión en Valdecilla',
      text:
        'Se compromete a devolver el Plan Concertado de Servicios Sociales al mínimo de 15 millones de euros y subir un 10 % anual el presupuesto del Instituto de Investigación Marqués de Valdecilla.',
      measureNumbers: [64, 86],
    },
    {
      title: 'Garantía Juvenil y fondo de capital riesgo de 5 millones',
      text:
        'Destina 4,5 millones de euros a la Garantía Juvenil para menores de 30 años y 5 millones a un fondo especial de capital riesgo joven para emprendedores menores de 35.',
      measureNumbers: [140, 141],
    },
  ],
};
