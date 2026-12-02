/**
 * Burned-in captions: the WORDS come from the script, only the TIMINGS come from Whisper.
 *
 * Speech recognition is reliable about when a word is spoken and unreliable about
 * what the word is, above all for names, brands and jargon. If the transcript text
 * goes on screen, every mishearing ships with the video. Here the script (the exact
 * text sent to text-to-speech, or read by the presenter) is aligned to Whisper's
 * timed words, and each script word borrows the start and end of the Whisper word
 * it lines up with. Words Whisper dropped, split or merged get timings interpolated
 * from their neighbours, so no script word is ever lost or duplicated.
 *
 * Zero dependencies. Runs in Node, Deno, Bun and the browser.
 */

export interface TimedWord {
  word: string;
  start: number;
  end: number;
}

export interface AlignOptions {
  /**
   * Words whose casing must always be exact on screen, for example
   * ["GitHub", "macOS"]. Matching is on the letters only and must be exact, so
   * "github" becomes "GitHub" but "githubs" is left alone. The script is the
   * source of truth, so this only matters when the script itself has a typo.
   */
  canonical?: string[];
  /** Above n * m cells, skip the alignment matrix and map proportionally. Default 250000. */
  maxCells?: number;
}

/** Comparison key: lower case, letters and digits only. */
export function norm(word: string): string {
  return word.toLowerCase().replace(/[^a-z0-9]+/g, '');
}

function applyCanonical(word: string, canonical: Map<string, string>): string {
  if (canonical.size === 0) return word;
  return word.replace(/[A-Za-z0-9]+/g, (run) => canonical.get(run.toLowerCase()) ?? run);
}

/**
 * One TimedWord per script word, in order, with non-decreasing timings.
 * When Whisper returned nothing the input array is returned unchanged, so the
 * caller can fall back to its own script-only timing.
 */
export function alignScriptToWhisper(
  scriptText: string,
  whisper: TimedWord[],
  options: AlignOptions = {},
): TimedWord[] {
  const scriptWords = (scriptText ?? '').trim().split(/\s+/).filter(Boolean);
  if (scriptWords.length === 0 || !whisper || whisper.length === 0) return whisper ?? [];

  const canonical = new Map((options.canonical ?? []).map((w) => [w.toLowerCase(), w] as [string, string]));
  const maxCells = options.maxCells ?? 250_000;
  const n = scriptWords.length;
  const m = whisper.length;
  const totalStart = whisper[0].start;
  const totalEnd = whisper[m - 1].end;

  // For script word k, the Whisper index it aligns to, or -1 for none.
  let mapTo: number[];
  if (n * m > maxCells) {
    mapTo = Array.from({ length: n }, (_, k) => Math.min(m - 1, Math.round((k * m) / n)));
  } else {
    mapTo = needlemanWunsch(scriptWords.map(norm), whisper.map((w) => norm(w.word)));
  }

  const starts: Array<number | null> = new Array(n).fill(null);
  const ends: Array<number | null> = new Array(n).fill(null);
  for (let k = 0; k < n; k++) {
    const w = mapTo[k];
    if (w >= 0) {
      starts[k] = whisper[w].start;
      ends[k] = whisper[w].end;
    }
  }

  const anchored: number[] = [];
  for (let k = 0; k < n; k++) if (starts[k] !== null) anchored.push(k);

  // Spread the unanchored words between anchor a and anchor b evenly.
  // a = -1 is a virtual anchor at the first spoken moment, b = n at the last.
  const fill = (a: number, b: number) => {
    const count = b - a - 1;
    if (count <= 0) return;
    const lo = a === -1 ? totalStart : (ends[a] as number);
    const hi = Math.max(b === n ? totalEnd : (starts[b] as number), lo + 0.001);
    const width = (hi - lo) / count;
    for (let t = 0; t < count; t++) {
      starts[a + 1 + t] = lo + width * t;
      ends[a + 1 + t] = lo + width * (t + 1);
    }
  };

  if (anchored.length === 0) {
    fill(-1, n);
  } else {
    fill(-1, anchored[0]);
    for (let i = 0; i < anchored.length - 1; i++) fill(anchored[i], anchored[i + 1]);
    fill(anchored[anchored.length - 1], n);
  }

  return scriptWords.map((w, k) => ({
    word: applyCanonical(w, canonical),
    start: starts[k] as number,
    end: ends[k] as number,
  }));
}

/**
 * Global sequence alignment (Needleman-Wunsch) of two normalised word lists.
 * Returns, for each word in `a`, the index in `b` it aligns with, or -1 for a gap.
 * Order preserving, so the returned indices never decrease.
 */
export function needlemanWunsch(a: string[], b: string[]): number[] {
  const n = a.length;
  const m = b.length;
  const MATCH = 2;
  const MISMATCH = -1;
  const GAP = -1;

  const score: Float64Array[] = Array.from({ length: n + 1 }, () => new Float64Array(m + 1));
  // 0 = diagonal, 1 = gap in b (script word unmatched), 2 = gap in a (extra Whisper word)
  const move: Uint8Array[] = Array.from({ length: n + 1 }, () => new Uint8Array(m + 1));
  for (let i = 1; i <= n; i++) {
    score[i][0] = i * GAP;
    move[i][0] = 1;
  }
  for (let j = 1; j <= m; j++) {
    score[0][j] = j * GAP;
    move[0][j] = 2;
  }

  for (let i = 1; i <= n; i++) {
    for (let j = 1; j <= m; j++) {
      const same = a[i - 1].length > 0 && a[i - 1] === b[j - 1];
      let best = score[i - 1][j - 1] + (same ? MATCH : MISMATCH);
      let dir = 0;
      const up = score[i - 1][j] + GAP;
      const left = score[i][j - 1] + GAP;
      if (up > best) {
        best = up;
        dir = 1;
      }
      if (left > best) {
        best = left;
        dir = 2;
      }
      score[i][j] = best;
      move[i][j] = dir;
    }
  }

  const mapTo = new Array<number>(n).fill(-1);
  let i = n;
  let j = m;
  while (i > 0 && j > 0) {
    const dir = move[i][j];
    if (dir === 0) {
      mapTo[i - 1] = j - 1;
      i--;
      j--;
    } else if (dir === 1) {
      i--;
    } else {
      j--;
    }
  }
  return mapTo;
}
