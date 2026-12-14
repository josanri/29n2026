import { describe, expect, it } from 'vitest';
import { canonicalPartyId, partyIdInElection } from './party-identity';

const in1982 = { kind: 'generales', year: 1982, ym: '198210' };
const municipales2023 = { kind: 'municipales', year: 2023, ym: '202305' };

describe('the id of a party', () => {
  it('joins the names of one party', () => {
    expect(['PSOE', 'PSOE-A', 'P.S.O.E.', 'PSC', 'PSE-EE', 'PSC-PSOE'].map(canonicalPartyId)).toEqual(Array(6).fill('psoe'));
    expect(['PP', 'AP-PDP', 'CP', 'UPN-PP'].map(canonicalPartyId)).toEqual(Array(4).fill('pp'));
    expect(canonicalPartyId('COMPROMÍS')).toBe('compromis');
  });

  it('keeps a different party that only looks like one', () => {
    expect(canonicalPartyId('Compromiso por Galicia')).not.toBe('compromis');
    expect(canonicalPartyId('Partido Nuevo')).toBe('partido-nuevo');
  });

  it('gives an acronym another party in one election only', () => {
    expect(partyIdInElection({ ...in1982, acronym: 'PP', id: 'x-pp' })).toBe('partido-proverista');
    expect(partyIdInElection({ ...in1982, acronym: 'AP-PDP', id: 'pp' })).toBe('pp');
    expect(partyIdInElection({ kind: 'generales', year: 1989, ym: '198910', acronym: 'PP', id: 'pp' })).toBe('pp');
    expect(partyIdInElection({ ...municipales2023, acronym: 'AM' })).toBe('erc');
    expect(partyIdInElection({ ...municipales2023, acronym: 'CM' })).toBe('junts');
    expect(partyIdInElection({ kind: 'municipales', year: 2019, ym: '201905', acronym: 'AM' })).toBe('am');
    expect(partyIdInElection({ kind: 'generales', year: 1977, ym: '197706', acronym: 'FA' })).toBe('falange-autentica');
    expect(partyIdInElection({ kind: 'generales', year: 2026, ym: '202607', acronym: 'FA' })).not.toBe('falange-autentica');
  });
});
