import type { APIRoute } from 'astro';
import { getGeneralElection } from '@/lib/general-election';
import { renderSearchIndex } from '@/lib/search-index';

export const GET: APIRoute = () => renderSearchIndex(getGeneralElection('repeticiones/2019/generales').publishedPrograms);
