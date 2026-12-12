import type { KeyFinding } from '@/lib/election-data';

/** Key findings of the programs of the 20 de noviembre de 2011, by program id. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'bng': [
    {
      title: 'Sectores productivos gallegos, reforma fiscal y salida social a la crisis',
      text:
        'El bloque de sectores productivos (crédito, energía, naval, agro, pesca e infraestructuras) lidera el programa con 56 de las 203 medidas, seguido por políticas sociales (27) y finanzas públicas (26), junto con 150 millones mínimos para aliviar el endeudamiento agrario.',
      measureNumbers: [1, 2, 94, 100],
    },
    {
      title: 'IRPF al 50 % desde 100.000 euros, Sociedades al 35 % y vuelta al IVA del 16 %',
      text:
        'Propone crear un tramo del 50 % en el IRPF para rentas superiores a 100.000 euros, elevar al 35 % el Impuesto de Sociedades a grandes beneficios y revertir la subida del IVA al 16 % general y 7 % reducido.',
      measureNumbers: [3, 6, 7],
    },
    {
      title: 'Jubilación a los 65 años, despido de 45 días y equiparación social con la UE',
      text:
        'Defiende recuperar la edad de jubilación a los 65 años con 15 años de cómputo, restablecer los 45 días por año de indemnización por despido improcedente y equiparar en cuatro años el gasto en protección social con la media europea.',
      measureNumbers: [28, 41, 53, 152],
    },
    {
      title: 'Caducidad de ENCE en 2018, 1,5 % del PIB a universidades y derogación de la Ley Sinde',
      text:
        'Exige mantener la caducidad en 2018 de la concesión de ENCE-ELNOSA en la ría de Pontevedra, elevar la financiación universitaria al 1,5 % del PIB, derogar el cierre gubernativo de webs de la Ley Sinde y cerrar de inmediato Guantánamo.',
      measureNumbers: [129, 151, 158, 203],
    },
  ],
  pacma: [
    {
      title: 'Los animales, en cuatro de cada cinco propuestas',
      text:
        '52 de las 65 propuestas nombran a los animales, repartidas en once áreas: también en las de ciencia, fomento, trabajo o política exterior.',
      measureNumbers: [1, 25, 52, 57],
    },
    {
      title: 'Prohibir espectáculos, caza, zoológicos y peletería',
      text:
        'Diez títulos empiezan por prohibir. Pide el fin de la tauromaquia, de los circos con animales, de la caza y la pesca, de los zoológicos y acuarios, de las granjas peleteras y de la experimentación animal.',
      measureNumbers: [11, 12, 13, 14, 32, 57],
    },
    {
      title: 'Penas más duras por el maltrato animal',
      text:
        'Quiere que la pena mínima por maltrato sea de tres años de cárcel, una Fiscalía contra la violencia sobre los animales y un registro europeo de personas inhabilitadas para tenerlos. También pide endurecer las penas a los pirómanos.',
      measureNumbers: [25, 37, 40, 41],
    },
    {
      title: 'Una democracia más participativa',
      text:
        'Propone un Defensor de los Animales, una ley electoral sin barrera, bajar de 500.000 a 100.000 las firmas de una iniciativa legislativa popular y votar ciertas decisiones por internet.',
      measureNumbers: [17, 19, 20, 22],
    },
    {
      title: 'Escuela pública, cooperación y vivienda',
      text:
        'El programa no trata solo de animales: pide un máximo de 20 alumnos por aula, el 0,7 % del PIB para la Ayuda Oficial al Desarrollo, un impuesto a las transacciones financieras, más vivienda protegida y mantener la ayuda de 400 euros a desempleados.',
      measureNumbers: [10, 28, 49, 51],
    },
    {
      title: 'Dos derogaciones',
      text:
        'Pide derogar la legislación sobre perros potencialmente peligrosos y la Ley del Patrimonio Natural y la Biodiversidad, junto con el rechazo al Catálogo de Especies Invasoras.',
      measureNumbers: [39, 62],
    },
  ],
  upyd: [
    {
      title: 'La economía, un tercio del programa',
      text:
        '«Economía» tiene 137 de las 424 propuestas. Pide recortar 42.000 millones de euros de gasto superfluo, eliminar el 80 % de los entes autonómicos y municipales, reformar las cajas de ahorro y un plan contra el fraude fiscal.',
      measureNumbers: [31, 40, 57, 68],
    },
    {
      title: 'Competencias de vuelta al Estado',
      text:
        'Plantea cerrar el modelo autonómico por reforma constitucional: justicia, educación, sanidad y medio ambiente serían del Estado, sin Concierto vasco y navarro ni diputaciones, y con fusión de los municipios de menos de 5.000 habitantes.',
      measureNumbers: [8, 15, 16, 53, 266],
    },
    {
      title: 'Otra ley electoral y 400 diputados',
      text:
        'Los dos primeros capítulos piden 400 diputados, 200 de ellos en una circunscripción nacional, listas desbloqueadas, un Senado territorial y un referéndum a petición de 500.000 ciudadanos.',
      measureNumbers: [2, 4, 5, 18, 28],
    },
    {
      title: 'Contrato indefinido con indemnización creciente',
      text:
        'La reforma laboral suprime los contratos temporales salvo para sustituciones, hace crecer la indemnización con la antigüedad y permite conservar la acumulada al cambiar de empleo.',
      measureNumbers: [90, 91, 93],
    },
    {
      title: 'Corrupción y transparencia',
      text:
        'Pide que los imputados por delitos contra la Administración no puedan ser candidatos, responsabilidad penal para partidos y sindicatos, acceso a la información pública y que solo el Tribunal de Cuentas controle su financiación.',
      measureNumbers: [320, 323, 327, 332],
    },
    {
      title: 'Violencia de género y custodia compartida',
      text:
        'Quiere sustituir la ley de violencia de género por otra que proteja a todos los miembros de la familia, suprimir los juzgados especializados como tales y hacer de la custodia compartida la opción preferente.',
      measureNumbers: [251, 252, 302],
    },
  ],
  psoe: [
    {
      title: 'Cuatro bloques y 794 medidas frente a la crisis y por el empleo',
      text:
        'Una economía sana y competitiva (271 medidas), La igualdad del siglo XXI (244) y Democracia (173) concentran un programa de cuatro partes y 794 medidas. En la taxonomía común lideran Productividad e innovación (120), Empleo y emprendimiento (101), Pensiones y cohesión social (90) y Educación (70).',
      measureNumbers: [1, 22, 794],
    },
    {
      title: 'Impuesto a grandes fortunas, tasa financiera y austeridad',
      text:
        'Propone crear un impuesto sobre las grandes fortunas en sustitución del Impuesto de Patrimonio, impulsar una tasa europea a las transacciones financieras e intensificar la lucha contra el fraude fiscal.',
      measureNumbers: [22, 724],
    },
    {
      title: 'Dación en pago pactada, alquiler y escolarización 0-3',
      text:
        'Plantea incentivar la dación en pago pactada frente a los embargos hipotecarios, reforzar el alquiler y la rehabilitación, ampliar las becas y lanzar un programa de acompañamiento en 800 centros escolares.',
      measureNumbers: [198, 231, 399],
    },
    {
      title: 'Aconfesionalidad del Estado, desarme y ayuda al desarrollo',
      text:
        'Compromete suprimir privilegios registrales en la legislación hipotecaria para profundizar en la aconfesionalidad del Estado, mantener el compromiso del 0,7 % en cooperación y continuar las iniciativas de desarme.',
      measureNumbers: [665, 754, 794],
    },
  ],
  pp: [
    {
      title: 'Seis bloques y 844 medidas frente a la crisis económica',
      text:
        '«Lo que España necesita» organiza 42 secciones encabezadas por Estabilidad y reformas para el empleo (258 medidas), Comprometidos con el bienestar (180) y La administración, motor del cambio (106).',
      measureNumbers: [1, 3, 18, 20],
    },
    {
      title: 'Cuentas públicas en orden, reforma laboral y apoyo a emprendedores',
      text:
        'Prioriza la estabilidad presupuestaria en el euro, la reactivación del crédito, una reforma laboral flexible, el impulso a autónomos y pymes y una reforma fiscal para el crecimiento.',
      measureNumbers: [4, 5, 21, 26],
    },
    {
      title: 'Educación, austeridad administrativa y política europea',
      text:
        'Plantea reformas en educación y formación profesional (93 medidas), transparencia y austeridad en las Administraciones, regeneración institucional y protagonismo en la Unión Europea (80 medidas).',
      measureNumbers: [8, 15, 28, 45],
    },
  ],
  iu: [
    {
      title: 'Nueve ejes y 815 propuestas en la Convocatoria Social de 2011',
      text:
        'Servicios públicos y Estado del bienestar (230 propuestas) y Propuestas económicas para salir de la crisis (159) encabezan un programa liderado por Educación (134), Democracia (116) y Fiscalidad (108).',
      measureNumbers: [1, 4, 7, 8],
    },
    {
      title: 'Reforma fiscal, empleo público, feminismo y servicios públicos',
      text:
        'Propone situar el empleo por encima del déficit, combatir la economía sumergida, ampliar impuestos progresivos, proteger sanidad y educación públicas y blindar derechos feministas.',
      measureNumbers: [9, 30, 78, 144],
    },
  ],
};
