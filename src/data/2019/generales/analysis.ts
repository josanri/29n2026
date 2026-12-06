import type { KeyFinding } from '@/lib/election-data';

/** Key findings of the programs of the 28 de abril de 2019, by program id. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  erc: [
    {
      title: 'Una gran mayoría de propuestas construye la República',
      text:
        'El bloque «República és llibertat» reúne 463 de las 490 propuestas. Los apartados más amplios son prosperidad y trabajo, con 168 propuestas, y cultura, lengua y diversidad, con 68.',
      measureNumbers: [28, 203, 371, 423, 463],
    },
    {
      title: 'El trabajo digno ocupa el núcleo económico',
      text:
        'La sección «Construïm una República emprenedora i amb treball digne» contiene 168 propuestas, desde empresas y fiscalidad hasta salarios, relaciones laborales y formación universitaria.',
      measureNumbers: [203, 210, 250, 300, 370],
    },
    {
      title: 'La propuesta combina democracia y soberanía',
      text:
        'Las propuestas sobre República catalana, derechos, represión, autodeterminación y reforma institucional aparecen desde las primeras medidas y ocupan tanto el bloque estratégico como el parlamentario.',
      measureNumbers: [1, 11, 28, 57, 117],
    },
    {
      title: 'La desigualdad y la sostenibilidad tienen apartados propios',
      text:
        'ERC dedica 50 propuestas a bienestar y pensiones, 52 a sostenibilidad y territorio y 36 a feminismo y emancipación. También reserva 60 propuestas a derechos y libertades.',
      measureNumbers: [153, 371, 423, 117, 57],
    },
  ],
  eb: [
    {
      title: 'Un programa de artículo único para dejar escaños vacíos',
      text:
        'La única propuesta es no adquirir la condición plena de diputado, no percibir sueldo, dietas ni complementos y no solicitar ni aceptar subvenciones públicas.',
      measureNumbers: [1],
    },
    {
      title: 'Dirigido a quien quiere votar y no se ve representado',
      text:
        'El programa quiere hacer eficaz, con escaños vacíos, la voluntad de los electores que, deseando participar, no se encuentran representados por ninguna de las candidaturas.',
      measureNumbers: [1],
    },
  ],
  pacma: [
    {
      title: 'Los animales están en casi todo el programa',
      text:
        'El primer compromiso, el de los animales, reúne 42 de las 119 propuestas, y la palabra «animal» aparece en 71. Pide el sacrificio cero, abolir los festejos con animales, oponerse a la caza y un sistema público de sanidad para los animales.',
      measureNumbers: [1, 3, 7, 8, 38],
    },
    {
      title: 'Muchas prohibiciones desde el título',
      text:
        'Doce títulos anuncian una prohibición: entre otras, la compraventa de animales de compañía, la pesca deportiva, el foie gras, los sacrificios halal y kosher y el fracking.',
      measureNumbers: [1, 11, 33, 34, 51],
    },
    {
      title: 'Tres derogaciones en el título',
      text:
        'Propone derogar las normas sobre animales potencialmente peligrosos, los acuerdos con la Santa Sede y otras religiones, y la Ley de Seguridad Ciudadana de 2015.',
      measureNumbers: [37, 111, 112],
    },
    {
      title: 'El clima, con fechas',
      text:
        'Quiere un sistema eléctrico 100 % renovable en menos de una década y reducir al menos a la mitad las emisiones del transporte en 2030. Pide también reducir el consumo de alimentos de origen animal y frenar las macrogranjas.',
      measureNumbers: [45, 49, 55, 60],
    },
    {
      title: 'El bloque más largo habla de las personas',
      text:
        'El compromiso con la justicia social suma 52 propuestas, más que el de los animales: planes contra los desahucios, sanidad sin copago, eutanasia, una nueva ley electoral y el blindaje constitucional de las pensiones.',
      measureNumbers: [70, 78, 97, 106, 110],
    },
  ],
  vox: [
    {
      title: 'Los impuestos, el bloque más largo',
      text:
        'El nuevo sistema impositivo reúne 16 de las 100 medidas: un tipo único del 22 % en el IRPF hasta 60.000 euros, Sociedades al 22 % y después al 12,5 %, IVA del 4 % en productos infantiles y geriátricos y la supresión de Patrimonio y Sucesiones.',
      measureNumbers: [39, 40, 41, 46, 48],
    },
    {
      title: 'Un Estado unitario',
      text:
        'Abre con la suspensión de la autonomía catalana y quiere un solo gobierno y un solo parlamento para toda España, suprimir las policías autonómicas y acabar con el Concierto vasco y el Convenio navarro.',
      measureNumbers: [1, 5, 6, 10],
    },
    {
      title: 'Inmigración: deportar y cerrar',
      text:
        'Pide deportar a los inmigrantes ilegales y a los legales que delincan, impedir de por vida que quien entró ilegalmente se regularice, levantar un muro en Ceuta y Melilla y retirar la sanidad gratuita a los inmigrantes ilegales.',
      measureNumbers: [14, 15, 17, 26, 59],
    },
    {
      title: 'Suprimir y derogar',
      text:
        'Dos medidas derogan leyes concretas: la de Memoria Histórica y las basadas en la «perspectiva de género». Otras suprimen el arraigo, las cuotas en las listas, el Impuesto de Sucesiones o el Jurado.',
      measureNumbers: [9, 12, 19, 46, 70, 95],
    },
    {
      title: 'Familia y natalidad',
      text:
        'Propone un Ministerio de Familia, una prestación de al menos 100 euros al mes por hijo, un permiso de maternidad de 180 días, la prohibición de los vientres de alquiler y el PIN parental en la escuela.',
      measureNumbers: [63, 71, 73, 78, 80],
    },
  ],
  'p-lib': [
    {
      title: 'Ochenta propuestas con un calendario de cuatro fases',
      text:
        'Las 80 propuestas tienen una acción de aplicación inmediata; 73 continúan en la primera legislatura, 38 en las dos o tres siguientes y 11 llegan al largo plazo.',
      measureNumbers: [7, 19, 20],
    },
    {
      title: 'Impuestos a la baja hasta eliminar el IRPF y Sociedades',
      text:
        'Pide abolir de inmediato Sucesiones y Donaciones y Patrimonio, un tipo único del 10 % en el IRPF y en Sociedades en la primera legislatura, el 5 % en la segunda y eliminar ambos en la tercera. El IVA vuelve de inmediato al 15 %, baja al 10 % en la primera legislatura y busca el 5 % después.',
      measureNumbers: [48, 49, 50, 52, 53],
    },
    {
      title: 'De los servicios públicos a la sociedad civil',
      text:
        'Plantea cheque escolar y sanitario, privatizar escuelas y servicios en favor de pymes y cooperativas, pasar las pensiones a capitalización individual y cubrir el desempleo con la «mochila austriaca».',
      measureNumbers: [7, 19, 20, 21],
    },
    {
      title: 'Legalizar la eutanasia, las drogas y la prostitución',
      text:
        'El primer bloque, «Libertades personales», es el más largo, con 18 propuestas. Pide legalizar la eutanasia, la maternidad subrogada, el cannabis y la prostitución, y flexibilizar la tenencia de armas.',
      measureNumbers: [2, 4, 10, 11, 18],
    },
    {
      title: 'Sin salario mínimo y sin banca central',
      text:
        'Propone abolir el Salario Mínimo Interprofesional, el patrón oro para el euro, banca libre, reconocer las cibermonedas y anunciar la abolición de la banca central en diez años.',
      measureNumbers: [60, 61, 62, 73],
    },
  ],
  jxcat: [
    {
      title: 'El empleo, el apartado con más propuestas',
      text:
        'El apartado de ocupación tiene 75 de las 669 propuestas, y le sigue el de transporte y comunicaciones, con 70. Fija como objetivos un paro del 7 % y la mitad de temporalidad, pide un salario mínimo catalán y quiere el 1 % del PIB para políticas activas gestionadas por la Generalitat.',
      measureNumbers: [225, 226, 232, 240],
    },
    {
      title: 'La Generalitat, en 84 propuestas',
      text:
        'De las 669 propuestas, 84 nombran la Generalitat. Muchas piden para ella dinero o gestión: el coste completo de las prestaciones delegadas, las políticas activas de empleo o la inversión que el Estado no haga.',
      measureNumbers: [7, 40, 240, 307],
    },
    {
      title: 'Deudas e inversiones mientras se paguen impuestos al Estado',
      text:
        'Reclama el pago inmediato de 759 M€ y otros 3.052 M€ por la disposición adicional 3.ª del Estatuto, una inversión según el peso del PIB catalán (19 %) y, mientras tanto, el 20 % del presupuesto del ICEX para ACCIÓ.',
      measureNumbers: [210, 211, 212, 307, 421],
    },
    {
      title: 'Rodalies y autopistas, entre las reclamaciones de transporte',
      text:
        'Pide ejecutar en un máximo de tres años las inversiones previstas del Plan de Rodalies 2008-2015, cumplir el traspaso del servicio, traspasar las autopistas estatales de peaje y que la inversión del Estado se sitúe entre el 16 % y el 19 %.',
      measureNumbers: [449, 450, 455, 483],
    },
    {
      title: 'Derogaciones: de la LOMCE a la prisión permanente revisable',
      text:
        'Entre las normas que quiere derogar están la LOMCE, la LRSAL, la reforma de la Ley del Tribunal Constitucional, la prisión permanente revisable y la «ley mordaza».',
      measureNumbers: [134, 543, 551, 565, 580],
    },
    {
      title: 'Autodeterminación en pocas propuestas; la República, en ninguna',
      text:
        'La presentación habla de construir la República catalana, pero ninguna de las 669 propuestas usa la palabra «República». La autodeterminación aparece en tres: una pregunta a los catalanes y dos sobre la Unión Europea.',
      measureNumbers: [539, 599, 602],
    },
  ],
  'eaj-pnv': [
    {
      title: 'Energía y medio ambiente, el capítulo con más propuestas',
      text:
        'El capítulo de energía y medio ambiente tiene 27 propuestas, más que derechos y libertades, con 24. Apoya los objetivos europeos para 2030, el autoconsumo, el cierre paulatino de las centrales de carbón y nucleares y el gas como transición hasta 2050.',
      measureNumbers: [42, 50, 53, 54],
    },
    {
      title: 'Transferencias: prisiones, Seguridad Social, sanidad y aeropuertos',
      text:
        'Reclama la gestión de las prisiones, la del régimen económico de la Seguridad Social, las competencias sanitarias pendientes y los tres aeropuertos de la Comunidad Autónoma de Euskadi.',
      measureNumbers: [5, 28, 32, 121],
    },
    {
      title: 'Pensiones según el IPC y cambios en el Factor de Sostenibilidad',
      text:
        'Propone vincular las pensiones al IPC de forma definitiva, derogar los efectos indeseados de la Ley 23/2013, limitar con un tope del 3 % el uso del Fondo de Reserva y actuar contra la brecha de género.',
      measureNumbers: [33, 34, 35, 36],
    },
    {
      title: 'Eutanasia, memoria y fin de la prisión permanente revisable',
      text:
        'Pide una ley integral que despenalice la ayuda médica a morir y la eutanasia, aplicar del todo la Ley de Memoria Histórica, reformar el «rechazo en frontera» y derogar la prisión permanente revisable.',
      measureNumbers: [12, 13, 18, 21],
    },
    {
      title: 'Secretos oficiales, lobbies, aforamientos y corrupción',
      text:
        'En ética propone una nueva Ley de Secretos Oficiales, regular los lobbies, derogar la llamada «Ley Berlusconi» y suprimir los aforamientos y la inviolabilidad del Rey en actos no institucionales.',
      measureNumbers: [128, 130, 131, 132],
    },
  ],
};
