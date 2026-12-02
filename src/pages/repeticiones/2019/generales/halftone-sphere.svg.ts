import type { APIRoute } from 'astro';
import { getGeneralElection } from '@/lib/general-election';
import { renderSphereSvg } from '@/lib/sphere-svg';

export const GET: APIRoute = () => renderSphereSvg(getGeneralElection('repeticiones/2019/generales').sphere.dots);
