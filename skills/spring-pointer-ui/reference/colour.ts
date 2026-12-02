/**
 * Colour mapped from pointer position. Every component samples the same field,
 * so the whole page shifts together as the pointer moves: left reads cool,
 * right reads warm, up and down shift the green channel.
 */

export interface RGB {
  r: number;
  g: number;
  b: number;
}

const clamp = (n: number, lo: number, hi: number) => Math.min(hi, Math.max(lo, n));

/**
 * Soft pastel from pointer position in percent of the viewport (0 to 100).
 * Channels never drop below `floor`, so text on top stays readable and nothing goes muddy.
 * `time` (seconds) adds a slow drift; pass 0 under reduced motion so colour only follows the user.
 */
export function pointerColour(xPc: number, yPc: number, time = 0, floor = 140): RGB {
  const channel = (pc: number) => Math.round(floor + ((255 - floor) * clamp(pc, 0, 100)) / 100);
  const rPc = clamp(xPc + Math.sin(time * 1.1) * 28, 0, 100);
  const gPc = clamp(yPc + Math.cos(time * 0.7) * 22, 0, 100);
  return { r: channel(rPc), g: channel(gPc), b: channel(100 - rPc) };
}

export const rgba = ({ r, g, b }: RGB, alpha = 1): string => `rgba(${r}, ${g}, ${b}, ${alpha})`;

/** 0 (far) to 1 (on top) closeness of a point to a rectangle, for proximity glows. */
export function proximity(
  rect: { left: number; top: number; right: number; bottom: number },
  x: number,
  y: number,
  reach = 160,
): number {
  const dx = Math.max(rect.left - x, 0, x - rect.right);
  const dy = Math.max(rect.top - y, 0, y - rect.bottom);
  return clamp(1 - Math.hypot(dx, dy) / reach, 0, 1);
}
