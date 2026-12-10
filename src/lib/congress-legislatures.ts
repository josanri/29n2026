/**
 * The legislatures of the Congress with open data of each vote (X to XV, 2011–2026), and the parties («bloques») in
 * which Electosfera counts the votes of each one (`src/lib/congress-votes.ts`).
 *
 * - `groups`: the code of a parliamentary group in the vote files, and its party. A group with more than one party
 *   (the Grupo Mixto, the Grupo Plural) is in `split`: each deputy goes with the party of the list that elected them.
 * - `lists`: the list of a deputy (`FORMACIONELECTORAL` of the deputies file) and its party. The first match wins.
 *   They decide the party in a split group and in the first votes, before the groups exist (`noGroupLists` first).
 * - `deputies`: a deputy whose list does not say the party (a joint list).
 * In a split group, a deputy of the list of a party that has its own group left that party: «otros» (`blocOfVote`).
 *
 * `scripts/congreso/votaciones.ts` prints, for each legislature, the deputies of a split group that no list placed:
 * they count as «otros». This file has no `@/` import: the script (Node) uses it too.
 */
import type { CongressBloc } from './congress-votes.ts';

export interface LegislatureConfig {
  /** The id in the URL: `xv`. */
  id: string;
  /** `XV`: the name in the open data of the Congress. */
  roman: string;
  /** The years: `2023–2026`. */
  years: string;
  /** The general election that made this Congress, and its name. */
  electionId: string;
  electionLabel: string;
  blocs: CongressBloc[];
  groups: Record<string, string>;
  split: string[];
  lists: [RegExp, string][];
  /** Lists that come before `lists` in the votes without a group, when a list means another party there. */
  noGroupLists?: [RegExp, string][];
  deputies?: Record<string, string>;
  /** A sentence for the note of the page, for a case that the data do not explain (dates, a deputy without party). */
  note?: string;
}

/** «Otros»: a deputy of a split group who does not belong to any party of the legislature. It has no page. */
const OTHERS: CongressBloc = { id: 'otros', acronym: 'Otros' };

/**
 * Parties that run inside the list of a bigger party and sit in the Grupo Mixto: Foro with the PP («PP-FORO»),
 * Nueva Canarias with the PSOE («PSOE-NCa»). They go before the lists of the bigger party.
 */
const LEAD_LISTS: [RegExp, string][] = [
  [/FORO/i, 'foro'],
  [/NCa$/i, 'nc'],
];

/** The lists of the parties that run with their own name in several legislatures. */
const COMMON_LISTS: [RegExp, string][] = [
  [/PSOE/i, 'psoe'],
  [/^PP$/i, 'pp'],
  [/^Vox$/i, 'vox'],
  [/^Cs$/i, 'cs'],
  [/PNV/i, 'pnv'],
  [/Bildu|AMAIUR/i, 'bildu'],
  [/^BNG/i, 'bng'],
  [/UPN|^NA\+$/i, 'upn'],
  [/^ERC/i, 'erc'],
  [/FORO/i, 'foro'],
  [/^PRC$/i, 'prc'],
];

