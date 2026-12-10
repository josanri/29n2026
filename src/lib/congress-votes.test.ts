import { describe, expect, it } from 'vitest';
import { legislatureById, LEGISLATURES } from '@/lib/congress-legislatures';
import { agreement, blocOfVote, blocPosition, blocSummary, type CongressVotesFile } from '@/lib/congress-votes';
import { legislatureVotes } from '@/lib/congress-votes-data';
import { unifiedPartyById } from '@/lib/all-parties';
import { getGeneralElection } from '@/lib/general-election';

describe('blocOfVote', () => {
  const xv = legislatureById('xv')!;
  const xiv = legislatureById('xiv')!;
  const xi = legislatureById('xi')!;

  it('takes the party from the group', () => {
    expect(blocOfVote(xv, 'GS', 'X', 'PSC-PSOE')).toBe('psoe');
    expect(blocOfVote(xv, 'GSUMAR', 'X', 'SUMAR')).toBe('sumar');
    expect(blocOfVote(xiv, 'GCUP-EC-GC', 'X', 'ECP-GUANYEM EL CANVI')).toBe('podemos');
  });

  it('splits the Grupo Mixto and the Grupo Plural by list and by deputy', () => {
    expect(blocOfVote(xv, 'GMx', 'Rego Candamil, Néstor', 'BNG')).toBe('bng');
    expect(blocOfVote(xv, 'GMx', 'Belarra Urteaga, Ione', 'SUMAR')).toBe('podemos');
    expect(blocOfVote(xv, 'GMx', 'Micó Micó, Àgueda', 'SUMAR')).toBe('compromis');
    expect(blocOfVote(xiv, 'GPlu', 'X', 'MÁS PAÍS-EQUO')).toBe('mas-pais');
    expect(blocOfVote(xiv, 'GPlu', 'X', 'JxCat-JUNTS (PDeCAT)')).toBe('pdecat');
    expect(blocOfVote(xiv, 'GMx', 'Quevedo Iturbe, Pedro', 'NC-CCa-PNC')).toBe('nc');
    expect(blocOfVote(xiv, 'GMx', 'Oramas González-Moro, Ana María', 'CCa-PNC-NC')).toBe('cc');
    expect(blocOfVote(xi, 'GMx', 'Martínez Oblanca, Isidro Manuel', 'PP-FORO')).toBe('foro');
  });

  it('counts a deputy who left the group of the party as «otros»', () => {
    expect(blocOfVote(xv, 'GMx', 'Ábalos Meco, José Luis', 'PSOE')).toBe('otros');
    expect(blocOfVote(xi, 'GMx', 'Gómez de la Serna y Villacieros, Pedro Ramón', 'PP')).toBe('otros');
  });

  it('uses the list before the groups exist', () => {
    expect(blocOfVote(xv, '', 'X', 'PSIB-PSOE')).toBe('psoe');
    expect(blocOfVote(xv, '', 'X', 'SUMAR')).toBe('sumar');
    expect(blocOfVote(xv, '', 'X', 'JxCAT-JUNTS')).toBe('junts');
    expect(blocOfVote(xv, '', 'X', undefined)).toBe('otros');
  });
});

describe('blocPosition', () => {
  it('takes the option of most deputies', () => {
    expect(blocPosition([120, 0, 0, 1])).toEqual({ position: 'si', divided: false });
    expect(blocPosition([0, 0, 0, 5])).toEqual({ position: 'ausente', divided: false });
  });

  it('does not call one vote against the party a split', () => {
    expect(blocPosition([0, 136, 1, 0]).divided).toBe(false);
    expect(blocPosition([3, 1, 0, 0]).divided).toBe(false);
  });

  it('marks a real split and a tie', () => {
    expect(blocPosition([20, 6, 0, 0]).divided).toBe(true);
    expect(blocPosition([2, 2, 0, 0]).divided).toBe(true);
  });
});

describe('summaries', () => {
  const file: CongressVotesFile = {
    legislatura: 'test',
    fuente: '',
    descargado: '',
    bloques: ['a', 'b'],
    votaciones: [
      { id: '1', fecha: '2024-01-01', sesion: 1, numero: 1, titulo: '', texto: '', subtitulo: '', punto: '', totales: [0, 0, 0, 0], b: [[3, 0, 0, 0], [2, 0, 0, 0]] },
      { id: '2', fecha: '2024-01-01', sesion: 1, numero: 2, titulo: '', texto: '', subtitulo: '', punto: '', totales: [0, 0, 0, 0], b: [[3, 0, 0, 0], [0, 2, 0, 0]] },
      { id: '3', fecha: '2025-01-01', sesion: 1, numero: 1, titulo: '', texto: '', subtitulo: '', punto: '', totales: [0, 0, 0, 0], b: [[0, 0, 3, 0], [0, 0, 0, 2]] },
    ],
  };

  it('counts the positions of a party in a year', () => {
    expect(blocSummary(file, 'a')).toMatchObject({ votes: 3, si: 2, abstencion: 1 });
    expect(blocSummary(file, 'b', '2025')).toMatchObject({ votes: 1, ausente: 1 });
  });

  it('leaves out the votes where one party did not vote', () => {
    expect(agreement(file, 'a', 'b')).toEqual({ same: 1, both: 2 });
    expect(agreement(file, 'a', 'b', '2025')).toBeNull();
  });
});

describe('the legislatures', () => {
  it('give every party a page and an existing program', () => {
    for (const config of LEGISLATURES) {
      const programs = new Set(getGeneralElection(config.electionId).programs.map((program) => program.id));
      for (const bloc of config.blocs) {
        if (bloc.partyId) expect(unifiedPartyById(bloc.partyId), `${config.id} ${bloc.id}`).toBeDefined();
        if (bloc.program) expect(programs.has(bloc.program), `${config.id} ${bloc.id} ${bloc.program}`).toBe(true);
      }
    }
  });

  it('only send votes to the parties of the legislature', () => {
    for (const config of LEGISLATURES) {
      const ids = new Set(config.blocs.map((bloc) => bloc.id));
      for (const target of [...Object.values(config.groups), ...(config.noGroupLists ?? []).map(([, id]) => id), ...Object.values(config.deputies ?? {})]) {
        expect(ids.has(target), `${config.id} ${target}`).toBe(true);
      }
    }
  });
});

describe('the data of the site', () => {
  it('has the parties in the order of the legislature', () => {
    for (const { config, file } of legislatureVotes) {
      expect(file.bloques).toEqual(config.blocs.map((bloc) => bloc.id));
      for (const vote of file.votaciones) expect(vote.b).toHaveLength(config.blocs.length);
    }
  });

  it('counts every seat of every vote', () => {
    for (const { file } of legislatureVotes) {
      for (const vote of file.votaciones) {
        const seats = vote.b.reduce((sum, counts) => sum + (counts ? counts.reduce((a, b) => a + b, 0) : 0), 0);
        // A secret vote (a «suplicatorio») has no vote of any deputy.
        if (seats === 0) continue;
        // Fewer than 350 while a seat waits for its new deputy.
        expect(seats, vote.id).toBeGreaterThanOrEqual(345);
        expect(seats, vote.id).toBeLessThanOrEqual(350);
      }
    }
  });
});
