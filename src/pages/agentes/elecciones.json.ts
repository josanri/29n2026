/** Data for the AI agents of the browser (WebMCP): every election with results, and its data files. See `agent-archive.ts`. */
import type { APIRoute } from 'astro';
import { electionsIndexData } from '@/lib/agent-archive';

export const GET: APIRoute = ({ site }) =>
  new Response(JSON.stringify(electionsIndexData(site)), {
    headers: { 'Content-Type': 'application/json; charset=utf-8' },
  });