export const LEGISLATURES: LegislatureConfig[] = [
  {
    id: 'x',
    roman: 'X',
    years: '2011–2015',
    electionId: '2011/generales',
    electionLabel: 'las elecciones de 2011',
    blocs: [
      { id: 'iu', acronym: 'La Izquierda Plural', partyId: 'iu', program: 'iu' },
      { id: 'psoe', acronym: 'PSOE', partyId: 'psoe', program: 'psoe' },
      { id: 'erc', acronym: 'ERC', partyId: 'erc' },
      { id: 'bildu', acronym: 'Amaiur', partyId: 'eh-bildu' },
      { id: 'bng', acronym: 'BNG', partyId: 'bng' },
      { id: 'compromis', acronym: 'Compromís', partyId: 'compromis' },
      { id: 'gbai', acronym: 'Geroa Bai', partyId: 'gbai' },
      { id: 'ciu', acronym: 'CiU', partyId: 'ciu' },
      { id: 'pnv', acronym: 'EAJ-PNV', partyId: 'eaj-pnv' },
      { id: 'nc', acronym: 'NC', partyId: 'nc' },
      { id: 'cc', acronym: 'CC', partyId: 'cc' },
      { id: 'upyd', acronym: 'UPyD', partyId: 'upyd', program: 'upyd' },
      { id: 'foro', acronym: 'Foro', partyId: 'fac' },
      { id: 'upn', acronym: 'UPN', partyId: 'upn' },
      { id: 'pp', acronym: 'PP', partyId: 'pp', program: 'pp' },
      OTHERS,
    ],
    groups: { GS: 'psoe', GP: 'pp', GIP: 'iu', GUPyD: 'upyd', 'GC-CiU': 'ciu', 'GV (EAJ-PNV)': 'pnv' },
    split: ['GMx'],
    lists: [
      ...LEAD_LISTS,
      [/^IZQ-PLU|^IU/i, 'iu'],
      [/^CiU$/i, 'ciu'],
      [/^UPyD$/i, 'upyd'],
      [/COMPROM/i, 'compromis'],
      [/^GB$/i, 'gbai'],
      [/^CC/i, 'cc'],
      [/^PP-/i, 'pp'],
      ...COMMON_LISTS,
    ],
    // The joint list of CC and NC elected one deputy of each party.
    deputies: { 'Quevedo Iturbe, Pedro': 'nc' },
  },
  {
    id: 'xi',
    roman: 'XI',
    years: '2016',
    electionId: '2015/generales',
    electionLabel: 'las elecciones de 2015',
    blocs: [
      { id: 'podemos', acronym: 'Podemos-En Comú-En Marea', partyId: 'podemos', program: 'podemos' },
      { id: 'iu', acronym: 'IU', partyId: 'iu', program: 'iu' },
      { id: 'compromis', acronym: 'Compromís', partyId: 'compromis' },
      { id: 'psoe', acronym: 'PSOE', partyId: 'psoe', program: 'psoe' },
      { id: 'erc', acronym: 'ERC', partyId: 'erc', program: 'erc' },
      { id: 'bildu', acronym: 'EH Bildu', partyId: 'eh-bildu', program: 'eh-bildu' },
      { id: 'dl', acronym: 'DL', partyId: 'cdc', program: 'cdc' },
      { id: 'pnv', acronym: 'EAJ-PNV', partyId: 'eaj-pnv', program: 'eaj-pnv' },
      { id: 'nc', acronym: 'NC', partyId: 'nc' },
      { id: 'cc', acronym: 'CC', partyId: 'cc', program: 'cc' },
      { id: 'cs', acronym: 'Cs', partyId: 'cs', program: 'cs' },
      { id: 'foro', acronym: 'Foro', partyId: 'fac' },
      { id: 'upn', acronym: 'UPN', partyId: 'upn' },
      { id: 'pp', acronym: 'PP', partyId: 'pp', program: 'pp' },
      OTHERS,
    ],
    groups: { GS: 'psoe', GP: 'pp', 'GP-EC-EM': 'podemos', GCs: 'cs', GER: 'erc', 'GC-DL': 'dl', 'GV (EAJ-PNV)': 'pnv' },
    split: ['GMx'],
    lists: [
      ...LEAD_LISTS,
      [/COMPROM/i, 'compromis'],
      [/^IU/i, 'iu'],
      [/^DL$/i, 'dl'],
      [/^CCa/i, 'cc'],
      [/PODEMOS|EN COMÚ|POD-/i, 'podemos'],
      [/^PP-/i, 'pp'],
      ...COMMON_LISTS,
    ],
  },
  {
    id: 'xii',
    roman: 'XII',
    years: '2016–2019',
    electionId: 'repeticiones/2016/generales',
    electionLabel: 'las elecciones de 2016',
    blocs: [
      { id: 'podemos', acronym: 'Unidos Podemos-En Comú-En Marea', partyId: 'podemos', program: 'podemos' },
      { id: 'compromis', acronym: 'Compromís', partyId: 'compromis' },
      { id: 'psoe', acronym: 'PSOE', partyId: 'psoe', program: 'psoe' },
      { id: 'erc', acronym: 'ERC', partyId: 'erc', program: 'erc' },
      { id: 'bildu', acronym: 'EH Bildu', partyId: 'eh-bildu', program: 'eh-bildu' },
      { id: 'pdecat', acronym: 'PDeCAT', partyId: 'cdc', program: 'cdc' },
      { id: 'pnv', acronym: 'EAJ-PNV', partyId: 'eaj-pnv', program: 'eaj-pnv' },
      { id: 'nc', acronym: 'NC', partyId: 'nc' },
      { id: 'cc', acronym: 'CC', partyId: 'cc', program: 'cc' },
      { id: 'cs', acronym: 'Cs', partyId: 'cs', program: 'cs' },
      { id: 'foro', acronym: 'Foro', partyId: 'fac' },
      { id: 'upn', acronym: 'UPN', partyId: 'upn' },
      { id: 'pp', acronym: 'PP', partyId: 'pp', program: 'pp' },
      OTHERS,
    ],
    groups: { GS: 'psoe', GP: 'pp', 'GCUP-EC-EM': 'podemos', GCs: 'cs', GER: 'erc', 'GV (EAJ-PNV)': 'pnv' },
    split: ['GMx'],
    lists: [
      ...LEAD_LISTS,
      [/^C-P-EUPV/i, 'compromis'],
      [/^CDC$/i, 'pdecat'],
      [/^CCa/i, 'cc'],
      [/^UP$|^ECP|^EM-/i, 'podemos'],
      [/^PP-/i, 'pp'],
      ...COMMON_LISTS,
    ],
  },
  {
    id: 'xiii',
    roman: 'XIII',
    years: '2019',
    electionId: '2019/generales',
    electionLabel: 'las elecciones de abril de 2019',
    blocs: [
      { id: 'podemos', acronym: 'Unidas Podemos', partyId: 'podemos', program: 'podemos' },
      { id: 'compromis', acronym: 'Compromís', partyId: 'compromis', program: 'compromis' },
      { id: 'psoe', acronym: 'PSOE', partyId: 'psoe', program: 'psoe' },
      { id: 'erc', acronym: 'ERC', partyId: 'erc', program: 'erc' },
      { id: 'bildu', acronym: 'EH Bildu', partyId: 'eh-bildu', program: 'eh-bildu' },
      { id: 'junts', acronym: 'JxCat', partyId: 'junts', program: 'jxcat' },
      { id: 'pnv', acronym: 'EAJ-PNV', partyId: 'eaj-pnv', program: 'eaj-pnv' },
      { id: 'nc', acronym: 'NC', partyId: 'nc' },
      { id: 'cc', acronym: 'CC', partyId: 'cc', program: 'cc' },
      { id: 'prc', acronym: 'PRC', partyId: 'prc', program: 'prc' },
      { id: 'cs', acronym: 'Cs', partyId: 'cs', program: 'cs' },
      { id: 'foro', acronym: 'Foro', partyId: 'fac' },
      { id: 'upn', acronym: 'NA+', partyId: 'upn', program: 'navarra-suma' },
      { id: 'pp', acronym: 'PP', partyId: 'pp', program: 'pp' },
      { id: 'vox', acronym: 'VOX', partyId: 'vox', program: 'vox' },
      OTHERS,
    ],
    groups: { GS: 'psoe', GP: 'pp', GVOX: 'vox', GCs: 'cs', 'GCUP-EC-GC': 'podemos', GR: 'erc', 'GV (EAJ-PNV)': 'pnv' },
    split: ['GMx'],
    lists: [
      ...LEAD_LISTS,
      [/^C:B-I-V|COMPROM/i, 'compromis'],
      [/JxCat|JUNTS/i, 'junts'],
      [/^CCa/i, 'cc'],
      [/^UP$|^ECP|^EC-UP/i, 'podemos'],
      [/^PP-/i, 'pp'],
      ...COMMON_LISTS,
    ],
  },
  {
    id: 'xiv',
    roman: 'XIV',
    years: '2019–2023',
    electionId: 'repeticiones/2019/generales',
    electionLabel: 'las elecciones de noviembre de 2019',
    blocs: [
      { id: 'cup', acronym: 'CUP', partyId: 'cup', program: 'cup' },
      { id: 'podemos', acronym: 'Unidas Podemos', partyId: 'podemos', program: 'podemos' },
      { id: 'mas-pais', acronym: 'Más País', partyId: 'mas-madrid', program: 'mas-pais' },
      { id: 'compromis', acronym: 'Compromís', partyId: 'compromis', program: 'compromis' },
      { id: 'psoe', acronym: 'PSOE', partyId: 'psoe', program: 'psoe' },
      { id: 'erc', acronym: 'ERC', partyId: 'erc', program: 'erc' },
      { id: 'bildu', acronym: 'EH Bildu', partyId: 'eh-bildu', program: 'eh-bildu' },
      { id: 'bng', acronym: 'BNG', partyId: 'bng', program: 'bng' },
      { id: 'junts', acronym: 'Junts', partyId: 'junts', program: 'jxcat' },
      { id: 'pdecat', acronym: 'PDeCAT', partyId: 'pdecat-espai-ciu' },
      { id: 'pnv', acronym: 'EAJ-PNV', partyId: 'eaj-pnv', program: 'eaj-pnv' },
      { id: 'nc', acronym: 'NC', partyId: 'nc' },
      { id: 'cc', acronym: 'CC', partyId: 'cc', program: 'cc' },
      { id: 'teruel-existe', acronym: 'Teruel Existe', partyId: 'teruel-existe', program: 'teruel-existe' },
      { id: 'prc', acronym: 'PRC', partyId: 'prc', program: 'prc' },
      { id: 'cs', acronym: 'Cs', partyId: 'cs', program: 'cs' },
      { id: 'foro', acronym: 'Foro', partyId: 'fac' },
      { id: 'upn', acronym: 'UPN', partyId: 'upn', program: 'navarra-suma' },
      { id: 'pp', acronym: 'PP', partyId: 'pp', program: 'pp' },
      { id: 'vox', acronym: 'VOX', partyId: 'vox', program: 'vox' },
      OTHERS,
    ],
    groups: { GS: 'psoe', GP: 'pp', GVOX: 'vox', GCs: 'cs', 'GCUP-EC-GC': 'podemos', GR: 'erc', 'GEH Bildu': 'bildu', 'GV (EAJ-PNV)': 'pnv' },
    split: ['GMx', 'GPlu'],
    lists: [
      ...LEAD_LISTS,
      [/^CUP/i, 'cup'],
      [/MÁS PAÍS/i, 'mas-pais'],
      [/COMPROM/i, 'compromis'],
      [/\(PDeCAT\)/i, 'pdecat'],
      [/JxCat|JUNTS/i, 'junts'],
      [/TERUEL/i, 'teruel-existe'],
      // The joint list of NC and CC: «NC-CCa-PNC» elected the deputies of NC (Las Palmas), «CCa-PNC-NC» the deputy of CC.
      [/^NC-/i, 'nc'],
      [/^CCa/i, 'cc'],
      [/^UP$|^ECP|^EC-UP/i, 'podemos'],
      [/^PP-/i, 'pp'],
      ...COMMON_LISTS,
    ],
  },
  {
    id: 'xv',
    note: 'Podemos cuenta aparte desde diciembre de 2023 y Compromís desde julio de 2025, cuando sus diputados pasaron al Grupo Mixto.',
    roman: 'XV',
    years: '2023–2026',
    electionId: '2023/generales',
    electionLabel: 'las elecciones de 2023',
    blocs: [
      { id: 'sumar', acronym: 'Sumar', partyId: 'sumar', program: 'sumar' },
      { id: 'podemos', acronym: 'Podemos', partyId: 'podemos', program: 'sumar', inList: 'Sumar' },
      { id: 'compromis', acronym: 'Compromís', partyId: 'compromis', program: 'sumar', inList: 'Sumar' },
      { id: 'psoe', acronym: 'PSOE', partyId: 'psoe', program: 'psoe' },
      { id: 'erc', acronym: 'ERC', partyId: 'erc', program: 'erc' },
      { id: 'bildu', acronym: 'EH Bildu', partyId: 'eh-bildu', program: 'eh-bildu' },
      { id: 'bng', acronym: 'BNG', partyId: 'bng', program: 'bng' },
      { id: 'junts', acronym: 'Junts', partyId: 'junts', program: 'jxcat' },
      { id: 'pnv', acronym: 'EAJ-PNV', partyId: 'eaj-pnv', program: 'eaj-pnv' },
      { id: 'cc', acronym: 'CC', partyId: 'cc', program: 'cc' },
      { id: 'upn', acronym: 'UPN', partyId: 'upn', program: 'upn' },
      { id: 'pp', acronym: 'PP', partyId: 'pp', program: 'pp' },
      { id: 'vox', acronym: 'VOX', partyId: 'vox', program: 'vox' },
      // José Luis Ábalos, in the Grupo Mixto from February 2024.
      OTHERS,
    ],
    groups: { GS: 'psoe', GP: 'pp', GVOX: 'vox', GSUMAR: 'sumar', GR: 'erc', GJxCAT: 'junts', 'GEH Bildu': 'bildu', 'GV (EAJ-PNV)': 'pnv' },
    split: ['GMx'],
    lists: [
      // A deputy of the Sumar list in the Grupo Mixto is a deputy of Podemos, except the ones in `deputies`.
      [/^SUMAR$/i, 'podemos'],
      [/JUNTS/i, 'junts'],
      [/^CCa$/i, 'cc'],
      ...COMMON_LISTS,
    ],
    // Before the groups, the deputies of the Sumar list are deputies of Sumar.
    noGroupLists: [[/^SUMAR$/i, 'sumar']],
    deputies: { 'Micó Micó, Àgueda': 'compromis' },
  },
];

