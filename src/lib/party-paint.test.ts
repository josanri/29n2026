import { describe, expect, it } from 'vitest';
import { duoFill, duoGradientId, duoPairs, splitBackground } from './party-paint';

describe('party-paint', () => {
  it('keeps a single color as it is', () => {
    expect(splitBackground({ color: '#1d84ce' })).toBe('#1d84ce');
    expect(duoFill({ color: '#1d84ce' })).toBe('#1d84ce');
  });

  it('puts a band of the second color at the top, with a hard edge', () => {
    expect(splitBackground({ color: '#1d84ce', color2: '#f48f1d' })).toBe(
      'linear-gradient(0deg, #1d84ce 70%, #f48f1d 70%)',
    );
  });

  it('points the fill of a seat to the gradient of the pair', () => {
    const pair = { color: '#1d84ce', color2: '#f48f1d' };
    expect(duoFill(pair)).toBe(`url(#${duoGradientId(pair)})`);
    expect(duoGradientId(pair)).toBe('duo-1d84ce-f48f1d');
  });

  it('lists each pair only once', () => {
    const parties = [
      { color: '#1d84ce', color2: '#f48f1d' },
      { color: '#e30613' },
      { color: '#1d84ce', color2: '#f48f1d' },
    ];
    expect(duoPairs(parties)).toHaveLength(1);
  });
});
