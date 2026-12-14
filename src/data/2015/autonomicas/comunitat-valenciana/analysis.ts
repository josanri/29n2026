import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the Comunitat Valenciana regional election of 24 de mayo de 2015. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'eupv': [
    {
      title: 'Derogar el RD-Ley 16/2012 y volver a la sanidad universal',
      text:
        'Propone derogar el RD-Ley 16/2012 y volver a un sistema sanitario público, universal y gratuito en el momento del uso, con participación de usuarios y trabajadores.',
      measureNumbers: [227],
    },
    {
      title: 'Modelo multilateral de financiación autonómica',
      text:
        'Quiere que la financiación de la Generalitat se base en un modelo multilateral que garantice los servicios fundamentales y resuelva la infrafinanciación.',
      measureNumbers: [721],
    },
    {
      title: 'Banca pública y apoyo al crédito',
      text:
        'Plantea facilitar financiación a las empresas ante las dificultades de crédito mediante la banca pública y el IVACE.',
      measureNumbers: [814],
    },
    {
      title: 'Ampliar el parque público de alquiler social',
      text:
        'Promete desarrollar y ampliar el parque público de vivienda, hoy deteriorado, y una ley que asegure la función social de la vivienda frente a la infravivienda y las viviendas vacías.',
      measureNumbers: [451, 452],
    },
    {
      title: 'Auditoría social de la cooperación y fin del clientelismo',
      text:
        'Promete erradicar el clientelismo en el programa de cooperación internacional e impulsar una auditoría social de los últimos años.',
      measureNumbers: [479],
    },
  ],
  'compromis': [
    {
      title: 'Concierto económico responsable',
      text:
        'Propone negociar entre el Estado y la Generalitat un modelo de financiación bilateral, con revisión del concierto siempre que haga falta.',
      measureNumbers: [5],
    },
    {
      title: 'Banca pública a partir del IVF',
      text:
        'Plantea convertir el Instituto Valenciano de Finanzas en banca pública. Pide estudiar la ficha bancaria para el IVF y una colaboración estable con las entidades de crédito valencianas.',
      measureNumbers: [49, 54],
    },
    {
      title: 'Reforma del IRPF autonómico',
      text:
        'Quiere reformar el tramo autonómico del IRPF y cambiar la naturaleza de las deducciones.',
      measureNumbers: [149],
    },
    {
      title: 'Educación pública y gratuita de 0 a 3 años',
      text:
        'Propone extender la enseñanza pública y gratuita a la educación infantil de 0 a 3 años y considerarla una etapa educativa. Los conciertos educativos serían subsidiarios de la escuela pública.',
      measureNumbers: [291, 309],
    },
    {
      title: 'Parque público de alquiler social',
      text:
        'Impulsa el alquiler social con las ayudas públicas de acceso a la vivienda. Crea un parque público de viviendas, ofrece en alquiler asequible las del IVVSA y recupera las vacías de los bancos.',
      measureNumbers: [275, 276, 281, 282],
    },
  ],
  eb: [
    {
      title: 'Artículo único: dejar el escaño vacío',
      text:
        'El programa consta de una sola propuesta: sus candidatos electos no adquieren la condición plena de diputado o concejal para visibilizar el voto en blanco mediante escaños vacíos.',
      measureNumbers: [1],
    },
    {
      title: 'Renuncia a sueldos, dietas y subvenciones públicas',
      text:
        'Al no ejercer el cargo, los electos no perciben sueldo, dietas ni complementos, y el partido rechaza cualquier subvención pública por escaños, votos o envío electoral.',
      measureNumbers: [1],
    },
  ],
};
