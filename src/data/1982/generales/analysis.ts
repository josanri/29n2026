import type { KeyFinding } from '@/lib/election-data';

/** Key findings of the programs of the 28 de octubre de 1982, by program id. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  psoe: [
    {
      title: 'Cinco bloques, 40 apartados y 360 medidas bajo «Por el cambio»',
      text:
        'La crisis económica y el empleo (Bloque 1, 127 medidas) y Una sociedad más justa e igualitaria (Bloque 2, 121) concentran el 69 % del programa, seguidos de Una sociedad más libre (44), Reforma de la Administración y Autonomías (42) y Política exterior (26).',
      measureNumbers: [1, 134, 249, 293, 335],
    },
    {
      title: '800.000 empleos netos, jornada de 40 horas y jubilación a los 64 años',
      text:
        'Fija como meta crear más de 800.000 empleos netos en cuatro años, implantar en el primer año la jornada de 40 horas y 30 días de vacaciones con tendencia a las 35 horas, rebajar la jubilación a los 64 años, crear el contrato de relevo a los 60 y escolarizar plenamente hasta los 16 años.',
      measureNumbers: [1, 9, 10, 12, 14],
    },
    {
      title: 'Dos derogaciones expresas y reforma de la educación y la justicia',
      text:
        'Se compromete a derogar la Ley de Estatutos de Centros Escolares y la Ley de Peligrosidad Social, además de despenalizar las medidas de seguridad predelictuales y reformar el Código Penal, la justicia militar y las instituciones penitenciarias.',
      measureNumbers: [152, 262, 278],
    },
    {
      title: 'Reducción de cotizaciones, Estado autonómico y Alianza Atlántica',
      text:
        'Propone duplicar la aportación estatal a la Seguridad Social reduciendo en un 20 % la cotización empresarial, completar el mapa autonómico y las transferencias, y revisar las relaciones con la Alianza Atlántica y EE. UU.',
      measureNumbers: [6, 353, 354, 360],
    },
  ],
  pp: [
    {
      title: 'Nueve bloques de «Soluciones» y 680 medidas de Coalición Popular',
      text:
        'Alianza Popular concurre en coalición con PDP, PAR, UPN y UV con un programa de 176 páginas encabezado por Soluciones para la economía (225 medidas) y Soluciones para el bienestar (163).',
      measureNumbers: [1, 7, 19, 28],
    },
    {
      title: 'Estado fuerte, política autonómica y unidad constitucional',
      text:
        'Combina el principio de unidad nacional con el desarrollo ordenado del Estado de las Autonomías, y defiende la autoridad democrática y la reforma de la Administración y la Justicia.',
      measureNumbers: [1, 2, 8, 9],
    },
    {
      title: 'Reconversión económica, bajada fiscal y bienestar social',
      text:
        'Plantea combatir el paro y la inflación mediante contención del déficit, reforma fiscal, apoyo a la empresa privada y modernización de la educación y la protección social.',
      measureNumbers: [12, 20, 29, 40],
    },
  ],
};
