/**
 * On-demand renderer for `<election>/partidos/<party>/bloque/<n>/index.md`.
 *
 * Reads only one line from the per-party bundle `<election>/partidos/<party>/bloques.json`,
 * packed at build time by `integrations/markdown-pages.mjs`. This replaces the static per-block
 * `index.md` files with one bundle per party while keeping every URL and response byte-for-byte
 * identical for AI agents and keeping all block HTML pages static and in the sitemap.
 */

export const BLOCK_MD = /^(.*\/partidos\/[a-z0-9-]+)\/bloque\/(\d+)\/index\.md$/;

/** Extract the single Markdown document for block `id` from a line-indexed `bloques.json` file. */
export function parseBlockMarkdown(text: string, id: string): string | null {
  const marker = `\n${JSON.stringify(id)}:`;
  const start = text.indexOf(marker);
  if (start < 0) return null;
  const valueStart = start + marker.length;
  const valueEnd = text.indexOf('\n', valueStart);
  const raw = (valueEnd < 0 ? text.slice(valueStart) : text.slice(valueStart, valueEnd)).replace(/,$/, '');
  return JSON.parse(raw) as string;
}
