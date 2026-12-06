/**
 * Paint of a party that has two colors (`color2`): a joint list such as PP+Cs, or a party whose single color
 * looks like the color of another party of the same election (UCD and PNV, ERC and Cs).
 *
 * The first color fills the shape. The second color is a band at the top, with a hard edge: `DUO_FOOT_BAND` is its
 * share of the height. A territory still reads as one color.
 * - `splitBackground`: the value of the CSS `background` for a swatch or a bar.
 * - `duoGradientId` and `duoFill`: the SVG `fill` of a seat or of a place of a map. The page writes one
 *   `<linearGradient>` for each pair (`DuoDefs.astro`).
 */

/** The share of the height that the second color takes, at the top. */
export const DUO_FOOT_BAND = 0.3;

export interface DuoColors {
  color: string;
  color2?: string | null;
}

/** A pair of colors: the main color and the second one. */
export type DuoPair = { color: string; color2: string };

const slug = (color: string) => color.replace(/[^0-9a-z]/gi, '').toLowerCase();

/** `background` of a swatch or a bar: the color itself, or the color with a band of the second color at the top. */
export const splitBackground = ({ color, color2 }: DuoColors) =>
  color2 ? `linear-gradient(0deg, ${color} ${(1 - DUO_FOOT_BAND) * 100}%, ${color2} ${(1 - DUO_FOOT_BAND) * 100}%)` : color;

/** The id of the SVG gradient or pattern of a pair of colors. */
export const duoGradientId = ({ color, color2 }: DuoPair, prefix = 'duo') =>
  `${prefix}-${slug(color)}-${slug(color2)}`;

/** `fill` of a seat: the color, or a reference to the gradient of the pair. */
export const duoFill = (party: DuoColors, prefix = 'duo') =>
  party.color2 ? `url(#${duoGradientId({ color: party.color, color2: party.color2 }, prefix)})` : party.color;

/** The pairs of colors of a list of parties, one entry for each pair. */
export const duoPairs = (parties: readonly DuoColors[]): DuoPair[] => {
  const pairs = new Map<string, DuoPair>();
  for (const party of parties) {
    if (!party.color2) continue;
    const pair = { color: party.color, color2: party.color2 };
    pairs.set(duoGradientId(pair), pair);
  }
  return [...pairs.values()];
};
