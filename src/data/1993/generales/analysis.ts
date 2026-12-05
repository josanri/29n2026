import type { KeyFinding } from '@/lib/election-data';

/** Key findings of the programs of the 6 de junio de 1993, by program id. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  psoe: [
    {
      title: 'Veinte capítulos y 622 medidas entre el impulso democrático y el empleo',
      text:
        'La educación (71 medidas), La política exterior (58) y Las infraestructuras (53) encabezan un programa de 20 capítulos y 622 medidas. En la taxonomía común lideran Infraestructuras y agua (63), Empleo y emprendimiento (52), Pensiones y cohesión social (50) y Exterior y Unión Europea (49).',
      measureNumbers: [1, 2, 115, 622],
    },
    {
      title: 'Autonomía del Banco de España, inversión del 5 % del PIB y pacto social',
      text:
        'Propone una Ley que dote de autonomía al Banco de España, mantener la inversión pública en el 5 % del PIB, buscar un pacto social por el empleo y destinar 500.000 millones de pesetas al Plan Nacional de Formación e Inserción Profesional.',
      measureNumbers: [2, 8, 60],
    },
    {
      title: 'Financiación de partidos, Plan de Vivienda para 500.000 familias y tiempos sanitarios',
      text:
        'Plantea prohibir las donaciones de empresas a partidos y limitar la campaña electoral, fijar tiempos máximos de espera sanitaria y aprobar un Plan de Vivienda 1996-1999 para al menos 500.000 familias.',
      measureNumbers: [88, 93, 461],
    },
    {
      title: 'Objetivo del 0,7 % de ayuda al desarrollo e impulso del Instituto Cervantes',
      text:
        'Compromete avanzar hacia el 0,7 % del PIB en cooperación al desarrollo recomendado por la ONU, reforestar un millón de hectáreas en 1993-1997 y expandir el Instituto Cervantes en el exterior.',
      measureNumbers: [617, 622],
    },
  ],
  pp: [
    {
      title: 'Cuatro partes y 869 medidas para afrontar la crisis de 1993',
      text:
        'Entre la solidaridad y la calidad de vida (355 medidas) y Una política para crear empleo (287) articulan el «Programa de Gobierno para todos», liderado por Democracia (136) e Innovación (98).',
      measureNumbers: [1, 8, 18, 28],
    },
    {
      title: 'Austeridad, reducción del déficit y convergencia con el euro',
      text:
        'Plantea un nuevo modelo de crecimiento basado en la inversión privada, la austeridad presupuestaria, la reforma fiscal para el ahorro, las privatizaciones y los criterios de Maastricht.',
      measureNumbers: [2, 21, 39, 41],
    },
    {
      title: 'Regeneración democrática, educación y apoyo a las pymes',
      text:
        'Propone medidas de transparencia institucional frente a la corrupción, reformas educativas (88 medidas), impulso a las pymes y políticas de vivienda y medio ambiente.',
      measureNumbers: [23, 31, 34, 125],
    },
  ],
  iu: [
    {
      title: '«La alternativa necesaria»: 244 propuestas ante la crisis de 1993',
      text:
        'Sanidad (40 propuestas), Educación (32), Productividad e innovación (23) y Empleo (16) encabezan un programa de 242 páginas centrado en un modelo de desarrollo sostenible.',
      measureNumbers: [1, 2, 4, 5],
    },
    {
      title: 'Gestión integrada del empleo, reconversión ecológica y fiscalidad',
      text:
        'Propone una política de austeridad solidaria, planificación integrada de recursos, reconversión ecológica de la producción y medidas contra el cambio climático.',
      measureNumbers: [1, 6, 11, 28],
    },
  ],
};
