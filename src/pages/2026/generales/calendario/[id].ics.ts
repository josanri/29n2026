import type { APIRoute, GetStaticPaths } from 'astro';
import { calendarEvents } from '@eleccion/calendario';
import type { CalendarEvent } from '@/lib/election-data';
import { buildIcs } from '@/lib/ics';
import { routes } from '@/lib/routes';

export const getStaticPaths = (() =>
  calendarEvents.map((event) => ({ params: { id: event.id }, props: { event } }))) satisfies GetStaticPaths;

/** One event of the calendar, in its own `.ics` file: the button «Apple, Outlook y otros (.ics)» of each event. */
export const GET: APIRoute = ({ props, site }) => {
  const event = props.event as CalendarEvent;
  const siteUrl = site ? new URL(routes.calendar(), site).href : '';
  return new Response(buildIcs([event], { name: event.title, siteUrl }), {
    headers: { 'Content-Type': 'text/calendar; charset=utf-8' },
  });
};
