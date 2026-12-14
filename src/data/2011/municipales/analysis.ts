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
  'erc-acord-agramunt': [
    {
      title: 'Equilibrio presupuestario, cuentas abiertas y pago ágil a proveedores',
      text:
        'En el bloque de economía (5 propuestas) y gobierno (7) plantea exponer el estado de las finanzas municipales, equilibrar gastos e ingresos para reducir la deuda, acortar el plazo de pago a proveedores y retribuir a los concejales sin dedicación en el mismo plazo que a los acreedores.',
      measureNumbers: [1, 5, 8, 9, 11, 12],
    },
    {
      title: 'Cohesión social, tercera edat, CAP y Llar d’Infants',
      text:
        'Diez propuestas corresponden a cohesión social y se suman a equipamientos básicos: finalizar la primera fase del CAP e impulsar la segunda, ampliar la Llar d’Infants con comedor, dinamizar el Casal d’avis, facilitar la teleasistencia y crear una bolsa de voluntariado.',
      measureNumbers: [18, 19, 20, 30, 31, 34],
    },
    {
      title: 'Identidad cultural de Agramunt, Fira del Torró y asociacionismo',
      text:
        'Dedica 10 propuestas a cultura, lengua, fiestas y deporte, más un bloque entero al asociacionismo (4). Incluye rehabilitar l’Escorxador con implicación ciudadana, reajustar el presupuesto de la Fira del Torró hacia el producto de proximidad, ofrecer cursos de catalán y crear un portal interactivo de entidades.',
      measureNumbers: [28, 32, 48, 50, 53, 57],
    },
    {
      title: 'Pueblos agregados, POUM, variante y reforma parcelaria',
      text:
        'Reserva un bloque propio a los núcleos agregados (5 propuestas), con más servicios, contenedores y rebaja del impuesto de obras, junto al impulso del POUM, la variante para tráfico pesado, el Plan de deyecciones ganaderas y la reforma parcelaria.',
      measureNumbers: [13, 15, 40, 42, 43, 45],
    },
  ],
};
