import { existsSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';
import { buildCommands, loadManifest } from '../../scripts/data_run';

const ROOT = process.cwd();

describe('scripts/data_run', () => {
  it('resolves every 2026/generales manifest entry to existing scripts', () => {
    const manifest = loadManifest('2026/generales');
    const entries = Object.entries(manifest);
    expect(entries.length).toBeGreaterThanOrEqual(40);
    for (const [id, target] of entries) {
      expect(existsSync(join(ROOT, 'scripts', target.script)), `${id}: missing ${target.script}`).toBe(true);
      if (target.enrich) {
        expect(existsSync(join(ROOT, 'scripts', target.enrich)), `${id}: missing ${target.enrich}`).toBe(true);
      }
    }
  });

  it('builds two-step extract + enrich commands for pp', () => {
    const manifest = loadManifest('2026/generales');
    expect(buildCommands('2026/generales', 'pp', manifest.pp)).toEqual([
      ['python', 'scripts/programas/extract/2026/generales/extract_pp.py', 'public/2026/generales/programas/pp-reconstruccion-nacional.pdf', '.cache/2026/generales/pp_raw.json'],
      ['python', 'scripts/programas/extract/2026/generales/enrich_pp.py', '.cache/2026/generales/pp_raw.json', 'src/data/2026/generales/programas/pp.json'],
    ]);
  });

  it('preserves custom output filename for junts and forwards extra args', () => {
    const manifest = loadManifest('2026/generales');
    expect(buildCommands('2026/generales', 'junts', manifest.junts, ['--depurar', 'out.txt'])).toEqual([
      ['python', 'scripts/programas/extract/2026/generales/extract_junts.py', 'public/2026/generales/programas/junts-programa-electoral-29n-2026.pdf', 'src/data/2026/generales/programas/jxcat.json', '--depurar', 'out.txt'],
    ]);
  });
});
