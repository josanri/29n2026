import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the Andalucía regional election of 22 de marzo de 2015. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'pcpe': [
    {
      title: 'Jornada de 35 horas, jubilación a los 60 y salario mínimo de 1.200 euros',
      text:
        'Propone reducir la jornada a 35 horas semanales sin pérdida de salario, jubilar a los 60 años, fijar el salario mínimo en 1.200 euros y establecer un subsidio de paro indefinido.',
      measureNumbers: [10],
    },
    {
      title: 'Salida de la UE, el euro y la OTAN',
      text:
        'Pide la salida inmediata de la Unión Europea, del euro y de la OTAN, y declarar Andalucía territorio de paz con la salida de las bases de Rota y Morón de la Frontera.',
      measureNumbers: [5, 19],
    },
    {
      title: 'Reforma agraria y socialización de los latifundios',
      text:
        'Plantea socializar los latifundios y entregarlos, mediante cooperativas, a quienes trabajan la tierra. Mientras tanto, quiere eliminar las peonadas como requisito del subsidio agrario y crear un PER especial de cuatro meses.',
      measureNumbers: [8],
    },
    {
      title: 'Paralizar los desahucios y expropiar las viviendas de los bancos',
      text:
        'Propone paralizar los desahucios, una moratoria de las hipotecas para quien esté en paro y la expropiación de las viviendas que tienen los bancos tras desahucios, para crear una bolsa de alquiler público a precios populares.',
      measureNumbers: [12],
    },
    {
      title: 'Socializar los servicios y los centros privados',
      text:
        'Pide socializar los centros educativos y hospitalarios privados y las viviendas vacías, mejorar los servicios públicos y suprimir las subvenciones y exenciones a la Iglesia católica y a otras religiones.',
      measureNumbers: [15, 16, 17],
    },
  ],
  'pumj': [
    {
      title: 'Renta mínima de inserción por encima del salario mínimo',
      text:
        'Propone subir las rentas mínimas de inserción hasta igualarlas con el salario mínimo interprofesional más un 10 % por cada miembro de la unidad familiar, y una ley para que la protección social sea un derecho de todas las personas que vivan en Andalucía.',
      measureNumbers: [24, 26, 27],
    },
    {
      title: 'Ley de transparencia y pacto anticorrupción',
      text:
        'Plantea una ley andaluza de transparencia, un pacto anticorrupción con el resto de los partidos y un organismo independiente que evalúe las políticas económicas.',
      measureNumbers: [11, 12, 13],
    },
    {
      title: 'Participación: presupuestos participativos y referéndum',
      text:
        'Quiere mecanismos de participación en la ley de presupuestos autonómica, el uso del referéndum como consulta ciudadana y nuevas herramientas en internet para controlar a los representantes electos.',
      measureNumbers: [6, 8, 9],
    },
    {
      title: 'Una pensión al menos igual al salario mínimo',
      text:
        'Pide garantizar una pensión, contributiva o no, al menos igual al salario mínimo interprofesional, además de reformar el PER y diseñar un régimen fiscal y de Seguridad Social propio para el sector agrícola y pesquero.',
      measureNumbers: [52, 64, 67],
    },
    {
      title: 'Protección de la infancia y desgravación por hijo',
      text:
        'Propone una desgravación en el IRPF por hijo a cargo, reembolsable como subsidio para las familias con menos ingresos, más prestaciones por hijo y protección frente a los desahucios de familias con niños.',
      measureNumbers: [77, 79, 80],
    },
  ],
};
