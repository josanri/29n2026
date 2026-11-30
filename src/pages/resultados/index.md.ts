/** The Markdown version of /resultados/, for the AI agents: the results from the files, not the empty page. See `src/lib/markdown/`. */
import type { APIRoute } from 'astro';
import { markdownResponse, resultsMarkdown } from '@/lib/markdown';

export const GET: APIRoute = ({ site }) => markdownResponse(resultsMarkdown(site));
