"""Shared helpers for the video-editor scripts. Standard library + ffmpeg/ffprobe only."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent

# Platform safe zones on a 1080x1920 canvas: (x0, y0, x1, y1) where key content may sit.
# Derived from published 2026 guides; platforms change their UI, so these are conservative.
SAFE_ZONES = {
    "reels": (60, 220, 940, 1500),
    "tiktok": (60, 200, 920, 1460),
    "shorts": (60, 220, 940, 1500),
    "youtube": (96, 54, 1824, 1026),     # 1920x1080, title-safe-ish 5% margins
    "feed45": (54, 54, 1026, 1296),      # 1080x1350
    "square": (54, 54, 1026, 1026),      # 1080x1080
}


def die(msg: str, code: int = 1):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def need(binary: str) -> str:
    path = shutil.which(binary)
    if not path:
        die(f"'{binary}' not found on PATH. Run scripts/check_env.py for install help.")
    return path


def run(cmd: list[str], quiet: bool = True, check: bool = True) -> subprocess.CompletedProcess:
    """Run a command; on failure print the tail of stderr so the agent can fix it."""
    p = subprocess.run(cmd, capture_output=True, text=True)
    if check and p.returncode != 0:
        tail = "\n".join((p.stderr or "").strip().splitlines()[-25:])
        die(f"command failed ({p.returncode}): {' '.join(cmd[:6])} ...\n{tail}")
    if not quiet and p.stdout:
        print(p.stdout)
    return p


def probe(path: str | Path) -> dict:
    need("ffprobe")
    p = run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path)])
    data = json.loads(p.stdout)
    v = next((s for s in data["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in data["streams"] if s["codec_type"] == "audio"), None)
    subs = [s for s in data["streams"] if s["codec_type"] == "subtitle"]
    info = {
        "path": str(path),
        "duration": float(data["format"].get("duration", 0) or 0),
        "size_mb": round(int(data["format"].get("size", 0)) / 1e6, 2),
        "has_audio": a is not None,
        "subtitle_streams": len(subs),
    }
    if v:
        w, h = int(v["width"]), int(v["height"])
        rot = 0
        for sd in v.get("side_data_list", []) or []:
            if "rotation" in sd:
                rot = int(sd["rotation"])
        rot = int(v.get("tags", {}).get("rotate", rot) or rot)
        if abs(rot) in (90, 270):
            w, h = h, w
        num, den = (v.get("avg_frame_rate") or v.get("r_frame_rate") or "30/1").split("/")
        fps = float(num) / float(den) if float(den) else 30.0
        info.update({
            "width": w, "height": h, "fps": round(fps, 3), "rotation": rot,
            "vcodec": v.get("codec_name"), "pix_fmt": v.get("pix_fmt"),
            "color_transfer": v.get("color_transfer"),
            "hdr": v.get("color_transfer") in ("arib-std-b67", "smpte2084"),
            "orientation": "vertical" if h > w else ("square" if h == w else "horizontal"),
        })
    if a:
        info.update({"acodec": a.get("codec_name"), "sample_rate": int(a.get("sample_rate", 0) or 0),
                     "channels": a.get("channels")})
    return info


def loudness(path: str | Path, start: float | None = None, dur: float | None = None) -> dict:
    """Integrated loudness (LUFS), true peak (dBTP) and range (LU) via ffmpeg ebur128."""
    need("ffmpeg")
    cmd = ["ffmpeg", "-hide_banner", "-nostats"]
    if start is not None:
        cmd += ["-ss", f"{start:.3f}"]
    if dur is not None:
        cmd += ["-t", f"{dur:.3f}"]
    cmd += ["-i", str(path), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"]
    p = run(cmd, check=False)
    txt = p.stderr
    summary = txt[txt.rfind("Summary:"):] if "Summary:" in txt else txt

    def grab(pattern):
        m = re.search(pattern, summary)
        return float(m.group(1)) if m else None
    return {
        "lufs": grab(r"I:\s+(-?[\d.]+) LUFS"),   # None when silent (-inf)
        "true_peak": grab(r"Peak:\s+(-?[\d.]+) dBFS"),
        "lra": grab(r"LRA:\s+(-?[\d.]+) LU"),
    }


def ensure_dir(p: str | Path) -> Path:
    p = Path(p)
    p.mkdir(parents=True, exist_ok=True)
    return p


def parse_size(s: str) -> tuple[int, int]:
    m = re.fullmatch(r"(\d+)[xX:](\d+)", s.strip())
    if not m:
        die(f"size must look like 1080x1920, got {s!r}")
    return int(m.group(1)), int(m.group(2))


def load_json(path: str | Path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save_json(obj, path: str | Path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)


def map_time(timeline: dict, t: float, source: str | None = None):
    """Map a source time to output time through timeline.json. None when t falls in a cut."""
    for seg in timeline["segments"]:
        if source and seg.get("source_key") not in (source, None) and seg.get("source") != source:
            continue
        if seg["src_start"] - 1e-6 <= t <= seg["src_end"] + 1e-6:
            return round(seg["out_start"] + (t - seg["src_start"]), 3)
    return None


def fmt_t(t: float) -> str:
    m, s = divmod(max(t, 0), 60)
    return f"{int(m):02d}:{s:05.2f}"
