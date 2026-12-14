import type { KeyFinding } from '@/lib/election-data';

/** «Las claves» of the programs of the Canarias regional election of 24 de mayo de 2015. */
export const keyFindingsByParty: Record<string, KeyFinding[]> = {
  cc: [
    {
      title: 'Sanidad con topes de espera y límite del 12 % a conciertos',
      text:
        'El bloque de Sanidad (73 propuestas) fija esperas máximas de 90 días para especialista y pruebas (menos de 30 en oncología), eleva la cirugía ambulatoria al 50 %, repone el 100 % de vacantes y topa en el 12 % el gasto en conciertos privados.',
      measureNumbers: [193, 197, 223, 231],
    },
    {
      title: 'Plan de Urgencias e integración del Hospital de Lanzarote en el primer año',
      text:
        'Compromete aprobar el Plan de Urgencias Canario y culminar la integración del Hospital Insular de Lanzarote en el Servicio Canario de la Salud durante el primer año de legislatura.',
      measureNumbers: [199, 207],
    },
    {
      title: 'Bonificaciones al transporte insular de hasta el 75 % y 100 %',
      text:
        'Propone elevar al 75 % la bonificación a pasajeros en rutas de débil tráfico y recuperar bonificaciones de hasta el 100 % al transporte de mercancías agrícolas e industriales.',
      measureNumbers: [146, 148],
    },
    {
      title: 'Peso de la economía productiva, el bienestar social y la Administración',
      text:
        'Sectores productivos (105 propuestas), Administración y ética pública (85) y Bienestar social e igualdad (99 en conjunto) concentran casi la mitad de las 629 propuestas del programa.',
      measureNumbers: [34, 261, 440],
    },
  ],
};
