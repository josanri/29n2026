import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the Andalucía regional election of 19 de junio de 2022. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'adelante-andalucia': [
    {
      title: 'Suelo de 26.000 millones para gasto social y reforma fiscal progresiva',
      text:
        'Propone fijar un suelo de inversión de 26.000 millones de euros en educación, sanidad y protección social para converger en diez años con la media estatal, y reformar Sucesiones, Patrimonio e IRPF.',
      measureNumbers: [4, 5, 36],
    },
    {
      title: 'Jornada laboral de 32 horas y permisos de 18 meses',
      text:
        'Plantea reducir progresivamente la jornada laboral a 32 horas semanales sin recorte salarial y ampliar las bajas de maternidad y paternidad hasta un total de 18 meses.',
      measureNumbers: [312, 332],
    },
    {
      title: 'Derogación del artículo 135, del RD 14/2012 y del decreto de Infantil',
      text:
        'Exige derogar la reforma del artículo 135 de la Constitución, el Real Decreto-ley 14/2012 de recortes educativos y el decreto autonómico de Educación Infantil.',
      measureNumbers: [3, 794, 836],
    },
    {
      title: 'Sistema de retorno de envases en 2025 y Cuerpo de Agentes Medioambientales',
      text:
        'Propone implantar el Sistema de Depósito, Devolución y Retorno (SDDR) para envases antes de 2025, anular el trasvase del río Castril y crear por ley el Cuerpo de Agentes Medioambientales.',
      measureNumbers: [376, 405, 511],
    },
    {
      title: 'Retirada inmediata de aulas prefabricadas y nueva Ley de Empleo Público',
      text:
        'Compromete un plan especial para retirar las aulas prefabricadas de los centros públicos y aprobar una Ley de Empleo Público de Andalucía.',
      measureNumbers: [595, 747],
    },
  ],
  'pacma': [
    {
      title: 'Nueva Ley de Bienestar Animal: sacrificio cero y fin de la compraventa',
      text:
        'Propone una nueva ley andaluza que proteja a todos los animales sin exclusiones, prohíba la compraventa de animales de compañía, imponga la esterilización obligatoria y el sacrificio cero.',
      measureNumbers: [1, 2, 3, 4],
    },
    {
      title: 'Abolición de la tauromaquia, circos, zoológicos y oposición a la caza',
      text:
        'Plantea abolir los festejos taurinos, circos con animales y zoológicos, y se opone a la caza con la revocación del BIC de la montería y la rehala.',
      measureNumbers: [6, 7, 8],
    },
    {
      title: 'Freno al cambio climático y veto a las macrogranjas en Andalucía',
      text:
        'Propone un modelo energético sostenible, la prohibición de las macrogranjas en Andalucía, el veto al glifosato y la protección del Espacio Natural de Doñana.',
      measureNumbers: [30, 34, 35, 43],
    },
    {
      title: 'Plan de rescate de la vivienda contra los desahucios',
      text:
        'Plantea un Plan de rescate de la vivienda en Andalucía contra los desahucios y ampliar el parque autonómico de vivienda social en compra y alquiler.',
      measureNumbers: [75, 76],
    },
    {
      title: 'Sanidad pública sin copago, salud mental y reforma electoral',
      text:
        'Defiende una sanidad pública universal sin copago, un nuevo Plan Integral de Salud Mental, medidas contra el fraude fiscal y la reforma de la Ley electoral de Andalucía.',
      measureNumbers: [50, 51, 55, 78, 80],
    },
  ],
};
