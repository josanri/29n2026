import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the Castilla y León regional election of 13 de febrero de 2022. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  psoe: [
    {
      title: 'Diez primeras decisiones: consultorios en 48 horas y 163 M€ en ayudas',
      text:
        'El programa abre con diez decisiones de aplicación inmediata: reabrir todos los consultorios médicos con espera máxima de 48 horas, habilitar 163 millones en ayudas directas y llevar a ley la gratuidad de los libros de texto.',
      measureNumbers: [1, 4, 5],
    },
    {
      title: 'Reto demográfico: 25 % de fondos europeos y 100 Mbps universales',
      text:
        'Lucha contra la despoblación, desarrollo rural y agricultura agrupan 157 propuestas, con la meta de captar el 25 % de los fondos de recuperación para el reto demográfico y llevar internet a 100 Mbps a todo el territorio.',
      measureNumbers: [38, 39, 40],
    },
    {
      title: 'Economía, educación y políticas sociales suman casi la mitad del programa',
      text:
        'Economía, empleo e industria (186 propuestas), Educación y ciencia (146) y Derechos sociales, igualdad y juventud (221 en conjunto) concentran el grueso de las 1.288 propuestas.',
      measureNumbers: [267, 577, 723],
    },
    {
      title: 'Jornada de 35 horas inmediata y mesa de alcaldías en el primer mes',
      text:
        'En Función Pública y Política Municipal compromete aplicar de forma inmediata la jornada de 35 horas y convocar en el primer mes la Conferencia de Titulares de Alcaldías y Diputaciones.',
      measureNumbers: [1248, 1271, 1279],
    },
  ],
};
