/**
 * The animated GIF of a canvas animation. It draws each frame on the big canvas, copies it at a smaller size and
 * encodes it with gifenc. Every browser can do it: it needs no recorder and no codec.
 * One palette for all the frames, taken from the final image and from three frames of the middle of the animation:
 * the colors do not flicker from frame to frame, also while a place fades in (its mixed colors are in the palette).
 * The image of the simulator (`simulator-gif.ts`) and the image of the map of /resultados/ use it.
 * A page loads this module only when the reader asks for a GIF.
 */
import { GIFEncoder, applyPalette, quantize } from 'gifenc';
import type { CanvasAnimation } from './canvas-video';

/** 12.5 frames each second: a GIF counts time in hundredths, so 80 ms is exact. */
const FRAME_MS = 80;
/**
 * A pixel keeps the palette color of the frame before while its true color is this near to it (the sum of the three
 * channels). Without it, a color that fades in can go from one palette color to another and back: a small flicker.
 */
const KEEP_DISTANCE = 24;

/**
 * The palette indexes of a frame. A pixel with the true color of the still image takes the index of the still image.
 * Any other pixel (a place that fades in) keeps the index of the frame before while that color is still near: a fade
 * only goes toward the final color, so no pixel goes back and forth, and the last frame of the movement is the still
 * image.
 */
const steadyIndexes = (
  data: Uint8ClampedArray,
  palette: number[][],
  final: { data: Uint8ClampedArray; indexes: Uint8Array },
  previous: Uint8Array | null,
) => {
  const indexes = applyPalette(data, palette);
  for (let i = 0, p = 0; i < indexes.length; i += 1, p += 4) {
    if (data[p] === final.data[p] && data[p + 1] === final.data[p + 1] && data[p + 2] === final.data[p + 2]) {
      indexes[i] = final.indexes[i];
      continue;
    }
    if (!previous || indexes[i] === previous[i]) continue;
    const kept = palette[previous[i]];
    const distance = Math.abs(data[p] - kept[0]) + Math.abs(data[p + 1] - kept[1]) + Math.abs(data[p + 2] - kept[2]);
    if (distance <= KEEP_DISTANCE) indexes[i] = previous[i];
  }
  return indexes;
};

/** The GIF at `scale` of the size of the animation, or null if `stop` says to stop before the end. */
export const encodeCanvasGif = async (
  canvas: HTMLCanvasElement,
  animation: CanvasAnimation,
  scale: number,
  onProgress: (share: number) => void,
  stop: () => boolean = () => false,
): Promise<Blob | null> => {
  const small = document.createElement('canvas');
  small.width = Math.round(animation.width * scale);
  small.height = Math.round(animation.height * scale);
  const ctx = small.getContext('2d', { willReadFrequently: true })!;
  ctx.imageSmoothingQuality = 'high';
  const pixels = (time?: number) => {
    animation.draw(time);
    ctx.drawImage(canvas, 0, 0, small.width, small.height);
    return ctx.getImageData(0, 0, small.width, small.height).data;
  };

  // The final image, and the frames at 40, 60 and 80 % of the movement: one list of pixels for one palette.
  const samples = [pixels(), ...[0.4, 0.6, 0.8].map((share) => pixels(animation.movingSeconds * share))];
  const all = new Uint8ClampedArray(samples.reduce((sum, sample) => sum + sample.length, 0));
  samples.reduce((offset, sample) => (all.set(sample, offset), offset + sample.length), 0);
  const palette = quantize(all, 256);
  const final = { data: samples[0], indexes: applyPalette(samples[0], palette) };
  const gif = GIFEncoder();
  const frames = Math.ceil((animation.movingSeconds * 1000) / FRAME_MS);
  let previous: Uint8Array | null = null;
  for (let frame = 0; frame < frames; frame += 1) {
    if (stop()) return null;
    previous = steadyIndexes(pixels((frame * FRAME_MS) / 1000), palette, final, previous);
    gif.writeFrame(previous, small.width, small.height, { palette, delay: FRAME_MS, repeat: 0 });
    onProgress(frame / frames);
    // Give the page a moment to paint the preview and the progress.
    await new Promise((resolve) => setTimeout(resolve, 0));
  }
  // The final image stays still, then the GIF starts again.
  const hold = Math.round((animation.seconds - animation.movingSeconds) * 1000);
  gif.writeFrame(final.indexes, small.width, small.height, { palette, delay: hold });
  gif.finish();
  onProgress(1);
  return new Blob([gif.bytes()], { type: 'image/gif' });
};
