import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the Comunidad Foral de Navarra regional election of 24 de mayo de 2015. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'eh-bildu': [
    {
      title: 'Reforma fiscal: IRPF marginal al 52 % y Sociedades del 24 % al 28 %',
      text:
        'En Hacienda (42 propuestas) plantea recuperar el tipo marginal del 52 % en el IRPF y fijar una escala progresiva en Sociedades del 24 % hasta 200.000 euros y del 28 % a partir de esa cuantía.',
      measureNumbers: [263, 267, 271],
    },
    {
      title: 'Sanidad, servicios sociales y política feminista lideran el programa',
      text:
        'Sanidad (147 propuestas), Política social (115), Deporte (113) y Política feminista (92) concentran más de un tercio de las 1.297 propuestas, con una OPE sanitaria inmediata y un techo del 20 % a la brecha salarial público-concertado.',
      measureNumbers: [1, 29, 141, 712],
    },
    {
      title: 'Salario mínimo de 1.075 euros y cooperación al 0,7 %',
      text:
        'Reivindica fijar el salario mínimo interprofesional en 1.075 euros por encima del umbral de pobreza y avanzar durante la legislatura hacia el 0,7 % del presupuesto en cooperación.',
      measureNumbers: [115, 305, 309],
    },
    {
      title: 'Euskera en toda la red pública y derogación de la Ley de Símbolos',
      text:
        'Propone garantizar la posibilidad de estudiar en euskera en la enseñanza pública de toda Navarra, reforzar la financiación local desde los Presupuestos de 2016 y derogar la Ley Foral de Símbolos.',
      measureNumbers: [804, 1281, 1295],
    },
  ],
};
