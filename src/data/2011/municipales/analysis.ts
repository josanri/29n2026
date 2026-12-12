import type { KeyFinding } from '@/lib/election-data';

/** Key findings of the programs, by program id. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'bng': [
    {
      title: 'Empleo público local y reactivación económica desde los ayuntamientos',
      text:
        'Reclama suprimir las limitaciones a la creación de empleo público en servicios básicos locales, fomentar el cooperativismo y la economía social y reforzar la autonomía y financiación de los municipios gallegos.',
      measureNumbers: [1, 2, 28, 53],
    },
    {
      title: 'Normalización del gallego y política cultural propia',
      text:
        'Propone crear o reforzar áreas municipales específicas de normalización lingüística del gallego e impulsar una política cultural arraigada en la realidad social y nacional gallega.',
      measureNumbers: [77, 106],
    },
    {
      title: 'Servicios sociales universales, ordenación territorial y sostenibilidad',
      text:
        'Defiende extender los servicios sociales municipales de forma homogénea, hacer prevalecer el interés público en la ordenación del territorio y garantizar redes públicas de abastecimiento y sostenibilidad.',
      measureNumbers: [144, 178, 183],
    },
    {
      title: 'Igualdad, participación juvenil y deporte accesible',
      text:
        'Plantea fortalecer el asociacionismo de mujeres y la atención integral contra la violencia de género, situar a la juventud en el diseño de políticas municipales y universalizar el acceso al deporte público.',
      measureNumbers: [216, 228, 242],
    },
  ],
};
