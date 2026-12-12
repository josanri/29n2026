/**
 * The image of the map of «Por territorio» (/resultados/), drawn on a canvas: the map that the page shows (Spain, the
 * municipalities of a province or the districts of a city) with its colors, its figures and its legend, a title and
 * the band of the site. It has the sizes and the themes of the image of the simulator (`simulator-image.ts`), and a
 * PNG can have twice the pixels (`scale`). The map is vector paths, so it stays sharp at any size.
 * The video and the GIF draw its frames: the empty map, then the places fill in from west to east, and the figures
 * appear at the end. Colors: `ink`, `paper` and `pending` follow the theme of the image, not the theme of the page.
 */
import { BODY, DISPLAY, HIGHLIGHT, IMAGE_FORMATS, ON_HIGHLIGHT, THEMES, type ImageFormat, type ImageTheme } from './simulator-image';
import { DUO_FOOT_BAND } from './party-paint';

/** A color of the map: a party color, or `ink`, `paper` or `pending` (the grey of «sin escrutar») of the theme. */
export type MapColor = string;

export interface MapRampStop {
  color: MapColor;
  /** The intensity of the color over the paper, 0 to 1. */
  opacity: number;
  /** The place of the stop on the bar, 0 (left) to 1 (right). */
  at: number;
}

/** A row of the legend: the page writes it as HTML, and the image draws it. */
export type MapLegendItem =
  | { kind: 'line'; text: string }
  | { kind: 'note'; text: string }
  | { kind: 'swatch'; color: MapColor; /** A second color: a band of it at the top of the swatch. */ color2?: string; opacity?: number; text: string }
  | { kind: 'ramp'; stops: MapRampStop[]; low: string; high: string };

/** A place of the map: its path (in the units of `viewBox`), its color and the center of its box. */
export interface MapShape {
  d: string;
  fill: MapColor;
  /** A second color: a band of it at the top of the place (a party with two colors). */
  fill2?: string;
  opacity: number;
  cx: number;
  cy: number;
  /** The box of the path: a tall image moves the insets under the mainland, and it needs the size of the mainland. */
  box?: { x: number; y: number; width: number; height: number };
  /** Shared land: paper with a dashed border. */
  dashed?: boolean;
  evenOdd?: boolean;
}

export interface MapFrame {
  x: number;
  y: number;
  width: number;
  height: number;
}

/** A text of the map: a figure of a change (`gain`, `loss`), the name of an inset (`label`) or of a city (`city`). */
export interface MapText {
  x: number;
  y: number;
  text: string;
  /** The size of the font in the units of `viewBox`. */
  size: number;
  kind: 'gain' | 'loss' | 'label' | 'city';
}

export interface MapImageInput {
  format: ImageFormat;
  theme: ImageTheme;
  /** 1, or 2 for a PNG with twice the pixels: the same layout, sharper. */
  scale: number;
  /** The text of the yellow label above the title. */
  kicker: string;
  title: string;
  /** The title when the reader leaves it empty. */
  defaultTitle: string;
  /** Under the title: the place and the counted share. */
  subtitle: string;
  viewBox: { x: number; y: number; width: number; height: number };
  /** `province`: the map of Spain, with thicker borders. `town`: many small places, with thin borders. */
  borders: 'province' | 'town';
  shapes: MapShape[];
  frames: MapFrame[];
  texts: MapText[];
  /** The outline of the selected place, if there is one. */
  outline?: { d: string; evenOdd?: boolean };
  /**
   * A map that is already an image, drawn in place of `shapes` (which is then empty): the map on OpenStreetMap, with
   * its shapes and no tiles, on a transparent background. `viewBox` is then its size in pixels. With `order` (the
   * same picture with each shape in its own color, #000001, #000002…), the video fills in the shapes one by one from
   * west to east, as with `shapes`; without it, the picture shows from west to east.
   */
  raster?: { image: CanvasImageSource; width: number; height: number; order?: CanvasImageSource };
  legend: MapLegendItem[];
  /** The source of the data, in the band. */
  source: string;
  brand: string;
  /** The address of the page, without «https://». */
  address: string;
}

