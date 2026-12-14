import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the Aragón regional election of 26 de mayo de 2019. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'cha': [
    {
      title: 'Una financiación más justa desde el Estado',
      text:
        'Pedirá al Gobierno de España que reparta el dinero de forma más justa, teniendo en cuenta el tamaño y la población dispersa de Aragón, y que dé más dinero para infraestructuras.',
      measureNumbers: [4, 5],
    },
    {
      title: 'Ley de renta social básica y plan contra la pobreza infantil',
      text:
        'Aprobará una ley de renta social básica y un plan contra la pobreza infantil, y asegurará el dinero del Sistema Aragonés de Atención a la Dependencia.',
      measureNumbers: [23, 25, 26],
    },
    {
      title: 'Hospitales de Teruel y Alcañiz',
      text:
        'Trabajará para poner en marcha los nuevos hospitales de Teruel y Alcañiz y para ofrecer más servicios en los centros de salud.',
      measureNumbers: [30, 31],
    },
    {
      title: 'Autobús a todas las localidades y proyecto ARAtren',
      text:
        'Hará que el autobús llegue a cualquier localidad de Aragón, pondrá en marcha el proyecto ARAtren y arreglará las carreteras. Se opone al trasvase de cualquier río de Aragón.',
      measureNumbers: [36, 37, 38, 40],
    },
    {
      title: 'Más impuestos a quien más tiene y fondo contra la despoblación',
      text:
        'Defiende que las personas con más dinero paguen más impuestos, planes de empleo para jóvenes y parados de larga duración, y más dinero para el Fondo de Cohesión Territorial contra la despoblación.',
      measureNumbers: [42, 44, 45, 46, 47],
    },
  ],
};
