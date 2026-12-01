import type { APIRoute } from 'astro';
import { publishedPrograms } from '@/lib/programs';
import { renderSearchIndex } from '@/lib/search-index';

export const GET: APIRoute = () => renderSearchIndex(publishedPrograms);
