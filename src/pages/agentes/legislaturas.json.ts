/** Data for the AI agents of the browser (WebMCP): every legislature of the Congress with votes. See `agent-archive.ts`. */
import type { APIRoute } from 'astro';
import { legislaturesIndexData } from '@/lib/agent-archive';

export const GET: APIRoute = ({ site }) =>
  new Response(JSON.stringify(legislaturesIndexData(site)), {
    headers: { 'Content-Type': 'application/json; charset=utf-8' },
  });
