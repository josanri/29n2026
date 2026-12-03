import type { KeyFinding } from '@/lib/election-data';

/** Key findings of the programs of the 9 de marzo de 2008, by program id. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  upyd: [
    {
      title: 'Competencias de vuelta al Estado',
      text:
        'Quiere cerrar en la Constitución el reparto de competencias, con materias exclusivas e intransferibles del Estado. Pide que vuelvan al Estado las competencias de educación y que solo el Estado fije la cartera de servicios sanitarios.',
      measureNumbers: [1, 2, 136, 242],
    },
    {
      title: 'Otra ley electoral y límite de mandatos',
      text:
        'Propone un Congreso de 400 diputados, la comunidad autónoma como circunscripción, estudiar un distrito único para una parte de los escaños, un máximo de ocho años en el cargo y la elección directa de los alcaldes.',
      measureNumbers: [13, 14, 24, 25],
    },
    {
      title: 'Fin del trato especial del País Vasco y Navarra',
      text:
        'Quiere suprimir la disposición constitucional sobre los derechos históricos de los territorios forales y la que afecta a Navarra, y revisar el Cupo y la Aportación para que ambas comunidades paguen todo el coste de las competencias del Estado.',
      measureNumbers: [3, 4, 35, 128],
    },
    {
      title: 'Una escuela sin religión',
      text:
        'Suprime del artículo 16 de la Constitución la mención a la cooperación con la Iglesia católica, quiere cambiar los acuerdos con el Vaticano y pide una escuela sin signos religiosos, con la religión fuera del horario escolar y sin nota.',
      measureNumbers: [9, 18, 142],
    },
    {
      title: 'Economía y política social, un tercio del programa',
      text:
        '104 de las 311 propuestas están en el capítulo económico y social. Pide devolver la presión del IRPF al nivel de 2004, un copago sanitario con actos exentos, dedicar la vivienda protegida solo al alquiler y agilizar el desahucio por impago.',
      measureNumbers: [35, 117, 120, 121],
    },
    {
      title: 'Mucha política exterior',
      text:
        '68 propuestas, más de una de cada cinco, son del capítulo de política exterior, que repasa región por región y tema por tema. Quiere un Estado que actúe solo en cooperación, sin agencias autonómicas.',
      measureNumbers: [163, 165, 200, 222],
    },
  ],
};
