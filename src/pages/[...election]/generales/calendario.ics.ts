import type { APIRoute, GetStaticPaths } from 'astro';
import { getGeneralElection, HISTORICAL_ELECTION_IDS, type HistoricalElectionId } from '@/lib/general-election';
import { buildIcs } from '@/lib/ics';

export const getStaticPaths = (() =>
  HISTORICAL_ELECTION_IDS.map((electionId) => ({
    params: { election: electionId.replace(/\/generales$/, '') },
    props: { electionId },
  }))) satisfies GetStaticPaths;

export const GET: APIRoute = ({ props, site }) => {
  const ctx = getGeneralElection(props.electionId as HistoricalElectionId);
  const siteUrl = site ? new URL(ctx.routes.calendar(), site).href : '';
  return new Response(
    buildIcs(ctx.calendar.events, { name: `${ctx.election.name} ${ctx.election.shortName} ${ctx.election.year}`, siteUrl }),
    { headers: { 'Content-Type': 'text/calendar; charset=utf-8' } },
  );
};
