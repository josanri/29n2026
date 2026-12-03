import type { KeyFinding } from '@/lib/election-data';

/** Key findings of the programs of the 20 de noviembre de 2011, by program id. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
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
};
