import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the Comunitat Valenciana regional election of 28 de mayo de 2023. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'pspv': [
    {
      title: 'Reducir las listas de espera a menos de 70 días',
      text:
        'Promete bajar la demora de las intervenciones quirúrgicas no urgentes por debajo de 70 días con el Plan Óptima. Desarrollará por completo el Plan Estratégico de Atención Primaria.',
      measureNumbers: [2, 3],
    },
    {
      title: 'Avales públicos y ayudas para la vivienda',
      text:
        'Propone con el IVF un programa de avales para comprar la primera vivienda, de modo que la financiación llegue hasta el 100 % del valor. Mantendrá la ayuda de 300 a 600 euros para las hipotecas variables.',
      measureNumbers: [47, 41],
    },
    {
      title: 'Nueva tarifa del IRPF y deducciones',
      text:
        'Aprobará una nueva tarifa autonómica del IRPF según el informe de la Comisión de Expertos, con rebajas fiscales. Añade una deducción temporal de 100 euros por la inflación.',
      measureNumbers: [110, 112],
    },
    {
      title: 'Plaza gratuita de 0 a 3 años',
      text:
        'Se compromete a que antes del fin de la legislatura todo el alumnado de 0 a 3 años tenga una plaza gratuita en una escuela infantil.',
      measureNumbers: [185],
    },
    {
      title: 'Financiación justa y derecho civil valenciano',
      text:
        'Seguirá reclamando una financiación justa y que el Estado absorba la deuda autonómica. Exigirá la reforma constitucional que recupere el derecho civil valenciano.',
      measureNumbers: [322, 315],
    },
  ],
};
