import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the Castilla-La Mancha regional election of 28 de mayo de 2023. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'psoe': [
    {
      title: 'Superar las 100.000 prestaciones de dependencia y 1.000 plazas más',
      text:
        'Promete superar las 100.000 prestaciones en dependencia durante la legislatura, invertir 95 millones en centros públicos de atención y crear 1.000 plazas residenciales más para mayores.',
      measureNumbers: [1, 20, 26],
    },
    {
      title: '200 millones para política de vivienda y 47 millones en rehabilitación',
      text:
        'Incluye una inversión de 200 millones de euros en política de vivienda, el Plan Regional de Vivienda 2023-2026 y 47 millones en ayudas de rehabilitación para 11.500 beneficiarios.',
      measureNumbers: [133, 143, 144],
    },
    {
      title: '60 millones para centros de atención a mujeres y cinco centros de crisis',
      text:
        'Compromete 60 millones de euros en cuatro años para la red de atención a mujeres y la apertura de cinco centros específicos para víctimas de agresiones sexuales.',
      measureNumbers: [57, 60],
    },
    {
      title: 'Banco de libros en 2024-2025 y horario lectivo de 18 horas',
      text:
        'Plantea poner en marcha el banco de libros en el curso 2024-2025 y avanzar de forma progresiva hacia el horario lectivo de 18 horas en Secundaria y Formación Profesional.',
      measureNumbers: [257, 271],
    },
    {
      title: '1.000 millones de euros en investigación hasta 2027',
      text:
        'Fija el objetivo de destinar 1.000 millones de euros a investigación hasta 2027 y diseñar un nuevo Plan Regional de I+D+i a partir de 2024.',
      measureNumbers: [352, 356],
    },
  ],
  'vox': [
    {
      title: 'Derogación de leyes climáticas y reindustrialización regional',
      text:
        'Promete derogar las leyes climáticas, impulsar incentivos para el retorno de industrias deslocalizadas y bonificar la cuota de autónomos con ingresos netos inferiores al SMI.',
      measureNumbers: [8, 10, 11],
    },
    {
      title: 'Desalojo de ocupaciones en 24 horas y cierre de centros de menores extranjeros',
      text:
        'Propone cambios legales para recuperar viviendas ocupadas en un plazo máximo de 24 horas, prioridad nacional en ayudas sociales y el cierre de los centros de menores extranjeros no acompañados.',
      measureNumbers: [25, 26, 27],
    },
    {
      title: 'Supresión de impuestos autonómicos y fin de subvenciones a sindicatos',
      text:
        'Plantea bonificar al máximo los tributos cedidos y reducir progresivamente todos los impuestos autonómicos, además de eliminar subvenciones a sindicatos, patronales y partidos.',
      measureNumbers: [39],
    },
    {
      title: 'Defensa de la caza, licencia única y control de importaciones agrarias',
      text:
        'Defiende la caza con rebaja de tasas y una licencia única nacional, exige una oficina contra el fraude en el reetiquetado y retira ayudas públicas a organizaciones ecologistas.',
      measureNumbers: [16, 19, 21],
    },
    {
      title: 'Derogación de leyes educativas y devolución de competencias al Estado',
      text:
        'Promete derogar las leyes que considera ideológicas en las aulas, reducir el gasto político autonómico y trabajar por la devolución de competencias al Estado.',
      measureNumbers: [54, 75],
    },
  ],
};
