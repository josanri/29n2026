import type { APIRoute } from 'astro';
import { election } from '@eleccion/eleccion';
import { nationalPrograms, regionalProgramsIn, regionalRegions } from '@/lib/presence';
import { announcedMeasures, publishedFirst, type Program } from '@/lib/programs';
import { routes } from '@/lib/routes';

export const GET: APIRoute = ({ site }) => {
  const origin = site ?? new URL('http://localhost:4321');
  const abs = (path: string) => new URL(path, origin).href;
  const partyLine = (party: Program) => {
    const url = abs(`${routes.party(party.id)}index.md`);
    const count = announcedMeasures(party).length;
    const status = party.hasProgram ? `${count} medidas` : 'sin programa publicado';
    return `- [${party.acronym} — ${party.partyName}](${url}) (${status})`;
  };

  const national = publishedFirst(nationalPrograms);
  const lines = [
    '---',
    `title: ${JSON.stringify(`Partidos · ${election.name} ${election.shortName}`)}`,
    `url: ${abs(routes.parties())}`,
    `description: ${JSON.stringify(`Todas las candidaturas y programas analizados para las ${election.name.toLowerCase()} del ${election.longDate}.`)}`,
    '---',
    '',
    `# Partidos · ${election.name} (${election.shortName})`,
    '',
    '## Ámbito estatal',
    '',
    ...national.map(partyLine),
    '',
    '## Ámbito autonómico',
    '',
    ...regionalRegions.flatMap((region) => [
      `### ${region}`,
      '',
      ...publishedFirst(regionalProgramsIn(region)).map(partyLine),
      '',
    ]),
  ];

  return new Response(lines.join('\n'), {
    headers: { 'Content-Type': 'text/markdown; charset=utf-8' },
  });
};
