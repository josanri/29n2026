import type { APIRoute } from 'astro';
import { getGeneralElection } from '@/lib/general-election';
import { renderSphereSvg } from '@/lib/sphere-svg';

export const GET: APIRoute = () => renderSphereSvg(getGeneralElection('2004/generales').sphere.dots);
