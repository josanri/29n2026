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
  upn: [
    {
      title: 'Sanidad y servicios sociales concentran un tercio del programa',
      text: 'Sanidad (148 medidas) y servicios sociales, dependencia y discapacidad (115) suman 263 de las 803 medidas (33 %). Promete recortar un 65 % la lista de espera de primera consulta sanitaria, de 60.000 a 20.000 personas.',
      measureNumbers: [369, 583, 585, 668],
    },
    {
      title: 'Derogar el Mapa Local y dar Carta de Capitalidad a Pamplona y Tudela',
      text: 'El apartado de desarrollo local plantea derogar la Ley Foral 4/2019 de Reforma de la Administración Local, aprobar un nuevo Plan de Inversiones Locales y dotar de Carta de Capitalidad con presupuesto propio a Pamplona y Tudela.',
      measureNumbers: [234, 239, 241],
    },
    {
      title: 'Rebajas fiscales: Patrimonio al 100 % y Sociedades al 24 %',
      text: 'Propone deflactar el IRPF, bonificar al 100 % el Impuesto de Patrimonio, bajar Sociedades al 24 % (22 % para pequeñas empresas) y crear deducciones directas para familias con hijos y una ayuda de 1.000 euros por nacimiento.',
      measureNumbers: [93, 104, 105, 743],
    },
    {
      title: 'TAV por Ezkio, Canal de Navarra y 6.000 viviendas protegidas',
      text: 'Prioriza la conexión del TAV con la Y Vasca por Ezkio y la eliminación del bucle ferroviario de Pamplona, acelerar la 2ª fase del Canal de Navarra y construir 6.000 viviendas protegidas movilizando suelo como Donapea y el PSIS del TAV.',
      measureNumbers: [152, 153, 163, 764, 765],
    },
    {
      title: 'Más Policía Foral y defensa del Régimen Foral',
      text: 'Plantea ampliar la Policía Foral hasta 1.500 efectivos manteniendo la colaboración con Guardia Civil y Policía Nacional, reformar la Ley Foral de Símbolos y revisar la normativa del euskera en la Administración.',
      measureNumbers: [334, 1, 312],
    },
  ],
};
