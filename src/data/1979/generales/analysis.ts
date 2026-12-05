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
};
