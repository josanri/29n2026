/**
 * The votes of the plenary of the Congress in one year of one legislature, with the votes of each party.
 * The list of votes of `/legislaturas/<id>/` and of the page of each party load one year at a time.
 */
import type { APIRoute, GetStaticPaths } from 'astro';
import { legislatureVotes, legislatureVotesById, votesOfYear } from '@/lib/congress-votes-data';

export const getStaticPaths: GetStaticPaths = () =>
  legislatureVotes.flatMap((legislature) => legislature.years.map((year) => ({ params: { legislatura: legislature.config.id, year } })));

export const GET: APIRoute = ({ params }) => {
  const legislature = legislatureVotesById(params.legislatura!)!;
  return new Response(JSON.stringify({ bloques: legislature.file.bloques, votaciones: votesOfYear(legislature, params.year!) }), {
    headers: { 'Content-Type': 'application/json; charset=utf-8' },
  });
};
