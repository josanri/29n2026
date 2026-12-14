import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the Cataluña regional election of 21 de diciembre de 2017. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  psc: [
    {
      title: 'Federalismo y votar de nuevo, sin referéndum de independencia',
      text:
        'El capítulo final tiene solo cuatro propuestas: un acuerdo de reconciliación, un nuevo modelo de financiación (hacienda federal), una reforma constitucional federal y «sancionar los acuerdos votando de nuevo», con una doble votación: primero la reforma en toda España y después el nuevo estatuto en Cataluña.',
      measureNumbers: [711, 712, 713, 714],
    },
    {
      title: 'Educación al 6 % del PIB y matrículas un 30 % más baratas',
      text:
        'Compromete destinar el 6 % del PIB a educación, rebajar de inmediato en el primer año un 30 % el coste de las matrículas universitarias e igualar el de los másteres con el de los grados, y llevar la cultura al 1,5 % del presupuesto, el doble del actual.',
      measureNumbers: [273, 299, 231],
    },
    {
      title: 'Agenda de trabajo en seis meses y salario mínimo al 60 % del medio',
      text:
        'Plantea aprobar en los primeros seis meses de gobierno la Agenda pel Treball i les Noves Oportunitats y promover un salario mínimo del 60 % del salario medio en tres años. Los cinco apartados del capítulo 1 reúnen 210 de las 714 propuestas.',
      measureNumbers: [1, 54],
    },
    {
      title: 'Dos derogaciones explícitas y fin de las nucleares en 2027',
      text:
        'Propone impulsar la derogación del Plan hidrológico de la cuenca del Ebro y de la Ley de racionalización y sostenibilidad de la administración local (LRSAL), y cerrar los reactores nucleares al final de su vida útil de 40 años, de modo que el último esté cerrado en 2027.',
      measureNumbers: [79, 664, 66],
    },
    {
      title: 'Cohesión social: infancia al 2,2 % del PIB y recuperar la Llei de Barris',
      text:
        'El capítulo 3, de cohesión social, reúne 216 propuestas. Incluye subir gradualmente la protección social de la infancia del 0,9 % al 2,2 % del PIB y recuperar los objetivos sociales de la Llei de Barris para transformar los barrios.',
      measureNumbers: [553, 318],
    },
    {
      title: 'Subvenciones competitivas y más dinero para los ayuntamientos',
      text:
        'Quiere que el 95 % de las subvenciones a particulares y entidades se concedan en concurrencia competitiva, y subir las transferencias a los ayuntamientos hasta el 5 % de los ingresos corrientes de la Generalitat en 2019.',
      measureNumbers: [609, 671],
    },
  ],
};
