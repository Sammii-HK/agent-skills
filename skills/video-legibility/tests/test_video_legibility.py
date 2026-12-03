import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT))

import video_legibility as vl  # noqa: E402

W, H = 54, 96


def frame(ground=20, text=240, text_box=None, gradient=False):
    """A synthetic grey frame: a ground with an optional bright text block (box in fractions: x0, y0, x1, y1)."""
    rows = []
    for y in range(H):
        base = ground + (y * 3 // H if gradient else 0)
        row = bytearray([base] * W)
        if text_box:
            x0, y0, x1, y1 = text_box
            if int(H * y0) <= y < int(H * y1):
                for x in range(int(W * x0), int(W * x1)):
                    row[x] = text
        rows.append(bytes(row))
    return b"".join(rows)


def run(frames, platform="all"):
    return vl.analyse(frames, platform, W, H)


def test_centred_text_is_not_under_ui():
    rep = run([frame(text_box=(0.2, 0.4, 0.8, 0.5))])
    assert rep["metrics"]["ui_bright_share"] == 0
    assert rep["metrics"]["contrast"] > 7


def test_text_in_bottom_band_is_flagged():
    rep = run([frame(text_box=(0.1, 0.85, 0.9, 0.95))], "tiktok")
    assert rep["metrics"]["ui_bright_share"] > 0.9
    assert any("UNDER UI" in v for v in rep["verdicts"])


def test_right_rail_counts_as_ui():
    rep = run([frame(text_box=(0.9, 0.4, 1.0, 0.6))], "tiktok")
    assert rep["metrics"]["ui_bright_share"] > 0.9


def test_low_contrast_is_flagged():
    rep = run([frame(ground=120, text=150, text_box=(0.2, 0.4, 0.8, 0.5))])
    assert rep["metrics"]["contrast"] < vl.MIN_CONTRAST
    assert any("LOW CONTRAST" in v for v in rep["verdicts"])


def test_dark_frame_reports_dark():
    rep = run([frame(ground=10, text_box=(0.2, 0.4, 0.8, 0.5))])
    assert any(v.startswith("DARK") for v in rep["verdicts"])


def test_bright_frame_needs_no_lift():
    rep = run([frame(ground=90, text_box=(0.2, 0.4, 0.8, 0.5))])
    assert rep["lift"]["needed"] is False


def test_lift_suggested_for_dark_textured_ground():
    # a ground spread across many levels leaves room for a lift without banding
    rows = []
    for y in range(H):
        rows.append(bytes([max(0, min(255, 5 + (x * 2 + y) % 30)) for x in range(W)]))
    buf = bytearray(b"".join(rows))
    for y in range(40, 44):
        for x in range(15, 35):
            buf[y * W + x] = 250
    rep = run([bytes(buf)])
    lift = rep["lift"]
    assert lift["needed"]
    assert lift["filter"].startswith("eq=gamma=")
    assert lift["contrast_after"] >= vl.MIN_CONTRAST
    assert lift["banding_after"] <= vl.MAX_SHADOW_STEP
    assert lift["mean_after"] > rep["metrics"]["mean"]


def test_flat_two_level_ground_has_no_safe_lift_when_banding():
    # few levels, very dark: any lift stretches steps
    rep = run([frame(ground=3, text_box=(0.2, 0.4, 0.8, 0.5))])
    lift = rep["lift"]
    assert lift["needed"]
    assert lift.get("safe_lift", 1) is None or lift["banding_after"] <= vl.MAX_SHADOW_STEP


def test_gamma_is_monotone_and_keeps_pixel_count():
    hist = [0] * 256
    hist[10], hist[20], hist[200] = 5, 7, 9
    out = vl.apply_gamma(hist, 2.0)
    assert sum(out) == 21
    assert out.index(max(out)) >= 0
    assert vl.mean_of(out) > vl.mean_of(hist)


def test_platform_all_uses_widest_insets():
    a = vl.merged_insets("all")
    for p in vl.INSETS.values():
        assert all(x >= y for x, y in zip(a, p))


def test_main_with_mocked_grabber(capsys, monkeypatch):
    monkeypatch.setattr(vl, "ANALYSIS_W", W)
    monkeypatch.setattr(vl, "ANALYSIS_H", H)
    frames = [frame(text_box=(0.2, 0.4, 0.8, 0.5))]
    code = vl.main(["x.mp4", "--platform", "reels", "--json"], grab=lambda path, fps, n: frames)
    data = json.loads(capsys.readouterr().out)
    assert code == 0 and data["platform"] == "reels"


def test_main_reports_error_without_frames(capsys):
    def grab(path, fps, max_frames):
        raise RuntimeError("ffmpeg not found on PATH")

    assert vl.main(["x.mp4"], grab=grab) == 2
    assert "ffmpeg not found" in capsys.readouterr().err


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg not installed")
def test_real_clip_end_to_end(tmp_path):
    clip = tmp_path / "t.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=c=0x101010:s=270x480:d=2:r=5",
                    "-vf", "drawbox=x=60:y=200:w=130:h=30:color=white:t=fill", "-pix_fmt", "yuv420p", str(clip)],
                   check=True)
    p = subprocess.run([sys.executable, str(SCRIPT / "video_legibility.py"), str(clip), "--json"],
                       capture_output=True, text=True)
    data = json.loads(p.stdout)
    assert data["metrics"]["frames_sampled"] >= 1
    assert data["metrics"]["contrast"] > 7
    assert data["metrics"]["ui_bright_share"] == 0
