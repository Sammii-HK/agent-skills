/**
 * React bindings. The pattern: read the shared pointer and run springs inside one
 * requestAnimationFrame loop per component, and write styles straight to the DOM
 * node. React state is never set per frame, so moving the mouse re-renders nothing.
 */
import { useEffect, useRef, type RefObject } from 'react';
import { pointerStore, prefersReducedMotion, type PointerSnapshot } from './pointer-store';
import { smooth, stepSpring, isAtRest, SPRINGS, type SpringConfig, type SpringState } from './spring';

/**
 * Live, smoothed pointer for rAF loops. Returns a ref, not state: read `.current`
 * inside your frame callback. `lerp` is the smoothing per 60 fps frame (lower is lazier).
 */
export function usePointer(lerp = 0.08): RefObject<PointerSnapshot> {
  const ref = useRef<PointerSnapshot>({ x: 0, y: 0, xPc: 50, yPc: 50, active: false });
  useEffect(() => {
    const store = pointerStore();
    let target = store.get();
    const unsubscribe = store.subscribe((p) => (target = p));
    let raf = 0;
    let last = performance.now();
    const tick = (now: number) => {
      const dt = Math.min((now - last) / 1000, 0.1);
      last = now;
      const cur = ref.current;
      const k = prefersReducedMotion() ? 1 : lerp;
      ref.current = {
        x: smooth(cur.x, target.x, k, dt),
        y: smooth(cur.y, target.y, k, dt),
        xPc: smooth(cur.xPc, target.xPc, k, dt),
        yPc: smooth(cur.yPc, target.yPc, k, dt),
        active: target.active,
      };
      raf = requestAnimationFrame(tick);
    };
    raf = requestAnimationFrame(tick);
    return () => {
      unsubscribe();
      cancelAnimationFrame(raf);
    };
  }, [lerp]);
  return ref;
}

/**
 * Drive one value with a spring. `getTarget` is read every frame (so it can read the
 * pointer ref or a live prop); `onFrame` receives the position and is where you write
 * `element.style`. The loop sleeps when the spring is at rest and wakes on the next
 * pointer event, or when you call the returned `wake()` (do that after a prop change
 * that moves the target, such as `checked` on a toggle).
 */
export function useSpring(
  getTarget: () => number,
  onFrame: (value: number, velocity: number) => void,
  config: SpringConfig = SPRINGS.snappy,
  initial = 0,
): { state: RefObject<SpringState>; wake: () => void } {
  const state = useRef<SpringState>({ position: initial, velocity: 0 });
  const live = useRef({ getTarget, onFrame, config });
  live.current = { getTarget, onFrame, config };
  const wakeRef = useRef<() => void>(() => {});

  useEffect(() => {
    let raf = 0;
    let last = 0;
    let running = false;
    let lastGoal = NaN;
    const tick = (now: number) => {
      const dt = (now - last) / 1000;
      last = now;
      const { getTarget: target, onFrame: draw, config: cfg } = live.current;
      const goal = target();
      stepSpring(state.current, goal, cfg, dt, prefersReducedMotion());
      draw(state.current.position, state.current.velocity);
      // Sleep only when settled AND the target stopped moving (a smoothed pointer keeps drifting after the last event).
      const still = Math.abs(goal - lastGoal) < 1e-4;
      lastGoal = goal;
      if (still && isAtRest(state.current, goal)) {
        running = false;
        return;
      }
      raf = requestAnimationFrame(tick);
    };
    const wake = () => {
      if (running) return;
      running = true;
      last = performance.now();
      raf = requestAnimationFrame(tick);
    };
    wakeRef.current = wake;
    wake();
    const unsubscribe = pointerStore().subscribe(wake);
    return () => {
      unsubscribe();
      cancelAnimationFrame(raf);
    };
  }, []);

  return { state, wake: () => wakeRef.current() };
}
