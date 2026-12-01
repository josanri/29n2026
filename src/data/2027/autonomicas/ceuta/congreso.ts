import type { CongressGroup } from '@/lib/election-data';
import { assemblyGroups } from '@/lib/assembly-groups';

export const CONGRESS_SEATS = 25;
export const ABSOLUTE_MAJORITY = 13;

/** The Assembly of Ceuta is the council of Ceuta (INE 51001): the same groups and colors as its municipal page. */
export const congressGroups: CongressGroup[] = assemblyGroups('51001', {
  PP: ['pp', 'Partido Popular'],
  PSOE: ['psoe', 'PSOE Ceuta'],
  VOX: ['vox', 'Vox'],
  MDYC: ['mdyc', 'Movimiento por la Dignidad y la Ciudadanía'],
  'CEUTA YA!': ['ceuta-ya', 'Ceuta Ya!'],
});
