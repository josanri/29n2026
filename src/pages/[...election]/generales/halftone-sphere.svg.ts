import type { APIRoute, GetStaticPaths } from 'astro';
import { getGeneralElection, HISTORICAL_ELECTION_IDS, type HistoricalElectionId } from '@/lib/general-election';
import { renderSphereSvg } from '@/lib/sphere-svg';

export const getStaticPaths = (() =>
  HISTORICAL_ELECTION_IDS.map((electionId) => ({
    params: { election: electionId.replace(/\/generales$/, '') },
    props: { electionId },
  }))) satisfies GetStaticPaths;

export const GET: APIRoute = ({ props, params }) => {
  const electionId = (props?.electionId ?? `${params?.election}/generales`) as HistoricalElectionId;
  return renderSphereSvg(getGeneralElection(electionId).sphere.dots);
};
