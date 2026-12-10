import type { APIRoute } from 'astro';
import { getGeneralElection } from '@/lib/general-election';
import { renderSphereSvg } from '@/lib/sphere-svg';

export const GET: APIRoute = () => renderSphereSvg(getGeneralElection('1993/generales').sphere.dots);
