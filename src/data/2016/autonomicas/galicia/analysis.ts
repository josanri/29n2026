import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the Galicia regional election of 25 de septiembre de 2016. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'pacma': [
    {
      title: 'Una de cada cuatro propuestas es para los animales',
      text:
        'El primer capítulo, «Por la defensa de los animales», reúne 56 de las 220 propuestas (el 25 %), y en total 64 hablan de animales, caza, pesca, circos o granjas. Pide prohibir todos los festejos taurinos, los circos con animales, la caza y la pesca deportiva, y cerrar las granjas peleteras y de foie gras.',
      measureNumbers: [27, 32, 34, 36, 37],
    },
    {
      title: 'Sacrificio cero en perreras y una Consejería de Defensa Animal',
      text:
        'Propone prohibir en una nueva ley sacrificar animales recogidos, eliminando el plazo de 20 días, con esterilización, adopción y campañas contra el abandono. Plantea crear una Consejería de Defensa Animal que centralice las competencias y un modelo de colonias felinas controladas.',
      measureNumbers: [13, 15, 16, 24, 25],
    },
    {
      title: 'Prevención de incendios, no solo extinción',
      text:
        'Pide dedicar a la prevención el doble de recursos que a la extinción, no recortar personal ni material contra los incendios forestales, ampliar el periodo de máximo riesgo del 1 de junio al 30 de octubre y prohibir la pirotecnia.',
      measureNumbers: [186, 187, 188, 192, 191],
    },
    {
      title: 'Expropiar los pisos vacíos de los bancos',
      text:
        'Plantea expropiar a los dieciocho meses los inmuebles vacíos de bancos e inmobiliarias de entidades financieras y entregar esas viviendas a la Administración para venderlas a familias con dificultades o alquilarlas a precio social. Añade una Oficina de la Vivienda.',
      measureNumbers: [87, 89, 90],
    },
    {
      title: 'Agricultura sobre ganadería, con deducciones fiscales',
      text:
        'Quiere subvencionar la agricultura en detrimento de la ganadería y ofrece una deducción autonómica del 40 % del IRPF, con tope de 4.000 euros y durante dos ejercicios, a los agricultores socios de cooperativas y al primer contrato indefinido en el sector.',
      measureNumbers: [72, 73, 74, 77],
    },
    {
      title: 'Energía renovable y fin de las nucleares',
      text:
        'Pide cerrar las centrales nucleares que hayan superado su vida útil, apoyar el autoconsumo fotovoltaico y la generación distribuida y rehabilitar edificios hasta reducir al menos el 70 % de su consumo energético.',
      measureNumbers: [208, 201, 206, 200],
    },
  ],
};
