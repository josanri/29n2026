import type { APIRoute, GetStaticPaths } from 'astro';
import { getGeneralElection, HISTORICAL_ELECTION_IDS, type HistoricalElectionId } from '@/lib/general-election';
import { renderSearchIndex } from '@/lib/search-index';

export const getStaticPaths = (() =>
  HISTORICAL_ELECTION_IDS.map((electionId) => ({
    params: { election: electionId.replace(/\/generales$/, '') },
    props: { electionId },
  }))) satisfies GetStaticPaths;

export const GET: APIRoute = ({ props }) =>
  renderSearchIndex(getGeneralElection(props.electionId as HistoricalElectionId).publishedPrograms);
