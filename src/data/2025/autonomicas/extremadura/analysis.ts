import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the extremadura regional election of 2025-12-21. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'mundo-mas-justo': [
    {
      title: 'Renta Extremeña Garantizada ligada al SMI y Ley de Servicios a 20 minutos',
      text:
        'Propone vincular la Renta Extremeña Garantizada al SMI con concesión automatizada, ayudas de cuidados hasta los 14 años, «cohousing» rural para mayores y una Ley de Servicios a 20 minutos que asegure sanidad, educación, cajero e internet en cada núcleo rural.',
      measureNumbers: [2, 3, 5, 7, 94],
    },
    {
      title: 'Repoblación con inmigración reglada, voto municipal y 0,7 % a cooperación',
      text:
        'Plantea una Oficina Regional de Acompañamiento para alojar y formar a familias migrantes en zonas rurales, permitir el voto municipal a residentes legales y destinar el 0,7 % del presupuesto regional a Cooperación Internacional.',
      measureNumbers: [8, 20, 21, 30],
    },
    {
      title: 'Reforma del SEXPE, hubs de teletrabajo rural y central de Almaraz con transición justa',
      text:
        'Dedica 26 medidas a empleo y economía del bien común —reforma del SEXPE, hubs rurales con fibra y sello de Comercio Justo Extremeño— y propone mantener Almaraz durante su vida útil preparando un Plan de Transición Laboral Justa.',
      measureNumbers: [47, 50, 69, 87, 88],
    },
    {
      title: 'Salud mental comunitaria, topes al alquiler y prohibición de desahucios sin alternativa',
      text:
        'Incluye centros comunitarios de salud mental sin derivaciones largas, universalización de la educación 0-3 años, topes temporales a alquileres en zonas tensionadas, parque público de alquiler rural y prohibición de desahucios sin alternativa habitacional.',
      measureNumbers: [73, 76, 81, 107, 109, 110],
    },
  ],
  'cs': [
    {
      title: 'Becas «Quédate» y tres años sin cuota de autónomos en pueblos pequeños',
      text:
        'Propone matrícula gratuita en grados y FP estratégicos a cambio de trabajar tres años en zonas rurales, prácticas de FP dual remuneradas y bonificación del 100 % de la cuota de autónomos durante tres años en municipios de menos de 5.000 habitantes.',
      measureNumbers: [1, 2, 8, 12],
    },
    {
      title: 'Continuidad de Almaraz y Plan VIVE ampliado hasta los 40 años',
      text:
        'Defiende prolongar la central nuclear de Almaraz combinada con renovables y comunidades energéticas, elevar a 40 años y 150.000 euros el Plan VIVE de primera vivienda y endurecer el desahucio exprés contra la ocupación ilegal.',
      measureNumbers: [20, 21, 23, 24],
    },
    {
      title: 'AVE Madrid-Lisboa, autovía Cáceres-Badajoz antes de 2029 y 20.000 hectáreas contra incendios',
      text:
        'Exige acelerar el AVE Madrid-Lisboa, terminar la autovía Cáceres-Badajoz antes de 2029, finalizar la fase 2 del hospital de Cáceres con fechas verificables e intervenir anualmente en 20.000 hectáreas estratégicas frente a incendios.',
      measureNumbers: [28, 29, 35, 36],
    },
    {
      title: 'Limitación a dos mandatos, Gobierno Abierto 360º y auditorías anuales',
      text:
        'Dedica 11 medidas a regeneración democrática: reformar el Estatuto para limitar a dos mandatos la presidencia y las consejerías, publicar en tiempo real contratos y subvenciones y someter cada consejería a auditorías independientes anuales.',
      measureNumbers: [43, 44, 46, 47],
    },
  ],
  psoe: [
    {
      title: 'Empleo, industria y campo abren el programa',
      text: 'El bloque económico es el más largo. Propone prioridad industrial ligada a la energía, una ley de agricultura familiar y llevar el paro a la media española.',
      measureNumbers: [1, 10, 42, 57],
    },
    {
      title: 'Más presupuesto para educación y atención primaria',
      text: 'Fija un 6 % del PIB regional (o el 20 % del presupuesto) para educación y un 25 % del gasto sanitario para la Atención Primaria.',
      measureNumbers: [197, 198, 300],
    },
    {
      title: 'Vivienda con precio máximo',
      text: 'Plantea 1.000 viviendas a un máximo de 90.000 euros y rehabilitar 5.000 viviendas vacías en el medio rural.',
      measureNumbers: [366, 369],
    },
    {
      title: 'Una derogación: la Ley de Concordia',
      text: 'Es la única norma que anuncia derogar, para recuperar la Ley de Memoria.',
      measureNumbers: [500],
    },
  ],
  'unidas-por-extremadura': [
    {
      title: '850 propuestas, con los derechos como bloque mayor',
      text: 'El bloque «Extremadura con derechos» reúne 289 propuestas y el de servicios públicos, 238.',
      measureNumbers: [189, 277, 316],
    },
    {
      title: 'Suelos de gasto en servicios públicos',
      text: 'Fija como mínimos un 11 % del PIB en sanidad, un 7 % en educación y un 2 % en servicios sociales.',
      measureNumbers: [122, 277, 316, 381],
    },
    {
      title: 'Vivienda protegida y más impuestos a grandes tenedores',
      text: 'Plantea al menos 5.000 viviendas protegidas a un máximo de 80.000 euros y un tipo del 20 % en transmisiones para grandes tenedores.',
      measureNumbers: [117, 189, 195],
    },
    {
      title: 'Cuatro derogaciones explícitas',
      text: 'Anuncia derogar un decreto sanitario, la Ley de Concordia, la de Grandes Instalaciones de Ocio y la de una Administración más Ágil.',
      measureNumbers: [299, 676, 799, 821],
    },
  ],
  pp: [
    {
      title: 'La sanidad y la educación pesan más',
      text: 'Los capítulos de sanidad, cuidados y familia y de educación suman cerca de cuatro de cada diez de las 608 medidas.',
      measureNumbers: [1, 7, 55],
    },
    {
      title: 'Ayudas directas a los autónomos',
      text: 'Encadena ayudas de 2.500 y 3.000 euros por mantener el alta y amplía la tarifa cero.',
      measureNumbers: [154, 155, 158, 159],
    },
    {
      title: 'Más de 3.000 viviendas protegidas',
      text: 'Plantea continuar el Plan Habita y construir más de 3.000 viviendas de protección oficial.',
      measureNumbers: [299],
    },
    {
      title: 'Rebajas de impuestos',
      text: 'Amplía los tipos reducidos en la compra de vivienda y rebaja el impuesto ligado a Almaraz si la central sigue abierta.',
      measureNumbers: [587, 588, 589],
    },
  ],
  vox: [
    {
      title: 'Derogaciones: género, cooperación y adoctrinamiento',
      text: 'Anuncia derogar las leyes de género, la Ley 3/2023 de Cooperación y las leyes que, según el partido, imponen adoctrinamiento.',
      measureNumbers: [245, 388, 390],
    },
    {
      title: 'Bajada de impuestos',
      text: 'Plantea un mínimo exento de 22.000 euros, rebajar Actos Jurídicos Documentados del 1,5 % al 0,5 % y derogar normas al ritmo de tres por cada nueva.',
      measureNumbers: [258, 263, 280],
    },
    {
      title: 'El campo y la caza, con mucho peso',
      text: 'Los dos capítulos rurales suman 71 medidas y piden revisar acuerdos comerciales y recuperar la preferencia comunitaria.',
      measureNumbers: [183, 184, 205],
    },
    {
      title: 'Inmigración y seguridad',
      text: 'Pide la deportación de los extranjeros que cometan agresiones y la expulsión de los ocupantes ilegales en 24 horas.',
      measureNumbers: [12, 284, 320],
    },
  ],
};
