#!/usr/bin/env python3
"""Measure a finished vertical video for legibility and suggest a safe brightness lift.

Usage:
    python3 video_legibility.py clip.mp4
    python3 video_legibility.py clip.mp4 --platform reels --json
    python3 video_legibility.py clip.mp4 --platform all --fps 2

Samples frames with ffmpeg (grey, scaled to a fixed size), builds a luminance histogram for the
safe area and for the area each platform's interface covers, and reports:

    mean / p50 / p99      brightness of the safe area (0-255)
    contrast              WCAG-style ratio between the text-bright pixels (p99) and the ground (p50)
    ui_bright_share       how much of the bright (text-like) content sits under platform UI
    banding_step          code values between neighbouring shadow levels: what a tone lift would amplify
    lift                  the gentlest gamma that helps without breaking contrast or banding, or none

It never edits the video. The suggested lift is an ffmpeg filter string for you to apply.
Standard library plus the ffmpeg and ffprobe binaries.
"""
from __future__ import annotations

import argparse
import collections
import json
import shutil
import subprocess
import sys
from typing import Callable, Dict, Iterable, List, Optional, Sequence, Tuple

# Fractions of the frame covered by each app's own interface: top, bottom, left, right.
# Conservative round numbers: apps change them, so keep a margin and verify on a real device.
INSETS: Dict[str, Tuple[float, float, float, float]] = {
    "tiktok": (0.10, 0.25, 0.05, 0.16),
    "reels": (0.08, 0.22, 0.05, 0.14),
    "shorts": (0.08, 0.22, 0.05, 0.14),
}

ANALYSIS_W, ANALYSIS_H = 540, 960
BRIGHT = 200                 # a pixel above this is treated as text-like
DARK_MEAN = 40.0             # below this the whole frame reads as a black rectangle
MIN_CONTRAST = 4.5           # body text floor
TARGET_MEAN = 60.0
MAX_SHADOW_STEP = 2.0        # above this a tone lift shows banding on smooth gradients
OVERSHOOT_MEAN = 110.0       # a lift past this is a washout


def merged_insets(platform: str) -> Tuple[float, float, float, float]:
    if platform == "all":
        cols = list(zip(*INSETS.values()))
        return tuple(max(c) for c in cols)  # type: ignore[return-value]
    return INSETS[platform]


