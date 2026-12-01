/**
 * Grupos del Senado de la XV Legislatura (elecciones generales del 23 de julio de 2023).
 *
 * El Senado de la XV Legislatura cuenta con 266 escaños: 208 elegidos directamente el 23J
 * (`seats2023`) y 58 designados por los parlamentos autonómicos (`seatsAutonomous`, art. 69.5 CE).
 *
 * `seatsNow` es la suma por partido de origen (`seats2023 + seatsAutonomous`): PP 143 (120 + 23),
 * PSOE 91 (72 + 19, incluido PSC), Vox 5 (0 + 5), EH Bildu 5 (4 + 1), EAJ-PNV 5 (4 + 1),
 * ERC 4 (3 + 1), Junts 4 (1 + 3), BNG 1 (0 + 1), CC 1 (0 + 1), Compromís 1 (0 + 1),
 * Sumar / Más Madrid 1 (0 + 1), Geroa Bai 1 (0 + 1), UPN 1 (1 + 0), ASG 1 (1 + 0), AHI 1 (1 + 0)
 * y Eivissa i Formentera al Senat 1 (1 + 0).
 *
 * El orden es solo visual: recorre el hemiciclo de izquierda a derecha.
 */
import type { SenateGroup } from '@/lib/election-data';

export const SENATE_SEATS = 266;
/** Senadores elegidos directamente en circunscripciones provinciales e insulares. */
export const SENATE_ELECTED_SEATS = 208;
/** Senadores designados por los parlamentos de las comunidades autónomas (art. 69.5 CE). */
export const SENATE_AUTONOMOUS_SEATS = 58;
/** Mayoría absoluta: mitad más uno de los escaños (veto del art. 90.2 y art. 155 CE). */
export const SENATE_ABSOLUTE_MAJORITY = 134;
/** Mayoría de tres quintos (art. 167 CE, reforma constitucional y órganos constitucionales). */
export const SENATE_THREE_FIFTHS = 160;
/** Mayoría de dos tercios (art. 168 CE, reforma constitucional agravada). */
export const SENATE_TWO_THIRDS = 178;

export const senateGroups: SenateGroup[] = [
  {
    id: 'sumar',
    acronym: 'SUMAR',
    name: 'Sumar (Más Madrid)',
    seatsNow: 1,
    seats2023: 0,
    seatsAutonomous: 1,
    color: '#e6007e',
    programId: 'sumar',
  },
  {
    id: 'compromis',
    acronym: 'Compromís',
    name: 'Compromís',
    seatsNow: 1,
    seats2023: 0,
    seatsAutonomous: 1,
    color: '#f0861e',
    programId: 'sumar',
  },
  {
    id: 'psoe',
    acronym: 'PSOE',
    name: 'Partido Socialista Obrero Español',
    seatsNow: 91,
    seats2023: 72,
    seatsAutonomous: 19,
    color: '#e30613',
    programId: 'psoe',
  },
  {
    id: 'erc',
    acronym: 'ERC',
    name: 'Esquerra Republicana de Catalunya',
    seatsNow: 4,
    seats2023: 3,
    seatsAutonomous: 1,
    color: '#ffa51f',
    programId: 'erc',
  },
  {
    id: 'bildu',
    acronym: 'EH Bildu',
    name: 'Euskal Herria Bildu',
    seatsNow: 5,
    seats2023: 4,
    seatsAutonomous: 1,
    color: '#00c1a2',
    programId: 'eh-bildu',
  },
  {
    id: 'bng',
    acronym: 'BNG',
    name: 'Bloque Nacionalista Galego',
    seatsNow: 1,
    seats2023: 0,
    seatsAutonomous: 1,
    color: '#5bb5e6',
    programId: 'bng',
  },
  {
    id: 'geroa',
    acronym: 'Geroa Bai',
    name: 'Geroa Bai',
    seatsNow: 1,
    seats2023: 0,
    seatsAutonomous: 1,
    color: '#3a5a98',
    programId: 'geroa-bai',
  },
  {
    id: 'asg',
    acronym: 'ASG',
    name: 'Agrupación Socialista Gomera',
    seatsNow: 1,
    seats2023: 1,
    seatsAutonomous: 0,
    color: '#d21a1a',
  },
  {
    id: 'junts',
    acronym: 'Junts',
    name: 'Junts per Catalunya',
    seatsNow: 4,
    seats2023: 1,
    seatsAutonomous: 3,
    color: '#00a99d',
    programId: 'jxcat',
  },
  {
    id: 'pnv',
    acronym: 'EAJ-PNV',
    name: 'Partido Nacionalista Vasco',
    seatsNow: 5,
    seats2023: 4,
    seatsAutonomous: 1,
    color: '#2e8b57',
    programId: 'eaj-pnv',
  },
  {
    id: 'cc',
    acronym: 'CC',
    name: 'Coalición Canaria',
    seatsNow: 1,
    seats2023: 0,
    seatsAutonomous: 1,
    color: '#f4d03f',
    programId: 'cc',
  },
  {
    id: 'ahi',
    acronym: 'AHI',
    name: 'Agrupación Herreña Independiente',
    seatsNow: 1,
    seats2023: 1,
    seatsAutonomous: 0,
    color: '#009c4c',
  },
  {
    id: 'upn',
    acronym: 'UPN',
    name: 'Unión del Pueblo Navarro',
    seatsNow: 1,
    seats2023: 1,
    seatsAutonomous: 0,
    color: '#1b4a8a',
    programId: 'upn',
  },
  {
    id: 'pp',
    acronym: 'PP',
    name: 'Partido Popular',
    seatsNow: 143,
    seats2023: 120,
    seatsAutonomous: 23,
    color: '#1d84ce',
    programId: 'pp',
  },
  {
    id: 'vox',
    acronym: 'VOX',
    name: 'Vox',
    seatsNow: 5,
    seats2023: 0,
    seatsAutonomous: 5,
    color: '#63be21',
    programId: 'vox',
  },
  {
    id: 'otros',
    acronym: 'Otros',
    name: 'Eivissa i Formentera al Senat',
    seatsNow: 1,
    seats2023: 1,
    seatsAutonomous: 0,
    color: '#8a857a',
  },
];
