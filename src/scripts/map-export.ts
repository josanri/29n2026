/**
 * The dialog «Compartir el mapa» of /resultados/: an image, a video or a GIF of the map of «Por territorio», with a live
 * preview. It copies the dialog of the simulator (src/scripts/simulator.ts): the kind of file, the size, the background
 * and the title. A PNG can also have twice the pixels («Calidad»). The page gives what the map shows now
 * (`MapImageContent`); the dialog takes it when it opens, so a refresh of the data does not change an image in progress.
 */
import { MAP_ANIMATION_SECONDS, MAP_GIF_SCALE, MAP_MOVING_SECONDS, drawMapImage, mapImageSize, type MapImageInput } from '@/lib/map-image';
import { IMAGE_FORMATS, loadImageFonts, type ImageFormat, type ImageTheme } from '@/lib/simulator-image';
import { VIDEO_FPS, hasWebCodecsApi, pickMediaRecorderType, pickWebCodecsConfig, videoBitrateFor } from '@/lib/simulator-video-config';

/** What the map shows now: everything of the image except the options of the dialog. */
export type MapImageContent = Omit<MapImageInput, 'format' | 'theme' | 'scale' | 'title'> & {
  /** A part of the name of the file: «espana-mas-votado», «sevilla-psoe». */
  fileSlug: string;
  /** The text that goes with the file when the reader shares it. */
  shareText: string;
};

type FileKind = 'png' | 'video' | 'gif';
const STORAGE_KEY = 'resultados-mapa-imagen';

