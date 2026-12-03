import type { KeyFinding } from '@/lib/election-data';

/** Key findings of the programs of the 23 de julio de 2023, by program id. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'escanos-en-blanco': [
    {
      title: 'Un programa de artículo único para dejar escaños vacíos',
      text:
        'La única propuesta es no adquirir la condición plena de diputado, no percibir sueldo, dietas ni complementos y no solicitar ni aceptar subvenciones públicas.',
      measureNumbers: [1],
    },
    {
      title: 'El texto incluye el desacuerdo con el sistema representativo',
      text:
        'El programa se dirige a los electores que no están conformes con el sistema representativo vigente y/o no se encuentran representados. Las versiones de 2015 a 2019 hablaban de electores que deseaban participar.',
      measureNumbers: [1],
    },
  ],
};
