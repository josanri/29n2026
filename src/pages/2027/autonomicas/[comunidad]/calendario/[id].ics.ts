import type { APIRoute, GetStaticPaths } from 'astro';
import { defaultCalendarEvents } from '@/lib/default-calendar';
import type { CalendarEvent, ElectionInfo } from '@/lib/election-data';
import { buildIcs } from '@/lib/ics';
import { regionalElections2027 } from '@/lib/regional-elections';
import { routesFor } from '@/lib/routes';

export const getStaticPaths = (() =>
  regionalElections2027.flatMap(({ slug, election }) =>
    defaultCalendarEvents(election.date).map((event) => ({
      params: { comunidad: slug, id: event.id },
      props: { election, event },
    })),
  )) satisfies GetStaticPaths;

export const GET: APIRoute = ({ props, site }) => {
  const { election, event } = props as { election: ElectionInfo; event: CalendarEvent };
  const routes = routesFor(election.id);
  const siteUrl = site ? new URL(routes.calendar(), site).href : '';
  return new Response(buildIcs([event], { name: event.title, siteUrl }), {
    headers: { 'Content-Type': 'text/calendar; charset=utf-8' },
  });
};
