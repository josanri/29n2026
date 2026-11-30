import type { APIRoute, GetStaticPaths } from 'astro';
import { election } from '@/data/2027/municipales/eleccion';
import { calendarEvents } from '@/data/2027/municipales/calendario';
import type { CalendarEvent } from '@/lib/election-data';
import { buildIcs } from '@/lib/ics';
import { routesFor } from '@/lib/routes';

const routes = routesFor(election.id);

export const getStaticPaths = (() =>
  calendarEvents.map((event) => ({ params: { id: event.id }, props: { event } }))) satisfies GetStaticPaths;

export const GET: APIRoute = ({ props, site }) => {
  const event = props.event as CalendarEvent;
  const siteUrl = site ? new URL(routes.calendar(), site).href : '';
  return new Response(buildIcs([event], { name: event.title, siteUrl }), {
    headers: { 'Content-Type': 'text/calendar; charset=utf-8' },
  });
};
