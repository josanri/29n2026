import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the Aragon regional election of 28 May 2023. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'psoe': [
    {
      title: 'Edición oficial en Lectura Fácil centrada en el Estado de Bienestar',
      text:
        'El documento resume las propuestas del PSOE Aragón 2023-2027 en formato de Lectura Fácil: Servicios Sociales (19 bloques), Pacto por el Crecimiento (15), Educación (9) y Sanidad (9) concentran más de la mitad de las 99 propuestas.',
      measureNumbers: [15, 22, 57, 62],
    },
    {
      title: 'Más de 20.000 pisos de alquiler social en 20 años y ayudas para menores de 40',
      text:
        'Propone construir más de 20.000 pisos de alquiler social en terreno público en un horizonte de 20 años, financiar parte de la vivienda a menores de 40 años y rehabilitar edificios para reducir su consumo energético.',
      measureNumbers: [24, 25, 26, 27],
    },
    {
      title: 'Centro Aragonés de Talento en Zaragoza y escuelas infantiles de 0 a 3 años',
      text:
        'Plantea crear el Centro Aragonés de Talento (CAT) para impulsar ciencia, investigación y empresas, combatir la subcontratación laboral y extender las escuelas infantiles de 0 a 3 años en pueblos y ciudades.',
      measureNumbers: [15, 22, 57],
    },
    {
      title: 'Urgencias 24 horas todo el año, transporte eléctrico y digitalización rural',
      text:
        'Compromete un servicio de urgencias y emergencias 24 horas todos los días del año, mejorar el transporte público eléctrico, apoyar a agricultores y ganaderos y llevar la sociedad digital a municipios envejecidos y dispersos.',
      measureNumbers: [28, 29, 62, 85],
    },
  ],
  'cha': [
    {
      title: 'Feminismos, medio ambiente, sanidad y educación dominan las 1.173 medidas',
      text:
        'Es el programa más extenso de la convocatoria aragonesa de 2023: Feminismos y diversidades (137 medidas), Sostenibilidad medioambiental (99), Sanidad (95), Educación (65) y Políticas Sociales (65) concentran casi cuatro de cada diez propuestas.',
      measureNumbers: [128, 163, 459, 825],
    },
    {
      title: 'Máximo autogobierno, financiación bilateral y sufragio desde los 16 años',
      text:
        'Reivindica completar el techo competencial del Estatuto de Autonomía, exigir el acuerdo bilateral de financiación Aragón-Estado, crear una policía autonómica propia y ampliar el derecho de sufragio activo y pasivo a los mayores de 16 años.',
      measureNumbers: [5, 7, 33, 58],
    },
    {
      title: '18 horas lectivas en secundaria, cribado desde los 45 años y freno a macroproyectos de más de 20 MW',
      text:
        'Propone recuperar las 18 horas lectivas en secundaria y 23 en maestros, adelantar a los 45 años el cribado de cáncer de mama y frenar macroproyectos eólicos y fotovoltaicos de más de 20 MW concebidos como producto financiero en favor del autoconsumo.',
      measureNumbers: [128, 163, 389],
    },
    {
      title: 'Dos derogaciones explícitas: Pacto de Estabilidad y Concordatos con la Iglesia',
      text:
        'Plantea reformar el artículo 135 de la Constitución con la derogación del Pacto de Estabilidad y proponer la derogación inmediata de los Concordatos con la Iglesia Católica para garantizar la laicidad institucional.',
      measureNumbers: [805, 1139],
    },
  ],
  'teruel-existe': [
    {
      title: 'Pacto Aragonés de Salud, Atención Primaria al 25 % y empresa pública Transporte Salud',
      text:
        'Abre con 33 medidas sanitarias: elevar la Atención Primaria al 18 % en tres años y al 25 % como objetivo final, crear la empresa pública Transporte Salud con urgencias 24 horas los 365 días y reforzar los consultorios rurales y las plazas de difícil cobertura.',
      measureNumbers: [1, 6, 7, 11],
    },
    {
      title: 'FITE a 100 millones anuales y Departamento de Repoblación con Mecanismo Rural de Garantía',
      text:
        'Propone aumentar en 40 millones al año el Fondo de Inversiones de Teruel hasta alcanzar 100 millones de euros, crear una consejería específica de Repoblación, Desarrollo Rural y Digitalización y aplicar un Mecanismo Rural de Garantía en toda norma autonómica.',
      measureNumbers: [68, 90, 91, 92],
    },
    {
      title: 'Servicios sociales, sector primario y consolidación docente en zonas rurales',
      text:
        'Los bloques de servicios sociales e igualdad (53 medidas), sanidad (33) y sector primario (28) concentran un tercio del programa, junto con la consolidación de plaza en cinco años para docentes rurales y la ampliación del campus de Teruel.',
      measureNumbers: [48, 56, 175, 223],
    },
    {
      title: 'Democratización energética, prevención forestal todo el año y vivienda rural pública',
      text:
        'Defiende autoconsumo y renovables ordenadas sin macropoyectos lesivos, cuadrillas forestales activas los doce meses del año, mejora del corredor ferroviario y carreteras de Teruel y creación de una categoría específica de vivienda rural pública en alquiler.',
      measureNumbers: [108, 128, 293, 314],
    },
  ],
  pp: [
    {
      title: 'Sistema social, sanidad y educación suman más de un tercio del programa',
      text: 'El bloque «Aragón y un sistema social solidario» es el más extenso, con 138 de las 1.068 medidas (12,9 %), seguido de sanidad (122; 11,4 %) y educación (120; 11,2 %). Entre los tres reúnen 380 medidas, el 35,6 % del total.',
      measureNumbers: [94, 181, 241, 309],
    },
    {
      title: 'Rebajas fiscales en IRPF, Sucesiones, Patrimonio, ITP y AJD',
      text: 'Aunque el bloque fiscal reúne 29 medidas (2,7 %), concentra buena parte de las cifras del programa: rebaja de medio punto en los cinco primeros tramos del IRPF, bonificación del 99 % en Sucesiones y Donaciones entre familiares directos, mínimo exento de 700.000 euros en Patrimonio (800.000 para discapacidad), ITP al 6 % y AJD al 0,75 % (0,1 % reducido).',
      measureNumbers: [489, 493, 494, 499, 500, 503],
    },
    {
      title: 'Sanidad con topes de espera y 25 % para Atención Primaria',
      text: 'Fija como compromiso que el gasto en Atención Primaria alcance el 25 % del presupuesto de Sanidad y marca plazos máximos de espera: 72 horas en Atención Primaria, 45 días para primeras consultas con el especialista, 30 días para pruebas diagnósticas y para prioridad 1 hospitalaria, y 90 días para prioridad 2. En los cien primeros días propone cambiar el pliego del transporte sanitario urgente.',
      measureNumbers: [94, 101, 117, 118, 137],
    },
    {
      title: 'Una «Agenda Aragón» de 27 reivindicaciones ante el Gobierno de España',
      text: 'El programa abre con un bloque específico dirigido a la Administración General del Estado («gobierne quien gobierne»): desarrollo pleno del Estatuto, nueva financiación autonómica que pondere dispersión y envejecimiento, corredores ferroviarios y carreteras, obras hidráulicas, ayudas al funcionamiento del 20 % en Teruel y candidatura olímpica de invierno de 2034.',
      measureNumbers: [1, 3, 7, 8, 9, 27],
    },
    {
      title: 'Despoblación, cheque bebé y ciencia al 3 % del PIB',
      text: 'Propone impulsar de forma inmediata un Pacto contra la Despoblación y crear una Consejería de Medio Rural y Lucha contra la Despoblación. En natalidad plantea un cheque bebé de 1.500 euros por nacimiento y en innovación fija el objetivo de llevar el presupuesto de ciencia y tecnología hasta el 3 % del PIB.',
      measureNumbers: [241, 640, 714, 715],
    },
    {
      title: 'Dos derogaciones explícitas: LOMLOE y Ley de Bienestar Animal',
      text: 'El programa pide de forma expresa la derogación de los artículos de la LOMLOE que considera un retroceso para la libertad educativa y de la Ley de Bienestar Animal, que propone sustituir por programas retribuidos en las explotaciones.',
      measureNumbers: [290, 827],
    },
  ],
};
