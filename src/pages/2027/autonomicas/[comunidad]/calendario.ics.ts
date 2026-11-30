import type { APIRoute, GetStaticPaths } from 'astro';
import { defaultCalendarEvents } from '@/lib/default-calendar';
import { buildIcs } from '@/lib/ics';
import { regionalElections2027, type RegionalElection2027 } from '@/lib/regional-elections';
import { routesFor } from '@/lib/routes';

export const getStaticPaths = (() =>
  regionalElections2027.map((item) => ({ params: { comunidad: item.slug }, props: { item } }))) satisfies GetStaticPaths;

export const GET: APIRoute = ({ props, site }) => {
  const { election } = (props as { item: RegionalElection2027 }).item;
  const routes = routesFor(election.id);
  const events = defaultCalendarEvents(election.date);
  const siteUrl = site ? new URL(routes.calendar(), site).href : '';
  return new Response(buildIcs(events, { name: `${election.name} ${election.shortName} ${election.year}`, siteUrl }), {
    headers: { 'Content-Type': 'text/calendar; charset=utf-8' },
  });
};
