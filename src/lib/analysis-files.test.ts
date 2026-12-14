/**
 * «Las claves» are data (`src/data/<election>/analysis.json`), so no type checks them: this test does. Each party has a
 * list of findings with a title, a text and the numbers of the measures that support it.
 */
import { describe, expect, it } from 'vitest';

const FILES = import.meta.glob<unknown>('/src/data/**/analysis.json', { eager: true, import: 'default' });

const problems = (path: string, file: unknown): string[] => {
  if (typeof file !== 'object' || file === null) return [`${path}: not an object`];
  const { keyFindingsByParty, ...rest } = file as Record<string, unknown>;
  const errors = Object.keys(rest)
    .filter((key) => key !== 'nota')
    .map((key) => `${path}: unknown field «${key}»`);
  if (typeof keyFindingsByParty !== 'object' || keyFindingsByParty === null) return [...errors, `${path}: no keyFindingsByParty`];
  for (const [party, findings] of Object.entries(keyFindingsByParty)) {
    if (!Array.isArray(findings)) {
      errors.push(`${path} ${party}: not a list`);
      continue;
    }
    findings.forEach((finding, index) => {
      const { title, text, measureNumbers, ...extra } = finding ?? {};
      const where = `${path} ${party} #${index + 1}`;
      if (typeof title !== 'string' || !title.trim()) errors.push(`${where}: no title`);
      if (typeof text !== 'string' || !text.trim()) errors.push(`${where}: no text`);
      if (!Array.isArray(measureNumbers) || !measureNumbers.every((n) => Number.isInteger(n) && n > 0)) errors.push(`${where}: bad measureNumbers`);
      if (Object.keys(extra).length) errors.push(`${where}: unknown fields ${Object.keys(extra).join(', ')}`);
    });
  }
  return errors;
};

describe('the files of «Las claves»', () => {
  it('exist', () => {
    expect(Object.keys(FILES).length).toBeGreaterThan(50);
  });

  it('have the shape of KeyFinding', () => {
    expect(Object.entries(FILES).flatMap(([path, file]) => problems(path, file))).toEqual([]);
  });
});
