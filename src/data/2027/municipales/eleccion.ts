import type { ElectionInfo } from '@/lib/election-data';

/**
 * Las elecciones municipales de toda España: una sola elección para los 8.138 municipios. Los municipios no tienen
 * carpeta propia: sus datos están en `municipios.json` (`scripts/municipios_ine.py`) y la página de cada uno la
 * compone el Worker (`/<municipio>/`).
 */
export const election = {
  id: '2027/municipales',
  year: 2027,
  kind: 'municipales',
  place: 'España',
  shortName: '23M',
  name: 'Elecciones municipales',
  date: '2027-05-23',
  longDate: '23 de mayo de 2027',
  sections: ['inicio', 'municipios'],
} as const satisfies ElectionInfo;

export const electionLabel = `${election.name} · ${election.longDate}`;
