import type { KeyFinding } from '@/lib/election-data';

/** Key findings of the programs of the 9 de marzo de 2008, by program id. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'cs': [
    {
      title: 'Primer programa estatal de Ciudadanos: 552 medidas en doce bloques',
      text:
        'En sus primeras elecciones generales (9M de 2008), Ciudadanos presenta 552 medidas lideradas por asuntos sociales y trabajo (94), educación y cultura (75), modelo de Estado y democracia (62) y vivienda e infraestructuras (61).',
      measureNumbers: [1, 38, 63, 131, 214],
    },
    {
      title: 'Ley de Acceso a la Vivienda y parque público con el 75 % de la nueva VPO',
      text:
        'Propone una Ley de Derecho de Acceso a la Vivienda que permita al Estado subrogar competencias autonómicas si no se cumple, calificar la VPO a perpetuidad, destinar el 75 % de la nueva VPO a alquiler público y reservar un 20 % a alquiler social.',
      measureNumbers: [63, 65, 67, 68],
    },
    {
      title: 'Pactos de Estado, limitación a dos mandatos y Consejo de las Lenguas',
      text:
        'Abre defendiendo grandes pactos de Estado en educación, terrorismo, inmigración y modelo territorial, la limitación de cargos ejecutivos a dos legislaturas y una ley de oficialidad del castellano y protección de todas las lenguas de España.',
      measureNumbers: [1, 38, 61, 62],
    },
    {
      title: '5,8 % del PIB para educación y 3 % en I+D+i para 2012',
      text:
        'Fija como objetivo para 2012 alcanzar la media de la OCDE en educación (5,8 % del PIB) y el 3 % del PIB en I+D+i, y plantea llegar en dos legislaturas a una cama por habitación hospitalaria con un Decreto de Garantía de Plazos Mínimos.',
      measureNumbers: [131, 300, 312, 423],
    },
    {
      title: 'Subida del IRPF del capital del 18 % al 20 % y nuevo Fondo de Desarrollo Territorial',
      text:
        'En fiscalidad propone elevar del 18 % al 20 % el tipo de las rentas del capital, equiparar las pensiones más bajas al SMI y crear una Secretaría de Estado de Financiación y un Fondo Español de Desarrollo Territorial.',
      measureNumbers: [214, 488, 515, 516],
    },
  ],
  upyd: [
    {
      title: 'Competencias de vuelta al Estado',
      text:
        'Quiere cerrar en la Constitución el reparto de competencias, con materias exclusivas e intransferibles del Estado. Pide que vuelvan al Estado las competencias de educación y que solo el Estado fije la cartera de servicios sanitarios.',
      measureNumbers: [1, 2, 136, 242],
    },
    {
      title: 'Otra ley electoral y límite de mandatos',
      text:
        'Propone un Congreso de 400 diputados, la comunidad autónoma como circunscripción, estudiar un distrito único para una parte de los escaños, un máximo de ocho años en el cargo y la elección directa de los alcaldes.',
      measureNumbers: [13, 14, 24, 25],
    },
    {
      title: 'Fin del trato especial del País Vasco y Navarra',
      text:
        'Quiere suprimir la disposición constitucional sobre los derechos históricos de los territorios forales y la que afecta a Navarra, y revisar el Cupo y la Aportación para que ambas comunidades paguen todo el coste de las competencias del Estado.',
      measureNumbers: [3, 4, 35, 128],
    },
    {
      title: 'Una escuela sin religión',
      text:
        'Suprime del artículo 16 de la Constitución la mención a la cooperación con la Iglesia católica, quiere cambiar los acuerdos con el Vaticano y pide una escuela sin signos religiosos, con la religión fuera del horario escolar y sin nota.',
      measureNumbers: [9, 18, 142],
    },
    {
      title: 'Economía y política social, un tercio del programa',
      text:
        '104 de las 311 propuestas están en el capítulo económico y social. Pide devolver la presión del IRPF al nivel de 2004, un copago sanitario con actos exentos, dedicar la vivienda protegida solo al alquiler y agilizar el desahucio por impago.',
      measureNumbers: [35, 117, 120, 121],
    },
    {
      title: 'Mucha política exterior',
      text:
        '68 propuestas, más de una de cada cinco, son del capítulo de política exterior, que repasa región por región y tema por tema. Quiere un Estado que actúe solo en cooperación, sin agencias autonómicas.',
      measureNumbers: [163, 165, 200, 222],
    },
  ],
  psoe: [
    {
      title: 'Ocho capítulos y 1.784 medidas con foco en modernización y derechos',
      text:
        'Los motores de la modernización (451 medidas), Más democracia, más ciudadanía (427) y Fortalecer el sistema de bienestar (193) concentran el grueso de un programa de ocho capítulos. En la taxonomía común lideran Productividad e innovación (228), Pensiones y cohesión social (176), Educación (168) y Lengua, cultura y memoria (146).',
      measureNumbers: [1, 19, 1784],
    },
    {
      title: 'Dos millones de empleos, SMI hacia 800 euros y deducción de 400 euros',
      text:
        'Fija como meta crear dos millones de nuevos empleos y superar el 70 % de tasa de empleo media, elevar el salario mínimo interprofesional hasta los 800 euros y establecer una deducción de 400 euros en la cuota estatal del IRPF.',
      measureNumbers: [1, 19, 533],
    },
    {
      title: 'Educación infantil 0-3, dependencia, 150.000 viviendas y pensiones',
      text:
        'Impulsa la creación de 300.000 plazas de 0 a 3 años, el despliegue de la Ley de Dependencia, la mejora de las pensiones mínimas y un plan con 150.000 viviendas protegidas anuales.',
      measureNumbers: [167, 325, 780],
    },
    {
      title: 'Igualdad de trato, educación para la ciudadanía y Alianza de Civilizaciones',
      text:
        'Propone una ley de igualdad de trato y no discriminación, consolidar Educación para la Ciudadanía, impulsar la reforma de la Justicia y situar la Alianza de Civilizaciones y el objetivo del 0,7 % como ejes exteriores.',
      measureNumbers: [780, 1634, 1684],
    },
  ],
  pp: [
    {
      title: 'Dos grandes bloques y 1.670 propuestas numeradas en «Las ideas claras»',
      text:
        'Un nuevo consenso (520 propuestas) y Proteger nuestro modelo social (1.150) articulan el programa de 2008, encabezado en la taxonomía por Democracia (317), Innovación (177) y Empleo (157).',
      measureNumbers: [1, 37, 50, 81],
    },
    {
      title: 'Derrotar al terrorismo, consenso constitucional y democracia',
      text:
        'El primer bloque sitúa en portada la derrota del terrorismo, el consenso sobre la Constitución, las lenguas y las autonomías, la independencia judicial y el refuerzo de la seguridad.',
      measureNumbers: [2, 38, 39, 49],
    },
    {
      title: 'Pleno empleo, educación, igualdad e integración de inmigrantes',
      text:
        'El segundo bloque propone reformas económicas y energéticas, medidas para alcanzar el pleno empleo, mejora del sistema educativo (109 medidas) y políticas de igualdad, familia y vivienda.',
      measureNumbers: [56, 258, 287, 477],
    },
  ],
  iu: [
    {
      title: '«Más Izquierda»: siete bloques y 856 propuestas en 2008',
      text:
        'Cambiar nuestro modo de producir y consumir (148 propuestas) y Una política social para hacer reales los derechos (96) vertebran un programa liderado por Democracia (148) e Innovación (112).',
      measureNumbers: [1, 2, 16, 22],
    },
    {
      title: 'Renta básica, moratoria nuclear, federalismo y República',
      text:
        'Propone implantar la renta básica, reforzar la dependencia, aprobar una moratoria nuclear, invertir en ferrocarril convencional y avanzar hacia un Estado federal republicano.',
      measureNumbers: [4, 17, 23, 34],
    },
  ],
  bng: [
    {
      title: '409 propostas e peso nas políticas estatais',
      text:
        '319 das 409 propostas quedan no bloque estatal e 202 están clasificadas en Democracia. O programa tamén concentra propostas de emprego, identidade e fiscalidade.',
      measureNumbers: [1, 50, 319, 409],
    },
  ],
};
