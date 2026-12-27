import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';
import { packBlockMarkdown } from '../../integrations/markdown-pages.mjs';
import { BLOCK_MD, parseBlockMarkdown } from '../../worker/block.ts';

describe('worker block Markdown bundling', () => {
  it('matches block Markdown URLs across election shapes', () => {
    expect(BLOCK_MD.exec('/2026/generales/partidos/pp/bloque/1/index.md')?.slice(1)).toEqual([
      '/2026/generales/partidos/pp',
      '1',
    ]);
    expect(BLOCK_MD.exec('/2024/autonomicas/galicia/partidos/bng/bloque/12/index.md')?.slice(1)).toEqual([
      '/2024/autonomicas/galicia/partidos/bng',
      '12',
    ]);
    expect(BLOCK_MD.exec('/repeticiones/2019/generales/partidos/psoe/bloque/3/index.md')?.slice(1)).toEqual([
      '/repeticiones/2019/generales/partidos/psoe',
      '3',
    ]);
    expect(BLOCK_MD.exec('/2026/generales/partidos/pp/bloque/1/index.html')).toBeNull();
    expect(BLOCK_MD.exec('/2026/generales/partidos/pp/index.md')).toBeNull();
  });

  it('packs block index.md files into one line-indexed bloques.json and round-trips byte-for-byte', () => {
    const root = mkdtempSync(join(tmpdir(), 'block-pack-'));
    try {
      const partyDir = join(root, '2026', 'generales', 'partidos', 'pp');
      const blocks: Record<string, string> = {
        '1': '---\ntitle: "Bloque 1"\n---\n\n# Reparar el Estado\n\nTexto con «comillas» y "dobles".\n',
        '2': '---\ntitle: "Bloque 2"\n---\n\n# Economía\n\nMás texto.\n',
        '10': '---\ntitle: "Bloque 10"\n---\n\n# Futuro\n',
      };
      for (const [id, md] of Object.entries(blocks)) {
        const blockDir = join(partyDir, 'bloque', id);
        mkdirSync(blockDir, { recursive: true });
        writeFileSync(join(blockDir, 'index.html'), '<main><h1>Bloque</h1></main>', 'utf8');
        writeFileSync(join(blockDir, 'index.md'), md, 'utf8');
      }

      const result = packBlockMarkdown(root);
      expect(result).toEqual({ bundles: 1, packed: 3 });

      const bundlePath = join(partyDir, 'bloques.json');
      expect(existsSync(bundlePath)).toBe(true);
      const raw = readFileSync(bundlePath, 'utf8');
      expect(JSON.parse(raw)).toEqual(blocks);

      for (const [id, md] of Object.entries(blocks)) {
        expect(existsSync(join(partyDir, 'bloque', id, 'index.html'))).toBe(true);
        expect(existsSync(join(partyDir, 'bloque', id, 'index.md'))).toBe(false);
        expect(parseBlockMarkdown(raw, id)).toBe(md);
      }
      expect(parseBlockMarkdown(raw, '3')).toBeNull();
      expect(parseBlockMarkdown(raw, '99')).toBeNull();
    } finally {
      rmSync(root, { recursive: true, force: true });
    }
  });
});
