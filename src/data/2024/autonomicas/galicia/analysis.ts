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
  'pp': [
    {
      title: 'Duplicar el parque de vivienda pública hasta 8.000 viviendas en 2028',
      text:
        'Propone duplicar el parque autonómico hasta 8.000 viviendas de promoción pública en 2028, renovar el pacto social por la vivienda, crear una plataforma de suelo residencial para vivienda protegida y ayudar a los concellos a crear sus parques públicos de vivienda.',
      measureNumbers: [23, 26, 27, 28, 30],
    },
    {
      title: 'Consolidar las rebajas de IRPF y sucesiones',
      text:
        'Promete consolidar las rebajas del IRPF y del impuesto de sucesiones, para que más del 99,9 % de los gallegos sigan sin pagar por la herencia de un familiar directo, y mantener la exención del impuesto de transmisiones para jóvenes, familias numerosas y otros colectivos que compren su vivienda habitual en zonas poco pobladas.',
      measureNumbers: [216, 217],
    },
    {
      title: 'Primera ley de infancia y gratuidad de las escuelas infantiles',
      text:
        'Anuncia la primera ley de infancia de Galicia y garantiza la gratuidad de las escuelas infantiles, en la que Galicia fue pionera. El capítulo de familia reúne las propuestas sobre natalidad y conciliación.',
      measureNumbers: [1, 3],
    },
    {
      title: 'Universidad: matrícula gratuita y el 1 % del PIB',
      text:
        'Propone la gratuidad de la primera matrícula universitaria por materia para el alumnado gallego, destinar el 1 % del PIB gallego a recursos públicos para las universidades del sistema universitario gallego y una nueva ley de universidades de Galicia.',
      measureNumbers: [58, 59, 60],
    },
    {
      title: 'Lo que pide al Gobierno de España',
      text:
        'El último capítulo lista las demandas al Estado: modificar la ley estatal de vivienda por invadir competencias autonómicas, endurecer las penas por ocupación de una vivienda, suprimir la tasa de reposición en el empleo público y rebajar el IVA de los productos del mar y cárnicos o compensar a Galicia.',
      measureNumbers: [758, 754, 767, 789],
    },
  ],
  'sumar': [
    {
      title: 'Triplicar el parque público de vivienda',
      text:
        'El programa «Emerxencia Vivenda» parte de 3.788 viviendas públicas frente a una demanda de 18.000 y propone triplicar el parque en la primera legislatura. Añade un banco de suelo urbano, el alquiler social y límites a las viviendas de uso turístico.',
      measureNumbers: [270, 271, 281],
    },
    {
      title: 'Consellería de Igualdad y lucha contra la brecha salarial',
      text:
        'Propone crear una Consellería de Igualdad, una nueva ley gallega de salud sexual y reproductiva que derogue la Ley 5/2010 y garantice el derecho al aborto en la sanidad pública, y medidas contra la brecha salarial.',
      measureNumbers: [2, 9, 10, 11],
    },
    {
      title: 'Plan de rescate de la atención primaria',
      text:
        'Plantea un plan de rescate de la atención primaria y atención en menos de 48 horas, con solo 24 horas para las urgencias.',
      measureNumbers: [61, 62],
    },
    {
      title: 'Cultura al 2 % del presupuesto en 2028',
      text:
        'Quiere subir de forma gradual el presupuesto de la Consellaría de Cultura desde el 0,9 % actual hasta el 2 % en 2028, y crear un Fondo Cultural Galego junto con una ley del mecenazgo.',
      measureNumbers: [88, 89],
    },
    {
      title: 'Más capacidad fiscal y fiscalidad verde',
      text:
        'Pide más capacidad fiscal y más autofinanciación para la Xunta, y crear una fiscalidad verde que grave la contaminación atmosférica, las emisiones de gases de efecto invernadero, el uso de energías no renovables y la generación de residuos.',
      measureNumbers: [352, 356],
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
