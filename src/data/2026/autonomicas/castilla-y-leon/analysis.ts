import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the castilla-y-leon regional election of 2026-03-15. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  pp: [
    {
      title: 'Empleo y competitividad, el bloque más largo',
      text: 'El primer bloque reúne 287 de las 999 medidas (29 %). Incluye apoyar la automoción y los sectores de más valor añadido, y subir un 20 % el número de empresas internacionalizadas.',
      measureNumbers: [1, 2, 27, 46],
    },
    {
      title: 'Natalidad: el bono nacimiento sube a 5.000 euros',
      text: 'Quiere duplicar la cuantía del bono nacimiento hasta los 5.000 euros y mantener la tarjeta de familias.',
      measureNumbers: [554],
    },
    {
      title: 'Vivienda y transporte con cifra',
      text: 'Amplía los avales hipotecarios a jóvenes hasta el 20 % (hoy, 17,5 %) y destina 10 millones al año a bonificar peajes mientras sigan.',
      measureNumbers: [290, 604],
    },
    {
      title: 'Montes: más de 50 millones de árboles',
      text: 'Compromete plantar más de 50 millones de árboles con nuevas masas arboladas y regeneración.',
      measureNumbers: [782],
    },
  ],
  psoe: [
    {
      title: 'Atención Primaria: el 25 % del presupuesto sanitario',
      text: 'La sanidad abre el programa. Sube los recursos de Atención Primaria hasta el 25 % del presupuesto sanitario y crea la primera Agencia de Salud Pública.',
      measureNumbers: [2, 3],
    },
    {
      title: 'Autónomos y territorio en los impuestos',
      text: 'Bonifica el 100 % de la cuota de los nuevos autónomos durante 24 meses y crea deducciones de hasta el 25 % en la base autonómica del IRPF según dónde se resida.',
      measureNumbers: [269, 313],
    },
    {
      title: 'Universidad, cultura y cooperación con suelo de gasto',
      text: 'Fija al menos el 1 % del PIB para la universidad pública, al menos el 1 % del presupuesto para patrimonio cultural y llegar al 0,7 % en cooperación en ocho años.',
      measureNumbers: [71, 93, 141],
    },
    {
      title: 'Un fondo de contingencia de 500 millones',
      text: 'Quiere dotar cada presupuesto con un fondo de contingencia de 500 millones de euros.',
      measureNumbers: [487],
    },
  ],
  'mundo-mas-justo': [
    {
      title: 'Un programa corto centrado en los cuidados',
      text: 'Ordena sus 54 medidas alrededor de «cuidar»: personas, democracia, empleo, territorio, servicios públicos y vivienda.',
      measureNumbers: [1, 9, 14],
    },
    {
      title: 'Servicios a 20 minutos',
      text: 'Propone una ley que garantice a menos de 20 minutos la sanidad, la educación, los servicios sociales, la banca y la conectividad.',
      measureNumbers: [32],
    },
    {
      title: 'Vivienda como derecho',
      text: 'Ampliar el parque público, prohibir desahucios sin alternativa habitacional y rehabilitar vivienda vacía en los pueblos.',
      measureNumbers: [49, 50, 52],
    },
  ],
  vox: [
    { title: 'El campo y el modo de vida rural', text: 'Las partes sobre el sector primario y sobre el modo de vida, la caza y las tradiciones suman 109 de las 509 medidas, el mayor bloque temático del programa.', measureNumbers: [149, 164] },
    { title: 'Prioridad nacional en las ayudas', text: 'La «prioridad nacional» aparece para los servicios públicos, las ayudas a las familias, la vivienda y las ayudas a los jóvenes.', measureNumbers: [99, 310, 360, 402, 454] },
    { title: 'Rebajas de impuestos concretas', text: 'Propone bajar Actos Jurídicos Documentados del 1,5 % al 0,5 %, bonificar la compra de vivienda habitual y subir la deducción por hijo en el IRPF hasta 3.000 euros.', measureNumbers: [314, 390, 478] },
    { title: 'Normas que quiere derogar', text: 'Pide derogar la ley estatal de cambio climático, las leyes que a su juicio imponen adoctrinamiento y el artículo sobre los expresidentes de la Junta.', measureNumbers: [252, 462, 469] },
  ],
};
