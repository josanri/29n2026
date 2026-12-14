import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the Illes Balears regional election of 26 de mayo de 2019. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'mes-per-mallorca': [
    {
      title: 'Reformar la ley de alquileres urbanos',
      text:
        'Pide una reforma inmediata de la LAU que ate la actualización de la renta al IPC y alargue los contratos a 5 años con propietarios personas físicas y a 7 con personas jurídicas.',
      measureNumbers: [1, 2],
    },
    {
      title: 'Renta básica de emancipación juvenil',
      text:
        'Plantea un plan de choque contra la pobreza juvenil con una renta básica de emancipación para las personas de 25 a 30 años.',
      measureNumbers: [391],
    },
    {
      title: 'Debate sobre una renta básica universal',
      text:
        'Quiere impulsar el debate social y ciudadano sobre una renta básica universal e incondicional.',
      measureNumbers: [454],
    },
    {
      title: 'Un 70 % de energía renovable',
      text:
        'Propone modificar el Plan Territorial Insular de Mallorca para zonificar las renovables y llegar al menos al 70 % de energía renovable, con prioridad para el suelo urbano o degradado.',
      measureNumbers: [580],
    },
    {
      title: 'El catalán, lengua vehicular de la escuela',
      text:
        'Promete que el catalán sea la lengua vehicular del sistema educativo y que al menos el 50 % de las actividades docentes y complementarias sean en catalán.',
      measureNumbers: [187],
    },
  ],
};
