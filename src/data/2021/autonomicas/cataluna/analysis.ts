import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the Cataluña regional election of 14 de febrero de 2021. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'psc': [
    {
      title: 'Un plan de oposición: presentar, impulsar, elaborar',
      text:
        'No es un programa de gobierno sino el plan del Govern Alternatiu. De sus 198 medidas, 62 empiezan por «Presentar» (proposiciones de ley, planes, informes), 27 por «Impulsar» y 25 por «Elaborar»: más de la mitad se formulan como iniciativas que el PSC llevaría al Parlament.',
      measureNumbers: [1, 3, 13, 135, 118],
    },
    {
      title: 'Planes de choque en seis ámbitos',
      text:
        'Pide un plan de choque contra el paro juvenil, uno social contra la pobreza, otros para recuperar la cultura y el tejido deportivo, y uno de accesibilidad de trámites de la administración. También denuncia el desistimiento de la Generalitat en la prestación de servicios.',
      measureNumbers: [28, 43, 98, 121, 177, 188],
    },
    {
      title: 'Cifras concretas de presupuesto',
      text:
        'Las cinco cifras del plan son de gasto: I+D hasta el 2,3 % del PIB, recuperar el 70 % del presupuesto industrial perdido en diez años, el 25 % del presupuesto de Salud a Atención Primaria, Cultura al 2 % del presupuesto en la legislatura y 200 millones para el Fondo de Cooperación Local.',
      measureNumbers: [14, 19, 80, 97, 190],
    },
    {
      title: 'Federalismo y diálogo, sin hablar de derogaciones',
      text:
        'Propone impulsar una Taula de Diàleg entre partidos catalanes, reactivar los marcos bilaterales Estado-Generalitat y hacer seguimiento de la mesa entre los dos gobiernos. Ninguna medida plantea derogar una ley.',
      measureNumbers: [168, 169, 170, 171],
    },
    {
      title: 'Vivienda: servicio público y seguimiento',
      text:
        'Plantea una proposición de ley para crear el Servei Català de l’Habitatge, un pacto nacional por la vivienda y más parques de vivienda pública, además de informes sobre la reserva del 30 % de vivienda protegida y las ayudas al alquiler de menores de 35 años.',
      measureNumbers: [135, 139, 117, 118, 142],
    },
  ],
  erc: [
    {
      title: 'Economía productiva y Estado del bienestar suman el 57 % del programa',
      text:
        'Los dos primeros bloques reúnen 518 de las 912 propuestas, centradas en la reactivación económica poscovid, los servicios públicos, la igualdad y el sistema de cuidados.',
      measureNumbers: [1, 6, 274],
    },
    {
      title: 'Inversiones 2021-2025: 692,5 M€ en regadíos, 400 M€ en energía y 200 M€ en bioeconomía',
      text:
        'Concreta cuatro programas plurianuales para 2021-2025: 692,5 millones en modernización de regadíos, 400 millones en transición energética, 200 millones en bioeconomía y 65 millones en producción agrícola sostenible.',
      measureNumbers: [45, 50, 51, 55],
    },
    {
      title: 'Tres derogaciones estatales: Ley de Extranjería, reformas laborales y art. 315.3 CP',
      text:
        'Insta al Estado a derogar la Ley de Extranjería, exige la derogación de las reformas laborales del PP y del PSOE y promueve suprimir el artículo 315.3 del Código Penal.',
      measureNumbers: [312, 552, 555],
    },
    {
      title: 'Acción exterior y horizonte del 0,7 % en cooperación para 2030',
      text:
        'Dedica 49 propuestas a la proyección europea e internacional de Cataluña, con el compromiso de incrementar el presupuesto de cooperación hacia el 0,7 % en 2030.',
      measureNumbers: [859, 895],
    },
  ],
};
