import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the Comunidad de Madrid regional election of 4 de mayo de 2021. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'cs': [
    {
      title: 'Vacunación 24 horas y mantenimiento del refuerzo sanitario',
      text:
        'Propone vacunar 24 horas al día los 7 días de la semana, activar un Plan Integral de Rescate para empresas, autónomos y familias, y mantener contratados a los sanitarios de refuerzo de la pandemia.',
      measureNumbers: [1, 2, 5],
    },
    {
      title: 'Devolución de matrículas universitarias y cheque para el curso 2021-2022',
      text:
        'Promete devolver el importe de las matrículas universitarias del curso 2020-2021, entregar un cheque para las tasas de grado en 2021-2022 y dotar de una tableta a cada alumno en enseñanza obligatoria.',
      measureNumbers: [14, 16, 17],
    },
    {
      title: 'No subir impuestos y oposición a la Ley Celaá',
      text:
        'Se compromete a no subir impuestos en Madrid, defender la libre elección de centro educativo (incluida la educación especial) y oponerse a la Ley Celaá.',
      measureNumbers: [9, 19, 20, 22],
    },
    {
      title: 'Plantar un millón de árboles y abono transporte de 30 euros',
      text:
        'Plantea plantar un millón de árboles, prohibir los plásticos de un solo uso y crear un abono transporte mensual de 30 euros para jóvenes de entre 26 y 30 años.',
      measureNumbers: [40, 43, 45],
    },
    {
      title: 'Plan contra la violencia hacia mayores y fondo de accesibilidad',
      text:
        'Incluye un Plan para la Prevención y Detección de la Violencia contra mayores en hogares y residencias, y un fondo para eliminar barreras arquitectónicas en edificios públicos.',
      measureNumbers: [35, 46],
    },
  ],
  'mas-madrid': [
    {
      title: 'Reembolso de copagos, jornada de 35 horas y derogación del Área Única',
      text:
        'Propone reembolsar copagos farmacéuticos y no farmacéuticos a rentas inferiores a 18.000 euros, recuperar la jornada de 35 horas en sanidad y derogar la ley del Área Única.',
      measureNumbers: [6, 14, 126],
    },
    {
      title: 'Ley de Cambio Climático (-55 % en 2030) y cierre de Valdemingómez',
      text:
        'Fija reducir las emisiones un 55 % en 2030 respecto a 1990 y recortar la incineración en Valdemingómez un 50 % en 2022 para eliminarla por completo en 2025.',
      measureNumbers: [281, 363],
    },
    {
      title: 'Plan de Emergencia en 100 días e I+D al 3 % del PIB en 2030',
      text:
        'Plantea un Plan de Emergencia en los primeros 100 días para rescatar a trabajadores, familias y empresas, y elevar la inversión en I+D al 2 % del PIB en 2023 y al 3 % en 2030.',
      measureNumbers: [434, 487, 490],
    },
    {
      title: 'Prestación de 1.200 euros por hijo y 4 % del presupuesto a vivienda',
      text:
        'Propone una prestación universal por hijo a cargo de 1.200 euros anuales hasta los 16 años y elevar gradualmente el presupuesto regional de vivienda hasta el 4 %.',
      measureNumbers: [516, 721],
    },
    {
      title: 'Horario lectivo de 18 horas y transición hacia las 32 horas laborales',
      text:
        'Se compromete a volver a la jornada de docencia directa máxima de 18 horas en educación y negociar la reducción progresiva de la jornada laboral hacia las 32 horas semanales.',
      measureNumbers: [753, 810],
    },
  ],
};
