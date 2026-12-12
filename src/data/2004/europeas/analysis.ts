import type { KeyFinding } from '@/lib/election-data';

/** Key findings of the programs, by program id. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'pnv': [
    {
      title: 'Europa federal de soberanías divididas y presencia de Euskadi',
      text:
        'Propone una Unión federal con cuatro niveles de gobierno que reconozca a Euskadi como nación europea y garantice su representación directa en el Consejo en asuntos de su competencia.',
      measureNumbers: [1, 3],
    },
    {
      title: 'Pleno empleo, Europa Atlántica y espacio social',
      text:
        'Sitúa el pleno empleo y la formación continua como prioridad económica junto al impulso de la Eurorregión con Aquitania, el eje atlántico, el equilibrio ecológico y el espacio social europeo.',
      measureNumbers: [5, 6, 7, 8],
    },
    {
      title: 'Oficialidad del euskera y proyección cultural y deportiva',
      text:
        'Exige reformar el régimen lingüístico comunitario para usar el euskera ante las instituciones de la UE, reclama representación cultural vasca internacional y defiende selecciones deportivas vascas oficiales.',
      measureNumbers: [9, 10],
    },
  ],
};
