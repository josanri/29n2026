/**
 * Lightweight, zero-dependency pan and zoom controller for inline SVG maps.
 * Manipulates only the SVG `viewBox`, keeping vector edges crisp at any zoom level and preserving click selection
 * by ignoring tiny pointer movements below `DRAG_THRESHOLD_PX`.
 */

export interface ViewBox {
  x: number;
  y: number;
  w: number;
  h: number;
}

export interface PanZoomController {
  setBaseBox: (width: number, height: number) => void;
  zoomBy: (factor: number) => void;
  reset: () => void;
  /** True right after a real drag gesture, so click handlers can ignore the release event. */
  wasDragged: () => boolean;
}

const MIN_SCALE = 1;
const MAX_SCALE = 18;
const DRAG_THRESHOLD_PX = 5;

const clampBox = (box: ViewBox, base: ViewBox): ViewBox => {
  const w = Math.min(base.w / MIN_SCALE, Math.max(base.w / MAX_SCALE, box.w));
  const h = (w / base.w) * base.h;
  const maxX = Math.max(base.x, base.x + base.w - w);
  const maxY = Math.max(base.y, base.y + base.h - h);
  return {
    x: Math.min(maxX, Math.max(base.x, box.x)),
    y: Math.min(maxY, Math.max(base.y, box.y)),
    w,
    h,
  };
};

export const attachSvgPanZoom = (
  svg: SVGSVGElement,
  onScaleChange?: (scale: number) => void,
): PanZoomController => {
  let base: ViewBox = { x: 0, y: 0, w: 600, h: 600 };
  let current: ViewBox = { ...base };
  let dragging = false;
  let moved = false;
  let startClientX = 0;
  let startClientY = 0;
  let startBox: ViewBox = { ...base };
  let activePointerId: number | null = null;
  const pointers = new Map<number, { x: number; y: number }>();
  let pinchStartDist = 0;
  let pinchStartBox: ViewBox = { ...base };

  const apply = (next: ViewBox) => {
    current = clampBox(next, base);
    svg.setAttribute('viewBox', `${current.x.toFixed(2)} ${current.y.toFixed(2)} ${current.w.toFixed(2)} ${current.h.toFixed(2)}`);
    const scale = base.w / current.w;
    svg.classList.toggle('is-zoomed', scale > 1.02);
    onScaleChange?.(scale);
  };

  const zoomAt = (factor: number, normX: number, normY: number) => {
    const targetW = current.w / factor;
    const clampedW = Math.min(base.w / MIN_SCALE, Math.max(base.w / MAX_SCALE, targetW));
    const clampedH = (clampedW / base.w) * base.h;
    const anchorX = current.x + current.w * normX;
    const anchorY = current.y + current.h * normY;
    apply({
      x: anchorX - clampedW * normX,
      y: anchorY - clampedH * normY,
      w: clampedW,
      h: clampedH,
    });
  };

  svg.addEventListener(
    'wheel',
    (event) => {
      const rect = svg.getBoundingClientRect();
      if (!rect.width || !rect.height) return;
      event.preventDefault();
      const normX = (event.clientX - rect.left) / rect.width;
      const normY = (event.clientY - rect.top) / rect.height;
      const factor = event.deltaY < 0 ? 1.25 : 0.8;
      zoomAt(factor, normX, normY);
    },
    { passive: false },
  );

  svg.addEventListener('pointerdown', (event) => {
    if (event.button !== 0 && event.pointerType === 'mouse') return;
    pointers.set(event.pointerId, { x: event.clientX, y: event.clientY });
    if (pointers.size === 2) {
      const [a, b] = [...pointers.values()];
      pinchStartDist = Math.hypot(b.x - a.x, b.y - a.y);
      pinchStartBox = { ...current };
      dragging = false;
      return;
    }
    dragging = true;
    moved = false;
    activePointerId = event.pointerId;
    startClientX = event.clientX;
    startClientY = event.clientY;
    startBox = { ...current };
    svg.setPointerCapture(event.pointerId);
  });

  svg.addEventListener('pointermove', (event) => {
    if (pointers.has(event.pointerId)) {
      pointers.set(event.pointerId, { x: event.clientX, y: event.clientY });
    }
    if (pointers.size === 2 && pinchStartDist > 0) {
      const [a, b] = [...pointers.values()];
      const dist = Math.hypot(b.x - a.x, b.y - a.y);
      const rect = svg.getBoundingClientRect();
      if (!rect.width || !rect.height) return;
      const factor = dist / pinchStartDist;
      const midX = ((a.x + b.x) / 2 - rect.left) / rect.width;
      const midY = ((a.y + b.y) / 2 - rect.top) / rect.height;
      const nextW = Math.min(base.w / MIN_SCALE, Math.max(base.w / MAX_SCALE, pinchStartBox.w / factor));
      const nextH = (nextW / base.w) * base.h;
      const anchorX = pinchStartBox.x + pinchStartBox.w * midX;
      const anchorY = pinchStartBox.y + pinchStartBox.h * midY;
      moved = true;
      apply({ x: anchorX - nextW * midX, y: anchorY - nextH * midY, w: nextW, h: nextH });
      return;
    }
    if (!dragging || event.pointerId !== activePointerId) return;
    const dx = event.clientX - startClientX;
    const dy = event.clientY - startClientY;
    if (!moved && Math.hypot(dx, dy) < DRAG_THRESHOLD_PX) return;
    moved = true;
    const rect = svg.getBoundingClientRect();
    if (!rect.width || !rect.height) return;
    apply({
      x: startBox.x - (dx / rect.width) * startBox.w,
      y: startBox.y - (dy / rect.height) * startBox.h,
      w: startBox.w,
      h: startBox.h,
    });
  });

  const endPointer = (event: PointerEvent) => {
    pointers.delete(event.pointerId);
    if (event.pointerId === activePointerId) {
      dragging = false;
      activePointerId = null;
      if (svg.hasPointerCapture(event.pointerId)) svg.releasePointerCapture(event.pointerId);
    }
    if (pointers.size < 2) pinchStartDist = 0;
  };

  svg.addEventListener('pointerup', endPointer);
  svg.addEventListener('pointercancel', endPointer);

  return {
    setBaseBox: (width, height) => {
      base = { x: 0, y: 0, w: width, h: height };
      apply(base);
    },
    zoomBy: (factor) => zoomAt(factor, 0.5, 0.5),
    reset: () => apply(base),
    wasDragged: () => {
      const value = moved;
      moved = false;
      return value;
    },
  };
};
