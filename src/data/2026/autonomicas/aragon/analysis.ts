import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the Aragon regional election of 8 February 2026. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  cha: [
    {
      title: 'La movilidad es el bloque más largo',
      text: 'El bloque «Derecho a la movilidad» reúne 35 de las 385 medidas (9 %), más que cualquier otro. Propone una red de cercanías con las vías que ya existen, sin construir ni un kilómetro nuevo (ARAtren), un acuerdo con el Ministerio y Renfe para que Aragón participe en su gestión, la reapertura del ferrocarril del Canfranc y seguir con el Plan Extraordinario de Carreteras.',
      measureNumbers: [156, 155, 161, 164],
    },
    {
      title: 'Sanidad con cifras: Atención Primaria y listas de espera',
      text: 'Pide que la Atención Primaria llegue, al menos, al 25 % del gasto sanitario y que el presupuesto sanitario suba hasta los 2.000 euros por habitante. Quiere que las listas de espera no superen los tres meses y revertir de forma progresiva los conciertos con la sanidad privada.',
      measureNumbers: [1, 2, 10],
    },
    {
      title: 'Educación: del 5 % al 6 % del PIB y menos conciertos',
      text: 'Propone una inversión del 5 % del PIB en educación pública, con el objetivo de llegar al 6 % al final de la legislatura, y eliminar de forma progresiva los conciertos con centros privados. Añade un plan de 5 millones de euros para que todos los colegios públicos tengan cocina in situ a lo largo de la legislatura.',
      measureNumbers: [18, 20],
    },
    {
      title: 'Una moratoria a las grandes renovables',
      text: 'Declara una moratoria temporal a los proyectos eólicos y fotovoltaicos de más de 20 MW, y a sus líneas de evacuación, que no tengan todas las autorizaciones y una declaración ambiental favorable, hasta que se apruebe el Plan Energético de Aragón y la Directriz del Paisaje. También quiere planificar la industria de los centros de datos según los límites energéticos e hídricos del territorio.',
      measureNumbers: [109, 125],
    },
    {
      title: 'Vivienda: ley aragonesa, empresa pública y vivienda protegida permanente',
      text: 'Propone una Ley Aragonesa de Vivienda que desarrolle el derecho subjetivo a la vivienda, y desarrollar la empresa pública Suelo y Vivienda de Aragón con un programa de intermediación de vivienda vacía. Pide que la vivienda protegida de Aragón no caduque por ley, medidas para los municipios afectados por la vivienda turística y un ITP del 0 % en la primera vivienda de segunda mano para jóvenes.',
      measureNumbers: [38, 41, 42, 47, 48, 50],
    },
    {
      title: 'Lenguas propias y laicidad',
      text: 'Reforma el Estatuto para dar cooficialidad al aragonés y al catalán de Aragón y recuperar el Consejo Superior de las Lenguas. Propone la derogación inmediata de los Concordatos del Estado con la Iglesia católica.',
      measureNumbers: [303, 335],
    },
  ],
  'iu-sumar': [
    {
      title: 'La mitad del programa son servicios públicos y protección social',
      text: 'El primer bloque, «Servicios públicos de calidad y protección social plena», reúne 413 de las 819 medidas (50 %). Sanidad (71) y educación (78) suman 149, el 18 % del programa. Propone «primero la gestión directa» y que cada externalización se justifique con un informe.',
      measureNumbers: [17, 26, 29],
    },
    {
      title: 'Atención Primaria con un 25 % del presupuesto sanitario',
      text: 'Pide una Gerencia propia de Atención Primaria con un presupuesto diferenciado del 25 % del presupuesto sanitario, y recuperar las jornadas deslizantes para que los centros de salud urbanos abran hasta las 20 horas. Plantea además internalizar el transporte sanitario y la limpieza de los centros.',
      measureNumbers: [29, 31, 26],
    },
    {
      title: 'Más impuestos a las grandes fortunas y fin de las reglas fiscales del PP',
      text: 'Quiere reformar el impuesto sobre el patrimonio con una base homogénea, un mínimo exento de hasta 1 millón de euros y una tarifa igual en todas las comunidades. También propone derogar la Ley Anti-Ayuntamientos y las reglas fiscales del PP.',
      measureNumbers: [409, 579],
    },
    {
      title: 'Una moratoria a los proyectos eléctricos de más de 10 MW',
      text: 'Propone una moratoria a los proyectos de producción eléctrica de más de 10 MW hasta que haya una zonificación vinculante del territorio, y suspender los proyectos y empresas promotoras investigados por corrupción. Para los centros de datos pide una comisión de estudio en las Cortes de Aragón.',
      measureNumbers: [693, 523],
    },
    {
      title: 'Vivienda: 1 % del gasto no financiero',
      text: 'Fija como objetivo que el presupuesto de la Comunidad para vivienda pública llegue al 1 % del gasto no financiero, y que las subvenciones de rehabilitación cubran el 100 % de la actuación en los casos de vulnerabilidad.',
      measureNumbers: [174, 190],
    },
    {
      title: 'Jornada de 35 horas y cooperación al 0,7 % en 2030',
      text: 'Propone reducir la jornada hasta las 35 horas semanales en las administraciones públicas, avanzando hacia las 32 horas y 4 días laborales. En cooperación quiere un suelo del 0,2 % y llegar al 0,7 % en 2030.',
      measureNumbers: [551, 388],
    },
  ],
};
