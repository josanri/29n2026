import type { KeyFinding } from '@/lib/election-data';

/** Key findings of the programs, by program id. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'ciu': [
    {
      title: 'Derecho a decidir y papel de Cataluña en una Europa federal',
      text:
        'Sitúa el derecho a decidir de Cataluña y la promoción del catalán y la cultura propia junto a la apuesta por una Europa federal basada en la unidad en la diversidad.',
      measureNumbers: [1, 11, 19],
    },
    {
      title: 'Integración de la zona euro, empleo juvenil e innovación',
      text:
        'Propone reforzar la gobernanza de la zona euro, apoyar la empresa, la ocupación y la innovación, y activar políticas específicas para los jóvenes y el sector turístico.',
      measureNumbers: [3, 4, 5, 6, 8],
    },
    {
      title: 'Sostenibilidad, infraestructuras y defensa del sector primario',
      text:
        'Defiende las infraestructuras sostenibles y las conexiones europeas, la defensa del consumidor y el apoyo a la agricultura, la ganadería, la pesca y el desarrollo rural.',
      measureNumbers: [7, 12, 13],
    },
    {
      title: 'Iniciativa legislativa del Parlamento y control democrático de la Troika',
      text:
        'Reclama dotar de iniciativa legislativa al Parlamento Europeo, financiar la UE con recursos propios, exigir rendición de cuentas a la Troika y elegir democráticamente la presidencia de la Comisión.',
      measureNumbers: [19, 20],
    },
  ],
  'pnv': [
    {
      title: 'Unión económica, impuesto a transacciones y lucha contra el fraude',
      text:
        'Defiende profundizar la unión económica y fiscal, combatir el fraude y la corrupción, implantar el impuesto sobre transacciones financieras y mejorar la financiación europea para las pymes.',
      measureNumbers: [1, 3, 4, 5, 39],
    },
    {
      title: 'Igualdad de género, cuotas y estrategia contra la violencia machista',
      text:
        'Propone situar la igualdad como eje transversal en la UE, aprobar una estrategia integral europea contra la violencia de género y apoyar cuotas en consejos de administración y candidaturas.',
      measureNumbers: [20, 21, 22, 24, 27],
    },
    {
      title: 'Corredor Atlántico, espacio ferroviario único y energías marinas',
      text:
        'Exige cumplir los plazos de la red transeuropea y las infraestructuras comprometidas en Euskadi, impulsar el ferrocarril y estructurar un sector industrial de energías marinas renovables en el Arco Atlántico.',
      measureNumbers: [55, 56, 60, 124],
    },
    {
      title: 'Garantía Juvenil, Erasmus de FP y oficialidad del euskera',
      text:
        'Plantea desplegar la Garantía Juvenil, impulsar la movilidad en Formación Profesional, fortalecer el multilingüismo europeo y ampliar el uso del euskera en las instituciones comunitarias.',
      measureNumbers: [14, 66, 105],
    },
  ],
  'equo': [
    {
      title: 'Asamblea Constituyente europea, control de lobbies e ICE',
      text:
        'Propone iniciar un proceso constituyente mediante una Asamblea Constituyente elegida directamente, reforzar las Iniciativas Ciudadanas Europeas y hacer obligatorio y estricto el Registro de Transparencia de lobbies.',
      measureNumbers: [1, 3, 5, 15, 18],
    },
    {
      title: 'New Deal Verde, empleo verde y eficiencia energética',
      text:
        'Sitúa el New Deal Verde como respuesta a la crisis con una nueva política industrial sostenible, ahorro energético masivo y un Centro Europeo de Conocimiento para el empleo verde.',
      measureNumbers: [83, 84, 86, 87, 88],
    },
    {
      title: 'Impuesto a transacciones financieras, fin de paraísos fiscales y control del BCE',
      text:
        'Defiende un impuesto europeo a las transacciones financieras, una lista vinculante contra paraísos fiscales, la reforma del modelo bancario y el control democrático sobre la supervisión del BCE.',
      measureNumbers: [91, 97, 101, 104],
    },
    {
      title: 'Carta de derechos sociales, pensiones y biodiversidad europea',
      text:
        'Plantea una nueva Carta de derechos fundamentales deliberativa con igualdad para todas las personas residentes, pensiones dignas y extender la protección ambiental más allá de la Red Natura.',
      measureNumbers: [36, 37, 68, 190],
    },
  ],
  'pp': [
    {
      title: 'Tarjeta sanitaria europea interoperable y coordinación sociosanitaria',
      text:
        'Propone impulsar una tarjeta sanitaria interoperable en toda la Unión, reforzar la coordinación entre sistemas nacionales de salud y avanzar en la integración sociosanitaria y el envejecimiento activo.',
      measureNumbers: [1, 2, 3, 8, 19],
    },
    {
      title: 'Garantía Juvenil, formación profesional dual y empleo',
      text:
        'Plantea desplegar el Plan Nacional de Garantía Juvenil, reforzar la Formación Profesional vinculada a la empresa y coordinar los servicios públicos de empleo a escala europea.',
      measureNumbers: [9, 26, 43, 44, 45],
    },
    {
      title: 'Mercado energético común e interconexiones europeas',
      text:
        'Defiende completar el mercado interior de la energía, reforzar las interconexiones energéticas con el resto de Europa y adoptar soluciones comunes para abaratar el coste energético.',
      measureNumbers: [138, 139, 140, 141, 145],
    },
    {
      title: 'Inmigración vinculada al empleo y refuerzo de Frontex y Eurosur',
      text:
        'Propone vincular la inmigración regular al mercado laboral, firmar acuerdos bilaterales con países de origen y tránsito y reforzar las capacidades operativas de Frontex y Eurosur.',
      measureNumbers: [67, 68, 71, 74],
    },
  ],
  'iu-jovenes': [
    {
      title: 'Salario mínimo europeo al 60 % del salario medio y renta básica',
      text:
        'Pide una directiva que fije el salario mínimo europeo en el 60 % del salario medio, con revalorización, y un sistema de rentas básicas garantizadas en la Unión Europea para que toda persona tenga recursos mínimos.',
      measureNumbers: [1],
    },
    {
      title: 'Reparto del trabajo, fin de las ETT y del becario sin derechos',
      text:
        'Propone adelantar la jubilación, reducir la jornada y fomentar los contratos de relevo; eliminar las empresas de trabajo temporal y la figura del becario, que sería sustituida por trabajadores de pleno derecho; y exigir que el 10 % de las plantillas sean menores de 31 años.',
      measureNumbers: [2, 11, 12, 15],
    },
    {
      title: 'Educación pública y gratuita, sin enseñanza privada',
      text:
        'Plantea renunciar a la privatización de la educación, eliminar los precios públicos de acceso para garantizar la gratuidad, un sistema de becas públicas, más alojamiento universitario y la abolición de la enseñanza privada como fuente de desigualdad.',
      measureNumbers: [19, 21, 22, 23, 25],
    },
    {
      title: 'Red europea de vivienda pública con alquiler máximo del 20 % de los ingresos',
      text:
        'Propone una red de vivienda pública de alquiler a escala europea cuyo coste no supere el 20 % de los ingresos del solicitante y regular la vivienda como derecho, no como bien de consumo.',
      measureNumbers: [30, 31],
    },
    {
      title: 'Voto a los 16 años, anticoncepción gratuita y debate sobre el cannabis',
      text:
        'Quiere fijar la edad mínima de voto en los 16 años en cualquier elección, anticoncepción gratuita dentro del sistema de salud y abrir un debate europeo sobre la regulación del cannabis y la despenalización del consumo de drogas.',
      measureNumbers: [42, 34, 36],
    },
  ],
};
