/**
 * Hand-rolled damped spring. No library, no CSS transitions.
 *
 * Hooke's law plus damping, integrated with semi-implicit Euler:
 *   acceleration = stiffness * (target - position) - damping * velocity
 *   velocity    += acceleration * dt
 *   position    += velocity * dt
 *
 * Semi-implicit (velocity first, then position) is stable at 60 to 120 fps for
 * the stiffness range UI needs, and costs four multiplications a frame.
 */

export interface SpringConfig {
  /** Pull towards the target. Higher is snappier. */
  stiffness: number;
  /** Resistance to motion. Lower overshoots more. */
  damping: number;
}

export interface SpringState {
  position: number;
  velocity: number;
}

/**
 * Tuned by eye. Critical damping is 2 * sqrt(stiffness); the damping ratio is damping / that.
 * Ratio 0.6 overshoots about 10 percent, 0.8 about 1 percent, 1 and above not at all.
 */
export const SPRINGS = {
  /** Toggles, thumbs, small controls: quick, about 10 percent overshoot (2 to 3 px on a 24 px travel). */
  snappy: { stiffness: 180, damping: 16 },
  /** Glows and colour intensity: soft, no visible overshoot. */
  glow: { stiffness: 120, damping: 18 },
  /** Cards lifting, panels sliding: slower, settles cleanly. */
  gentle: { stiffness: 90, damping: 20 },
} satisfies Record<string, SpringConfig>;

/** Longest step integrated in one go. A backgrounded tab can hand rAF a 2 s gap; stepping that at once explodes. */
export const MAX_DT = 1 / 30;
const REST_DISTANCE = 0.001;
const REST_VELOCITY = 0.001;

/**
 * Advance one spring by `dt` seconds towards `target`. Mutates and returns `state`.
 * With `reduced` (prefers-reduced-motion) it jumps straight to the target.
 */
export function stepSpring(
  state: SpringState,
  target: number,
  config: SpringConfig,
  dt: number,
  reduced = false,
): SpringState {
  if (reduced) {
    state.position = target;
    state.velocity = 0;
    return state;
  }
  let remaining = Math.max(0, dt);
  while (remaining > 0) {
    const h = Math.min(remaining, MAX_DT);
    const acceleration = config.stiffness * (target - state.position) - config.damping * state.velocity;
    state.velocity += acceleration * h;
    state.position += state.velocity * h;
    remaining -= h;
  }
  if (isAtRest(state, target)) {
    state.position = target;
    state.velocity = 0;
  }
  return state;
}

/** True when the spring is close enough to stop its animation loop. */
export function isAtRest(state: SpringState, target: number): boolean {
  return Math.abs(target - state.position) < REST_DISTANCE && Math.abs(state.velocity) < REST_VELOCITY;
}

/** Exponential smoothing for the pointer itself. Frame-rate independent form of `a + (b - a) * factor`. */
export function smooth(current: number, target: number, factorAt60fps: number, dt: number): number {
  const factor = 1 - Math.pow(1 - factorAt60fps, dt * 60);
  return current + (target - current) * factor;
}
