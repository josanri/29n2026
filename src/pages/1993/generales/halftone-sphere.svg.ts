import type { APIRoute } from 'astro';
import { sphereDots } from '@/lib/sphere';
import { renderSphereSvg } from '@/lib/sphere-svg';

export const GET: APIRoute = () => renderSphereSvg(sphereDots);
