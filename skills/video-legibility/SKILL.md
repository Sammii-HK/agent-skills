---
name: video-legibility
description: Measure a finished vertical video (TikTok, Reels, Shorts) for legibility using ffmpeg frame sampling: brightness, text-to-background contrast, text sitting under each platform's interface (caption, buttons, side rail), and whether a brightness lift is safe or would cause banding. Use when asked to "check this video is readable", "is the text legible", "why does my video look black", "check safe zones", "will the captions be covered", "should I brighten this render", or as a gate after rendering and before publishing a vertical video.
---

# Video legibility

Dark is not the same as illegible, and brightening a dark video is not always safe. This skill measures what is actually on screen, reports against each platform's interface zones, and only suggests a lift that survives its own checks.

## When to use

- After a render and before publishing a vertical video.
- A video looks like a black tile in the feed and you want to know whether the text is the problem or just the ground.
- Captions or key text might sit under the platform's buttons or caption area.
- Deciding whether a tone lift will help or just introduce banding.

## Steps

1. Run the script on the finished file with the target platform (or `all` for the strictest union).
2. Read the metrics and the verdict lines.
3. Fix text under UI by moving it, not by shrinking it. Re-render.
4. If a safe lift is suggested, apply the printed ffmpeg filter yourself and measure again.
5. If it says no safe lift, fix the source: draw the background brighter in the renderer.

## What it measures, and why

- **Mean, p50, p99** of the safe area. p50 stands for the ground, p99 for the bright text pixels.
- **Contrast** between p99 and p50, using the WCAG relative luminance formula. Below 4.5:1 is flagged: body text needs it.
- **Under UI share**: of all the bright (text-like) pixels, how many fall in the zones each app covers. Apps overlay captions at the bottom, a button rail at one side and tabs at the top. Text there gets hidden or collides.
- **Banding step**: code values between neighbouring shadow levels. A tone curve is monotone, so it cannot add levels; it stretches the existing ones. On a smooth dark gradient a step above about 2 shows as contour lines.
- **Suggested lift**: the gentlest gamma that raises the mean toward a readable level while keeping contrast above the floor, banding under the limit and avoiding a washed-out result. If none qualifies it says so and leaves the file alone.

Safe zones are conservative round fractions, not official figures. Apps change their layouts, so confirm on a real phone before relying on a margin.

## Rules for the agent

- Never overwrite the source video. Print the suggestion and let a person apply it.
- Do not "fix" legibility by lifting a gradient that already bands. Report no safe lift.
- Keep the look: a dark brand is allowed to be dark. The target is readable text, not daylight.
- Audio is not touched by this skill. Do not add loudness changes as part of a legibility fix.
- Measure the final render, not the project file: compression changes the bands.
- A non vertical video is measured but warned about, since the zones assume 9:16.

## Run it

```bash
python3 skills/video-legibility/scripts/video_legibility.py clip.mp4
python3 skills/video-legibility/scripts/video_legibility.py clip.mp4 --platform reels --json
python3 skills/video-legibility/scripts/video_legibility.py clip.mp4 --platform all --fps 2
```

Example output:

```
platform: tiktok   frames: 12
mean 19.5  p50 20  p99 250  contrast 11.3:1
bright pixels 0.4%  under UI 0% (UI covers 47% of the frame)  banding step 1.0
  contrast ok: 11.3:1
  DARK: mean 19.5/255. Legible only if contrast is high; it can read as a black tile in a feed
suggested lift: -vf "eq=gamma=1.7" -> mean 60.5, contrast 11.3:1
```

Exit code 0 means contrast passes, 1 means it fails, 2 means the video could not be read. Needs `ffmpeg` and `ffprobe` on the path; everything else is the Python standard library (3.9 or newer). Tests run without ffmpeg using synthetic frames, plus one end-to-end test when ffmpeg is present: `python3 -m pytest skills/video-legibility/tests`.
