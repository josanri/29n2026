import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the Comunidad de Madrid regional election of 28 de mayo de 2023. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'mas-madrid': [
    {
      title: 'Más de 6.000 millones para la sanidad',
      text:
        'Quiere dedicar más de 6.000 millones de euros a mejorar la sanidad de la Comunidad de Madrid y cuidar la salud de las personas con varias propuestas.',
      measureNumbers: [1, 2],
    },
    {
      title: 'Doblar el transporte público y comprar 80 trenes',
      text:
        'Propone multiplicar por dos el transporte público, comprar 80 trenes para Metro de Madrid, crear un abono transporte familiar y una red de vías ciclistas seguras.',
      measureNumbers: [20, 21, 22, 24],
    },
    {
      title: 'Comprar 10.000 viviendas para pisos más baratos',
      text:
        'Plantea que la Comunidad compre 10.000 viviendas que se conviertan en pisos más baratos, apoyar cooperativas y asociaciones para construir vivienda barata y la rehabilitación.',
      measureNumbers: [43, 44, 45],
    },
    {
      title: 'Prueba de renta básica',
      text:
        'Plantea dos proyectos de prueba, entre ellos dar una renta básica a todas las personas de la Comunidad de Madrid sin importar sus ingresos.',
      measureNumbers: [25, 26],
    },
    {
      title: 'Ayuda por hijo y reconocimiento a las familias monoparentales',
      text:
        'Propone una ayuda por cada hijo o hija, con una ayuda añadida de 30 euros por hijo, y una norma que reconozca a las familias monoparentales.',
      measureNumbers: [59, 60, 61],
    },
  ],
  'pp': [
    {
      title: 'Sanidad es el reto más largo (71 medidas) y fija un 86 % de personal fijo en 2024',
      text:
        'El reto de salud, calidad de vida y prevención reúne 71 de las 459 medidas (15 %). Promete alcanzar el 86 % de personal sanitario fijo antes del 31 de diciembre de 2024 con más de 34.000 profesionales y reforzar la salud digital en el Hospital Enfermera Isabel Zendal.',
      measureNumbers: [3, 4, 215, 246],
    },
    {
      title: 'Rebajas fiscales en IRPF, Sucesiones y Donaciones y apoyo a la familia',
      text:
        'Los bloques de familia (42 medidas) y fiscalidad (21) incluyen un pago único de 1.800 euros por hijo en partos múltiples, bajar un 30 % el comedor escolar, subir un 50 % las deducciones educativas del IRPF, crear una deducción del 15 % para libros de texto, elevar al 50 % la bonificación de Sucesiones entre hermanos, tíos y sobrinos y bonificar al 100 % donaciones menores de 1.000 euros.',
      measureNumbers: [139, 148, 150, 151, 159, 164],
    },
    {
      title: 'Transporte con dos zonas tarifarias, Metro a 1,5 euros y nuevos intercambiadores',
      text:
        'El reto de transporte (26 medidas) simplifica las tarifas en dos zonas (Madrid A y resto de la región B), fija el billete sencillo de Metro en 1,5 euros, hace gratuito el transporte para personas con discapacidad del 65 % o superior y pone fecha a Valdebebas (1.er trimestre 2024), Conde de Casal (2.º trimestre 2026) y Chamartín (3.er trimestre 2026).',
      measureNumbers: [349, 350, 351, 367, 368, 369],
    },
    {
      title: 'Educación concertada (+15 % en gastos) y vivienda social (+1.000 pisos de la AVS)',
      text:
        'En educación (43 medidas) incrementa un 15 % los gastos de funcionamiento y personal no docente de los colegios concertados y proyecta tres nuevos centros de Educación Especial. En vivienda (20 medidas) amplía el parque social de la AVS en más de 1.000 viviendas y extiende Mi Primera Vivienda para menores de 35 años.',
      measureNumbers: [68, 76, 333, 340, 342],
    },
    {
      title: 'Digitalización regional y temporalidad del empleo público en el 8 %',
      text:
        'Abre con 38 medidas de pleno empleo y digitalización (cuatro regiones digitales y un Centro Regional de Hubs Digitales) y se compromete en Administración (24 medidas) a reducir la temporalidad del empleo público al 8 % a finales de 2024 y fomentar el 100 % de conectividad.',
      measureNumbers: [1, 2, 428, 441],
    },
  ],
};
