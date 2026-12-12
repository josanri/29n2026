import type { KeyFinding } from '@/lib/election-data';

/** Key findings of the programs of the 12 de marzo de 2000, by program id. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'erc': [
    {
      title: 'Cultura, mujer, medio ambiente y lengua suman más de un tercio de las 747 medidas',
      text:
        'El programa de ERC para el 12M de 2000 (en catalán original) concentra sus bloques más extensos en Cultura (90 medidas), Mujer (88), Política ambiental (56), Política lingüística (46) y Enseñanza (45).',
      measureNumbers: [431, 597, 615, 644],
    },
    {
      title: 'Estatuto Nacional de Autogobierno y concierto económico al margen de la LOFCA',
      text:
        'Abre con la reivindicación de relaciones bilaterales Cataluña-España, un nuevo Estatuto Nacional con reconocimiento del derecho de autodeterminación y un nuevo sistema de financiación fuera de la LOFCA basado en el concierto económico.',
      measureNumbers: [1, 2, 10, 44],
    },
    {
      title: 'Jornada laboral de 35 horas, reforma del artículo 3 y 1,5 % del PIB a I+D',
      text:
        'Propone reducir por ley la jornada laboral a 35 horas sin recorte salarial, reformar el artículo 3 de la Constitución para el reconocimiento pleno de la unidad y oficialidad del catalán y elevar el gasto en I+D por encima del 1,5 % del PIB.',
      measureNumbers: [135, 597, 617, 644],
    },
    {
      title: 'Derecho al aborto libre, amnistía a insumisos y derogación de la ley estatal de urbanismo',
      text:
        'Incluye el derecho al aborto libre y gratuito, la amnistía para insumisos ante el fin del servicio militar obligatorio y la derogación de la legislación estatal de urbanismo que invade competencias autonómicas.',
      measureNumbers: [159, 166, 431, 517],
    },
  ],
  psoe: [
    {
      title: 'Quince bloques temáticos y 490 medidas para la cohesión y el conocimiento',
      text:
        'Más democracia, mejor democracia (70 medidas), Calidad de vida (68) y Educación, ciencia, tecnología y cultura (50) encabezan un programa de 15 bloques. En la taxonomía común lideran Pensiones y cohesión social (59), Exterior y Unión Europea (45), Empleo y emprendimiento (42) y Familia e infancia (38).',
      measureNumbers: [1, 55, 257, 490],
    },
    {
      title: 'Paridad electoral 60/40, 200.000 pisos juveniles y 22 alumnos por aula',
      text:
        'Propone reformar la Ley Electoral para asegurar entre el 40 % y el 60 % de cada sexo en las listas, crear un parque de 200.000 apartamentos en alquiler para jóvenes y fijar un máximo de 22 alumnos por aula.',
      measureNumbers: [55, 68, 80, 433],
    },
    {
      title: 'Fondo de Reserva de pensiones, IRPF al alquiler e imposición verde',
      text:
        'Plantea constituir el Fondo de Reserva de la Seguridad Social con 200.000 millones de pesetas, restablecer las deducciones del IRPF por alquiler manteniendo tarifas y crear un impuesto sobre emisiones con efecto invernadero.',
      measureNumbers: [70, 257, 348, 349],
    },
    {
      title: 'Modelo federal, regeneración de barrios y fin de listas de espera',
      text:
        'Defiende un desarrollo federal del Estado autonómico, planes integrales de regeneración de barrios, cita con tiempos máximos garantizados en sanidad y habitación individual en los nuevos hospitales.',
      measureNumbers: [98, 294, 490],
    },
  ],
  pp: [
    {
      title: 'Cinco bloques y 1.172 medidas en «El compromiso del centro»',
      text:
        'Invertir en futuro (350 medidas), Del euro al pleno empleo (260) y Cuidar lo esencial: las personas (254) estructuran el programa tras la primera legislatura de gobierno.',
      measureNumbers: [1, 46, 56, 154],
    },
    {
      title: 'Del euro al pleno empleo y nuevas bajadas de impuestos',
      text:
        'Empleo y emprendimiento lidera la taxonomía (148 medidas), junto con Productividad e innovación (140), con propuestas de estabilidad presupuestaria, rebaja del IRPF y liberalización económica.',
      measureNumbers: [2, 58, 99, 118],
    },
    {
      title: 'Familia, Justicia, educación y sociedad de la información',
      text:
        'Refuerza las políticas de familia y conciliación, la reforma de la Justicia (110 medidas), la calidad educativa (105), la inversión en infraestructuras y la seguridad ciudadana.',
      measureNumbers: [154, 208, 210, 333],
    },
  ],
  iu: [
    {
      title: 'Catorce bloques y 310 propuestas para el cambio de siglo',
      text:
        'Desarrollo económico, social y ecológico (83 propuestas) y Política territorial y urbanismo (71) encabezan el programa del 12M, liderado por Innovación (39), Empleo (37) e Infraestructuras (32).',
      measureNumbers: [1, 2, 10, 20],
    },
    {
      title: 'Otra política económica, ecología y servicios públicos',
      text:
        'Defiende un Consejo Económico, Ecológico y Social, apoyo a pymes y sector social, energías renovables, protección del medio ambiente y refuerzo de educación y sanidad públicas.',
      measureNumbers: [13, 21, 35, 44],
    },
  ],
  bng: [
    {
      title: '164 propuestas e unha prioridade estatal na democracia',
      text:
        '112 das 164 propostas clasificadas por palabras pertencen a Democracia. Das 164, 135 quedan no bloque de propostas e alternativas do BNG.',
      measureNumbers: [1, 20, 100, 164],
    },
  ],
};
