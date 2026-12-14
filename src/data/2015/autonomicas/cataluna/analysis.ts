import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the Cataluña regional election of 27 de septiembre de 2015. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  jxsi: [
    {
      title: 'Hoja de ruta en dos fases hacia la independencia',
      text:
        'El bloque inicial plantea una primera fase con declaración de inicio del proceso, estructuras de Estado y ley de transitoriedad jurídica, seguida de elecciones constituyentes y referéndum constitucional.',
      measureNumbers: [1, 2, 3, 93],
    },
    {
      title: 'Estructuras de Estado: hacienda propia, pensiones y acción exterior',
      text:
        'Dedica cuatro bloques (166 de las 546 propuestas) a diseñar la hacienda propia, garantizar las pensiones, desplegar el Departament d’Afers Exteriors y pedir la continuidad en la Unión Europea y la eurozona.',
      measureNumbers: [5, 36, 130, 136],
    },
    {
      title: 'La economía concentra el 37 % del programa',
      text:
        'El bloque «Una economia al servei de les persones» reúne 202 de las 546 propuestas, incluido un pacto nacional para lograr una producción energética 100 % renovable en 2050.',
      measureNumbers: [246, 434],
    },
    {
      title: 'Inversión social al 30 % del PIB y reforma horaria en 2016',
      text:
        'Propone elevar progresivamente la inversión en políticas socials hasta el 30 % del PIB, ampliar las escuelas infantiles de 0 a 3 años y activar la reforma horaria en 2016 desde el Parlament.',
      measureNumbers: [171, 225, 543],
    },
  ],
  pacma: [
    {
      title: 'Defensa de los animales como primer bloque (23 % del programa)',
      text:
        'El primer capítulo reúne 78 de las 339 propuestas: sacrificio cero efectivo con esterilización obligatoria, recogida de animales las 24 horas y cese inmediato de la cría en cautividad.',
      measureNumbers: [1, 20, 38, 61],
    },
    {
      title: 'Recorte del 90 % en dietas y pagos públicos a 30 días',
      text:
        'En economía y empleo (61 propuestas) plantea recortar un 90 % el gasto en dietas y vehículos oficiales, fijar en 30 días el pago de las administraciones a pymes y deducciones del 40 % del IRPF agrario.',
      measureNumbers: [107, 108, 125, 138],
    },
    {
      title: 'Expropiación de viviendas vacías de bancos y fin del copago sanitario',
      text:
        'Propone expropiar a los dieciocho meses los inmuebles vacíos en manos de bancos, suprimir cualquier forma de copago en sanidad y ampliar el permiso de maternidad y paternidad hasta dos años.',
      measureNumbers: [140, 166, 171],
    },
    {
      title: 'Rehabilitación energética y duplicar la prevención de incendios',
      text:
        'En medio ambiente plantea duplicar el presupuesto dedicado a prevención de incendios frente a la extinción y rehabilitar edificios para reducir al menos el 70 % de su consumo energético.',
      measureNumbers: [321, 337],
    },
  ],
};
