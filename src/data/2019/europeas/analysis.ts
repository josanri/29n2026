import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the European Parliament election of 26 May 2019. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'iu': [
    {
      title: 'Auditoría de la deuda, control de capitales e impuesto a transacciones financieras',
      text:
        'Propone auditar la deuda pública, establecer controles al movimiento de capitales, prohibir transferencias con paraísos fiscales y crear un Impuesto sobre Transacciones Financieras.',
      measureNumbers: [30, 33, 35, 36],
    },
    {
      title: 'Jornada laboral de 34 horas y salario mínimo europeo en el 60 % del salario medio',
      text:
        'Plantea una directiva europea que limite la jornada normal a 34 horas semanales, fije el salario mínimo en el 60 % del salario medio, derogue reformas laborales restrictivas y blinde la educación y sanidad públicas.',
      measureNumbers: [9, 14, 26, 110, 171],
    },
    {
      title: 'Nuevo pacto ecosocial, reforma de la PAC y derechos de la igualdad',
      text:
        'Defiende una Directiva Marco del Territorio y urbanismo sostenible, vincular la PAC a criterios sociales y a la Red Natura, impulsar la Directiva de igualdad de trato y dar estatus consultivo a organizaciones feministas.',
      measureNumbers: [233, 239, 249, 307, 375],
    },
    {
      title: 'Reducción del presupuesto militar y cláusulas de derechos humanos en el comercio',
      text:
        'Reclama reducir el gasto militar en Europa, exigir el cumplimiento efectivo de derechos humanos en los acuerdos comerciales, consolidar la cooperación al desarrollo y respaldar una Distribuidora Europea de Cine.',
      measureNumbers: [477, 506, 508, 545],
    },
  ],
  'podemos': [
    {
      title: 'Superar el Tratado de Lisboa y democratizar la eurozona y el BCE',
      text:
        'Propone refundar la Unión Europea con plena capacidad legislativa para el Parlamento, crear un Parlamento de la eurozona, incluir el empleo en el mandato del BCE y reestructurar la deuda pública.',
      measureNumbers: [1, 2, 17, 19, 20, 22],
    },
    {
      title: 'Jornada de 34 horas, salario mínimo europeo y seguro de desempleo',
      text:
        'Plantea un salario mínimo digno europeo, un seguro de desempleo común, un suelo de inversión social exigible ante un Tribunal Europeo de Derechos Sociales, jornada de 34 horas semanales y educación gratuita de 0 a 3 años.',
      measureNumbers: [32, 33, 56, 57, 78, 79],
    },
    {
      title: 'Cierre de los CIE y sistema público europeo de salvamento marítimo',
      text:
        'Defiende abrir vías legales y seguras para migrantes y refugiados, crear un sistema público europeo de búsqueda y salvamento marítimo y cerrar los centros de internamiento de extranjeros.',
      measureNumbers: [94, 96, 97, 99],
    },
    {
      title: 'Plan Europeo de Empleo y Clima, fin de paraísos fiscales y cultura de paz',
      text:
        'Propone reducir a la mitad los combustibles fósiles en 2030, implantar fiscalidad verde, erradicar los paraísos fiscales, suprimir privilegios a inversores extranjeros y prohibir el comercio de armas usadas contra derechos humanos.',
      measureNumbers: [29, 113, 114, 149, 150, 156],
    },
  ],
  'vox': [
    {
      title: 'Europa de Estados-Nación soberanos y blindaje del artículo 50',
      text:
        'Exige respetar la soberanía y la integridad territorial de los Estados miembros, vetar reformas que cedan soberanía, blindar el artículo 50 del TUE y llevar al Parlamento Europeo la reclamación de Gibraltar.',
      measureNumbers: [1, 4, 5, 7, 13, 14],
    },
    {
      title: 'Deportación de inmigrantes irregulares y fin del efecto llamada',
      text:
        'Plantea reformar la política migratoria y de asilo, deportar a inmigrantes en situación irregular y a condenados por delitos, rechazar cuotas obligatorias de asilo y reforzar las fronteras y Eurodac.',
      measureNumbers: [20, 21, 22, 25, 48, 49],
    },
    {
      title: 'Reforma de la euroorden, lucha antiterrorista y mayor presupuesto de Defensa',
      text:
        'Propone reformar la euroorden y reducir plazos de entrega, prohibir homenajes a terroristas a escala europea, elevar el presupuesto de Defensa e impulsar la participación de España en el Fondo Europeo de Defensa.',
      measureNumbers: [50, 58, 59, 61, 99, 100],
    },
    {
      title: 'Mantenimiento de la PAC, simplificación agraria y reconocimiento de la caza',
      text:
        'Defiende mantener el presupuesto de la PAC, reducir la brecha digital rural, desregular el sector agrícola, rechazar aranceles arbitrarios y reconocer la caza como parte de la producción agraria.',
      measureNumbers: [65, 73, 80, 85, 91],
    },
  ],
  'psoe': [
    {
      title: 'Presupuesto de la zona euro, seguro de depósitos y Agencia Tributaria Europea',
      text:
        'Propone dotar a la zona euro de un presupuesto propio, culminar la unión bancaria con un Sistema Europeo de Seguro de Depósitos, mutualizar riesgos y crear una Agencia Tributaria Europea contra el fraude.',
      measureNumbers: [23, 24, 25, 27],
    },
    {
      title: 'Pleno empleo en el BCE, Seguro de Desempleo Europeo y Pilar Social vinculante',
      text:
        'Plantea ampliar el mandato del Banco Central Europeo para incluir el pleno empleo, crear un Seguro de Desempleo Europeo, reforzar el Pilar Social en el Semestre Europeo y aprobar una Estrategia Europea para la Igualdad de Género.',
      measureNumbers: [28, 33, 35, 46, 47],
    },
    {
      title: 'Green Deal europeo para la descarbonización y transición justa',
      text:
        'Defiende lanzar un «Green Deal para Europa» que convierta la descarbonización y las energías renovables en el eje de una nueva política industrial y económica socialmente justa.',
      measureNumbers: [53, 54, 55, 56, 57],
    },
    {
      title: 'Autonomía estratégica en defensa y listas transnacionales',
      text:
        'Impulsa una Unión Europea de la Defensa con capacidades propias, el establecimiento de listas transnacionales en las elecciones europeas y el refuerzo democrático del Parlamento Europeo.',
      measureNumbers: [75, 82, 100, 118],
    },
  ],
};
