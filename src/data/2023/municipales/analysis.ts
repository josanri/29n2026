import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the municipal elections of 28 May 2023. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  erc: [
    {
      title: 'El mundo rural abre el programa',
      text: 'El primer tema, «El país sencer», trata el equilibrio entre ciudades y pueblos y reúne 169 de las 1.215 propuestas (14 %), más que ningún otro tema. Repite la idea de mancomunar servicios y de trabajar a escala comarcal.',
      measureNumbers: [1, 2, 7],
    },
    {
      title: 'Energía y agua en manos de los municipios',
      text: 'Propone municipalizar la producción y la gestión de la energía renovable y la gestión del agua, crear agencias locales de energía y comunidades energéticas, y avanzar con cooperativas de consumo hacia un modelo 100 % renovable.',
      measureNumbers: [161, 162, 163, 524],
    },
    {
      title: 'Vivienda: censo de pisos vacíos y reserva para jóvenes',
      text: 'Pide un censo municipal de viviendas vacías, destinar a jóvenes el 30 % de la vivienda protegida pública, una oficina de vivienda en los municipios de más de 20.000 habitantes y convertir oficinas en vivienda de alquiler asequible.',
      measureNumbers: [761, 785, 769, 772, 753],
    },
    {
      title: 'El ayuntamiento como actor de la política lingüística',
      text: 'Un tema entero sobre el catalán plantea una concejalía de Política Lingüística, programas para quienes no lo entienden o no se atreven a hablarlo y apoyo a los comercios que atienden en catalán.',
      measureNumbers: [958, 952, 983],
    },
    {
      title: 'Más dinero y más autonomía frente al Estado',
      text: 'Reclama derogar la ley de racionalización y sostenibilidad de la Administración local (LRSAL), más autonomía fiscal, que los ayuntamientos gestionen más del 20 % del gasto público y suprimir el artículo 71 de la ley de bases de régimen local, que limita las consultas.',
      measureNumbers: [201, 208, 209, 174],
    },
    {
      title: 'Muchas intenciones y muy pocas cifras',
      text: '289 de las 1.215 propuestas (24 %) empiezan por «Promoure», «Impulsar» o «Fomentar», y solo 6 fijan un compromiso con una cifra, como una recogida selectiva de más del 60 % de los residuos o el 0,7 % de los recursos propios para cooperación.',
      measureNumbers: [145, 938, 785, 228],
    },
  ],
};
