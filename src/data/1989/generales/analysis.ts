import type { KeyFinding } from '@/lib/election-data';

/** Key findings of the programs of the 29 de octubre de 1989, by program id. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  psoe: [
    {
      title: 'Veinte capítulos temáticos y 354 medidas hacia el horizonte de 1992',
      text:
        'Infraestructuras (41 medidas), Política económica e industrial (37) y Agricultura, pesca y medio rural (30) lideran un programa de 20 capítulos centrado en la convergencia europea de 1992. En la taxonomía común destacan Social (46), Campo, mar y mundo rural (38), Empleo (33) y Política exterior (32).',
      measureNumbers: [1, 19, 175, 354],
    },
    {
      title: 'Mercado Único, Unión Económica y Monetaria y Europa Social',
      text:
        'Impulsa la participación española en la Unión Económica y Monetaria tras el Acta Única Europea, la armonización fiscal directa e indirecta en la CEE y la construcción de una Europa social y solidaria.',
      measureNumbers: [1, 19, 56],
    },
    {
      title: 'Protección a mayores de 45 años, eventuales agrarios a los 52 y educación 0-6',
      text:
        'Propone proteger hasta la jubilación a desempleados mayores de 45 años, rebajar a los 52 años la edad para acceder al subsidio agrario eventual, ampliar la oferta infantil de 0 a 3 años y escolarizar plenamente de 3 a 6 años.',
      measureNumbers: [70, 71, 112, 305],
    },
    {
      title: 'Infraestructuras hacia Europa, cooperación y Ayuda al Desarrollo',
      text:
        'Plantea equilibrar las cuencas hidráulicas, combatir el tráfico de drogas y la cooperación internacional contra el terrorismo, y acercar la Ayuda Oficial al Desarrollo a la media de los países de la OCDE con un Estatuto del Cooperante.',
      measureNumbers: [175, 340, 350, 354],
    },
  ],
  pp: [
    {
      title: 'Primer programa como Partido Popular: 702 medidas en cinco bloques',
      text:
        'Bajo el lema «Todo lo que va a cambiar», Una calidad de vida (313 medidas) y Una España en forma (200) concentran el grueso del primer programa tras la refundación de 1989.',
      measureNumbers: [1, 10, 21, 49],
    },
    {
      title: 'Educación, sanidad, seguridad ciudadana y lucha contra la droga',
      text:
        'Sitúa entre sus prioridades una enseñanza de calidad, un nuevo modelo sanitario, el refuerzo de la seguridad ciudadana y la lucha antiterrorista, y planes específicos contra la drogodependencia.',
      measureNumbers: [2, 20, 49, 50],
    },
    {
      title: 'Crecimiento sostenido, infraestructuras y proyección europea',
      text:
        'Combina propuestas de modernización de infraestructuras (93 medidas), regeneración democrática (137) y adaptación económica al mercado único europeo.',
      measureNumbers: [11, 19, 22, 40],
    },
  ],
  iu: [
    {
      title: '«Somos la alternativa»: 87 propuestas para crecer repartiendo',
      text:
        'El programa de 1989 gira en torno a un plan de empleo integral, economía ecológica y reforma fiscal redistributiva, con peso destacado de Innovación (13), Exterior (11), Educación (10) y Sanidad (8).',
      measureNumbers: [1, 2, 8, 10],
    },
    {
      title: 'Pleno empleo, reforma presupuestaria y vivienda',
      text:
        'Plantea reducir el desempleo mediante inversión pública, control de la economía sumergida, política presupuestaria social y acceso garantizado a la vivienda.',
      measureNumbers: [2, 4, 8, 13],
    },
  ],
};
