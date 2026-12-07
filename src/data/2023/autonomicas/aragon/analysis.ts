import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the Aragon regional election of 28 May 2023. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  pp: [
    {
      title: 'Sistema social, sanidad y educación suman más de un tercio del programa',
      text: 'El bloque «Aragón y un sistema social solidario» es el más extenso, con 138 de las 1.068 medidas (12,9 %), seguido de sanidad (122; 11,4 %) y educación (120; 11,2 %). Entre los tres reúnen 380 medidas, el 35,6 % del total.',
      measureNumbers: [94, 181, 241, 309],
    },
    {
      title: 'Rebajas fiscales en IRPF, Sucesiones, Patrimonio, ITP y AJD',
      text: 'Aunque el bloque fiscal reúne 29 medidas (2,7 %), concentra buena parte de las cifras del programa: rebaja de medio punto en los cinco primeros tramos del IRPF, bonificación del 99 % en Sucesiones y Donaciones entre familiares directos, mínimo exento de 700.000 euros en Patrimonio (800.000 para discapacidad), ITP al 6 % y AJD al 0,75 % (0,1 % reducido).',
      measureNumbers: [489, 493, 494, 499, 500, 503],
    },
    {
      title: 'Sanidad con topes de espera y 25 % para Atención Primaria',
      text: 'Fija como compromiso que el gasto en Atención Primaria alcance el 25 % del presupuesto de Sanidad y marca plazos máximos de espera: 72 horas en Atención Primaria, 45 días para primeras consultas con el especialista, 30 días para pruebas diagnósticas y para prioridad 1 hospitalaria, y 90 días para prioridad 2. En los cien primeros días propone cambiar el pliego del transporte sanitario urgente.',
      measureNumbers: [94, 101, 117, 118, 137],
    },
    {
      title: 'Una «Agenda Aragón» de 27 reivindicaciones ante el Gobierno de España',
      text: 'El programa abre con un bloque específico dirigido a la Administración General del Estado («gobierne quien gobierne»): desarrollo pleno del Estatuto, nueva financiación autonómica que pondere dispersión y envejecimiento, corredores ferroviarios y carreteras, obras hidráulicas, ayudas al funcionamiento del 20 % en Teruel y candidatura olímpica de invierno de 2034.',
      measureNumbers: [1, 3, 7, 8, 9, 27],
    },
    {
      title: 'Despoblación, cheque bebé y ciencia al 3 % del PIB',
      text: 'Propone impulsar de forma inmediata un Pacto contra la Despoblación y crear una Consejería de Medio Rural y Lucha contra la Despoblación. En natalidad plantea un cheque bebé de 1.500 euros por nacimiento y en innovación fija el objetivo de llevar el presupuesto de ciencia y tecnología hasta el 3 % del PIB.',
      measureNumbers: [241, 640, 714, 715],
    },
    {
      title: 'Dos derogaciones explícitas: LOMLOE y Ley de Bienestar Animal',
      text: 'El programa pide de forma expresa la derogación de los artículos de la LOMLOE que considera un retroceso para la libertad educativa y de la Ley de Bienestar Animal, que propone sustituir por programas retribuidos en las explotaciones.',
      measureNumbers: [290, 827],
    },
  ],
};
