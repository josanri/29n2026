/**
 * The animated GIF of the simulator: the animation of `simulator-image.ts` at half size, encoded by
 * `encodeCanvasGif` (see `canvas-gif.ts`). The page loads this module only when the reader asks for a GIF.
 */
import { encodeCanvasGif } from './canvas-gif';
import { GIF_SCALE, IMAGE_ANIMATION_SECONDS, IMAGE_FORMATS, IMAGE_MOVING_SECONDS, drawSimulatorImage, type ImageInput } from './simulator-image';

/** The GIF, or null if `stop` says to stop before the end. */
export const makeSimulatorGif = (
  canvas: HTMLCanvasElement,
  input: ImageInput,
  onProgress: (share: number) => void,
  stop: () => boolean = () => false,
): Promise<Blob | null> => {
  const { width, height } = IMAGE_FORMATS[input.format];
  return encodeCanvasGif(
    canvas,
    {
      width,
      height,
      seconds: IMAGE_ANIMATION_SECONDS,
      movingSeconds: IMAGE_MOVING_SECONDS,
      draw: (time) => drawSimulatorImage(canvas, input, time),
    },
    GIF_SCALE,
    onProgress,
    stop,
  );
};
