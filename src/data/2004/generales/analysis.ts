import type { KeyFinding } from '@/lib/election-data';

/** Key findings of the programs of the 14 de marzo de 2004, by program id. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'ciu': [
    {
      title: 'Nuevo Estatut, pacto fiscal inspirado en el concierto y reforma del Senado',
      text:
        'Abre el programa con 138 medidas de modelo de Estado: propone un nuevo Estatut que reconozca a Cataluña como nación con relación bilateral, un pacto fiscal inspirado en el concierto económico con publicación de balanzas fiscales y un Senado plurinacional.',
      measureNumbers: [1, 15, 30, 56],
    },
    {
      title: 'Un programa extenso de 2.121 medidas liderado por bienestar y economía',
      text:
        'Con 390 páginas y 2.121 medidas en once bloques, concentra la mayor parte en «El bienestar de las personas» (576 medidas), «Progreso y crecimiento económico» (444) y «La nueva sociedad del conocimiento» (253).',
      measureNumbers: [139, 417, 715, 863, 1307],
    },
    {
      title: 'Copropiedad del 20 % para vivienda joven y ley de dependencia',
      text:
        'En política social propone una ley que cree una prestación específica de dependencia, evitar la ejecución hipotecaria inmediata por fuerza mayor y aportar hasta el 20 % del coste de la primera vivienda en copropiedad a menores de 35 años.',
      measureNumbers: [417, 442, 443],
    },
    {
      title: 'Dos derogaciones explícitas: Ley General de Subvenciones y reglas de estabilidad',
      text:
        'En el bloque económico exige derogar la Ley General de Subvenciones y los conceptos de la Ley de Estabilidad que perjudiquen la inversión pública, y plantea subir del 10 % al 20 % la deducción fiscal por inversiones en Internet y nuevas tecnologías.',
      measureNumbers: [881, 883, 923],
    },
    {
      title: 'Inversión estatal en infraestructuras catalanas, renovables al 12 % y 0,7 % a cooperación',
      text:
        'Reclama elevar la inversión estatal en infraestructuras en Cataluña (107 medidas), cumplir el 12 % de demanda energética con renovables para 2010, reforzar el uso del catalán en la Administración del Estado y avanzar hacia el 0,7 % del PIB en Ayuda Oficial al Desarrollo.',
      measureNumbers: [1560, 1728, 1865, 2080],
    },
  ],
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