/** The grey of `--color-pending` in `src/styles/tokens.css`, in each theme. */
const PENDING: Record<ImageTheme, string> = { light: '#a6a6a6', dark: '#5c5c5c' };

// ---- The animation of the video ----
const INTRO = 0.5;
const SWEEP = 2.8;
const APPEAR = 0.5;
const LEGEND_FADE = 0.6;
const POP_SPREAD = 0.6;
const POP = 0.4;
const HOLD = 2.6;
/** The part of the animation that moves. After it, the final image stays still for `HOLD` seconds. */
export const MAP_MOVING_SECONDS = INTRO + SWEEP + APPEAR + POP_SPREAD + POP;
/** The length of the video, in seconds. */
export const MAP_ANIMATION_SECONDS = MAP_MOVING_SECONDS + HOLD;
/** The GIF is smaller than the image, so that the file stays small enough for a message. */
export const MAP_GIF_SCALE = 0.6;

const clamp01 = (value: number) => Math.min(1, Math.max(0, value));
const easeOutBack = (x: number) => 1 + 2.70158 * (x - 1) ** 3 + 1.70158 * (x - 1) ** 2;
const easeOutCubic = (x: number) => 1 - (1 - x) ** 3;

/** The size of the image in pixels. */
export const mapImageSize = (input: Pick<MapImageInput, 'format' | 'scale'>) => ({
  width: IMAGE_FORMATS[input.format].width * input.scale,
  height: IMAGE_FORMATS[input.format].height * input.scale,
});

/** A color of the map in the theme of the image. */
export const resolveMapColor = (color: MapColor, theme: ImageTheme) =>
  color === 'ink' ? THEMES[theme].ink : color === 'paper' ? THEMES[theme].paper : color === 'pending' ? PENDING[theme] : color;

const hexRgb = (hex: string) => {
  const value = hex.replace('#', '');
  const full = value.length === 3 ? [...value].map((char) => char + char).join('') : value;
  return [0, 2, 4].map((start) => parseInt(full.slice(start, start + 2), 16));
};

