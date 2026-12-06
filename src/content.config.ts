import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { createProgramSchema, programSchema } from './lib/program-schema';
import { debateSchema } from './lib/debate';

/** One JSON file per party program. The schema validates it and maps it to the English model.
 *  Astro caches parsed entries and only clears them when this file changes: after editing
 *  `program-schema.ts`, touch this line too (schema v3: election-scoped `documentUrl`). */
const programs = defineCollection({
  loader: glob({ pattern: '*.json', base: './src/data/2026/generales/programas' }),
  schema: programSchema,
});

const programs2023 = defineCollection({
  loader: glob({ pattern: '*.json', base: './src/data/2023/generales/programas' }),
  schema: createProgramSchema('2023/generales'),
});

/** One JSON file per debate, written by `scripts/`. Read it with `debates` from `@/lib/debates`.
 *  The same cache rule applies: after editing the schema in `debate.ts`, touch this line too (schema v1). */
const debates = defineCollection({
  loader: glob({ pattern: '*.json', base: './src/data/2026/generales/debates' }),
  schema: debateSchema,
});

/** The debates of every general election but 2026, each in `src/data/<election>/debates/`. Same schema.
 *  Read them with `debatesFor(electionId)` from `@/lib/debates`. */
const debatesArchive = defineCollection({
  loader: glob({
    pattern: ['*/generales/debates/*.json', 'repeticiones/*/generales/debates/*.json', '!2026/**'],
    base: './src/data',
  }),
  schema: debateSchema,
});

export const collections = { programs, programs2023, debates, debatesArchive };
