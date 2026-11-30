/**
 * La cámara de esta elección: la Asamblea de Madrid.
 *
 * La XIII legislatura (elecciones del 28 de mayo de 2023) tiene 135 diputados: PP 70, Más Madrid 27, PSOE 27 y Vox 11.
 * El número de 2027 depende de la población (Estatuto de Autonomía, art. 10.2: un diputado por cada 50.000 habitantes
 * o fracción superior a 25.000). El decreto de convocatoria lo fija: compruébalo en el BOCM.
 * El color de Más Madrid es un primer valor: compruébalo con el logotipo del partido.
 * El orden solo es visual: de la izquierda a la derecha del hemiciclo.
 */
import type { CongressGroup } from '@/lib/election-data';

export const CONGRESS_SEATS = 135;
export const ABSOLUTE_MAJORITY = 68;

export const congressGroups: CongressGroup[] = [
  { id: 'mas-madrid', acronym: 'Más Madrid', name: 'Más Madrid', seatsNow: 27, seats2023: 27, color: '#00b39b' },
  { id: 'psoe', acronym: 'PSOE', name: 'Partido Socialista Obrero Español', seatsNow: 27, seats2023: 27, color: '#e30613' },
  { id: 'pp', acronym: 'PP', name: 'Partido Popular', seatsNow: 70, seats2023: 70, color: '#1d84ce' },
  { id: 'vox', acronym: 'VOX', name: 'Vox', seatsNow: 11, seats2023: 11, color: '#63be21' },
];
