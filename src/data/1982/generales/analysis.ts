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
  pce: [
    {
      title: 'Un millón de empleos y una jornada de 40 horas en 1983',
      text:
        'El PCE propone aumentar la inversión pública en 300.000 millones de pesetas de 1982 cada año del cuatrienio. Su objetivo es crear un millón de empleos en cuatro años. Para repartir el trabajo, plantea una jornada máxima de 40 horas en 1983 con el objetivo de llegar a 35, y ayudas al primer empleo con una exención del 75 % de las cotizaciones empresariales para contratos de al menos doce meses.',
      measureNumbers: [1, 2, 3, 4],
    },
    {
      title: 'Alquiler público limitado al 10 % del salario y seguro de paro prorrogable',
      text:
        'Fija un tope del 10 % del salario para los alquileres de vivienda pública, un salario mínimo de 37.000 pesetas mensuales en 1983 y la equiparación en cuatro años de la pensión mínima con el salario mínimo. Propone doce meses de seguro de desempleo prorrogables otros doce si se ha cotizado al menos seis meses en los cuatro anteriores.',
      measureNumbers: [7, 11, 12, 13],
    },
    {
      title: 'Servicio Nacional de Salud y más presupuesto para la enseñanza',
      text:
        'Plantea integrar los recursos públicos en un Servicio Nacional de Salud de gestión descentralizada. En educación, propone llevar su parte del presupuesto estatal del 14 % al 25 % en cuatro años, alcanzar el 85 % de plazas públicas en los niveles obligatorios donde no se llegue a esa proporción y fijar un máximo de 30 alumnos por aula en la enseñanza pública. El objetivo para investigación es el 1,5 % del PIB.',
      measureNumbers: [18, 27, 28, 31],
    },
    {
      title: 'Más gasto municipal, proporcionalidad electoral y retirada de la LOAPA',
      text:
        'Propone duplicar la participación de los municipios en el gasto público del 8 % al 16 % el primer año, una ley electoral que desarrolle la proporcionalidad y una Ley del Jurado. Pide retirar la LOAPA y aprobar los estatutos de autonomía pendientes antes del 31 de diciembre de 1982.',
      measureNumbers: [36, 38, 39, 42],
    },
    {
      title: 'Neutralidad, referéndum sobre la OTAN y negociación con el Mercado Común',
      text:
        'Defiende una política exterior de neutralidad y un referéndum consultivo sobre la permanencia en la OTAN en seis meses, con las negociaciones de integración suspendidas hasta la consulta. Mantiene el objetivo de entrar en el Mercado Común, propone el 1 de enero de 1984 como fecha de adhesión y un período de adaptación de cinco a siete años.',
      measureNumbers: [48, 49, 50],
    },
  ],
};