/** A color at an intensity over the paper of the theme, as one solid color (for the legend). */
const mixMapColor = (color: MapColor, opacity: number, theme: ImageTheme) => {
  const base = resolveMapColor(color, theme);
  if (opacity >= 1 || !/^#([0-9a-f]{3}|[0-9a-f]{6})$/i.test(base)) return base;
  const paper = hexRgb(THEMES[theme].paper);
  const rgb = hexRgb(base).map((channel, index) => Math.round(paper[index] + (channel - paper[index]) * opacity));
  return `rgb(${rgb.join(', ')})`;
};

/** The paths of an input, made once: the video draws them in every frame. */
const pathCache = new WeakMap<MapImageInput, Path2D[]>();
const pathsOf = (input: MapImageInput) => {
  let paths = pathCache.get(input);
  if (!paths) {
    paths = input.shapes.map((shape) => new Path2D(shape.d));
    pathCache.set(input, paths);
  }
  return paths;
};

/**
 * The frames of a raster map with `order`, at one size: the colors of the picture, and the time at which each pixel
 * starts to show (the time of its shape, by the center of the shape from west to east, as `startTimes`). A frame only
 * changes the alpha of each pixel.
 */
type RasterFrames = { width: number; height: number; colors: Uint8ClampedArray; starts: Float32Array; frame: ImageData; canvas: HTMLCanvasElement };
const rasterCache = new WeakMap<MapImageInput, RasterFrames>();
const rasterFramesOf = (input: MapImageInput, width: number, height: number): RasterFrames | null => {
  const raster = input.raster;
  if (!raster?.order || width < 1 || height < 1) return null;
  const cached = rasterCache.get(input);
  if (cached && cached.width === width && cached.height === height) return cached;
  const read = (source: CanvasImageSource, smooth: boolean) => {
    const canvas = document.createElement('canvas');
    canvas.width = width;
    canvas.height = height;
    const ctx = canvas.getContext('2d', { willReadFrequently: true })!;
    ctx.imageSmoothingEnabled = smooth;
    if (smooth) ctx.imageSmoothingQuality = 'high';
    ctx.drawImage(source, 0, 0, width, height);
    return ctx.getImageData(0, 0, width, height).data;
  };
  const colors = read(raster.image, true);
  // The order is read with no smoothing: a mixed color would be another shape.
  const order = read(raster.order, false);
  const count = width * height;
  const shapeOf = new Uint32Array(count);
  const sums = new Map<number, { x: number; n: number }>();
  for (let i = 0; i < count; i += 1) {
    if (order[i * 4 + 3] < 255) continue;
    const id = (order[i * 4] << 16) | (order[i * 4 + 1] << 8) | order[i * 4 + 2];
    if (!id) continue;
    shapeOf[i] = id;
    const sum = sums.get(id) ?? sums.set(id, { x: 0, n: 0 }).get(id)!;
    sum.x += i % width;
    sum.n += 1;
  }
  const centers = new Map([...sums].map(([id, sum]) => [id, sum.x / sum.n]));
  const xs = [...centers.values()];
  const min = xs.length ? Math.min(...xs) : 0;
  const span = (xs.length ? Math.max(...xs) : width) - min || 1;
  const starts = new Float32Array(count);
  for (let i = 0; i < count; i += 1) {
    // A pixel of no shape (a line, an edge) starts with the place under it, by its own position.
    const center = shapeOf[i] ? centers.get(shapeOf[i])! : i % width;
    starts[i] = INTRO + SWEEP * clamp01((center - min) / span);
  }
  const canvas = document.createElement('canvas');
  canvas.width = width;
  canvas.height = height;
  const frame = new ImageData(new Uint8ClampedArray(colors), width, height);
  const frames = { width, height, colors, starts, frame, canvas };
  rasterCache.set(input, frames);
  return frames;
};
/** One frame of a raster map with `order`: each pixel at the alpha of its shape at `time`. */
const drawRasterFrame = (frames: RasterFrames, time: number) => {
  const { colors, starts, frame, canvas } = frames;
  const alpha = frame.data;
  for (let i = 0, p = 3; i < starts.length; i += 1, p += 4) {
    const shown = time <= starts[i] ? 0 : time >= starts[i] + APPEAR ? 1 : easeOutCubic((time - starts[i]) / APPEAR);
    alpha[p] = colors[p] * shown;
  }
  canvas.getContext('2d')!.putImageData(frame, 0, 0);
  return canvas;
};

type Offset = { dx: number; dy: number };
const NO_OFFSET: Offset = { dx: 0, dy: 0 };
/**
 * The layout of the map in a tall image: the insets (Canarias, Ceuta and Melilla), which are at the two sides of the
 * mainland, go under it, one at each side. The mainland is narrower than the whole map, so it gets larger. Returns the
 * new box of the map and the offset of each place, frame and text. Without two insets, the map stays as it is.
 */
const stackInsets = (input: MapImageInput) => {
  const frames = input.frames;
  const inside = (x: number, y: number) => frames.findIndex((f) => x >= f.x && x <= f.x + f.width && y >= f.y && y <= f.y + f.height);
  const main = input.shapes.filter((shape) => shape.box && inside(shape.cx, shape.cy) < 0).map((shape) => shape.box!);
  if (frames.length !== 2 || !main.length) return null;
  const x0 = Math.min(...main.map((b) => b.x));
  const y0 = Math.min(...main.map((b) => b.y));
  const x1 = Math.max(...main.map((b) => b.x + b.width));
  const y1 = Math.max(...main.map((b) => b.y + b.height));
  const ordered = [...frames].sort((a, b) => a.x - b.x);
  if (ordered[0].width + ordered[1].width > x1 - x0) return null;
  const gap = 24;
  const top = y1 + gap;
  const frameOffsets = frames.map((f) => ({ dx: (f === ordered[0] ? x0 : x1 - f.width) - f.x, dy: top - f.y }));
  const offsetAt = (x: number, y: number) => {
    const index = inside(x, y);
    return index < 0 ? NO_OFFSET : frameOffsets[index];
  };
  const height = Math.max(...frames.map((f) => f.height));
  return {
    viewBox: { x: x0, y: y0, width: x1 - x0, height: top + height - y0 },
    shapeOffsets: input.shapes.map((shape) => offsetAt(shape.cx, shape.cy)),
    frameOffsets,
    textOffsets: input.texts.map((text) => offsetAt(text.x, text.y)),
  };
};

/** When each place starts to fill: from west to east, over `SWEEP` seconds. */
const startTimes = (input: MapImageInput) => {
  const xs = input.shapes.map((shape) => shape.cx);
  const min = Math.min(...xs);
  const span = Math.max(...xs) - min || 1;
  return xs.map((x) => INTRO + (SWEEP * (x - min)) / span);
};

/**
 * Draws the image. Without `time`, it draws the final image. With `time` (seconds from the start of the video), it
 * draws that frame of the animation.
 */
export const drawMapImage = (canvas: HTMLCanvasElement, input: MapImageInput, time = Infinity) => {
  const { width: W, height: H } = mapImageSize(input);
  // A new size clears the canvas and the stream of a video: change it only when it is different.
  if (canvas.width !== W) canvas.width = W;
  if (canvas.height !== H) canvas.height = H;
  const ctx = canvas.getContext('2d')!;
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.globalAlpha = 1;
  ctx.setLineDash([]);
  const theme = THEMES[input.theme];
  // One unit is one pixel of the square image. The wide image is lower, so its unit is smaller.
  const u = Math.min(W / 1080, H / 760);

  const font = (weight: number, size: number, family = BODY) => {
    ctx.font = `${weight} ${Math.round(size)}px ${family}`;
  };
  const spacing = (px: number) => {
    if ('letterSpacing' in ctx) (ctx as CanvasRenderingContext2D & { letterSpacing: string }).letterSpacing = `${px}px`;
  };
  const fitSize = (text: string, weight: number, size: number, min: number, maxWidth: number, family = BODY) => {
    let current = size;
    font(weight, current, family);
    while (ctx.measureText(text).width > maxWidth && current > min) {
      current -= 1;
      font(weight, current, family);
    }
    return current;
  };
  const clip = (text: string, maxWidth: number) => {
    if (ctx.measureText(text).width <= maxWidth) return text;
    let cut = text;
    while (cut.length > 1 && ctx.measureText(`${cut}…`).width > maxWidth) cut = cut.slice(0, -1);
    return `${cut.trimEnd()}…`;
  };
  const wrap = (text: string, maxWidth: number, maxLines: number) => {
    const lines: string[] = [];
    let line = '';
    for (const word of text.split(' ')) {
      const attempt = line ? `${line} ${word}` : word;
      if (ctx.measureText(attempt).width > maxWidth && line) {
        lines.push(line);
        line = word;
      } else {
        line = attempt;
      }
    }
    if (line) lines.push(line);
    if (lines.length > maxLines) {
      lines.length = maxLines;
      lines[maxLines - 1] = clip(`${lines[maxLines - 1]} …`, maxWidth);
    }
    return lines.map((item) => clip(item, maxWidth));
  };

  const frame = Math.round(12 * u);
  const pad = Math.round(56 * u);
  const left = pad;
  const right = W - pad;
  const contentW = right - left;

  ctx.fillStyle = theme.paper;
  ctx.fillRect(0, 0, W, H);
  ctx.textBaseline = 'alphabetic';
  ctx.textAlign = 'left';

  // ---- Header: the yellow label, the title and the place ----
  font(800, 20 * u);
  spacing(3 * u);
  const kicker = clip(input.kicker.toUpperCase(), contentW - 26 * u);
  const chipH = Math.round(38 * u);
  const chipTop = frame + Math.round(pad * 0.7);
  const chipW = ctx.measureText(kicker).width + 26 * u;
  ctx.fillStyle = HIGHLIGHT;
  ctx.fillRect(left, chipTop, chipW, chipH);
  ctx.fillStyle = ON_HIGHLIGHT;
  ctx.fillText(kicker, left + 13 * u, chipTop + chipH / 2 + 7 * u);
  spacing(0);

  // A tall image (vertical, story) has more height than the map needs: a larger title on up to two lines, a larger
  // legend (`k`), and a map almost as wide as the image.
  const tall = H / W > 1.2;
  const k = tall ? Math.min(1.7, 1 + (H / W - 1) * 0.9) : 1;
  const title = (input.title.trim() || input.defaultTitle).toUpperCase();
  let titleSize: number;
  let titleLines: string[];
  if (tall) {
    // The largest size from 112 down to 56 units at which the title fits in two lines.
    titleSize = 112 * u;
    font(900, titleSize, DISPLAY);
    titleLines = wrap(title, contentW, 2);
    while (titleSize > 56 * u && (titleLines.length > 2 || titleLines.some((line) => line.endsWith('…')))) {
      titleSize -= 2;
      font(900, titleSize, DISPLAY);
      titleLines = wrap(title, contentW, 2);
    }
  } else {
    titleSize = fitSize(title, 900, 80 * u, 44 * u, contentW, DISPLAY);
    titleLines = [clip(title, contentW)];
  }
  ctx.fillStyle = theme.ink;
  let titleBaseline = chipTop + chipH + 12 * u + titleSize * 0.8;
  titleLines.forEach((line, index) => {
    if (index) titleBaseline += titleSize * 0.92;
    ctx.fillText(line, left, titleBaseline);
  });
  let headerBottom = titleBaseline + 8 * u;
  if (input.subtitle) {
    font(600, 24 * u * k);
    ctx.fillStyle = theme.muted;
    for (const line of wrap(input.subtitle, contentW, 2)) {
      headerBottom += 30 * u * k;
      ctx.fillText(line, left, headerBottom);
    }
  }

  // ---- Band of the site, at the bottom ----
  const bandH = Math.round(108 * u);
  const bandTop = H - frame - bandH;
  ctx.fillStyle = HIGHLIGHT;
  ctx.fillRect(0, bandTop, W, H - bandTop);
  ctx.fillStyle = theme.ink;
  ctx.fillRect(0, bandTop - frame / 2, W, frame / 2);
  ctx.fillStyle = ON_HIGHLIGHT;
  ctx.textAlign = 'right';
  font(700, 18 * u);
  ctx.fillText('Más resultados en', right, bandTop + bandH / 2 - 10 * u);
  const addressSize = fitSize(input.address, 800, 30 * u, 16 * u, contentW * 0.55);
  const addressW = ctx.measureText(input.address).width;
  ctx.fillText(clip(input.address, contentW * 0.55), right, bandTop + bandH / 2 + addressSize * 0.95);
  ctx.textAlign = 'left';
  const bandLeftW = contentW - Math.max(addressW, 200 * u) - 32 * u;
  fitSize(input.brand.toUpperCase(), 900, 50 * u, 30 * u, bandLeftW, DISPLAY);
  spacing(1 * u);
  ctx.fillText(input.brand.toUpperCase(), left, bandTop + bandH / 2 + 2 * u);
  spacing(0);
  fitSize(input.source, 600, 17 * u, 12 * u, bandLeftW);
  ctx.fillText(clip(input.source, bandLeftW), left, bandTop + bandH / 2 + 30 * u);

  // ---- Body: the map and the legend ----
  const bodyTop = headerBottom + 26 * u;
  const bodyBottom = bandTop - 30 * u;
  const bodyH = bodyBottom - bodyTop;
  const side = W / H > 1.4;
  const gap = 36 * u;

  /** The unit of the legend: larger in a tall image. */
  const lu = u * k;
  // The legend: the rows flow from left to right like the legend of the page. A line, a note and a bar take a row.
  const SWATCH = 22 * lu;
  const TEXT = 22 * lu;
  const ROW = 34 * lu;
  type Placed = { item: MapLegendItem; x: number; y: number; w: number; lines?: string[] };
  const layoutLegend = (width: number) => {
    const placed: Placed[] = [];
    let x = 0;
    let y = 0;
    let rowH = 0;
    const newRow = () => {
      if (x > 0) {
        y += rowH;
        x = 0;
        rowH = 0;
      }
    };
    for (const item of input.legend) {
      if (item.kind === 'swatch') {
        font(700, TEXT);
        // A long text goes on two lines, next to its swatch.
        const lines = wrap(item.text, width - SWATCH - 10 * lu, 2);
        const textW = Math.max(...lines.map((line) => ctx.measureText(line).width));
        const w = SWATCH + 10 * lu + textW;
        if (x > 0 && x + w > width) newRow();
        placed.push({ item, x, y, w, lines });
        x += w + 28 * lu;
        rowH = Math.max(rowH, ROW + (lines.length - 1) * 28 * lu);
        continue;
      }
      newRow();
      if (item.kind === 'ramp') {
        placed.push({ item, x: 0, y, w: Math.min(width, 440 * lu) });
        y += 62 * lu;
      } else {
        font(item.kind === 'line' ? 800 : 600, item.kind === 'line' ? 24 * lu : TEXT);
        const lines = wrap(item.text, width, 3);
        placed.push({ item, x: 0, y, w: width, lines });
        y += lines.length * 31 * lu + 8 * lu;
      }
    }
    newRow();
    return { placed, height: Math.max(0, y) };
  };
  const drawLegend = (placed: Placed[], ox: number, oy: number, alpha: number) => {
    if (alpha <= 0) return;
    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.textBaseline = 'middle';
    for (const { item, x, y, w, lines } of placed) {
      const px = ox + x;
      const py = oy + y;
      if (item.kind === 'swatch') {
        ctx.fillStyle = mixMapColor(item.color, item.opacity ?? 1, input.theme);
        ctx.fillRect(px, py + (ROW - SWATCH) / 2, SWATCH, SWATCH);
        if (item.color2) {
          // The band at the top, as the page paints the swatch.
          ctx.fillStyle = item.color2;
          ctx.fillRect(px, py + (ROW - SWATCH) / 2, SWATCH, SWATCH * DUO_FOOT_BAND);
        }
        ctx.strokeStyle = theme.ink;
        ctx.lineWidth = Math.max(1, 1.5 * u);
        ctx.strokeRect(px, py + (ROW - SWATCH) / 2, SWATCH, SWATCH);
        ctx.fillStyle = theme.ink;
        font(700, TEXT);
        (lines ?? [item.text]).forEach((line, index) => ctx.fillText(line, px + SWATCH + 10 * lu, py + ROW / 2 + 1 * lu + index * 28 * lu));
      } else if (item.kind === 'ramp') {
        const barH = 20 * lu;
        const gradient = ctx.createLinearGradient(px, 0, px + w, 0);
        for (const stop of item.stops) gradient.addColorStop(clamp01(stop.at), mixMapColor(stop.color, stop.opacity, input.theme));
        ctx.fillStyle = gradient;
        ctx.fillRect(px, py + 4 * lu, w, barH);
        ctx.strokeStyle = theme.ink;
        ctx.lineWidth = Math.max(1, 1.5 * u);
        ctx.strokeRect(px, py + 4 * lu, w, barH);
        ctx.fillStyle = theme.ink;
        font(600, 20 * lu);
        ctx.fillText(item.low, px, py + barH + 22 * lu);
        ctx.textAlign = 'right';
        ctx.fillText(item.high, px + w, py + barH + 22 * lu);
        ctx.textAlign = 'left';
      } else {
        ctx.fillStyle = item.kind === 'line' ? theme.ink : theme.muted;
        font(item.kind === 'line' ? 800 : 600, item.kind === 'line' ? 24 * lu : TEXT);
        (lines ?? []).forEach((line, index) => ctx.fillText(line, px, py + 15 * lu + index * 31 * lu));
      }
    }
    ctx.restore();
  };

  let mapBox: { x: number; y: number; w: number; h: number };
  let legend: ReturnType<typeof layoutLegend>;
  let legendX: number;
  let legendY: number;
  if (side) {
    const legendW = Math.min(contentW * 0.36, 400 * u);
    legend = layoutLegend(legendW);
    mapBox = { x: left, y: bodyTop, w: contentW - legendW - gap, h: bodyH };
    legendX = right - legendW;
    legendY = bodyTop + Math.max(0, (bodyH - legend.height) / 2);
  } else {
    legend = layoutLegend(contentW);
    const legendH = Math.min(legend.height, bodyH * 0.42);
    const legendGap = legendH ? gap : 0;
    // A tall image: the map goes almost to the edges, and the map and the legend are one block in the middle.
    const mapX = tall ? Math.round(pad * 0.25) : left;
    const mapW = W - 2 * mapX;
    const fitBox = (tall ? stackInsets(input)?.viewBox : undefined) ?? input.viewBox;
    const mapH = Math.min(bodyH - legendH - legendGap, tall ? (mapW / fitBox.width) * fitBox.height : Infinity);
    const top = bodyTop + Math.max(0, (bodyH - mapH - legendGap - legendH) / 2);
    mapBox = { x: mapX, y: top, w: mapW, h: mapH };
    legendX = left;
    legendY = mapBox.y + mapBox.h + legendGap;
  }

  // ---- The map ----
  const stacked = tall ? stackInsets(input) : null;
  const vb = stacked?.viewBox ?? input.viewBox;
  const shapeOffset = (index: number) => stacked?.shapeOffsets[index] ?? NO_OFFSET;
  const s = Math.min(mapBox.w / vb.width, mapBox.h / vb.height);
  const ox = mapBox.x + (mapBox.w - vb.width * s) / 2 - vb.x * s;
  const oy = mapBox.y + (mapBox.h - vb.height * s) / 2 - vb.y * s;
  const paths = pathsOf(input);
  const starts = Number.isFinite(time) ? startTimes(input) : [];
  const appear = (index: number) => (Number.isFinite(time) ? easeOutCubic(clamp01((time - starts[index]) / APPEAR)) : 1);
  const border = (input.borders === 'province' ? 1.3 : 0.6) * u;

  ctx.save();
  /** The transform of the map, moved by the offset of a place or a frame that a tall image stacks. */
  const place = (offset: Offset) => ctx.setTransform(s, 0, 0, s, ox + offset.dx * s, oy + offset.dy * s);
  place(NO_OFFSET);
  // With `order`, the final image takes the same pixels as the frames of the video: the last frame and the still image
  // are the same, so a GIF does not jump when it starts again.
  const frames = input.raster ? rasterFramesOf(input, Math.round(input.raster.width * s), Math.round(input.raster.height * s)) : null;
  if (input.raster && frames) {
    // The shapes one by one, from west to east.
    ctx.drawImage(drawRasterFrame(frames, time), 0, 0, input.raster.width, input.raster.height);
  } else if (input.raster) {
    const { image, width, height } = input.raster;
    const shown = Number.isFinite(time) ? clamp01((time - INTRO) / (SWEEP + APPEAR)) : 1;
    if (shown > 0) {
      ctx.save();
      ctx.beginPath();
      ctx.rect(0, 0, width * shown, height);
      ctx.clip();
      ctx.imageSmoothingQuality = 'high';
      ctx.drawImage(image, 0, 0, width, height);
      ctx.restore();
    }
  }
  // The colors first, then every border on top: a color never covers the border of the next place.
  input.shapes.forEach((shape, index) => {
    if (shape.fill === 'paper') return;
    const alpha = shape.opacity * appear(index);
    if (alpha <= 0) return;
    ctx.globalAlpha = alpha;
    ctx.fillStyle = resolveMapColor(shape.fill, input.theme);
    place(shapeOffset(index));
    ctx.fill(paths[index], shape.evenOdd ? 'evenodd' : 'nonzero');
    if (shape.fill2 && shape.box) {
      // The band of the second color at the top of the box, cut to the place.
      const { x, y, width, height } = shape.box;
      ctx.save();
      ctx.clip(paths[index], shape.evenOdd ? 'evenodd' : 'nonzero');
      ctx.fillStyle = shape.fill2;
      ctx.fillRect(x, y, width, height * DUO_FOOT_BAND);
      ctx.restore();
    }
  });
  ctx.globalAlpha = 1;
  ctx.strokeStyle = theme.ink;
  ctx.lineJoin = 'round';
  ctx.lineWidth = border / s;
  input.shapes.forEach((shape, index) => {
    ctx.setLineDash(shape.dashed ? [(3 * u) / s, (3 * u) / s] : []);
    place(shapeOffset(index));
    ctx.stroke(paths[index]);
  });
  ctx.setLineDash([]);
  ctx.lineWidth = (1.6 * u) / s;
  input.frames.forEach((box, index) => {
    place(stacked?.frameOffsets[index] ?? NO_OFFSET);
    ctx.strokeRect(box.x, box.y, box.width, box.height);
  });
  place(NO_OFFSET);
  if (input.outline) {
    const outline = new Path2D(input.outline.d);
    ctx.strokeStyle = theme.ink;
    ctx.lineWidth = (7 * u) / s;
    ctx.stroke(outline);
    ctx.strokeStyle = HIGHLIGHT;
    ctx.lineWidth = (3.5 * u) / s;
    ctx.stroke(outline);
  }
  ctx.restore();

  // The texts of the map. The figures pop in at the end, from west to east.
  const figures = input.texts.filter((text) => text.kind === 'gain' || text.kind === 'loss').sort((a, b) => a.x - b.x);
  const fillEnd = INTRO + SWEEP + APPEAR;
  input.texts.forEach((text, index) => {
    const offset = stacked?.textOffsets[index] ?? NO_OFFSET;
    const x = ox + (text.x + offset.dx) * s;
    const y = oy + (text.y + offset.dy) * s;
    if (text.kind === 'label' || text.kind === 'city') {
      font(700, Math.max(text.size * s, 13 * u) * Math.min(k, 1.3));
      ctx.fillStyle = text.kind === 'city' ? theme.ink : theme.muted;
      ctx.textAlign = text.kind === 'city' ? 'center' : 'left';
      ctx.textBaseline = 'alphabetic';
      ctx.fillText(text.text, x, y);
      return;
    }
    const rank = figures.indexOf(text);
    const start = fillEnd + (POP_SPREAD * rank) / Math.max(1, figures.length);
    const pop = Number.isFinite(time) ? clamp01((time - start) / POP) : 1;
    if (pop <= 0) return;
    const size = Math.max(text.size * s, 15 * u) * Math.min(k, 1.3) * easeOutBack(pop);
    font(800, size);
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.lineJoin = 'round';
    ctx.lineWidth = size * 0.2;
    ctx.globalAlpha = clamp01(pop * 2);
    ctx.strokeStyle = text.kind === 'gain' ? theme.paper : theme.ink;
    ctx.strokeText(text.text, x, y);
    ctx.fillStyle = text.kind === 'gain' ? theme.ink : theme.paper;
    ctx.fillText(text.text, x, y);
    ctx.globalAlpha = 1;
  });
  ctx.textAlign = 'left';
  ctx.textBaseline = 'alphabetic';

  // The legend fades in while the map fills.
  const legendAlpha = Number.isFinite(time) ? clamp01((time - INTRO) / LEGEND_FADE) : 1;
  ctx.save();
  ctx.beginPath();
  ctx.rect(legendX - 4 * u, legendY - 4 * u, W, bodyBottom - legendY + 8 * u);
  ctx.clip();
  drawLegend(legend.placed, legendX, legendY, legendAlpha);
  ctx.restore();
};
