import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the País Vasco regional election of 12 de julio de 2020. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  pnv: [
    {
      title: '150.000 empleos y 290 M€ en planes de choque y empleo local',
      text:
        'El primer bloque fija el objetivo de crear 150.000 empleos en la legislatura, un plan de choque de 150 millones para dar primera experiencia laboral a 30.000 jóvenes, 140 millones para planes locales y 4.000 nuevas empresas vía Lanbide.',
      measureNumbers: [1, 3, 4, 22],
    },
    {
      title: 'Educación, FP y ciencia concentran 152 iniciativas',
      text:
        'Educación (46 iniciativas), Formación Profesional (65) y Universidades e investigación (41) incluyen aprobar una Ley Vasca de Educación, una Ley Vasca de Ciencia y Universidad y el Plan de Ciencia, Tecnología e Innovación PCTI 2030.',
      measureNumbers: [87, 237, 283, 348],
    },
    {
      title: '3.500 viviendas públicas en alquiler y 100 % renovable en el Gobierno',
      text:
        'Propone fomentar la construcción pública de 3.500 nuevas viviendas en alquiler en 2020-2024 y garantizar que el 100 % de la electricidad contratada por el Gobierno Vasco proceda de fuentes renovables.',
      measureNumbers: [481, 858, 989],
    },
    {
      title: 'Completar el Estatuto de Gernika y agenda legislativa',
      text:
        'Cierra el programa con el compromiso de materializar todas las competencias pendientes del Estatuto de Gernika y remitir un programa legislativo completo al Parlamento en la XII legislatura.',
      measureNumbers: [991, 992],
    },
  ],
};
