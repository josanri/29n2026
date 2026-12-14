import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the Galicia regional election of 19 de junio de 2005. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  bng: [
    {
      title: '10.000 plazas residenciales y epidural garantizada al 100 %',
      text:
        'Las políticas sociales concentran un tercio de las 1.092 propuestas: propone crear 10.000 nuevas plazas en residencias de mayores y garantizar el acceso a la analgesia epidural en el 100 % de la red sanitaria pública.',
      measureNumbers: [159, 273],
    },
    {
      title: 'Universidad al 1,2 % del PIB e I+D+i al 2 % en 2010',
      text:
        'En enseñanza pública y universidad plantea alcanzar una inversión pública del 1,2 % del PIB en educación superior y converger con la media europea destinando el 2 % del PIB a I+D+i en 2010.',
      measureNumbers: [452, 511, 518],
    },
    {
      title: 'Transparencia inmediata y mínimo del 60 % de emisión en gallego',
      text:
        'En democracia y libertades (111 propuestas) plantea publicar en Internet de forma inmediata todas las adjudicaciones de contratos, reservar el 5 % de plazas públicas a personas con discapacidad y fijar un mínimo del 60 % de emisión en gallego.',
      measureNumbers: [988, 1011, 1074],
    },
    {
      title: 'Reducción anual del 1 % de residuos y política agraria y pesquera',
      text:
        'Dedica 98 propuestas a agricultura, medio rural y pesca, y 64 a sostenibilidad, con inventarios inmediatos de emisiones y un recorte anual del 1 % en los residuos generados desde 2006.',
      measureNumbers: [734, 927, 944],
    },
  ],
};
