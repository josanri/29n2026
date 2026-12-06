import type { KeyFinding } from '@/lib/election-data';

/** Key findings of the programs of the 15 de junio de 1977, by program id. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  psoe: [
    {
      title: 'Tres bloques con 77 medidas y el Estatuto de Libertades',
      text:
        'Cambiar la vida (Bloque 2) reúne 46 de las 77 medidas, seguido de La democracia, lo primero (25) y Abrir España al mundo (6). Dieciséis medidas corresponden al Estatuto de Libertades y cuatro categorías empatan con ocho medidas cada una: democracia, social, empleo y campo.',
      measureNumbers: [1, 5, 28, 42, 72],
    },
    {
      title: 'Cortes constituyentes, Estatuto de Libertades y autonomías',
      text:
        'Propone conseguir de forma inmediata una nueva Constitución democrática, unas Cortes constituyentes que supriman los residuos oligárquicos del régimen anterior, un Estatuto de Libertades con 16 derechos —incluidos el divorcio, el matrimonio civil y la igualdad de la mujer— y una Constitución abierta con Estatutos de Autonomía.',
      measureNumbers: [1, 3, 14, 15, 22, 23],
    },
    {
      title: 'Jornada de 40 horas, jubilación a los 60 años y 800 pesetas diarias',
      text:
        'Plantea reducir la jornada laboral a 40 horas semanales, bajar la jubilación a los 60 años, financiar la Seguridad Social con cargo a los presupuestos del Estado y fijar un salario mínimo de 800 pesetas diarias al que se vinculen pensiones, paro y ayudas familiares.',
      measureNumbers: [29, 31, 32, 36, 63],
    },
    {
      title: 'Delito fiscal, cinco impuestos, reforma agraria y enseñanza laica',
      text:
        'Propone crear el delito fiscal y gravar la capacidad de pago por cinco vías (renta personal, beneficios, patrimonio neto, sucesiones e IVA), expropiar con indemnización latifundios de baja rentabilidad y defender una enseñanza pública, gratuita y laica bajo control democrático.',
      measureNumbers: [39, 40, 45, 54, 56, 57],
    },
    {
      title: 'Ingreso en Europa y control de tratados o bases militares',
      text:
        'Reclama que el primer Gobierno democrático solicite el ingreso en el Consejo de Europa, entrar como miembro de pleno derecho en las Comunidades Europeas, la descolonización de Gibraltar y someter cualquier tratado, alianza o base militar a aprobación del Parlamento o referéndum.',
      measureNumbers: [72, 73, 76, 77],
    },
  ],
  pce: [
    {
      title: 'Cuatro bloques y 42 propuestas aprobadas en abril de 1977',
      text:
        'El folleto aprobado por el Pleno Ampliado del Comité Central (14-15 de abril de 1977) ordena 42 propuestas en cuatro bloques: pacto constitucional (11), saneamiento económico y planificación democrática (8), campo y pesca (11) y derechos laborales, servicios públicos y libertades sociales (12).',
      measureNumbers: [1, 12, 20, 31],
    },
    {
      title: 'Pacto constitucional con 11 bases para unas Cortes Constituyentes',
      text:
        'Propone elaborar una Constitución que garantice el libre juego de todos los partidos sin exclusiones, la supremacía del Parlamento y la independencia judicial, la separación entre Iglesia y Estado, la autonomía de las nacionalidades y regiones, la igualdad de la mujer y el voto a los 18 años.',
      measureNumbers: [1, 2, 5, 6, 7, 9],
    },
    {
      title: 'Plan económico de cuatro o cinco años y reforma fiscal progresiva',
      text:
        'Rechaza las políticas de austeridad basadas en congelar salarios y plantea un plan económico acordado con sindicatos y empresarios en perspectiva del Mercado Común, apoyado en reforma fiscal progresiva, control democrático de la banca, reforma de la Seguridad Social y saneamiento del INI.',
      measureNumbers: [12, 13, 14, 15, 16, 18],
    },
    {
      title: 'Reforma agraria, Código de Derechos de los Trabajadores y servicios públicos',
      text:
        'Plantea diez medidas para el campo —incluida la expropiación con indemnización de latifundios infrautilizados y la equiparación de la Seguridad Social agraria—, un Código de Derechos de los Trabajadores, enseñanza gratuita (EGB, BUP y FP), divorcio civil y un Ministerio de Sanidad.',
      measureNumbers: [22, 24, 31, 32, 36, 38],
    },
  ],
  pp: [
    {
      title: 'Cuatro bloques y 122 medidas en el Manifiesto de Alianza Popular',
      text:
        'Reforma social (47 medidas), La reforma política (36), Reforma económica (35) y Objetivos básicos (4) articulan un manifiesto de 18 páginas que defiende la reforma gradual frente a la ruptura constituyente.',
      measureNumbers: [1, 2, 10, 12],
    },
    {
      title: 'Estado de Derecho, unidad nacional y regiones',
      text:
        'Propone reformas institucionales graduales, defensa de la unidad de España con descentralización regional, independencia judicial y fortalecimiento de la seguridad interior y la defensa nacional.',
      measureNumbers: [14, 16, 18, 30],
    },
    {
      title: 'Libre empresa, estabilidad laboral y reforma fiscal',
      text:
        'Defiende el régimen de libre empresa, la estabilidad en el empleo, el fomento de la inversión privada y una reforma tributaria progresiva compatible con el ahorro.',
      measureNumbers: [4, 7, 12, 41],
    },
  ],
};
