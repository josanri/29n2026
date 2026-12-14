import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { readResultsFile } from './results-files';
import { SECTIONS_FORMAT, type SectionFeed } from './results_mesas';

export type StationCoverage = 'map' | string[] | null;

interface StationSources {
  sectionIndexUrl?: string;
  sectionFeedUrl?: string;
  mesaMap?: { congreso: string };
}

function readIndex(path: string): unknown[] {
  try {
    const index = JSON.parse(readFileSync(path, 'utf8'));
    return Array.isArray(index) ? index : [];
  } catch {
    return [];
  }
}

/** A municipality is searchable only if its indexed feed contains a real count. */
export function townsWithStations(index: unknown[], load: (code: string) => SectionFeed | null): string[] {
  const towns: string[] = [];
  for (const code of new Set(index)) {
    if (typeof code !== 'string' || !/^\d{5}$/.test(code)) continue;
    const feed = load(code);
    if (feed?.format !== SECTIONS_FORMAT || feed.municipality !== code ||
        (feed.kind !== 'definitivo' && feed.kind !== 'provisional') || !Array.isArray(feed.areas)) continue;
    if (feed.areas.some(area => Array.isArray(area?.mesas) && area.mesas.some(mesa =>
      Boolean(mesa?.code) && Number.isFinite(mesa.voters) && Array.isArray(mesa.parties)))) towns.push(code);
  }
  return towns;
}

/** Check the same two independent sources as GeneralResultsPage on each build. */
export function pollingStationCoverage(electionId: string, config: StationSources): StationCoverage {
  const root = join(process.cwd(), 'public');
  const mapId = config.mesaMap?.congreso;
  const maps = join(root, 'mapas', 'mesas', 'elecciones');
  if (mapId && existsSync(join(maps, `${mapId}.json.gz`)) &&
      readIndex(join(maps, 'index.json')).some(item => (item as { id?: string })?.id === mapId)) return 'map';

  if (!config.sectionIndexUrl || !config.sectionFeedUrl) return null;
  const index = readIndex(join(root, electionId, config.sectionIndexUrl));
  const template = config.sectionFeedUrl.replace(/^\/resultados\/datos\//, '');
  const towns = townsWithStations(index, code =>
    readResultsFile<SectionFeed>(template.replace('{municipio}', code), electionId));
  return towns.length ? towns : null;
}
