import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the Galicia regional election of 19 de octubre de 1997. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  bng: [
    {
      title: 'La política económica ocupa más de un tercio del programa',
      text:
        'El primer capítulo reúne 646 de las 1.765 propuestas, con el objetivo de elevar al menos al 12 % del total estatal la participación gallega en los fondos estructurales europeos y reforzar la autonomía financiera.',
      measureNumbers: [1, 58, 70],
    },
    {
      title: 'Depuración de aguas para el 85-90 % de la población en 4 años',
      text:
        'En Medio Ambiente (140 propuestas) fija el plazo de 4 años para que entre el 85 % y el 90 % de la población gallega cuente con depuración de aguas residuales, con prioridad para ciudades, villas y rías.',
      measureNumbers: [834, 915],
    },
    {
      title: 'Plan de Igualdad en 18 meses y derogación de leyes sociales',
      text:
        'En política laboral, social, mujeres y juventud (285 propuestas) compromete aprobar un Plan de Igualdad en 18 meses, cubrir con residencias al 15 % del alumnado universitario y derogar las leyes de servicios sociales y de familia.',
      measureNumbers: [1395, 1405, 1469],
    },
    {
      title: 'Normalización inmediata en la justicia y 50 % más de actualidad gallega',
      text:
        'En política institucional y cultura plantea medidas inmediatas de normalización del gallego en notarías y juzgados e incrementar un 50 % el tiempo dedicado a la actualidad gallega en los medios públicos.',
      measureNumbers: [1191, 1511, 1565],
    },
  ],
};
