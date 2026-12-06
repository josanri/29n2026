/** The debates of the election: loading and ordering. Server only (it reads the content collection). */
import { getCollection } from 'astro:content';
import type { Debate } from './debate';

const entries = await getCollection('debates');
const archiveEntries = await getCollection('debatesArchive');

/**
 * The debates that the site shows, the newest first. A debate with no date goes last.
 * A draft (`published: false`) shows only on the dev server, so it can be checked before it goes live.
 */
const publishedNewestFirst = (list: Debate[]) =>
  list
    .filter((debate) => debate.published !== false || import.meta.env.DEV)
    .sort((a, b) => (b.date ?? '').localeCompare(a.date ?? ''));

export const debates: Debate[] = publishedNewestFirst(entries.map((entry) => entry.data));
/** The debates of one election (`<year>/generales`, `repeticiones/<year>/generales`): the folder of the file says which. */
export const debatesFor = (electionId: string): Debate[] =>
  electionId === '2026/generales'
    ? debates
    : publishedNewestFirst(
        archiveEntries
          .filter((entry) => entry.filePath?.replaceAll('\\', '/').includes(`/data/${electionId}/debates/`))
          .map((entry) => entry.data),
      );
