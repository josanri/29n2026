import type { APIRoute } from 'astro';
import { getGeneralElection } from '@/lib/general-election';
import { renderSearchIndex } from '@/lib/search-index';

export const GET: APIRoute = () => renderSearchIndex(getGeneralElection('1982/generales').publishedPrograms);
