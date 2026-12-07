import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

export interface RegionalPartyResult {
  acronym: string;
  name: string;
  votes: number;
  share: number;
  seats?: number;
  color: string;
  color2?: string;
}

export interface RegionalElectionResumen {
  id: string;
  communitySlug: string;
  communityName: string;
  parliament: string;
  totalSeats: number;
  year: number;
  repetition?: boolean;
  yearLabel?: string;
  date: string;
  name: string;
  shortName: string;
  sourceName: string;
  sourceUrl: string;
  href?: string;
  summaryUrl?: string;
  license?: { name: string; url: string; attribution: string; downloadedOn: string };
  census?: number | null;
  voters?: number | null;
  turnout?: number | null;
  partyVotes: number;
  valid: number;
  parties: RegionalPartyResult[];
}

export interface RegionalCatalogEntry {
  id: string;
  communitySlug: string;
  year: number;
  repetition?: boolean;
  yearLabel?: string;
  date: string;
  shortName: string;
  href?: string;
  summaryUrl: string;
}

export interface RegionalSiblingYear {
  id: string;
  label: string;
  href: string;
}

export function regionalHrefOf(entry: Pick<RegionalCatalogEntry, 'year' | 'communitySlug' | 'repetition' | 'href'>): string {
  if (entry.href) return entry.href;
  return entry.repetition
    ? `/repeticiones/${entry.year}/autonomicas/${entry.communitySlug}/resultados/`
    : `/${entry.year}/autonomicas/${entry.communitySlug}/resultados/`;
}

export function getRegionalResultPaths(repetition: boolean) {
  const catalogPath = join(process.cwd(), 'public', 'archivo', 'autonomicas', 'catalogo.json');
  if (!existsSync(catalogPath)) return [];
  const entries = (JSON.parse(readFileSync(catalogPath, 'utf8')) as { elections?: RegionalCatalogEntry[] }).elections ?? [];
  return entries
    .filter((entry) => Boolean(entry.repetition) === repetition)
    .map((entry) => {
      const file = join(process.cwd(), 'public', entry.summaryUrl.replace(/^\//, ''));
      const data = JSON.parse(readFileSync(file, 'utf8')) as RegionalElectionResumen;
      const siblingYears: RegionalSiblingYear[] = entries
        .filter((other) => other.communitySlug === entry.communitySlug)
        .sort((a, b) => b.date.localeCompare(a.date))
        .map((other) => ({
          id: other.id,
          label: other.yearLabel ?? String(other.year),
          href: regionalHrefOf(other),
        }));
      return {
        params: { year: String(entry.year), comunidad: entry.communitySlug },
        props: { data, siblingYears },
      };
    });
}
