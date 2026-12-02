import type { APIRoute, GetStaticPaths } from 'astro';
import { calendarEvents } from '@/data/repeticiones/2019/generales/calendario';
import { election } from '@/data/repeticiones/2019/generales/eleccion';
import type { CalendarEvent } from '@/lib/election-data';
import { buildIcs } from '@/lib/ics';
import { routesFor } from '@/lib/routes';

export const getStaticPaths = (() =>
  calendarEvents.map((event) => ({ params: { id: event.id }, props: { event } }))) satisfies GetStaticPaths;

export const GET: APIRoute = ({ props, site }) => {
  const event = props.event as CalendarEvent;
  const r = routesFor(election.id);
  const siteUrl = site ? new URL(r.calendar(), site).href : '';
  return new Response(buildIcs([event], { name: event.title, siteUrl }), {
    headers: { 'Content-Type': 'text/calendar; charset=utf-8' },
  });
};
