// Run: node --test skills/subtitle-align/tests/subtitle-align.test.ts   (Node 22.18+ or 23.6+)
// Older Node: node --experimental-strip-types --test ...   or   npx tsx --test ...
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { alignScriptToWhisper, type TimedWord } from '../scripts/subtitle-align.ts';

const words = (out: TimedWord[]) => out.map((w) => w.word);
const monotonic = (out: TimedWord[]) =>
  out.every((w, i) => w.end >= w.start - 1e-9 && (i === 0 || w.start >= out[i - 1].start - 1e-9));
const timed = (text: string, step = 0.5): TimedWord[] =>
  text.split(' ').map((w, i) => ({ word: w, start: i * step, end: i * step + step }));

test('a misheard name shows the script word with the misheard timing', () => {
  const whisper: TimedWord[] = [
    { word: 'ask', start: 0.0, end: 0.3 },
    { word: 'shivon', start: 0.3, end: 0.9 },
    { word: 'about', start: 0.9, end: 1.2 },
    { word: 'it', start: 1.2, end: 1.4 },
  ];
  const out = alignScriptToWhisper('ask Siobhan about it', whisper);
  assert.deepEqual(words(out), ['ask', 'Siobhan', 'about', 'it']);
  assert.equal(out[1].start, 0.3);
  assert.equal(out[1].end, 0.9);
});

test('jargon split into two Whisper words keeps one script word', () => {
  const whisper: TimedWord[] = [
    { word: 'deploy', start: 0.0, end: 0.4 },
    { word: 'to', start: 0.4, end: 0.5 },
    { word: 'cooper', start: 0.5, end: 0.8 },
    { word: 'netties', start: 0.8, end: 1.2 },
    { word: 'today', start: 1.2, end: 1.6 },
  ];
  const out = alignScriptToWhisper('deploy to Kubernetes today', whisper);
  assert.deepEqual(words(out), ['deploy', 'to', 'Kubernetes', 'today']);
  assert.ok(monotonic(out));
  assert.ok(out[2].start >= 0.5 - 1e-9 && out[2].end <= 1.2 + 1e-9);
});

test('a 1:1 match keeps script casing and Whisper timings exactly', () => {
  const whisper = timed('Ship It On Friday');
  const out = alignScriptToWhisper('ship it on Friday', whisper);
  assert.deepEqual(words(out), ['ship', 'it', 'on', 'Friday']);
  assert.deepEqual(out.map((w) => [w.start, w.end]), whisper.map((w) => [w.start, w.end]));
});

test('a filler word Whisper invented never reaches the screen', () => {
  const whisper: TimedWord[] = [
    { word: 'the', start: 0, end: 0.2 },
    { word: 'um', start: 0.2, end: 0.5 },
    { word: 'grid', start: 0.5, end: 0.9 },
    { word: 'works', start: 0.9, end: 1.3 },
  ];
  const out = alignScriptToWhisper('the grid works', whisper);
  assert.deepEqual(words(out), ['the', 'grid', 'works']);
  assert.equal(out[1].start, 0.5);
});

test('a word Whisper dropped is kept with interpolated timing', () => {
  const whisper: TimedWord[] = [
    { word: 'this', start: 0.0, end: 0.3 },
    { word: 'change', start: 0.3, end: 0.8 },
    { word: 'your', start: 1.0, end: 1.3 },
    { word: 'layout', start: 1.3, end: 1.8 },
  ];
  const out = alignScriptToWhisper('this change fixes your layout', whisper);
  assert.deepEqual(words(out), ['this', 'change', 'fixes', 'your', 'layout']);
  assert.ok(out[2].start >= 0.8 - 1e-9 && out[2].end <= 1.0 + 1e-9);
  assert.ok(monotonic(out));
});

test('nothing matching still keeps every script word inside the spoken window', () => {
  const out = alignScriptToWhisper('alpha beta gamma', timed('x y z w'));
  assert.deepEqual(words(out), ['alpha', 'beta', 'gamma']);
  assert.ok(out[0].start >= 0 && out[2].end <= 2 + 1e-9);
  assert.ok(monotonic(out));
});

test('canonical casing fixes a script typo but never a near word', () => {
  const out = alignScriptToWhisper("push to github's api and githubs", timed("push to github's api and githubs"), {
    canonical: ['GitHub', 'API'],
  });
  assert.deepEqual(words(out), ['push', 'to', "GitHub's", 'API', 'and', 'githubs']);
});

test('empty Whisper output is returned unchanged for the caller to handle', () => {
  assert.deepEqual(alignScriptToWhisper('hello world', []), []);
});

test('long inputs use the proportional fallback and keep every word', () => {
  const script = Array.from({ length: 60 }, (_, i) => `w${i}`).join(' ');
  const out = alignScriptToWhisper(script, timed(script, 0.25), { maxCells: 10 });
  assert.equal(out.length, 60);
  assert.ok(monotonic(out));
});
