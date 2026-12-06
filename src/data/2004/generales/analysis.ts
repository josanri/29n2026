import type { KeyFinding } from '@/lib/election-data';

/** Key findings of the programs of the 14 de marzo de 2004, by program id. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  psoe: [
    {
      title: 'Seis grandes bloques y 1.453 medidas para el giro social y multilateral',
      text:
        'Hacia una economía más productiva (543 medidas), La democracia de los ciudadanos (282) y Un nuevo impulso a la sociedad del bienestar (235) estructuran un programa de seis bloques y 1.453 medidas. En la taxonomía común lideran Productividad e innovación (197), Impuestos (175), Lengua, cultura y memoria (147) y Educación (143).',
      measureNumbers: [1, 10, 1453],
    },
    {
      title: 'Ley Orgánica Integral contra la Violencia de Género y juzgados específicos',
      text:
        'Compromete una Ley Orgánica Integral como primer proyecto legislativo, acompañada de una Delegación del Gobierno contra la Violencia de Género, el Observatorio Nacional y Juzgados de Violencia de Género y Familia.',
      measureNumbers: [525, 527, 530, 532],
    },
    {
      title: 'Conferencia de Presidentes, Sistema de Servicios Sociales y Agencia Pública de Alquiler',
      text:
        'Propone crear la Conferencia de Presidentes autonómicos, articular un Sistema Público de Servicios Sociales frente a la dependencia y poner en marcha una Agencia Pública de Alquiler.',
      measureNumbers: [287, 331, 796],
    },
    {
      title: 'Reforma de Patrimonio y Sucesiones, 0,7 % exterior y retorno a la ONU',
      text:
        'Plantea eximir del Impuesto de Patrimonio al 85 % de los contribuyentes, suprimir Sucesiones para patrimonios pequeños y medianos, recuperar el 0,7 % del PIB en ayuda al desarrollo y reforzar el multilateralismo.',
      measureNumbers: [1, 10, 1055, 1060],
    },
  ],
  pp: [
    {
      title: 'El programa más extenso: siete bloques y 1.945 medidas',
      text:
        '«Avanzamos juntos» (363 páginas) se organiza en siete bloques encabezados por Hacia un mayor bienestar (518 medidas), Por un futuro mejor (438) y Más cerca del pleno empleo (376).',
      measureNumbers: [1, 27, 48, 111],
    },
    {
      title: 'Competitividad, pleno empleo y menos impuestos',
      text:
        'Productividad e innovación (405 medidas) y Empleo (141) concentran propuestas de estabilidad presupuestaria, rebajas fiscales, apoyo a la pyme, turismo y sector agroalimentario.',
      measureNumbers: [2, 71, 134, 312],
    },
    {
      title: 'Familia, educación, seguridad y proyección exterior',
      text:
        'Destaca la atención a la familia, las pensiones y la cohesión social, la calidad educativa, la lucha contra el terrorismo y el papel de España en la Unión Europea.',
      measureNumbers: [162, 293, 377, 420],
    },
  ],
  iu: [
    {
      title: '«Capaces de soñar, capaces de gobernar»: 572 propuestas en 2004',
      text:
        'El programa plantea un nuevo contrato social, ecológico y democrático con fuerte protagonismo de políticas de vivienda y territorio, defensa y paz (30), educación (27) y empleo (22).',
      measureNumbers: [1, 2, 3, 6],
    },
    {
      title: 'Derecho a la vivienda, movilidad sostenible y política de paz',
      text:
        'Propone un desarrollo territorial equilibrado, impulso al transporte público, retirada de tropas en el exterior, ampliación de derechos civiles y fiscalidad progresiva.',
      measureNumbers: [4, 7, 8, 11],
    },
  ],
  bng: [
    {
      title: '441 propostas extraídas por viñetas',
      text:
        '362 das 441 propostas quedan no bloque de alternativas políticas e 212 están clasificadas en Democracia. A extracción procede do OCR dunha edición escaneada.',
      measureNumbers: [1, 50, 362, 441],
    },
  ],
};
