import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the galicia regional election of 2024-02-18. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'pacma': [
    {
      title: 'Nueva ley gallega de protección animal sin exclusiones',
      text:
        'Propone ampliar la ley autonómica a todos los animales —incluidos équidos, fauna silvestre y animales de producción—, prohibir la compraventa y las granjas peleteras, implantar el sacrificio cero y retirar de inmediato las subvenciones a festejos como los toros o A Rapa das Bestas.',
      measureNumbers: [1, 2, 4, 7, 11],
    },
    {
      title: 'Macrogranjas, caza e incendios en el monte gallego',
      text:
        'Campo, mar y mundo rural reúne 19 de las 90 propuestas: exige el cese inmediato de autorizaciones a nuevas macrogranjas, se opone a la caza, pide proteger al lobo y amplía el periodo de máximo riesgo de incendios del 1 de junio al 31 de octubre.',
      measureNumbers: [8, 10, 36, 43],
    },
    {
      title: 'El bloque de personas suma 42 de las 90 propuestas',
      text:
        'Incluye medidas de salud mental y bucodental, plazas públicas de 0 a 3 años, ampliación del parque gallego de vivienda social y unidades policiales disponibles las 24 horas contra la violencia sobre la mujer.',
      measureNumbers: [56, 58, 76, 84],
    },
    {
      title: 'Reforma electoral gallega sin barrera del 5 %',
      text:
        'Defiende una circunscripción única con reparto proporcional sin la barrera electoral del 5 % en el Parlamento de Galicia, subvenciones por voto sin exigir escaño y menos trabas para las iniciativas legislativas populares.',
      measureNumbers: [80, 81, 82, 83],
    },
  ],
  'vox': [
    {
      title: 'Cuatro derogaciones explícitas',
      text:
        'Pide derogar las leyes lingüísticas aprobadas por el PP, la normativa que margina el español en las aulas, las leyes gallegas de igualdad y LGTBI, y la Ley de Bienestar Animal junto a la paralización de la Ley del Clima.',
      measureNumbers: [21, 26, 31, 46],
    },
    {
      title: 'Libre elección de lengua y cheque escolar',
      text:
        'Dedica diez de sus sesenta medidas a lengua, cultura y patrimonio: propone acabar con los requisitos de gallego en la función pública y en las ayudas, y crear un cheque escolar para elegir centro.',
      measureNumbers: [24, 33, 34, 35],
    },
    {
      title: 'Sector primario, monte y despoblación',
      text:
        'Otras diez medidas se centran en el campo, el mar y el interior gallego: rebaja de impuestos al gasóleo agrícola y marino, plan de gestión del lobo y el jabalí, limpieza forestal contra incendios y servicios frente al desequilibrio con el eje atlántico.',
      measureNumbers: [6, 9, 44, 49],
    },
    {
      title: 'Cinco medidas con aplicación inmediata',
      text:
        'Fija ejecución inmediata para bajar impuestos y frenar la marcha de empresas a Portugal, garantizar la enseñanza en español, desalojar viviendas ocupadas y exigir la expulsión de inmigrantes irregulares y la devolución de menores no acompañados.',
      measureNumbers: [11, 21, 52, 54, 55],
    },
  ],
  psoe: [
    {
      title: 'Campo, escuela y servicios sociales',
      text: 'De sus 212 medidas, 33 tratan de educación, 31 del campo y el mar y 26 de políticas sociales.',
      measureNumbers: [47, 105, 120],
    },
    {
      title: 'Plazos inmediatos en sanidad y violencia',
      text: 'Anuncia de forma inmediata un plan contra las esperas y centros de crisis de 24 horas en las cuatro provincias.',
      measureNumbers: [71, 124],
    },
    {
      title: 'Renovables con participación pública',
      text: 'Plantea una sociedad 100 % pública que gestione las energías renovables de Galicia.',
      measureNumbers: [35],
    },
    {
      title: 'Alquiler y vivienda joven',
      text: 'Busca que la juventud no dedique más del 30 % del sueldo a pagar su casa.',
      measureNumbers: [160],
    },
  ],
  bng: [
    {
      title: 'Autodeterminación y más autogobierno',
      text: 'El primer eje pide reconocer el derecho de autodeterminación de Galicia.',
      measureNumbers: [9],
    },
    {
      title: 'El bienestar social, el eje mayor',
      text: 'El eje 4 reúne 217 de las 645 propuestas.',
      measureNumbers: [109, 137, 222],
    },
    {
      title: 'Porcentajes de gasto',
      text: 'Plantea un 25 % del gasto sanitario para la atención primaria y llegar al 7 % del PIB en educación.',
      measureNumbers: [109, 137, 185],
    },
  ],
};
