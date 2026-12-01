/**
 * The animated GIF of a canvas animation. It draws each frame on the big canvas, copies it at a smaller size and
 * encodes it with gifenc. Every browser can do it: it needs no recorder and no codec.
 * One palette for all the frames, taken from the final image: the colors do not flicker from frame to frame.
 * The image of the simulator (`simulator-gif.ts`) and the image of the map of /resultados/ use it.
 * A page loads this module only when the reader asks for a GIF.
 */
import { GIFEncoder, applyPalette, quantize } from 'gifenc';
import type { CanvasAnimation } from './canvas-video';

/** 12.5 frames each second: a GIF counts time in hundredths, so 80 ms is exact. */
const FRAME_MS = 80;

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

  const palette = quantize(pixels(), 256);
  const gif = GIFEncoder();
  const frames = Math.ceil((animation.movingSeconds * 1000) / FRAME_MS);
  for (let frame = 0; frame < frames; frame += 1) {
    if (stop()) return null;
    const data = pixels((frame * FRAME_MS) / 1000);
    gif.writeFrame(applyPalette(data, palette), small.width, small.height, { palette, delay: FRAME_MS, repeat: 0 });
    onProgress(frame / frames);
    // Give the page a moment to paint the preview and the progress.
    await new Promise((resolve) => setTimeout(resolve, 0));
  }
  // The final image stays still, then the GIF starts again.
  const hold = Math.round((animation.seconds - animation.movingSeconds) * 1000);
  gif.writeFrame(applyPalette(pixels(), palette), small.width, small.height, { palette, delay: hold });
  gif.finish();
  onProgress(1);
  return new Blob([gif.bytes()], { type: 'image/gif' });
};
