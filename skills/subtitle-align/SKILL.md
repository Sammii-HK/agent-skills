---
name: subtitle-align
description: Build burned-in or SRT/VTT captions for a voiceover video by taking the words from the script and only the timings from Whisper (or any speech-to-text with word timestamps), so names, brands and jargon are never misheard on screen. Aligns script words to transcript words with Needleman-Wunsch and interpolates timings for words the transcriber dropped, split or merged. Zero-dependency TypeScript. Use when generating captions or subtitles for text-to-speech or scripted videos, when captions show a misspelt name or product, when wiring Whisper, whisper.cpp, Deepgram or AssemblyAI word timestamps into a video pipeline (Remotion, ffmpeg, canvas), or when asked to "fix the subtitles" or "use the script for captions".
---

# Subtitle align

Speech recognition is good at **when** a word was said and bad at **what** the word was, especially for names, product names and technical terms. If the transcript text goes on screen, every mishearing ships: "Kubernetes" becomes "cooper netties", "Siobhan" becomes "shivon".

When you already have the script (because you wrote it and fed it to text-to-speech, or a presenter read it), the transcript is only needed for timing. This skill keeps the script's words and borrows the transcriber's timestamps.

## When to use

- Any captioned video where a script exists: text-to-speech voiceovers, read-to-camera, explainer videos.
- When captions contain a misspelt name, brand or term that the script spells correctly.
- When building a caption pipeline from word-level timestamps.

Not for unscripted speech (interviews, podcasts): there is no script to trust, so the transcript is the only source of words.

## How it works

1. Split the script on whitespace into words. These are the only words that will ever appear.
2. Normalise both lists for comparison only (lower case, letters and digits).
3. Align them with Needleman-Wunsch: match +2, mismatch -1, gap -1. A misheard word usually aligns as a mismatch in the right position, so it still lends its timing to the correct script word.
4. Each aligned script word takes the start and end of its transcript word.
5. Script words with no partner (the transcriber dropped or merged them) are spread evenly across the gap between their nearest anchored neighbours. Leading and trailing gaps use the first and last spoken moments.
6. Output: exactly one timed word per script word, in order, timings never going backwards.

Above 250,000 comparison cells (roughly 500 by 500 words) it switches to a proportional mapping to stay fast. Chunk long scripts by paragraph rather than relying on that.

## The rules, and why

- **The script is the source of truth for text.** Your text-to-speech spoke the script, so the script is what the viewer heard.
- **The transcriber is the source of truth for time.** It listened to the actual audio, including pauses and pacing the script cannot know.
- **Never drop or duplicate a script word.** Interpolation guarantees every word appears once. A missing word on screen reads as a bug.
- **Filler the transcriber invented ("um", "uh") never appears**, because only script words are emitted.
- **Script casing wins.** If the script says "macOS", the caption says "macOS".
- **`canonical` is a safety net, not a fixer.** Pass names that must always be cased exactly (`['GitHub', 'API']`) to correct a typo in the script itself. Matching is exact on the letters, so "githubs" or "rapid" are never touched.
- **Empty transcript in, empty array out.** The caller decides the fallback (usually evenly spaced script words over the audio length). The function never invents timing from nothing.

## Use it

Copy `scripts/subtitle-align.ts` into your project (no dependencies), then:

```ts
import { alignScriptToWhisper } from './subtitle-align';

const words = alignScriptToWhisper(scriptText, whisperWords, { canonical: ['GitHub'] });
// [{ word: 'deploy', start: 0, end: 0.4 }, { word: 'Kubernetes', start: 0.5, end: 1.2 }, ...]
```

`whisperWords` is `{ word, start, end }[]` in seconds. With OpenAI's API that is `response.words` from `timestamp_granularities: ['word']`; with whisper.cpp use the `-ojf` (full JSON) output; with other providers map their word objects to that shape.

Then group words into caption lines by your own rule (a maximum character count, or a break at sentence punctuation) and render them, or write SRT/VTT cues from each group's first start and last end.

Pass `scriptText` exactly as sent to text-to-speech, after any cleaning you applied (for example removed stage directions). Text that was never spoken cannot be aligned.

## Tests

```bash
node --test skills/subtitle-align/tests/subtitle-align.test.ts                 # Node 22.18+ or 23.6+
node --experimental-strip-types --test skills/subtitle-align/tests/subtitle-align.test.ts   # Node 22.6+
```

The tests cover a misheard name, jargon split into two transcript words, a dropped word, an invented filler word, no matches at all, canonical casing and the long-input fallback.

## Rules for the agent

- Never put transcript text on screen when a script exists. If a pipeline joins `w.word` from transcription output into captions, replace that with this function.
- Keep secrets out of the alignment code: this file does no network calls. API keys for the transcriber belong in the caller's environment, never in the caption module.
- After changing a caption pipeline, render one test video with a hard name in the script and check the frame where it appears.
