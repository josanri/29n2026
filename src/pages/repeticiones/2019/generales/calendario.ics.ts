import type { APIRoute } from 'astro';
import { calendarEvents } from '@/data/repeticiones/2019/generales/calendario';
import { election } from '@/data/repeticiones/2019/generales/eleccion';
import { buildIcs } from '@/lib/ics';
import { routesFor } from '@/lib/routes';

export const GET: APIRoute = ({ site }) => {
  const r = routesFor(election.id);
  const siteUrl = site ? new URL(r.calendar(), site).href : '';
  return new Response(buildIcs(calendarEvents, { name: `${election.name} ${election.shortName} ${election.year}`, siteUrl }), {
    headers: { 'Content-Type': 'text/calendar; charset=utf-8' },
  });
};
