import { experimental_AstroContainer as AstroContainer } from 'astro/container';
import { expect, it } from 'vitest';
import { routesFor } from '@/lib/routes';
import HubResults from './HubResults.astro';

it('keeps Congress on the page when polling stations take over the poster', async () => {
  const container = await AstroContainer.create();
  const parties = [{ id: 'a', acronym: 'A', seats: 350, share: 100, change: 0, color: '#555555' }];
  const props = {
    election: { shortName: '29N', year: 2026, programs: 1, measures: 2, debates: 3, kind: 'generales' },
    routes: routesFor('2026/generales'),
    congress: { parties, seatOrder: parties, counted: 100, totalSeats: 350, turnout: 70 },
    senate: null, senateAutonomous: 0, majority: 176,
  };
  const initial = await container.renderToString(HubResults, { props: { ...props, coverage: null, final: false } });
  expect(initial).toContain('Buscar mi municipio');
  expect(initial).not.toContain('mesa a mesa');
  const published = await container.renderToString(HubResults, { props: { ...props, coverage: ['28079'], final: true } });
  expect(published).toContain('mesa a mesa');
  expect(published).toContain('Buscar mi mesa');
  expect(published).toContain('data-towns="28079"');
  expect(published).toContain('Escaños por partido');
  expect(published).not.toContain('Provisional');
});
