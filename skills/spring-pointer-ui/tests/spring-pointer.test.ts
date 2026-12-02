// Run: node --test skills/spring-pointer-ui/tests/spring-pointer.test.ts   (Node 22.18+ or 23.6+)
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { stepSpring, isAtRest, smooth, SPRINGS, type SpringState } from '../reference/spring.ts';
import { pointerColour, proximity } from '../reference/colour.ts';
import { createPointerStore } from '../reference/pointer-store.ts';

const run = (cfg = SPRINGS.snappy, target = 1, frames = 120, fps = 60) => {
  const s: SpringState = { position: 0, velocity: 0 };
  let peak = 0;
  for (let i = 0; i < frames; i++) {
    stepSpring(s, target, cfg, 1 / fps);
    peak = Math.max(peak, s.position);
  }
  return { s, peak };
};

test('spring settles on its target within two seconds', () => {
  const { s } = run();
  assert.equal(s.position, 1);
  assert.ok(isAtRest(s, 1));
});

test('snappy overshoots a little, glow does not visibly overshoot', () => {
  const snappy = run(SPRINGS.snappy).peak;
  assert.ok(snappy > 1.05 && snappy < 1.15, `snappy peak ${snappy}`);
  assert.ok(run(SPRINGS.glow).peak < 1.02);
  assert.equal(run(SPRINGS.gentle).peak, 1);
});

test('a huge frame gap does not explode the spring', () => {
  const s: SpringState = { position: 0, velocity: 0 };
  stepSpring(s, 1, SPRINGS.snappy, 3);
  assert.ok(Number.isFinite(s.position) && Math.abs(s.position - 1) < 0.01);
});

test('same motion at 60 and 120 fps', () => {
  const a = run(SPRINGS.gentle, 1, 30, 60).s.position;
  const b = run(SPRINGS.gentle, 1, 60, 120).s.position;
  assert.ok(Math.abs(a - b) < 0.05);
});

test('reduced motion jumps straight to the target', () => {
  const s = stepSpring({ position: 0, velocity: 5 }, 28, SPRINGS.snappy, 1 / 60, true);
  assert.deepEqual(s, { position: 28, velocity: 0 });
});

test('smoothing is frame-rate independent', () => {
  const at60 = smooth(0, 100, 0.1, 1 / 60);
  let at120 = 0;
  at120 = smooth(at120, 100, 0.1, 1 / 120);
  at120 = smooth(at120, 100, 0.1, 1 / 120);
  assert.ok(Math.abs(at60 - at120) < 1e-9);
});

test('colour follows the pointer and never drops below the floor', () => {
  const left = pointerColour(0, 50);
  const right = pointerColour(100, 50);
  assert.ok(left.b > left.r, 'left is cool');
  assert.ok(right.r > right.b, 'right is warm');
  for (const [x, y] of [[-50, -50], [0, 0], [100, 100], [500, 500]]) {
    for (const c of Object.values(pointerColour(x, y, 3.2))) assert.ok(c >= 140 && c <= 255);
  }
});

test('proximity is 1 on the element and 0 far away', () => {
  const rect = { left: 100, top: 100, right: 200, bottom: 150 };
  assert.equal(proximity(rect, 150, 120), 1);
  assert.equal(proximity(rect, 900, 900), 0);
  assert.ok(proximity(rect, 260, 120) > 0 && proximity(rect, 260, 120) < 1);
});

test('one store, one set of listeners, broadcast to every subscriber', () => {
  const handlers = new Map<string, (e: any) => void>();
  let adds = 0;
  const host = {
    addEventListener: (t: string, fn: (e: any) => void) => { adds++; handlers.set(t, fn); },
    removeEventListener: (t: string) => { handlers.delete(t); },
  };
  const store = createPointerStore(host, () => ({ width: 1000, height: 500 }));
  const seen: number[] = [];
  const off1 = store.subscribe((p) => seen.push(p.xPc));
  const off2 = store.subscribe((p) => seen.push(p.yPc));
  assert.equal(adds, 4, 'listeners attached once, not per subscriber');
  handlers.get('pointermove')!({ clientX: 250, clientY: 250 });
  assert.deepEqual(seen, [25, 50]);
  assert.equal(store.get().active, true);
  handlers.get('focusin')!({ target: { getBoundingClientRect: () => ({ left: 900, top: 0, width: 100, height: 100 }) } });
  assert.equal(store.get().xPc, 95, 'keyboard focus moves the point too');
  off1();
  off2();
  assert.equal(handlers.size, 0, 'listeners removed after the last subscriber');
});
