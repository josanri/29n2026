import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the Región de Murcia regional election of 26 de mayo de 2019. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  'podemos-equo': [
    {
      title: 'Salario Mínimo a 1.200 euros y fin de contratos temporales',
      text:
        'Propone apoyar la subida del Salario Mínimo hasta los 1.200 euros, prohibir los contratos temporales y garantizar la igualdad salarial entre mujeres y hombres.',
      measureNumbers: [1],
    },
    {
      title: '7.000 nuevos empleos en educación 0-3 e industria comarcal',
      text:
        'Promete crear más de 2.000 empleos extendiendo la educación de 0 a 3 años, otros 5.000 empleos mejorando la industria de cada comarca y cobertura de Seguridad Social para cuidadores familiares.',
      measureNumbers: [2],
    },
    {
      title: 'Educación 0-3 y universidad pública gratuitas, y sin listas de espera',
      text:
        'Plantea plazas gratuitas desde los cero años, gratuidad de la universidad pública, más plazas en centros de día y residencias, y eliminar las listas de espera en sanidad.',
      measureNumbers: [3, 4, 5],
    },
    {
      title: '1 % del presupuesto para igualdad y Consejería de Feminismo',
      text:
        'Compromete al menos el 1 % del presupuesto regional a políticas de igualdad y lucha contra las violencias machistas, una Consejería de Feminismo e Igualdad LGTBI y reforzar los CAVI.',
      measureNumbers: [6, 8],
    },
    {
      title: 'Ley de Cambio Climático y Ley especial para el Mar Menor',
      text:
        'Incluye una Ley de Cambio Climático, energías renovables para desaladoras, una ley específica para recuperar el Mar Menor y protección de espacios costeros.',
      measureNumbers: [9, 10],
    },
  ],
  'psoe': [
    {
      title: 'Ingreso Vital Mínimo y gratuidad de 0 a 3 años contra la pobreza infantil',
      text:
        'Propone un Ingreso Vital Mínimo para las familias más necesitadas, una figura coordinadora contra la pobreza y educación gratuita hasta los 3 años y ayudas de vivienda para familias en pobreza.',
      measureNumbers: [4, 5, 6],
    },
    {
      title: 'Plan de Rescate Joven y 50 % del coste de contratar universitarios',
      text:
        'Plantea un Plan de Rescate Joven con becas para retomar estudios y que la Comunidad Autónoma pague durante 3 años la mitad del coste de contratar a jóvenes con estudios universitarios.',
      measureNumbers: [13, 14],
    },
    {
      title: 'Dentista gratis, centros de salud por la tarde y mejora del Rosell',
      text:
        'Promete atención dental gratuita, apertura vespertina de centros de salud, consultas médicas más largas y mejoras en el Hospital del Rosell de Cartagena.',
      measureNumbers: [19, 20],
    },
    {
      title: 'Agencia Regional de Alquiler y más vivienda protegida',
      text:
        'Propone crear una Agencia Regional de Alquiler de Vivienda, aumentar el alquiler social y la vivienda protegida, y financiar obras de accesibilidad.',
      measureNumbers: [22, 23, 24],
    },
    {
      title: 'Trasvase Tajo-Segura, recuperación del Mar Menor y bahía de Portmán',
      text:
        'Defiende mantener el agua del Trasvase Tajo-Segura, abaratar el agua desalada, aprobar un pacto por la transición ecológica y recuperar el Mar Menor y la bahía de Portmán.',
      measureNumbers: [28, 29, 30],
    },
  ],
};
