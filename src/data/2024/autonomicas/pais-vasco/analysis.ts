import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the pais-vasco regional election of 2024-04-21. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'pacma': [
    {
      title: 'Reforma integral de la ley vasca de protección animal sin exclusiones',
      text:
        'Propone reformar la Ley 9/2022 del País Vasco para amparar a todos los animales —incluidos fauna silvestre, caza, pesca y espectáculos taurinos—, prohibir la compraventa y las granjas peleteras, implantar el sacrificio cero y retirar de inmediato las subvenciones a festejos con animales.',
      measureNumbers: [1, 2, 4, 7],
    },
    {
      title: 'Protección del lobo y del zorro, freno a macrogranjas y transición ecológica',
      text:
        'El bloque ambiental y animalista incluye la oposición a la caza, la protección del lobo y del zorro, el cese inmediato de autorizaciones a macrogranjas y la creación de una unidad especializada en defensa medioambiental y animal en la Ertzaintza.',
      measureNumbers: [8, 10, 12, 35],
    },
    {
      title: 'El bloque de personas reúne 42 de las 90 propuestas',
      text:
        'Incluye medidas de sanidad pública sin copago, salud mental y bucodental, plazas públicas suficientes de 0 a 3 años en la red vasca, mayor parque de vivienda social y unidades especializadas disponibles 24 horas contra la violencia machista.',
      measureNumbers: [50, 58, 76, 84],
    },
    {
      title: 'Reforma electoral vasca sin barrera y con mayor proporcionalidad',
      text:
        'Plantea reformar la Ley de elecciones al Parlamento Vasco para eliminar la barrera electoral y mejorar la proporcionalidad territorial, junto con menos trabas para la iniciativa legislativa popular y medidas contra la corrupción.',
      measureNumbers: [80, 81, 82, 83],
    },
  ],
  pnv: [
    { title: 'La economía es la parte más grande', text: 'La parte «Prosperidad inclusiva» reúne 200 de los 561 compromisos, algo más de un tercio. Las personas y los servicios que las atienden suman 148, y la parte verde, 82.', measureNumbers: [243, 244, 311, 312] },
    { title: 'Plazos de atención en Osakidetza', text: 'El programa promete cita con el médico de familia en 48 horas como máximo y listas de espera quirúrgicas por debajo de dos meses. Añade 250 millones de euros para equipos e infraestructuras sanitarias.', measureNumbers: [1, 13, 14] },
    { title: 'Vivienda en alquiler y avales', text: 'Compromete 7.000 viviendas en alquiler hasta 2030, con un 40 % reservado a menores de 36 años, una línea de avales de hasta 200 millones de euros y 3.000 viviendas rotatorias para jóvenes.', measureNumbers: [68, 70, 105, 109] },
    { title: 'Autogobierno y derecho a decidir', text: 'La parte «Identidad y reconocimiento nacional» tiene 52 compromisos. Pide culminar el Estatuto actual, ampliar competencias, una relación bilateral con el Estado y el ejercicio pactado del derecho a decidir.', measureNumbers: [487, 488, 489, 492, 493] },
  ],
  psoe: [
    { title: 'La sanidad abre el programa', text: 'La primera parte, sobre la sanidad pública, tiene 188 de las 872 propuestas: más de una de cada cinco. Entra en la Atención Primaria, las listas de espera y enfermedades concretas.', measureNumbers: [1, 2, 13, 30] },
    { title: 'Infraestructuras territorio a territorio', text: 'La parte de movilidad separa las obras de Bizkaia (11 propuestas), Gipuzkoa (10) y Álava (4), con líneas de metro, tranvía y cercanías concretas.', measureNumbers: [461, 472, 482, 483] },
    { title: 'Objetivos en la escuela', text: 'Fija un 90 % de continuidad del profesorado en cada centro público, oferta pública para todo el alumnado desde los 2 años y una mejora del 5 % en las competencias básicas.', measureNumbers: [304, 318, 321] },
    { title: 'Autogobierno sin consulta', text: 'El programa dedica 9 propuestas al autogobierno: traspasos pendientes y un nuevo pacto de convivencia. No menciona el derecho a decidir.', measureNumbers: [830, 832, 833, 834] },
  ],
  podemos: [
    { title: 'El programa más largo de los tres analizados', text: 'Tiene 1.599 propuestas. La parte «Economía social y verde» reúne 665, más de cuatro de cada diez, con apartados sobre energía, agricultura, industria y transporte.', measureNumbers: [515, 670, 851] },
    { title: 'El 7 % del PIB, dos veces', text: 'Fija como objetivo una inversión equivalente al 7 % del PIB en educación y otra del 7 % en sanidad.', measureNumbers: [3, 117] },
    { title: 'Vivienda pública y salario', text: 'Propone ampliar al menos un 25 % el parque público de alquiler asequible, desarrollar en el primer año el derecho subjetivo a la vivienda y un salario mínimo vasco de 1.400 euros.', measureNumbers: [192, 198, 201, 437] },
    { title: 'Tres derogaciones explícitas', text: 'Pide derogar la actual ley de educación, el Real Decreto 15/97 y la Ley de Amnistía.', measureNumbers: [1, 138, 1514] },
    { title: 'Energía renovable en 2045', text: 'Plantea un sistema energético basado al 100 % en renovables para 2045 y reducir un 75 % las emisiones en ese año.', measureNumbers: [519, 529] },
  ],
  'eh-bildu': [
    { title: 'Bienestar y reparto, la parte más larga', text: '«Garantizar el bienestar y repartir la riqueza» reúne 178 de las 599 propuestas, con salud, vivienda, empleo, cuidados, familia y pensiones.', measureNumbers: [139, 239, 265] },
    { title: 'Salario, pensiones y prestación por hijo', text: 'Plantea 1.400 euros de salario mínimo en la contratación con dinero público, pensiones de al menos 1.080 euros y 200 euros al mes por cada hijo.', measureNumbers: [188, 239, 265] },
    { title: 'Más empleo público', text: 'Compromete al menos 15.000 nuevas plazas públicas en la legislatura y plantea las 32 horas de jornada sin rebaja de sueldo.', measureNumbers: [546, 548] },
    { title: 'Nuevo estatus y derecho a decidir', text: 'El capítulo sobre el nuevo estatus político tiene 4 propuestas, entre ellas dar forma jurídica y política al derecho a decidir.', measureNumbers: [596] },
  ],
  sumar: [
    { title: 'Cuidar la vida abre y pesa más', text: 'La primera parte, sobre sanidad, infancia, juventud, mayores, educación, vivienda y cuidados, reúne 176 de las 477 medidas.', measureNumbers: [51, 102, 124] },
    { title: 'Porcentajes del PIB en educación', text: 'Fija el 7 % del PIB para la educación pública y el 1,5 % para la universidad pública.', measureNumbers: [102, 120] },
    { title: 'Parque público de alquiler', text: 'Propone que el parque público de alquiler llegue al 20 % de las viviendas de Euskadi en 2040 y reforzar Etxebide.', measureNumbers: [122, 124, 128] },
    { title: 'Jornada de 32 horas y renta básica a prueba', text: 'Plantea la jornada de 32 horas sin reducción salarial y un plan piloto de renta básica universal.', measureNumbers: [167, 194] },
  ],
  pp: [
    { title: 'La economía abre y pesa más', text: '«Una economía abierta para el desarrollo de Euskadi» reúne 196 de las 698 propuestas, con una reforma fiscal a la baja, autónomos, industria y campo.', measureNumbers: [1, 21, 26] },
    { title: 'Cierre del fondo Finkatuz', text: 'Propone cerrar Finkatuz, el fondo del Gobierno Vasco para participar en empresas.', measureNumbers: [21] },
    { title: 'Vivienda sin medidas impositivas', text: 'Plantea más deducciones por alquilar, avales para hipotecas de hasta el 100 % y movilizar vivienda vacía «con medidas positivas y no impositivas».', measureNumbers: [339, 341, 342] },
    { title: 'Euskera en el sector público', text: 'Quiere derogar el decreto de normalización del euskera en el sector público y dedica un apartado al euskera en el acceso a la función pública.', measureNumbers: [684] },
  ],
};
