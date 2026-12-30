/**
 * Election-scoped data extractor runner.
 *
 * Replaces dozens of per-party scripts in `package.json` with one pattern-based command:
 *   npm run data -- <election> <target> [extra args...]
 *   npm run data -- <target> [extra args...]             (uses ELECTION env var or default 2026/generales)
 *   npm run data -- [election] --list                    (lists available targets for that election)
 *   npm run data -- --dry-run [election] <target>        (prints the commands without running them)
 *
 * Targets for an election live in `scripts/data/<election>.json` (e.g. `scripts/data/2026/generales.json`).
 * If a target is not in the manifest, the runner falls back to `scripts/programas/extract/<election>/extract_<target>.py`.
 */
import { spawnSync } from 'node:child_process';
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

export interface DataTarget {
  script: string;
  pdf?: string;
  cache?: string;
  input?: string;
  enrich?: string;
  raw?: string;
  out?: string;
  noOutputArg?: boolean;
}

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const DEFAULT_ELECTION = process.env.ELECTION || '2026/generales';
const ELECTION_RE = /^(?:repeticiones\/)?\d{4}\/[a-z0-9-]+(?:\/[a-z0-9-]+)?$/;

export function manifestPath(election: string): string {
  return join(ROOT, 'scripts', 'data', `${election}.json`);
}

export function loadManifest(election: string): Record<string, DataTarget> {
  const file = manifestPath(election);
  if (!existsSync(file)) return {};
  return JSON.parse(readFileSync(file, 'utf8')) as Record<string, DataTarget>;
}

export function buildCommands(
  election: string,
  targetId: string,
  target: DataTarget,
  extraArgs: string[] = [],
): string[][] {
  const outFile = `src/data/${election}/programas/${target.out ?? `${targetId}.json`}`;
  const scriptPath = `scripts/${target.script}`;
  const input = target.pdf
    ? `public/${election}/programas/${target.pdf}`
    : target.cache
      ? `.cache/${election}/${target.cache}`
      : target.input;

  if (target.enrich) {
    const rawFile = `.cache/${election}/${target.raw ?? `${targetId}_raw.json`}`;
    return [
      ['python', scriptPath, ...(input ? [input] : []), rawFile, ...extraArgs],
      ['python', `scripts/${target.enrich}`, rawFile, outFile],
    ];
  }

  const args = ['python', scriptPath];
  if (input) args.push(input);
  if (!target.noOutputArg) args.push(outFile);
  args.push(...extraArgs);
  return [args];
}

function readMethodNote(file: string): string | undefined {
  if (!existsSync(file)) return undefined;
  return (JSON.parse(readFileSync(file, 'utf8')) as { notaMetodo?: string }).notaMetodo;
}

/** Old extractors do not write `notaMetodo`: put back the note that the program JSON had. */
export function keepMethodNote(file: string, note: string | undefined): void {
  if (!note || !existsSync(file) || readMethodNote(file)) return;
  const json = readFileSync(file, 'utf8');
  writeFileSync(file, json.replace('{', () => `{
 "notaMetodo": ${JSON.stringify(note)},`));
}

function main() {
  const rawArgs = process.argv.slice(2);
  let dryRun = false;
  let listOnly = false;
  const positional: string[] = [];
  const extra: string[] = [];

  for (let i = 0; i < rawArgs.length; i++) {
    const arg = rawArgs[i];
    if (arg === '--dry-run' && positional.length < 2) {
      dryRun = true;
    } else if ((arg === '--list' || arg === '-l') && positional.length < 2) {
      listOnly = true;
    } else if (arg === '--') {
      extra.push(...rawArgs.slice(i + 1));
      break;
    } else if (arg.startsWith('-') && positional.length >= 1) {
      extra.push(...rawArgs.slice(i));
      break;
    } else {
      positional.push(arg);
    }
  }

  let election = DEFAULT_ELECTION;
  let targetId: string | undefined;

  if (positional.length > 0 && ELECTION_RE.test(positional[0])) {
    election = positional[0];
    targetId = positional[1];
    extra.unshift(...positional.slice(2));
  } else {
    targetId = positional[0];
    extra.unshift(...positional.slice(1));
  }

  const manifest = loadManifest(election);

  if (listOnly || !targetId) {
    const keys = Object.keys(manifest);
    console.log(`Election: ${election} (${keys.length} targets)`);
    if (keys.length) console.log(keys.join(', '));
    console.log('\nUsage: npm run data -- [year/kind[/place]] <target> [extra args...]');
    process.exit(targetId || listOnly ? 0 : 1);
  }

  const target = manifest[targetId] ?? { script: `programas/extract/${election}/extract_${targetId.replace(/-/g, '_')}.py` };
  if (!existsSync(join(ROOT, 'scripts', target.script))) {
    console.error(`Unknown target "${targetId}" for ${election} (missing scripts/${target.script}).`);
    console.error(`Run "npm run data -- ${election} --list" to see available targets.`);
    process.exit(1);
  }

  const commands = buildCommands(election, targetId, target, extra);
  const outFile = join(ROOT, 'src', 'data', election, 'programas', target.out ?? `${targetId}.json`);
  const note = dryRun ? undefined : readMethodNote(outFile);
  for (const [cmd, ...args] of commands) {
    if (dryRun) {
      console.log([cmd, ...args].join(' '));
      continue;
    }
    const result = spawnSync(cmd, args, { cwd: ROOT, stdio: 'inherit' });
    if (result.status !== 0) process.exit(result.status ?? 1);
  }
  keepMethodNote(outFile, note);
}

if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) {
  main();
}