export const legislatureById = (id: string) => LEGISLATURES.find((legislature) => legislature.id === id);

/**
 * The legislatures before the open data (I to IX, 1979–2011). The «Diario de Sesiones» of each session of the plenary
 * gives only the totals of each vote, not the vote of each deputy: `scripts/congreso/diarios.ts` reads them into
 * `src/data/congreso/<id>/totales.json`. `sessions` is the number of the last Diario of the plenary (`PL_<nnn>.PDF`).
 */
export interface TotalsLegislatureConfig {
  id: string;
  roman: string;
  /** The number in the paths of the Diario: `L9`. */
  number: number;
  years: string;
  electionId: string;
  electionLabel: string;
  sessions: number;
}

const totalsLegislature = (number: number, roman: string, years: string, election: string, sessions: number): TotalsLegislatureConfig => ({
  id: roman.toLowerCase(),
  roman,
  number,
  years,
  electionId: `${election}/generales`,
  electionLabel: `las elecciones de ${election}`,
  sessions,
});

export const TOTALS_LEGISLATURES: TotalsLegislatureConfig[] = [
  totalsLegislature(1, 'I', '1979–1982', '1979', 255),
  totalsLegislature(2, 'II', '1982–1986', '1982', 281),
  totalsLegislature(3, 'III', '1986–1989', '1986', 208),
  totalsLegislature(4, 'IV', '1989–1993', '1989', 265),
  totalsLegislature(5, 'V', '1993–1996', '1993', 197),
  totalsLegislature(6, 'VI', '1996–2000', '1996', 286),
  totalsLegislature(7, 'VII', '2000–2004', '2000', 310),
  totalsLegislature(8, 'VIII', '2004–2008', '2004', 315),
  totalsLegislature(9, 'IX', '2008–2011', '2008', 279),
];

export interface LegislatureRef {
  id: string;
  roman: string;
  years: string;
  electionId: string;
  electionLabel: string;
  /** True for X–XV (party-by-party open data); false for I–IX (plenary totals only). */
  hasPartyVotes: boolean;
}

/** The Congress legislature produced by a general election (`2023/generales` -> XV, `1979/generales` -> I). */
export function legislatureByElectionId(electionId: string): LegislatureRef | undefined {
  const full = LEGISLATURES.find((legislature) => legislature.electionId === electionId);
  if (full) {
    return {
      id: full.id,
      roman: full.roman,
      years: full.years,
      electionId: full.electionId,
      electionLabel: full.electionLabel,
      hasPartyVotes: true,
    };
  }
  const totals = TOTALS_LEGISLATURES.find((legislature) => legislature.electionId === electionId);
  if (totals) {
    return {
      id: totals.id,
      roman: totals.roman,
      years: totals.years,
      electionId: totals.electionId,
      electionLabel: totals.electionLabel,
      hasPartyVotes: false,
    };
  }
  return undefined;
}
