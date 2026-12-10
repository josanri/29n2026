import type { KeyFinding } from '@/lib/election-data';

/** Key findings of the programs of the 1 de marzo de 1979, by program id. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  psoe: [
    {
      title: 'Tres bloques, 26 apartados y 315 medidas programáticas',
      text:
        'Bienestar social (Bloque 3) concentra 170 de las 315 medidas, seguido de Economía (78) y Política (67). En la taxonomía común destacan Empleo y emprendimiento (31), Hacienda y política fiscal (28), Sanidad (27), Infraestructuras, transporte y vivienda pública (26) y Campo, mar y mundo rural (23).',
      measureNumbers: [1, 79, 150, 187, 315],
    },
    {
      title: 'Ley contra el paro, subsidio para autónomos y red eléctrica pública',
      text:
        'Plantea aprobar su proposición de ley contra el paro con un subsidio para autónomos y jóvenes en busca del primer empleo, unificar la gestión en el Instituto de Empleo, nacionalizar la red eléctrica de alta tensión y abrir un debate parlamentario sobre la energía nuclear.',
      measureNumbers: [9, 10, 12, 74, 77],
    },
    {
      title: 'Desarrollo constitucional, divorcio, Estatutos y fuerzas de seguridad',
      text:
        'Se compromete a llevar a las Cortes leyes orgánicas de derechos laborales y Estatuto de los Trabajadores, la ley de divorcio, el desarrollo autonómico y una dirección única policial dependiente del Ministerio del Interior.',
      measureNumbers: [85, 91, 99, 103, 125],
    },
    {
      title: 'Servicio Nacional de Salud, planificación familiar y choque escolar en dos años',
      text:
        'Propone crear un Ministerio de Salud Pública y un Servicio Nacional de Salud con centros comarcales y planificación familiar, acabar en dos años con el déficit de plazas en EGB y Bachillerato y equiparar la pensión básica al salario mínimo.',
      measureNumbers: [152, 162, 172, 187, 304],
    },
    {
      title: 'Adhesión a la CEE, Gibraltar y no alineamiento militar',
      text:
        'Defiende negociar la adhesión de España a la Comunidad Económica Europea, rechazar la vinculación a bloques militares y reclamar que la remodelación institucional europea suponga la plena soberanía sobre Gibraltar.',
      measureNumbers: [140, 142, 143],
    },
  ],
  pp: [
    {
      title: 'Programa de Gobierno de Coalición Democrática en 29 secciones',
      text:
        'Reúne 293 medidas centradas en la respuesta a la crisis económica: Productividad e innovación (56), Empleo y emprendimiento (37), Impuestos (26) y Defensa (20) encabezan la taxonomía.',
      measureNumbers: [1, 2, 5, 31],
    },
    {
      title: 'Inversión privada, empleo y lucha contra la inflación',
      text:
        'Fija metas concretas para reactivar la inversión privada, estimular la dinámica empresarial, regular la movilidad laboral y contener la inflación y el gasto público.',
      measureNumbers: [2, 6, 13, 32],
    },
    {
      title: 'Relaciones laborales, agricultura, educación y política exterior',
      text:
        'Propone regular los requisitos mínimos de la huelga, apoyar al sector agrario, ampliar la oferta educativa y de vivienda y reforzar la proyección exterior de España.',
      measureNumbers: [56, 79, 90, 92],
    },
  ],
  pce: [
    {
      title: 'La enseñanza es el apartado más largo',
      text:
        'De los 24 apartados, «Plena escolarización gratuita y democratización de la enseñanza» reúne 16 de las 141 propuestas, más que ningún otro: enseñanza obligatoria y gratuita hasta los 16 años, preescolar para todos los niños de 4 a 6 años, subvenciones a los centros privados que sean gratuitos y acepten el control democrático y, como meta, la Escuela Pública, con la reconversión gradual de los centros privados subvencionados. La enseñanza religiosa queda para los hijos de los padres que la pidan.',
      measureNumbers: [38, 39, 40, 42, 46, 50],
    },
    {
      title: 'Once cifras, con el empleo y la vivienda en cabeza',
      text:
        'El programa pone cantidad a 11 compromisos. Los mayores son 300.000 puestos de trabajo al año con más sector público y 1,5 millones de viviendas dignas en cuatro años. También fija una subida de las pensiones del 25 % en 1979, un 20 % del coste de la Sanidad y la Seguridad Social pagado por el Estado en 1983 y una presión fiscal que sube cerca de un punto al año.',
      measureNumbers: [65, 131, 89, 82, 66],
    },
    {
      title: 'Mercado Común sí, OTAN no',
      text:
        'Pide el ingreso en el Mercado Común dos veces, en el modelo económico y en la política exterior, y se opone al ingreso en la OTAN, con el debate aplazado hasta 1986. La política exterior pide también la autodeterminación del Sáhara con el reconocimiento del Frente Polisario, no reconocer a Israel mientras no cumpla las resoluciones de las Naciones Unidas y recuperar la soberanía sobre Gibraltar.',
      measureNumbers: [76, 135, 134, 137, 138, 139],
    },
    {
      title: 'Divorcio, aborto y un nuevo derecho de familia',
      text:
        'En «Derechos y libertades» propone un procedimiento rápido de amparo y el «habeas corpus», la patria potestad de los dos padres y la igualdad de todos los hijos, una ley de divorcio también por mutuo acuerdo y centros de planificación familiar, con los anticonceptivos a cargo de la Seguridad Social. Pide regular la interrupción del embarazo «bajo control médico y en los términos que fije la ley».',
      measureNumbers: [24, 25, 26, 27],
    },
    {
      title: 'Un Congreso de 400 diputados',
      text:
        'Contra unos procedimientos electorales «no equitativos», propone una ley con 400 diputados en vez de 350, un diputado por provincia para sus primeros cien mil habitantes y uno más por cada cien mil, y el voto efectivo de los emigrantes. La síntesis de la contraportada la llama «auténticamente proporcional».',
      measureNumbers: [62, 63, 64],
    },
    {
      title: 'Campo y pesca: 18 propuestas y la única derogación',
      text:
        'La categoría «Campo, mar y mundo rural» tiene 18 propuestas: una Reforma Agraria con un Fondo de Tierras y procedimientos de expropiación e indemnización «eficaces y justos», un Estatuto de Defensa de la Explotación familiar y la defensa de las 200 millas. La única derogación del programa es la del Decreto y la Orden de 1978 sobre Cofradías de Pescadores.',
      measureNumbers: [112, 110, 122, 121],
    },
  ],
};
