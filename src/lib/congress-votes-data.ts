/**
 * The votes of each legislature (`src/data/congreso/<legislatura>/votaciones.json`, made by
 * `scripts/congreso/votaciones.ts`), and the parties of the site that have votes.
 * The vote of each deputy (`diputados.json`) is not read here: it is the data for a seat-by-seat view of the Congress.
 */
import { LEGISLATURES, type LegislatureConfig } from '@/lib/congress-legislatures';
import type { CongressBloc, CongressVote, CongressVotesFile } from '@/lib/congress-votes';

const files = import.meta.glob<CongressVotesFile>('../data/congreso/*/votaciones.json', { eager: true, import: 'default' });
const fileById = new Map(Object.values(files).map((file) => [file.legislatura, file]));

export interface LegislatureVotes {
  config: LegislatureConfig;
  file: CongressVotesFile;
  /** The parties with at least one vote. */
  blocs: CongressBloc[];
  years: string[];
}

/** The legislatures with votes, the newest first. */
export const legislatureVotes: LegislatureVotes[] = LEGISLATURES.flatMap((config) => {
  const file = fileById.get(config.id);
  if (!file || file.votaciones.length === 0) return [];
  const blocs = config.blocs.filter((bloc) => {
    const index = file.bloques.indexOf(bloc.id);
    return file.votaciones.some((vote) => vote.b[index]);
  });
  const years = [...new Set(file.votaciones.map((vote) => vote.fecha.slice(0, 4)))].sort();
  return [{ config, file, blocs, years }];
}).reverse();

export const legislatureVotesById = (id: string) => legislatureVotes.find((legislature) => legislature.config.id === id);

/** The party of the Congress of one page of `/partidos/<id>/` in one legislature, by any of its ids. «Otros» has no page. */
export const blocForParty = (legislature: LegislatureVotes, partyIds: readonly string[]) =>
  legislature.blocs.find((bloc) => bloc.partyId && partyIds.includes(bloc.partyId));

/** The votes of one year of one legislature, for the JSON file that the browser loads. */
export const votesOfYear = (legislature: LegislatureVotes, year: string): CongressVote[] =>
  legislature.file.votaciones.filter((vote) => vote.fecha.startsWith(year));
