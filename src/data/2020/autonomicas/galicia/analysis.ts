import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the Galicia regional election of 12 de julio de 2020. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'bng': [
    {
      title: 'Nuevo estatus político de nación y concierto económico',
      text:
        'Reclama un nuevo marco político y jurídico que reconozca a Galicia como nación con derecho a decidir, un nuevo sistema de financiación y la gestión propia del Impuesto de Sociedades.',
      measureNumbers: [1, 3, 52, 53],
    },
    {
      title: 'Plan de Atención Primaria de 200 millones y fin de privatizaciones',
      text:
        'Propone un Plan de Mellora de Atención Primaria dotado con 200 millones de euros, elevar su peso al 25 % del presupuesto sanitario y derogar la Lei de Garantías de Prestación Sanitaria.',
      measureNumbers: [363, 385],
    },
    {
      title: 'Reforma fiscal progresiva y devolución de 38 millones eléctricos',
      text:
        'Plantea rebajar el mínimo exento de Patrimonio a 300.000 euros, subir el IRPF a rentas superiores a 100.000 euros, derogar subidas del IVA y reclamar 38 millones por el sobrecoste tarifario eléctrico.',
      measureNumbers: [52, 53, 60, 118],
    },
    {
      title: 'Derogación de reformas laborales y defensa de pensiones',
      text:
        'Defiende la derogación de las reformas laborais estatales y de las últimas reformas del sistema público de pensiones, junto con un refuerzo del Servizo Público de Emprego de Galiza.',
      measureNumbers: [321, 327, 330, 341],
    },
    {
      title: 'Reforma electoral con voto a los 16 años y barrera al 3 %',
      text:
        'Propone reformar la ley electoral para instaurar la circunscripción única autonómica, rebajar la barrera al 3 %, reconocer el voto a los 16 años y derogar la llamada Lei da mordaza.',
      measureNumbers: [972, 976],
    },
  ],
  'cs': [
    {
      title: 'Plan de Reactivación post-COVID y solución para Alcoa',
      text:
        'Propone un Plan de Reactivación Económica e Industrial tras la pandemia, exigir el Estatuto de la Industria Electrointensiva para Alcoa en Lugo y extender a 2 años la tarifa plana de autónomos.',
      measureNumbers: [1, 2, 20],
    },
    {
      title: 'Bonificación del 100 % de Sucesiones y pago a 30 días',
      text:
        'Promete bonificar el 100 % del Impuesto de Sucesiones y Donaciones entre parientes directos, evitar subidas de impuestos y garantizar el pago a proveedores de la Xunta en un máximo de 30 días.',
      measureNumbers: [4, 5, 8],
    },
    {
      title: 'Supresión de aforamientos, auditoría y debates obligatorios',
      text:
        'Plantea reformar el Estatuto de Autonomía para suprimir aforamientos, realizar una auditoría integral del gasto público, reducir gastos electorales y hacer obligatorios los debates electorales.',
      measureNumbers: [80, 82, 102, 103],
    },
    {
      title: 'Ley de Cambio Climático, residuos 2030 y Pacto contra la Despoblación',
      text:
        'Impulsa una Ley gallega de Cambio Climático, el plan de vivienda rehaVIta 2020-2025, la meta del 65 % de reciclaje municipal antes de 2030 y un Pacto Gallego contra la Despoblación.',
      measureNumbers: [3, 34, 38, 45],
    },
    {
      title: 'Gratuidad de 0 a 3 años y tarjeta única de transporte',
      text:
        'Propone avanzar hacia la universalización y gratuidad de la Educación Infantil de 0 a 3 años, unificar la tarjeta de transporte metropolitano y combatir la ocupación ilegal de viviendas.',
      measureNumbers: [147, 245, 253],
    },
  ],
};
