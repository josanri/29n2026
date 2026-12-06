import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the Andalusia regional election of 17 May 2026. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  psoe: [
    {
      title: 'La sanidad abre el programa, con 18.000 profesionales y un plazo para las listas de espera',
      text: 'El primer bloque, «Salvar la sanidad pública», reúne 245 de las 1.768 medidas (14 %). Promete contratar a 18.000 profesionales y acabar con las listas de espera en los 6 primeros meses del año. Fija 30 días como espera máxima para las primeras consultas y para las pruebas diagnósticas, y 15 días para salud mental.',
      measureNumbers: [1, 21, 93, 95, 159],
    },
    {
      title: 'Vivienda: derogar la ley del PP en cien días y una nueva ley en seis meses',
      text: 'Propone derogar la Ley de Vivienda del Gobierno de Moreno Bonilla en los cien primeros días y aprobar una nueva ley en los seis primeros meses. Quiere aplicar la ley estatal de vivienda y declarar zonas tensionadas, crear el Plan Entrada Cero (para quien no tiene el 20 % de ahorros) y bonificar hasta el 100 % del seguro de impago del alquiler, con un máximo de 600 euros al año.',
      measureNumbers: [250, 253, 268, 284, 287],
    },
    {
      title: 'Educación y universidad: más plazas, menos alumnos por aula y derogar la LUPA',
      text: 'Convoca un mínimo de 6.000 plazas de acceso a Cátedras durante la legislatura y baja la ratio hasta 18 alumnos en Educación Infantil con un calendario 2026-2030. Propone derogar la LUPA y devolver íntegramente los 135 millones que se detrajeron de los remanentes de las universidades.',
      measureNumbers: [455, 530, 891, 897],
    },
    {
      title: 'Las cifras de los compromisos: carreteras, ciencia y cooperación',
      text: 'Reducir un 30 % la mortalidad en las carreteras en la próxima legislatura respecto de 2025, llegar al 2 % del PIB andaluz en I+D+i antes de 2030 y alcanzar el 0,7 % en Ayuda Oficial al Desarrollo en 2030 son los compromisos con una meta y un año.',
      measureNumbers: [802, 856, 1754],
    },
    {
      title: 'Igualdad: un 50 % más de financiación contra la violencia machista y plazos de 3 y 12 meses',
      text: 'Incrementa en un 50 % la financiación actual de la prevención de la violencia contra las mujeres y de la atención a las víctimas. Pide reactivar el Pacto Andaluz por la Igualdad en los primeros 3 meses de legislatura y aprobar una Estrategia Andaluza de Igualdad en los primeros 12 meses.',
      measureNumbers: [1296, 1263, 1258],
    },
  ],
  pp: [
    {
      title: 'Una de cada cinco medidas es una continuidad',
      text: 'De las 1.924 medidas, 428 (22 %) empiezan con «Seguiremos», «Continuaremos», «Mantendremos» o «Proseguiremos». El programa describe la acción del Gobierno de Juanma Moreno y promete mantenerla; no separa lo que ya existe de lo que es nuevo.',
      measureNumbers: [1, 2, 7, 8],
    },
    {
      title: 'El bloque más largo es el de la Andalucía productiva y sostenible',
      text: 'El bloque «Productiva y sostenible» reúne 676 medidas (35 %). El capítulo «Infraestructuras y movilidad» tiene 265 (14 %), con las obras y las inversiones por provincia, como la mejora de más de 1.000 km de firmes con más de 150 millones de euros en 2026 y 2027.',
      measureNumbers: [1190, 1195, 1234, 1262],
    },
    {
      title: 'Vivienda: la segunda fase del Plan Vive y 20.000 viviendas protegidas',
      text: 'Propone aprobar la segunda fase del Plan Vive 2020-2030 para promover 20.000 viviendas protegidas, con 1.197 millones de euros en 2026-2030. Añade ayudas al alquiler y a la compra de vivienda que beneficiarían a 66.000 personas.',
      measureNumbers: [576, 594, 596, 598],
    },
    {
      title: 'Ocho plazos y ninguna derogación',
      text: 'Solo 8 medidas dicen cuándo se aplican y ninguna deroga una ley. Los plazos son «en la legislatura», «a lo largo de la legislatura» y «en la próxima legislatura», más «en los próximos 4 años», «en los próximos 5 años» y los periodos 2026-2027 y 2026-2032.',
      measureNumbers: [115, 270, 617, 1190, 1195],
    },
    {
      title: 'Pocas metas con número, como el 2 % del PIB en I+D+i',
      text: 'Los compromisos con una meta cifrada son pocos: 20 medidas. Entre ellos están alcanzar el 2 % del PIB en I+D+i, que el 80 % de la población tenga competencias digitales básicas, reducir la temporalidad del empleo público por debajo del 8 % y elevar la inversión productiva por encima del 20 % del PIB autonómico.',
      measureNumbers: [190, 1026, 1721, 115],
    },
  ],
  'adelante-andalucia': [
    {
      title: 'Casi la mitad del programa son servicios públicos',
      text: 'El bloque «Servicios públicos» reúne 756 de las 1.659 propuestas (46 %). En sanidad fija por ley un suelo del 7 % del PIB andaluz y un 25 % del gasto sanitario para la Atención Primaria; en educación pide una ratio máxima de 15 alumnos por aula en Infantil y Primaria y recuperar las 2.700 aulas suprimidas.',
      measureNumbers: [57, 58, 162, 161],
    },
    {
      title: 'Impuestos a la riqueza y a la tierra',
      text: 'Propone un Impuesto sobre la Riqueza y la Propiedad de la Tierra, con un mínimo exento de 500.000 euros y un tipo general del 1 % sobre el patrimonio neto. Añade una reforma de Sucesiones y Donaciones, sin reducciones, y de Transmisiones Patrimoniales, con más progresividad.',
      measureNumbers: [798, 792, 799],
    },
    {
      title: 'Vivienda: precios regulados, tope del 20 % de la renta y más vivienda protegida',
      text: 'Pide una ley de medidas urgentes con regulación obligatoria de los precios del alquiler en zonas tensionadas y que ningún hogar destine más del 20 % de su renta a la vivienda. Quiere pasar de forma inmediata el 100 % de las viviendas de la SAREB en Andalucía a la empresa pública y reservar al menos el 50 % de la superficie de las nuevas promociones a vivienda protegida.',
      measureNumbers: [338, 345, 354, 343],
    },
    {
      title: 'Lo público «al 100 %»: escuela, servicios complementarios, RTVA y agua',
      text: 'Cuatro propuestas piden un servicio «100 % público»: una escuela pública gratuita y universal, los servicios complementarios de la escuela (aula matinal y comedor) con gestión directa, una RTVA pública con gestión directa y los operadores del ciclo integral del agua.',
      measureNumbers: [166, 219, 590, 1097],
    },
    {
      title: 'Siete derogaciones, de leyes andaluzas, estatales y europeas',
      text: 'Siete propuestas piden derogar: la Ley LISTA, el Decreto-Ley 8/2022 de los vehículos de turismo con conductor, la declaración de la Caza con Rehala como Bien de Interés Cultural, la Disposición decimoquinta de la Ley 22/2012 (trasvase del Castril), la Ley de Amnistía de 1977, la reforma del artículo 135 de la Constitución y el Pacto de Estabilidad y Crecimiento.',
      measureNumbers: [1655, 1654, 1439, 1087, 1481, 759, 758],
    },
  ],
};
