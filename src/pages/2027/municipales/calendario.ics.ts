import type { APIRoute } from 'astro';
import { election } from '@/data/2027/municipales/eleccion';
import { calendarEvents } from '@/data/2027/municipales/calendario';
import { buildIcs } from '@/lib/ics';
import { routesFor } from '@/lib/routes';

const routes = routesFor(election.id);

export const GET: APIRoute = ({ site }) => {
  const siteUrl = site ? new URL(routes.calendar(), site).href : '';
  return new Response(buildIcs(calendarEvents, { name: `${election.name} ${election.shortName} ${election.year}`, siteUrl }), {
    headers: { 'Content-Type': 'text/calendar; charset=utf-8' },
  });
};
