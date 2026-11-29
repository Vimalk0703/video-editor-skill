#!/usr/bin/env python3
"""Make a copy that fits a size limit (chat attachments are often capped near 30 MB).

Two pass H.264 at the video bitrate that fits --max-mb for the clip's duration, AAC audio.
Leaves the master untouched.

Usage: python3 deliver.py edit/final.mp4 --max-mb 29 --out edit/final_chat.mp4 [--audio-kbps 128]
"""
import argparse
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _common import die, need, probe, run  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--max-mb", type=float, default=29.0)
    ap.add_argument("--audio-kbps", type=int, default=128)
    ap.add_argument("--max-video-kbps", type=int, default=8000, help="never exceed this, even for short clips")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    need("ffmpeg")
    info = probe(a.video)
    out = a.out or str(Path(a.video).with_name(Path(a.video).stem + "_chat.mp4"))
    if info["size_mb"] <= a.max_mb:
        run(["ffmpeg", "-y", "-v", "error", "-i", a.video, "-c", "copy", "-movflags", "+faststart", out])
        print(f"already {info['size_mb']} MB, copied to {out}")
        return 0
    D = info["duration"]
    budget_kbit = a.max_mb * 8 * 1000 * 0.97          # 3 percent container overhead margin
    vkbps = int(budget_kbit / D - a.audio_kbps)
    vkbps = min(vkbps, a.max_video_kbps)
    if vkbps < 400:
        die(f"{D:.0f} s cannot fit in {a.max_mb} MB at watchable quality ({vkbps} kbps); raise --max-mb")
    with tempfile.TemporaryDirectory() as td:
        log = os.path.join(td, "pass")
        common = ["-c:v", "libx264", "-b:v", f"{vkbps}k", "-maxrate", f"{int(vkbps * 1.5)}k",
                  "-bufsize", f"{vkbps * 2}k", "-preset", "medium", "-pix_fmt", "yuv420p", "-passlogfile", log]
        run(["ffmpeg", "-y", "-v", "error", "-i", a.video, *common, "-pass", "1", "-an", "-f", "mp4", os.devnull])
        run(["ffmpeg", "-y", "-v", "error", "-i", a.video, *common, "-pass", "2", "-c:a", "aac",
             "-b:a", f"{a.audio_kbps}k", "-movflags", "+faststart", out])
    got = probe(out)["size_mb"]
    print(f"wrote {out}: {got} MB at {vkbps} kbps video + {a.audio_kbps} kbps audio (limit {a.max_mb} MB)")
    if got > a.max_mb:
        print("WARNING: still over the limit; rerun with a slightly lower --max-mb")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
