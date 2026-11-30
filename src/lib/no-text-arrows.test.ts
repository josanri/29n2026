/**
 * Rule (AGENTS.md, «Flechas»): the interface never writes an arrow as a character (→ ← ↑ ↓). It uses the icon
 * `<Icon name="arrow-right" inline />` (or `arrow-left`, `arrow-down`), which has the same stroke as the other icons.
 * Comments may mention the characters.
 */
import { readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';

const ARROWS = /[→←↑↓]/;

const filesIn = (dir: string): string[] =>
  readdirSync(dir, { withFileTypes: true }).flatMap((entry) => {
    const path = join(dir, entry.name);
    if (entry.isDirectory()) return filesIn(path);
    return /\.(astro|ts)$/.test(entry.name) && !entry.name.endsWith('.test.ts') ? [path] : [];
  });

// Removes HTML, block and line comments (a `//` inside a URL keeps its text: it follows a colon).
const withoutComments = (code: string) =>
  code
    .replace(/<!--[\s\S]*?-->/g, '')
    .replace(/\/\*[\s\S]*?\*\//g, '')
    .replace(/(^|[^:])\/\/.*$/gm, '$1');

describe('arrows in the interface', () => {
  it('no component or script writes an arrow as a character', () => {
    const offenders = filesIn(join(process.cwd(), 'src')).flatMap((file) =>
      withoutComments(readFileSync(file, 'utf8'))
        .split('\n')
        .filter((line) => ARROWS.test(line))
        .map((line) => `${file.slice(process.cwd().length + 1)}: ${line.trim()}`),
    );
    expect(offenders).toEqual([]);
  });
});
