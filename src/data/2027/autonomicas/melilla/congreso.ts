import type { CongressGroup } from '@/lib/election-data';
import { assemblyGroups } from '@/lib/assembly-groups';

export const CONGRESS_SEATS = 25;
export const ABSOLUTE_MAJORITY = 13;

/** The Assembly of Melilla is the council of Melilla (INE 52001): the same groups and colors as its municipal page. */
export const congressGroups: CongressGroup[] = assemblyGroups('52001', {
  PP: ['pp', 'Partido Popular'],
  CPM: ['cpm', 'Coalición por Melilla'],
  PSOE: ['psoe', 'PSOE Melilla'],
  VOX: ['vox', 'Vox'],
  SML: ['somos-melilla', 'Somos Melilla'],
});
