import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the Cantabria regional election of 28 de mayo de 2023. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'pp': [
    {
      title: 'Deflactar el IRPF y extender la bonificación de Sucesiones',
      text:
        'Propone deflactar los tipos del IRPF para bases inferiores a 60.000 euros. Extiende a los hermanos la bonificación del 100 % del Impuesto de Sucesiones que hoy se aplica entre padres, hijos y cónyuges.',
      measureNumbers: [43, 65],
    },
    {
      title: 'Ayudas a los jóvenes para la primera vivienda',
      text:
        'Plantea una deducción del 15 % en el IRPF, hasta 2.500 euros, para jóvenes menores de 36 años que compren su primera vivienda. Añade ayudas para que la hipoteca llegue hasta el 95 % del valor.',
      measureNumbers: [54, 1190],
    },
    {
      title: 'Nueva ley de vivienda y vivienda social',
      text:
        'Aprobará una nueva ley de vivienda y de lucha contra la ocupación ilegal. Reactivará la promoción de vivienda social para venta y alquiler y creará un programa de incentivo al alquiler de viviendas vacías.',
      measureNumbers: [464, 465, 470],
    },
    {
      title: 'Hospital Virtual Valdecilla y adecuación asistencial',
      text:
        'Potenciará el Hospital Virtual Valdecilla como centro de innovación y entrenamiento para profesionales sanitarios. También adaptará la organización de Valdecilla a la nueva realidad asistencial.',
      measureNumbers: [808, 840, 843],
    },
    {
      title: 'Bonificar al 100 % impuestos para el mundo rural',
      text:
        'Bonificará al 100 % el Impuesto de Transmisiones Patrimoniales y el Impuesto sobre el Patrimonio en el ámbito forestal. También bonificará las inversiones en gestión forestal sostenible.',
      measureNumbers: [222, 223, 224],
    },
  ],
  'psoe': [
    {
      title: 'Ley integral de vivienda y 3.000 viviendas públicas en 2030',
      text:
        'Promete aprobar la primera ley integral de vivienda de Cantabria. Destinará el 2,5 % del presupuesto anual a ampliar el parque público hasta 3.000 viviendas de alquiler en 2030, 2.000 de ellas en Santander.',
      measureNumbers: [93, 97],
    },
    {
      title: 'Rehabilitar 12.000 viviendas hasta 2030',
      text:
        'Plantea una estrategia autonómica de rehabilitación para renovar 12.000 viviendas en 2030, con más ayudas a comunidades y particulares y oficinas permanentes de rehabilitación.',
      measureNumbers: [108, 109, 110],
    },
    {
      title: 'Un 3 % del presupuesto para I+D+i en 2027',
      text:
        'Propone una financiación pública de la I+D+i estable y creciente, hasta el 3 % del presupuesto de Cantabria en 2027, y una estrategia plurianual de ciencia para 2024-2030.',
      measureNumbers: [26],
    },
    {
      title: 'Nueva ley de derechos y servicios sociales',
      text:
        'Aprobará una nueva ley de derechos y servicios sociales que actualice la cartera de servicios del sistema de dependencia, con prestaciones nuevas y otras redefinidas.',
      measureNumbers: [164],
    },
    {
      title: 'Ley de Economía Social y Ley del Trabajo Autónomo',
      text:
        'Promete una ley de economía social con su consejo y una ley del trabajo autónomo con un consejo propio. También un segundo plan de empleo joven y un plan para parados de larga duración.',
      measureNumbers: [3, 6, 16, 20],
    },
  ],
};