def frame_stats(path: str, fps: float = 1.0, max_frames: int = 60,
                width: int = ANALYSIS_W, height: int = ANALYSIS_H, timeout: int = 120) -> List[bytes]:
    """Decode sampled frames to raw grey bytes. Raises RuntimeError with a plain message on failure."""
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg not found on PATH")
    cmd = [ffmpeg, "-v", "error", "-nostdin", "-i", path, "-an",
           "-vf", f"fps={fps:g},scale={width}:{height}", "-frames:v", str(max_frames),
           "-pix_fmt", "gray", "-f", "rawvideo", "-"]
    try:
        out = subprocess.run(cmd, capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        raise RuntimeError("ffmpeg timed out")
    if out.returncode != 0 or not out.stdout:
        raise RuntimeError("ffmpeg could not read frames: " + out.stderr.decode(errors="replace")[:200])
    size = width * height
    return [out.stdout[i:i + size] for i in range(0, len(out.stdout) - size + 1, size)]


def probe_aspect(path: str) -> Optional[float]:
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        return None
    try:
        out = subprocess.run([ffprobe, "-v", "error", "-select_streams", "v:0", "-show_entries",
                              "stream=width,height", "-of", "json", path], capture_output=True, text=True, timeout=30)
        s = json.loads(out.stdout)["streams"][0]
        return s["width"] / s["height"]
    except Exception:
        return None


def histograms(frames: Sequence[bytes], width: int, height: int,
               insets: Tuple[float, float, float, float]) -> Tuple[List[int], List[int]]:
    """Return (safe_hist, ui_hist), 256 bins each, summed over frames."""
    top, bottom, left, right = insets
    r0, r1 = int(height * top), int(height * (1 - bottom))
    c0, c1 = int(width * left), int(width * (1 - right))
    safe = collections.Counter()
    ui = collections.Counter()
    for buf in frames:
        for row in range(height):
            line = buf[row * width:(row + 1) * width]
            if r0 <= row < r1:
                safe.update(line[c0:c1])
                ui.update(line[:c0])
                ui.update(line[c1:])
            else:
                ui.update(line)
    to_list = lambda c: [c.get(i, 0) for i in range(256)]  # noqa: E731
    return to_list(safe), to_list(ui)


def percentile(hist: Sequence[int], q: float) -> int:
    total = sum(hist)
    if total == 0:
        return 0
    target, run = total * q / 100.0, 0
    for v, n in enumerate(hist):
        run += n
        if run >= target:
            return v
    return 255


def mean_of(hist: Sequence[int]) -> float:
    total = sum(hist)
    return sum(v * n for v, n in enumerate(hist)) / total if total else 0.0


def _lin(v: float) -> float:
    x = v / 255.0
    return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4


def contrast_ratio(light: float, dark: float) -> float:
    hi, lo = max(light, dark), min(light, dark)
    return round((_lin(hi) + 0.05) / (_lin(lo) + 0.05), 2)


def shadow_step(hist: Sequence[int]) -> float:
    """Code values between neighbouring populated levels across p10..p90: 1.0 means fully smooth."""
    p10, p90 = percentile(hist, 10), percentile(hist, 90)
    levels = sum(1 for v in range(p10, p90 + 1) if hist[v] > 0)
    span = p90 - p10
    return round(span / (levels - 1), 2) if levels > 1 else float(span)


def apply_gamma(hist: Sequence[int], gamma: float) -> List[int]:
    """Histogram after an ffmpeg eq gamma lift (out = in ** (1 / gamma)). A monotone curve cannot add levels."""
    out = [0] * 256
    for v, n in enumerate(hist):
        out[min(255, round(255 * (v / 255.0) ** (1.0 / gamma)))] += n
    return out


def measure(hist_safe: Sequence[int], hist_ui: Sequence[int],
            insets: Tuple[float, float, float, float], frames_n: int) -> Dict:
    p50, p99 = percentile(hist_safe, 50), percentile(hist_safe, 99)
    bright_safe = sum(hist_safe[BRIGHT + 1:])
    bright_ui = sum(hist_ui[BRIGHT + 1:])
    bright_total = bright_safe + bright_ui
    pixels = sum(hist_safe) + sum(hist_ui)
    return {
        "frames_sampled": frames_n,
        "mean": round(mean_of(hist_safe), 1),
        "p50": p50,
        "p99": p99,
        "contrast": contrast_ratio(p99, p50),
        "bright_fraction_pct": round(100.0 * bright_total / pixels, 3) if pixels else 0.0,
        "ui_area_share": round(sum(hist_ui) / pixels, 3) if pixels else 0.0,
        "ui_bright_share": round(bright_ui / bright_total, 3) if bright_total else 0.0,
        "banding_step": shadow_step(hist_safe),
        "insets": {"top": insets[0], "bottom": insets[1], "left": insets[2], "right": insets[3]},
    }


def suggest_lift(hist_safe: Sequence[int], current: Dict) -> Dict:
    """Gentlest gamma that raises the mean toward the target without failing contrast, banding or overshoot."""
    if current["mean"] >= DARK_MEAN:
        return {"needed": False, "reason": f"mean {current['mean']} is already at or above {DARK_MEAN:g}"}
    best = None
    for tenth in range(11, 41):
        g = tenth / 10.0
        h = apply_gamma(hist_safe, g)
        m, c, step = mean_of(h), contrast_ratio(percentile(h, 99), percentile(h, 50)), shadow_step(h)
        if m > OVERSHOOT_MEAN:
            break
        if c < MIN_CONTRAST or step > MAX_SHADOW_STEP:
            continue
        best = {"gamma": g, "mean_after": round(m, 1), "contrast_after": c, "banding_after": step}
        if m >= TARGET_MEAN:
            break
    if best is None:
        return {"needed": True, "safe_lift": None,
                "reason": "no gamma reaches a useful brightness without banding or losing contrast. Leave the file and "
                          "draw the background brighter at source instead"}
    best["needed"] = True
    best["filter"] = f"eq=gamma={best['gamma']:g}"
    best["reason"] = "gentlest tone lift that stays inside the contrast and banding limits"
    return best


def verdicts(m: Dict, lift: Dict) -> List[str]:
    out = []
    if m["contrast"] < MIN_CONTRAST:
        out.append(f"LOW CONTRAST: text-to-ground {m['contrast']}:1 is under {MIN_CONTRAST}:1")
    else:
        out.append(f"contrast ok: {m['contrast']}:1")
    if m["mean"] < DARK_MEAN:
        out.append(f"DARK: mean {m['mean']}/255. Legible only if contrast is high; it can read as a black tile in a feed")
    if m["ui_bright_share"] > 0.35 and m["bright_fraction_pct"] >= 0.05:
        out.append(f"TEXT UNDER UI: {int(m['ui_bright_share'] * 100)}% of bright content sits where the app draws buttons or captions")
    if lift.get("needed") and lift.get("safe_lift", True) is None:
        out.append("NO SAFE LIFT: a tone curve would band. Fix at source")
    return out


def analyse(frames: Sequence[bytes], platform: str = "all", width: Optional[int] = None, height: Optional[int] = None) -> Dict:
    width, height = width or ANALYSIS_W, height or ANALYSIS_H
    if not frames:
        raise RuntimeError("no frames to analyse")
    insets = merged_insets(platform)
    hs, hu = histograms(frames, width, height, insets)
    m = measure(hs, hu, insets, len(frames))
    lift = suggest_lift(hs, m)
    return {"platform": platform, "metrics": m, "lift": lift, "verdicts": verdicts(m, lift)}


def render(rep: Dict) -> str:
    m, lift = rep["metrics"], rep["lift"]
    lines = [f"platform: {rep['platform']}   frames: {m['frames_sampled']}",
             f"mean {m['mean']}  p50 {m['p50']}  p99 {m['p99']}  contrast {m['contrast']}:1",
             f"bright pixels {m['bright_fraction_pct']}%  under UI {int(m['ui_bright_share'] * 100)}% "
             f"(UI covers {int(m['ui_area_share'] * 100)}% of the frame)  banding step {m['banding_step']}"]
    lines += ["  " + v for v in rep["verdicts"]]
    if lift.get("filter"):
        lines.append(f"suggested lift: -vf \"{lift['filter']}\" -> mean {lift['mean_after']}, contrast {lift['contrast_after']}:1")
    else:
        lines.append("lift: " + lift["reason"])
    return "\n".join(lines)


def main(argv: Optional[Iterable[str]] = None, grab: Callable = frame_stats) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("video")
    ap.add_argument("--platform", choices=sorted(INSETS) + ["all"], default="all")
    ap.add_argument("--fps", type=float, default=1.0, help="frames sampled per second (default 1)")
    ap.add_argument("--max-frames", type=int, default=60)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(list(argv) if argv is not None else None)
    try:
        frames = grab(args.video, args.fps, args.max_frames)
        rep = analyse(frames, args.platform)
    except RuntimeError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    aspect = probe_aspect(args.video) if grab is frame_stats else None
    if aspect and abs(aspect - 9 / 16) > 0.05:
        rep["verdicts"].append(f"not 9:16 (aspect {aspect:.2f}): safe zones assume a vertical video")
    print(json.dumps(rep, indent=2) if args.json else render(rep))
    return 1 if rep["metrics"]["contrast"] < MIN_CONTRAST else 0


if __name__ == "__main__":
    sys.exit(main())
