import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the Comunidad Foral de Navarra regional election of 28 de mayo de 2023. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'geroa-bai': [
    {
      title: 'Plan de 1.000 millones para la transformación ecológica y digital',
      text:
        'Quiere que el Gobierno de Navarra invierta 1.000 millones de euros en un Plan de Transformación Ecológica y Digital para la industria, el comercio, el turismo y las pymes, con una economía productiva, sostenible, digital y circular.',
      measureNumbers: [11, 12],
    },
    {
      title: 'Autogobierno económico: Convenio y Hacienda Foral en la UE',
      text:
        'Propone actualizar el Convenio Económico entre Navarra y España y pedir que la Hacienda Foral entre de manera independiente en el Consejo de Asuntos Económicos y Financieros de la Unión Europea.',
      measureNumbers: [31, 32],
    },
    {
      title: 'Psicólogos en todos los centros de atención primaria',
      text:
        'Promete psicólogas o psicólogos en todos los centros de atención primaria y mejorar la salud mental infantojuvenil, con programas de intervención precoz y prevención del suicidio.',
      measureNumbers: [51],
    },
    {
      title: 'Euskera como mérito en toda Navarra',
      text:
        'Plantea aprobar una ley para que el euskera cuente como mérito en toda Navarra, el Segundo Plan Estratégico del Euskera y más plazas en euskera en la educación.',
      measureNumbers: [64, 85, 86],
    },
    {
      title: 'Ley Foral de Vivienda y más alquiler público',
      text:
        'Propone desarrollar la Ley Foral de Vivienda que apoyó Geroa Bai y mejorar el sistema público de viviendas de alquiler para que todas las personas accedan a una vivienda digna y de calidad.',
      measureNumbers: [69, 70, 71],
    },
  ],
  'psn': [
    {
      title: 'Más fuerza a los servicios públicos de calidad',
      text:
        'La idea fuerza 5 promete dar más fuerza a los servicios públicos, que deben ser para todas las personas y de calidad. Es una declaración general, sin medidas ni cifras.',
      measureNumbers: [5],
    },
    {
      title: 'Navarra unida y contra la despoblación',
      text:
        'Plantea una Navarra unida que luche contra la despoblación y menciona como infraestructuras básicas el Canal de Navarra y el tren de altas prestaciones.',
      measureNumbers: [6],
    },
    {
      title: 'Feminismo y eliminación de las violencias machistas',
      text:
        'Defiende el feminismo, la igualdad de género y la eliminación de todas las violencias machistas, junto con la paz y la convivencia.',
      measureNumbers: [3, 4],
    },
    {
      title: 'Amejoramiento del Fuero y derechos históricos',
      text:
        'Considera el Amejoramiento del Fuero la ley navarra más importante y promete seguir trabajando por los derechos históricos con responsabilidad, solidaridad y buscando el acuerdo en la Comunidad Foral.',
      measureNumbers: [10, 11],
    },
    {
      title: 'Digitalización y Agenda 2030',
      text:
        'Quiere una Navarra moderna que avance hacia la digitalización y trabajar para que se cumpla la Agenda 2030, con lucha contra el cambio climático y sostenibilidad.',
      measureNumbers: [7, 8],
    },
  ],
  'iun-neb': [
    {
      title: 'Derechos sociales es el bloque más largo (49 propuestas) y apuesta por gestión pública directa',
      text:
        'El bloque de Derechos sociales reúne 49 de las 362 propuestas (14 %). Propone gestión pública y directa de los servicios sociales, publificar los centros de servicios sociales y las empresas de inserción, ampliar la Renta Garantizada y traspasar las escuelas infantiles 0–3 a Educación.',
      measureNumbers: [35, 40, 47, 49, 79],
    },
    {
      title: 'Medio ambiente y energía suman 43 propuestas con flota foral cero emisiones y bici subvencionada',
      text:
        'Es el segundo bloque más amplio (43 propuestas). Incluye convertir el 50 % de la flota del Gobierno de Navarra en 100 % cero emisiones y crear un plan que subvencione al 40 % la compra de bicicletas urbanas no eléctricas.',
      measureNumbers: [322, 325],
    },
    {
      title: 'Sanidad: elevar al 20 % el gasto en Atención Primaria y mejorar listas de espera',
      text:
        'En Salud (22 propuestas) plantea aumentar hasta un 20 % el gasto sanitario destinado a Atención Primaria sin recortar otras áreas, abordar las listas de espera en especializada y reforzar la salud mental.',
      measureNumbers: [85, 86, 101, 102],
    },
    {
      title: 'Vivienda: llevar el parque de alquiler al 12 % del total',
      text:
        'En Vivienda y urbanismo (12 propuestas) se marca el objetivo de aumentar el parque de alquiler, tanto libre como público, hasta alcanzar el 12 % del parque de vivienda de Navarra.',
      measureNumbers: [341],
    },
    {
      title: 'Autogobierno, memoria histórica, euskera y planes 2023–2027',
      text:
        'Dedica 23 propuestas a autogobierno, memoria y democracia (incluyendo exhumaciones y reforma de las ILP), 12 a política lingüística con un Plan Estratégico de Euskera 2023–2026 y planes plurianuales de Juventud (2024–2026) y Cultura (2023–2027).',
      measureNumbers: [7, 16, 20, 117, 195, 227],
    },
  ],
  'contigo-navarra': [
    {
      title: 'Educación, ciencia, cultura y deporte concentran 105 de las 574 propuestas (18 %)',
      text:
        'Es el bloque más extenso del programa. Incluye el objetivo del 1,5 % real del presupuesto para Cultura, el desarrollo del Plan Estratégico de Cultura 2023–2027 y el refuerzo de la escuela pública inclusiva.',
      measureNumbers: [187, 205],
    },
    {
      title: 'Vivienda: 100 millones en la legislatura, 25 % de solares dotacionales y créditos al 0 %',
      text:
        'El bloque de Vivienda (38 propuestas) fija una partida mínima de 100 millones en la legislatura, permite destinar hasta el 25 % de los solares dotacionales locales a vivienda pública, ofrece créditos al 0 % para rehabilitación, reclama limitar alquileres y exige completar el Registro de Viviendas Deshabitadas.',
      measureNumbers: [436, 438, 445, 448, 456, 460],
    },
    {
      title: 'Sanidad: 25 % del gasto en Atención Primaria y más recursos para salud mental',
      text:
        'En Salud (40 propuestas) plantea elevar hasta el 25 % el gasto sanitario destinado a Atención Primaria y reforzar la red pública de salud mental, que cifra en el 3 % del presupuesto.',
      measureNumbers: [99, 119, 131],
    },
    {
      title: 'Derechos sociales e igualdad: 200 euros al mes por menor y 93 propuestas conjuntas',
      text:
        'Derechos sociales (53 propuestas) e Igualdad (40) reúnen el 16 % del programa. Garantiza 200 euros al mes por hijo o hija menor de 18 años y plantea una estrategia territorial de servicios sociales y planes de empleo para personas con discapacidad.',
      measureNumbers: [245, 268, 287],
    },
    {
      title: 'Autogobierno foral, mundo rural y 0,7 % para cooperación internacional',
      text:
        'Combina 41 propuestas de autogobierno y administración pública, 40 sobre administración local y entorno rural y 31 de acción exterior, con el compromiso de destinar el 0,7 % del presupuesto a cooperación al desarrollo.',
      measureNumbers: [1, 8, 37, 508, 567],
    },
  ],
};
