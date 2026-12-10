import type { APIRoute, GetStaticPaths } from 'astro';
import type { CalendarEvent } from '@/lib/election-data';
import { getGeneralElection, HISTORICAL_ELECTION_IDS, type HistoricalElectionId } from '@/lib/general-election';
import { buildIcs } from '@/lib/ics';

export const getStaticPaths = (() =>
  HISTORICAL_ELECTION_IDS.flatMap((electionId) => {
    const election = electionId.replace(/\/generales$/, '');
    return getGeneralElection(electionId).calendar.events.map((event) => ({
      params: { election, id: event.id },
      props: { electionId, event },
    }));
  })) satisfies GetStaticPaths;

export const GET: APIRoute = ({ props, site }) => {
  const event = props.event as CalendarEvent;
  const ctx = getGeneralElection(props.electionId as HistoricalElectionId);
  const siteUrl = site ? new URL(ctx.routes.calendar(), site).href : '';
  return new Response(buildIcs([event], { name: event.title, siteUrl }), {
    headers: { 'Content-Type': 'text/calendar; charset=utf-8' },
  });
};
