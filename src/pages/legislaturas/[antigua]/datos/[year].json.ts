/**
 * The votes of the plenary of the Congress in one year of a legislature before the open data (I to IX): only the
 * totals, from the «Diario de Sesiones». The list of `/legislaturas/<id>/` loads one year at a time.
 * The legislatures with the vote of each deputy (X to XV) are in `../../[legislatura]/datos/`.
 */
import type { APIRoute, GetStaticPaths } from 'astro';
import { legislatureTotals, legislatureTotalsById, totalsOfYear } from '@/lib/congress-totals-data';

export const getStaticPaths: GetStaticPaths = () =>
  legislatureTotals.flatMap((legislature) => legislature.years.map((year) => ({ params: { antigua: legislature.config.id, year } })));

export const GET: APIRoute = ({ params }) => {
  const legislature = legislatureTotalsById(params.antigua!)!;
  return new Response(JSON.stringify(totalsOfYear(legislature, params.year!)), {
    headers: { 'Content-Type': 'application/json; charset=utf-8' },
  });
};
