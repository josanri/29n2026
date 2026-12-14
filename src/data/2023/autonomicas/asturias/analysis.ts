import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the Principado de Asturias regional election of 28 de mayo de 2023. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'convocatoria': [
    {
      title: 'Empresas públicas y una oficina que evalúe los servicios',
      text:
        'Aumentar el dinero de los servicios públicos, crear empresas públicas para prestar servicio a las personas y una oficina que evalúe los servicios con la opinión de la ciudadanía. Además, atender en la Administración sin cita previa.',
      measureNumbers: [1, 2],
    },
    {
      title: 'Educación pública, laica y gratuita',
      text:
        'Defiende una educación pública, laica y gratuita en todas las etapas, con libros de texto y material gratuitos, educación infantil de 0 a 3 años pública y gratuita, y sacar la asignatura de religión de los colegios públicos.',
      measureNumbers: [14, 15, 19, 22],
    },
    {
      title: 'Universidad más barata',
      text:
        'Propone aumentar el dinero de la Universidad de Oviedo y de la investigación, y reducir el precio de la matrícula, además de crear nuevas carreras.',
      measureNumbers: [24, 25],
    },
    {
      title: 'Transporte gratuito y apoyo al mundo rural',
      text:
        'Plantea un transporte gratuito, facilitar el acceso a las entidades bancarias, ayudas a empresas y a jóvenes y mujeres que quieran vivir en zonas rurales y mantener las escuelas rurales.',
      measureNumbers: [43],
    },
    {
      title: 'Más vivienda pública y más impuestos a las viviendas vacías',
      text:
        'Quiere crear más viviendas públicas de alquiler a precios bajos y que los propietarios de viviendas vacías paguen más impuestos para facilitar que las alquilen.',
      measureNumbers: [46, 47],
    },
  ],
  'mj': [
    {
      title: 'Plan de salud mental y prevención del suicidio',
      text:
        'Arranca el programa con medidas de salud mental: más plazas de psicología, psiquiatría y enfermería especializada en cada centro de salud, un comité de prevención del suicidio, un decreto sobre cómo informar de los suicidios y hospitalización domiciliaria.',
      measureNumbers: [2, 3, 5, 6, 10],
    },
    {
      title: 'Protección de la infancia hasta los 21 años',
      text:
        'Propone alargar de forma voluntaria la protección de la infancia hasta los 21 años para los menores tutelados por el Principado, ayudas a las familias monoparentales y reformar la figura del Defensor del Menor.',
      measureNumbers: [24, 25, 26],
    },
    {
      title: 'Bomberos: 120 fijos y auditoría externa del SEPA',
      text:
        'Quiere ampliar la plantilla a 120 bomberos fijos, proponer una auditoría externa del SEPA, prohibir las horas extras y ampliar la formación hasta seis meses impartida por instituciones públicas.',
      measureNumbers: [43, 45, 46, 47],
    },
    {
      title: 'Mundo rural: transporte escolar y servicios básicos',
      text:
        'Plantea garantizar el transporte escolar sin mínimo de usuarios en todo el territorio asturiano, promover escuelas, centros de salud y farmacias, internet para todos y medidas contra la despoblación.',
      measureNumbers: [39, 58, 59, 61, 62],
    },
    {
      title: 'Transparencia: contabilidad pública en tiempo real',
      text:
        'Propone publicar en tiempo real la contabilidad de todas las instituciones públicas dependientes del Principado y atender con y sin cita previa, con un servicio ambulante de ayuda para trámites electrónicos.',
      measureNumbers: [68, 72, 74],
    },
  ],
};
