/**
 * Offline MP4 video generator for the simulator: the animation of `simulator-image.ts`, encoded by
 * `encodeCanvasVideo` (WebCodecs and `mp4-muxer`, see `canvas-video.ts`).
 * The page loads this module only when the reader asks for a video.
 */
import { encodeCanvasVideo } from './canvas-video';
import { IMAGE_ANIMATION_SECONDS, IMAGE_FORMATS, IMAGE_MOVING_SECONDS, drawSimulatorImage, type ImageInput } from './simulator-image';

/**
 * Encodes the simulator animation as a standard H.264 MP4 (`video/mp4`).
 * Returns `null` when stopped by the caller or when the browser cannot encode H.264 with WebCodecs.
 */
export const makeSimulatorVideo = (
  canvas: HTMLCanvasElement,
  input: ImageInput,
  onProgress: (share: number) => void,
  stop: () => boolean = () => false,
): Promise<Blob | null> => {
  const { width, height } = IMAGE_FORMATS[input.format];
  return encodeCanvasVideo(
    canvas,
    {
      width,
      height,
      seconds: IMAGE_ANIMATION_SECONDS,
      movingSeconds: IMAGE_MOVING_SECONDS,
      draw: (time) => drawSimulatorImage(canvas, input, time),
    },
    onProgress,
    stop,
  );
};