export const setupMapExport = (content: () => MapImageContent | null | Promise<MapImageContent | null>) => {
  const $ = <T extends Element = HTMLElement>(selector: string) => document.querySelector<T>(selector)!;
  const dialog = $<HTMLDialogElement>('#map-export');
  const form = $<HTMLFormElement>('#map-export-form');
  const canvas = $<HTMLCanvasElement>('#map-export-canvas');
  const sizeText = $<HTMLElement>('#map-export-size');
  const status = $<HTMLElement>('#map-export-status');
  const shareButton = $<HTMLButtonElement>('#map-export-share');
  const copyButton = $<HTMLButtonElement>('#map-export-copy');
  const titleInput = form.elements.namedItem('title') as HTMLInputElement;
  const fileInputs = [...form.querySelectorAll<HTMLInputElement>('input[name="file"]')];
  const qualityInputs = [...form.querySelectorAll<HTMLInputElement>('input[name="quality"]')];

  // ---- The kinds of file. PNG always; the video and the GIF only where this browser can make them ----
  const mediaRecorderType = pickMediaRecorderType();
  const mediaRecorderCan = !!mediaRecorderType && typeof canvas.captureStream === 'function';
  const mediaRecorderExtension = mediaRecorderType?.startsWith('video/mp4') ? 'mp4' : 'webm';
  const mediaRecorderMime = mediaRecorderType?.split(';')[0] ?? 'video/mp4';
  let webCodecsMp4 = hasWebCodecsApi();
  const canReadPixels = (() => {
    try {
      return !!document.createElement('canvas').getContext('2d')?.getImageData(0, 0, 1, 1);
    } catch {
      return false;
    }
  })();
  const FILES: Record<FileKind, { extension: string; type: string; noun: string; can: boolean; why: string }> = {
    png: { extension: 'png', type: 'image/png', noun: 'imagen', can: true, why: '' },
    video: {
      extension: webCodecsMp4 ? 'mp4' : mediaRecorderExtension,
      type: webCodecsMp4 ? 'video/mp4' : mediaRecorderMime,
      noun: 'vídeo',
      can: webCodecsMp4 || mediaRecorderCan,
      why: 'Este navegador no puede crear vídeo.',
    },
    gif: { extension: 'gif', type: 'image/gif', noun: 'GIF', can: canReadPixels, why: 'Este navegador no puede crear el GIF.' },
  };
  const syncFileAvailability = () => {
    for (const input of fileInputs) {
      const can = FILES[input.value as FileKind].can;
      input.disabled = !can;
      if (!can && input.checked) {
        input.checked = false;
        fileInputs.find((item) => item.value === 'png')!.checked = true;
      }
    }
    $('#map-export-video-detail').textContent = FILES.video.can
      ? `${FILES.video.extension.toUpperCase()}, ${Math.round(MAP_ANIMATION_SECONDS)} s`
      : 'No disponible';
    const note = $('#map-export-file-note');
    const unsupported = Object.values(FILES).filter((file) => !file.can);
    note.hidden = unsupported.length === 0;
    note.textContent = unsupported.map((file) => file.why).join(' ');
    if (!FILES.video.can) {
      for (const label of document.querySelectorAll<HTMLElement>('[data-map-export-label]')) label.textContent = label.dataset.mapExportLabel!;
    }
  };
  syncFileAvailability();
  if (webCodecsMp4) {
    void pickWebCodecsConfig(IMAGE_FORMATS.wide.width, IMAGE_FORMATS.wide.height).then((config) => {
      if (config) return;
      webCodecsMp4 = false;
      FILES.video.extension = mediaRecorderExtension;
      FILES.video.type = mediaRecorderMime;
      FILES.video.can = mediaRecorderCan;
      syncFileAvailability();
      if (dialog.open) render();
    });
  }

  // The kind of file, the size, the background and the quality of the last image are kept in this browser.
  try {
    const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) ?? '{}') as Record<string, string>;
    for (const [name, value] of Object.entries(saved)) {
      const input = form.querySelector<HTMLInputElement>(`input[name="${CSS.escape(name)}"][value="${CSS.escape(String(value))}"]`);
      if (input && !input.disabled) input.checked = true;
    }
    if (!saved.theme) {
      const pageTheme = document.documentElement.dataset.theme ?? (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
      form.querySelector<HTMLInputElement>(`input[name="theme"][value="${pageTheme === 'dark' ? 'dark' : 'light'}"]`)!.checked = true;
    }
  } catch {
    /* No storage: the defaults stay. */
  }

  const options = () => {
    const data = new FormData(form);
    const file = (fileInputs.find((input) => input.checked && !input.disabled)?.value ?? 'png') as FileKind;
    const quality = Number(qualityInputs.find((input) => input.checked)?.value ?? 2);
    return {
      file,
      format: String(data.get('format') ?? 'wide') as ImageFormat,
      theme: (data.get('theme') === 'dark' ? 'dark' : 'light') as ImageTheme,
      // The video and the GIF are at the normal size: an H.264 video has a maximum size, and a GIF must stay small.
      scale: file === 'png' ? quality : 1,
      quality,
      title: titleInput.value,
    };
  };

  /** What the map showed when the dialog opened. */
  let snapshot: MapImageContent | null = null;
  const imageInput = (): MapImageInput | null => {
    if (!snapshot) return null;
    const { fileSlug: _slug, shareText: _text, ...rest } = snapshot;
    const { format, theme, scale, title } = options();
    return { ...rest, format, theme, scale, title };
  };

  // The preview is the image itself: the download is the canvas that the reader sees.
  let drawn: Promise<void> = Promise.resolve();
  const render = () => {
    drawn = loadImageFonts().then(() => {
      const input = imageInput();
      if (!input) return;
      drawMapImage(canvas, input);
      const { file } = options();
      const { width, height } = mapImageSize(input);
      sizeText.textContent =
        file === 'gif'
          ? `GIF de ${Math.round(width * MAP_GIF_SCALE)} × ${Math.round(height * MAP_GIF_SCALE)} píxeles`
          : `${file === 'video' ? `Vídeo ${FILES.video.extension.toUpperCase()}` : 'Imagen PNG'} de ${width} × ${height} píxeles`;
      canvas.setAttribute('aria-label', `Vista previa: ${input.title.trim() || input.defaultTitle}. ${input.subtitle}`);
    });
    // The quality is for the PNG: the size of each quality follows the size of the image.
    const { file, format } = options();
    const base = IMAGE_FORMATS[format];
    for (const input of qualityInputs) {
      const factor = Number(input.value);
      input.disabled = file !== 'png' || busy;
      const detail = input.parentElement!.querySelector('small');
      if (detail) detail.textContent = `${base.width * factor} × ${base.height * factor}`;
    }
    $('#map-export-quality-note').hidden = file === 'png';
    renderActions();
    return drawn;
  };

  let timer = 0;
  const say = (message: string) => {
    status.textContent = message;
    clearTimeout(timer);
    timer = window.setTimeout(() => (status.textContent = ''), 4000);
  };
  const pngBlob = async () => {
    await drawn;
    return new Promise<Blob | null>((resolve) => canvas.toBlob(resolve, 'image/png'));
  };
  const fileName = (extension?: string) => {
    const { file, format, scale } = options();
    return `resultados-${snapshot?.fileSlug ?? 'mapa'}-${format}${scale > 1 ? `-${scale}x` : ''}.${extension ?? FILES[file].extension}`;
  };
  const saveFile = (blob: Blob, name: string) => {
    const link = document.createElement('a');
    link.href = URL.createObjectURL(blob);
    link.download = name;
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 1000);
  };
  const canShareType = (kind: FileKind) =>
    typeof navigator.canShare === 'function' &&
    navigator.canShare({ files: [new File([new Blob()], `prueba.${FILES[kind].extension}`, { type: FILES[kind].type })] });
  const canCopy = typeof ClipboardItem === 'function' && typeof navigator.clipboard?.write === 'function';

  // A video or a GIF takes some seconds to make. The page keeps the last one, so the reader can share it with a new tap.
  let made: { key: string; file: File } | null = null;
  const optionsKey = () => JSON.stringify({ ...options(), slug: snapshot?.fileSlug, opened });
  let opened = 0;
  let busy = false;
  let cancelled = false;

  const renderActions = () => {
    const { file } = options();
    const fresh = made?.key === optionsKey() ? made.file : null;
    $('#map-export-download-label').textContent =
      file === 'png' ? 'Descargar imagen' : file === 'video' ? `Crear vídeo (${FILES.video.extension.toUpperCase()})` : 'Crear GIF';
    $('#map-export-share-label').textContent = `Compartir ${FILES[file].noun}`;
    shareButton.hidden = !canShareType(file) || (file !== 'png' && !fresh);
    copyButton.hidden = !(canCopy && file === 'png');
  };
  const setBusy = (value: boolean) => {
    busy = value;
    for (const control of dialog.querySelectorAll<HTMLInputElement | HTMLButtonElement>('input, .export__actions button')) {
      const off = control.name === 'file' && !FILES[(control as HTMLInputElement).value as FileKind].can;
      control.disabled = value || off || (control.name === 'quality' && options().file !== 'png');
    }
  };

  form.addEventListener('input', (event) => {
    render();
    const target = event.target as HTMLInputElement;
    if (!['file', 'format', 'theme', 'quality'].includes(target.name)) return;
    const { file, format, theme, quality } = options();
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify({ file, format, theme, quality: String(quality) }));
    } catch {
      /* No storage: the choice is kept only in this visit. */
    }
  });
  form.addEventListener('submit', (event) => event.preventDefault());

  /** The title that the dialog wrote last: a title that the reader wrote stays when the map changes. */
  let lastDefault = '';
  // The map on OpenStreetMap gives its image after a frame: `content` can be a promise. A second click waits for it.
  let opening = false;
  const open = async () => {
    if (opening) return;
    opening = true;
    try {
      snapshot = await content();
    } catch (error) {
      console.error(error);
      snapshot = null;
    } finally {
      opening = false;
    }
    if (!snapshot) return;
    opened += 1;
    const current = titleInput.value.trim();
    if (!current || current === lastDefault) titleInput.value = snapshot.defaultTitle;
    lastDefault = snapshot.defaultTitle;
    status.textContent = '';
    dialog.showModal();
    render();
  };
  for (const opener of document.querySelectorAll<HTMLButtonElement>('[data-map-export-open]')) opener.addEventListener('click', () => void open());
  dialog.querySelector('[data-map-export-close]')!.addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', (event) => {
    if (event.target === dialog) dialog.close();
  });
  // Closing the dialog stops a video or a GIF that is in progress, and nothing is saved.
  dialog.addEventListener('close', () => {
    if (busy) cancelled = true;
  });

  const animation = (input: MapImageInput) => ({
    ...mapImageSize(input),
    seconds: MAP_ANIMATION_SECONDS,
    movingSeconds: MAP_MOVING_SECONDS,
    draw: (time?: number) => drawMapImage(canvas, input, time),
  });

  // Backup video recorder: real-time canvas capture when WebCodecs H.264 is not available.
  const recordVideoFallback = async (input: MapImageInput) => {
    if (!mediaRecorderCan || !mediaRecorderType) return null;
    const { width, height } = mapImageSize(input);
    drawMapImage(canvas, input, 0);
    const stream = canvas.captureStream(VIDEO_FPS);
    const recorder = new MediaRecorder(stream, { mimeType: mediaRecorderType, videoBitsPerSecond: videoBitrateFor(width, height) });
    const chunks: Blob[] = [];
    recorder.addEventListener('dataavailable', (event) => {
      if (event.data.size) chunks.push(event.data);
    });
    const stopped = new Promise((resolve) => recorder.addEventListener('stop', resolve));
    try {
      recorder.start();
      const start = performance.now();
      await new Promise<void>((resolve) => {
        const tick = () => {
          const seconds = (performance.now() - start) / 1000;
          if (cancelled || seconds >= MAP_ANIMATION_SECONDS) return resolve();
          drawMapImage(canvas, input, seconds);
          status.textContent = `Grabando el vídeo: faltan ${Math.ceil(MAP_ANIMATION_SECONDS - seconds)} s. Deja esta pestaña abierta.`;
          requestAnimationFrame(tick);
        };
        requestAnimationFrame(tick);
      });
      if (!cancelled) {
        drawMapImage(canvas, input);
        const track = stream.getVideoTracks()[0] as (MediaStreamTrack & { requestFrame?: () => void }) | undefined;
        track?.requestFrame?.();
        await new Promise((resolve) => setTimeout(resolve, Math.ceil(1000 / VIDEO_FPS)));
      }
      if (recorder.state !== 'inactive') {
        recorder.stop();
        await stopped;
      }
    } finally {
      for (const track of stream.getTracks()) track.stop();
    }
    return chunks.length ? new Blob(chunks, { type: mediaRecorderMime }) : null;
  };

  const makeVideo = async (input: MapImageInput) => {
    if (webCodecsMp4) {
      try {
        const { encodeCanvasVideo } = await import('@/lib/canvas-video');
        const blob = await encodeCanvasVideo(
          canvas,
          animation(input),
          (part) => (status.textContent = `Creando el vídeo: ${Math.round(part * 100)} %.`),
          () => cancelled,
        );
        if (blob || cancelled) return blob;
      } catch (error) {
        console.error(error);
        if (cancelled) return null;
      }
    }
    return recordVideoFallback(input);
  };

  const makeGif = async (input: MapImageInput) => {
    const { encodeCanvasGif } = await import('@/lib/canvas-gif');
    return encodeCanvasGif(
      canvas,
      animation(input),
      MAP_GIF_SCALE,
      (part) => (status.textContent = `Creando el GIF: ${Math.round(part * 100)} %.`),
      () => cancelled,
    );
  };

  $('#map-export-download').addEventListener('click', async () => {
    const { file } = options();
    if (file === 'png') {
      const blob = await pngBlob();
      if (!blob) return say('No se pudo crear la imagen.');
      saveFile(blob, fileName());
      return say('Imagen descargada.');
    }
    if (busy) return;
    await loadImageFonts();
    // Read the options before the controls turn off: a form does not give the values of controls that are off.
    const key = optionsKey();
    const baseName = fileName();
    const input = imageInput();
    if (!input) return;
    cancelled = false;
    setBusy(true);
    let blob: Blob | null = null;
    try {
      blob = await (file === 'video' ? makeVideo : makeGif)(input);
    } catch (error) {
      console.error(error);
      blob = null;
    }
    setBusy(false);
    render();
    if (cancelled) {
      status.textContent = '';
      return;
    }
    if (!blob) return say(`No se pudo crear el ${FILES[file].noun}.`);
    const type = blob.type || FILES[file].type;
    const name = file === 'video' ? baseName.replace(/\.[^.]+$/, `.${type.startsWith('video/mp4') ? 'mp4' : 'webm'}`) : baseName;
    made = { key, file: new File([blob], name, { type }) };
    saveFile(blob, name);
    renderActions();
    say(`${file === 'video' ? 'Vídeo' : 'GIF'} descargado.${shareButton.hidden ? '' : ' También puedes compartirlo.'}`);
  });

  // Share the file itself (phones). A video or a GIF is the one that the reader made last.
  shareButton.addEventListener('click', async () => {
    const { file } = options();
    let shared: File | null = null;
    if (file === 'png') {
      const blob = await pngBlob();
      if (blob) shared = new File([blob], fileName(), { type: 'image/png' });
    } else if (made?.key === optionsKey()) {
      shared = made.file;
    }
    if (!shared) return say('No se pudo compartir el archivo.');
    try {
      await navigator.share({ files: [shared], title: snapshot?.shareText ?? '', text: `${snapshot?.shareText ?? ''}\n${location.href}` });
    } catch {
      /* The reader closed the share sheet. */
    }
  });
  copyButton.addEventListener('click', async () => {
    try {
      // Safari needs the item at once, with the promise of the image inside it.
      await navigator.clipboard.write([new ClipboardItem({ 'image/png': pngBlob().then((blob) => blob ?? Promise.reject(new Error('Sin imagen'))) })]);
      say('Imagen copiada. Pégala en un mensaje o una publicación.');
    } catch {
      say('No se pudo copiar la imagen. Descárgala.');
    }
  });

  return { open };
};
