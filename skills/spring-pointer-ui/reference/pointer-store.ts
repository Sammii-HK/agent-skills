/**
 * One shared pointer for the whole page. One set of listeners, any number of
 * components reading it. Framework free; see react.ts for the hooks.
 *
 * Mouse, touch and keyboard focus all move the point, so keyboard users get the
 * same colour response as pointer users.
 */

export interface PointerSnapshot {
  /** Pointer x in pixels. */
  x: number;
  /** Pointer y in pixels. */
  y: number;
  /** x as 0 to 100 percent of the viewport width. */
  xPc: number;
  /** y as 0 to 100 percent of the viewport height. */
  yPc: number;
  /** False until the first real input, and after the pointer leaves the window. */
  active: boolean;
}

type Listener = (p: PointerSnapshot) => void;

interface Host {
  addEventListener(type: string, fn: (e: any) => void, opts?: any): void;
  removeEventListener(type: string, fn: (e: any) => void): void;
}

export interface PointerStore {
  get(): PointerSnapshot;
  subscribe(fn: Listener): () => void;
}

/**
 * Create a store bound to `host` (normally `window`). Listeners are attached on
 * the first subscriber and removed after the last, so an idle page costs nothing.
 */
export function createPointerStore(
  host: Host,
  viewport: () => { width: number; height: number },
): PointerStore {
  let snap: PointerSnapshot = { x: 0, y: 0, xPc: 50, yPc: 50, active: false };
  const listeners = new Set<Listener>();

  const set = (x: number, y: number, active: boolean) => {
    const { width, height } = viewport();
    snap = { x, y, xPc: (x / Math.max(1, width)) * 100, yPc: (y / Math.max(1, height)) * 100, active };
    listeners.forEach((fn) => fn(snap));
  };
  const onMove = (e: { clientX: number; clientY: number }) => set(e.clientX, e.clientY, true);
  const onFocus = (e: { target?: { getBoundingClientRect?: () => DOMRect } }) => {
    const r = e.target?.getBoundingClientRect?.();
    if (r) set(r.left + r.width / 2, r.top + r.height / 2, true);
  };
  const onLeave = () => set(snap.x, snap.y, false);

  const attach = () => {
    host.addEventListener('pointermove', onMove, { passive: true });
    host.addEventListener('pointerdown', onMove, { passive: true });
    host.addEventListener('focusin', onFocus);
    host.addEventListener('blur', onLeave);
  };
  const detach = () => {
    host.removeEventListener('pointermove', onMove);
    host.removeEventListener('pointerdown', onMove);
    host.removeEventListener('focusin', onFocus);
    host.removeEventListener('blur', onLeave);
  };

  return {
    get: () => snap,
    subscribe(fn) {
      if (listeners.size === 0) attach();
      listeners.add(fn);
      return () => {
        listeners.delete(fn);
        if (listeners.size === 0) detach();
      };
    },
  };
}

let shared: PointerStore | null = null;

/** The page-wide store. Safe to import on the server: it is created on first use in the browser. */
export function pointerStore(): PointerStore {
  if (!shared) {
    shared = createPointerStore(window, () => ({ width: window.innerWidth, height: window.innerHeight }));
  }
  return shared;
}

/** Read live, every frame, so a change to the OS setting applies mid-animation. */
export function prefersReducedMotion(): boolean {
  return typeof window !== 'undefined' && !!window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
}
