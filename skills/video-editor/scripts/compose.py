#!/usr/bin/env python3
"""Composite the final video: base, graphics, person matte, captions (last), audio.

overlays.json: [
  {"file": "edit/graphics/hook/render.mov", "start": 0.0, "duration": 4.8, "behind_person": true},
  {"file": "edit/graphics/panel/render.mov", "start": 12.3},
  {"file": "edit/graphics/logo.png", "start": 3, "duration": 40, "x": 860, "y": 260, "width": 140}
]
  start/duration are OUTPUT seconds. Graphics should be full canvas transparent renders (x, y = 0).
  "behind_person": true puts the speaker (from --matte) in front of that graphic.
  Optional per overlay: "x", "y", "width", "fade_in", "fade_out", "trim_start".

Usage:
  python3 compose.py --base edit/base.mp4 --overlays edit/overlays.json [--matte edit/matte.mp4]
      [--captions edit/captions.ass --fontsdir edit/fonts] [--audio edit/mix.wav] [--end-hold 2.0]
      --out edit/final.mp4
  python3 compose.py --audio-only --video edit/final.mp4 --audio edit/mix.wav --out edit/final_v2.mp4
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _common import die, load_json, need, probe, run  # noqa: E402

IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp"}
# overlays.json values go into an ffmpeg filter graph; allow numbers and simple size math only.
SAFE_EXPR = re.compile(r"^[0-9.+\-*/() ]*(?:[WHwh](?:[0-9.+\-*/() ]|[WHwh])*)?$")


def num(v, name):
    if isinstance(v, (int, float)):
        return float(v)
    try:
        return float(v)
    except (TypeError, ValueError):
        die(f"overlay '{name}' must be a number, got {v!r}")


def expr(v, name):
    s = str(v)
    if not SAFE_EXPR.match(s) or len(s) > 40:
        die(f"overlay '{name}' must be a number or simple expression like (W-w)/2, got {v!r}")
    return s


def esc(p):
    s = str(Path(p).resolve()).replace("\\", "/")
    return s.replace(":", "\\:").replace("'", "\\'").replace(",", "\\,")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base")
    ap.add_argument("--overlays", default=None)
    ap.add_argument("--matte", default=None, help="grayscale person matte from matte.py (same size as base)")
    ap.add_argument("--captions", default=None)
    ap.add_argument("--fontsdir", default=None)
    ap.add_argument("--audio", default=None, help="final mix wav (default: base audio)")
    ap.add_argument("--end-hold", type=float, default=0.0, help="freeze the last frame this long")
    ap.add_argument("--crf", type=int, default=18)
    ap.add_argument("--preset", default="medium")
    ap.add_argument("--audio-only", action="store_true", help="swap audio onto --video without re-encoding")
    ap.add_argument("--video", default=None)
    ap.add_argument("--out", default="edit/final.mp4")
    a = ap.parse_args()
    need("ffmpeg")

    if a.audio_only:
        if not (a.video and a.audio):
            die("--audio-only needs --video and --audio")
        run(["ffmpeg", "-y", "-v", "error", "-i", a.video, "-i", a.audio, "-map", "0:v", "-map", "1:a",
             "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", a.out])
        print(f"wrote {a.out} (audio swapped, video untouched)")
        return 0

    if not a.base:
        die("--base is required")
    base = probe(a.base)
    W, H, fps, D = base["width"], base["height"], base["fps"], base["duration"]
    total = D + a.end_hold
    overlays = load_json(a.overlays) if a.overlays else []
    if isinstance(overlays, dict):
        overlays = overlays.get("overlays", [])

    inputs = ["-i", a.base]
    idx = 1
    matte_idx = None
    if a.matte:
        inputs += ["-i", a.matte]
        matte_idx = idx; idx += 1
    ov_idx = []
    for o in overlays:
        f = Path(o["file"])
        if not f.exists():
            die(f"overlay not found: {f}")
        if f.suffix.lower() in IMAGE_EXT:
            dur = float(o.get("duration", 3))
            inputs += ["-loop", "1", "-t", f"{num(dur, 'duration'):.3f}", "-i", str(f)]
        else:
            if "trim_start" in o:
                inputs += ["-ss", f"{num(o['trim_start'], 'trim_start'):.3f}"]
            inputs += ["-i", str(f)]
            if "duration" not in o:
                o["duration"] = probe(f)["duration"] - float(o.get("trim_start", 0))
        ov_idx.append(idx); idx += 1
    audio_idx = None
    if a.audio:
        inputs += ["-i", a.audio]
        audio_idx = idx; idx += 1

    g = []
    hold = f",tpad=stop_mode=clone:stop_duration={a.end_hold:.3f}" if a.end_hold > 0 else ""
    g.append(f"[0:v]fps={fps},format=yuv420p{hold}[base]")
    cur = "base"
    person = None
    if matte_idx is not None:
        g.append(f"[{matte_idx}:v]scale={W}:{H},fps={fps},format=gray{hold}[m]")
        g.append(f"[{cur}]split[{cur}a][pb]")
        cur = f"{cur}a"
        g.append("[pb][m]alphamerge[person]")
        person = "person"

    def add_overlay(i, o, n):
        nonlocal cur
        st, du = num(o["start"], "start"), num(o["duration"], "duration")
        chain = f"[{i}:v]fps={fps},format=yuva420p"
        if "width" in o:
            chain += f",scale={int(num(o['width'], 'width'))}:-1"
        fi, fo = num(o.get("fade_in", 0), "fade_in"), num(o.get("fade_out", 0), "fade_out")
        if fi:
            chain += f",fade=t=in:st=0:d={fi}:alpha=1"
        if fo:
            chain += f",fade=t=out:st={max(0, du - fo):.3f}:d={fo}:alpha=1"
        chain += f",setpts=PTS-STARTPTS+{st:.4f}/TB[o{n}]"
        g.append(chain)
        x, y = expr(o.get("x", 0), "x"), expr(o.get("y", 0), "y")
        g.append(f"[{cur}][o{n}]overlay=x={x}:y={y}:eof_action=pass:"
                 f"enable='between(t,{st:.4f},{st + du:.4f})'[v{n}]")
        cur = f"v{n}"

    n = 0
    for i, o in zip(ov_idx, overlays):
        if o.get("behind_person"):
            add_overlay(i, o, n); n += 1
    if person:
        until = max((float(o["start"]) + float(o["duration"]) for o in overlays if o.get("behind_person")),
                    default=total)
        g.append(f"[{cur}][{person}]overlay=0:0:enable='lte(t,{until:.4f})'[vp]")
        cur = "vp"
    for i, o in zip(ov_idx, overlays):
        if not o.get("behind_person"):
            add_overlay(i, o, n); n += 1
    if a.captions:
        fd = f":fontsdir='{esc(a.fontsdir)}'" if a.fontsdir else ""
        g.append(f"[{cur}]ass='{esc(a.captions)}'{fd}[vc]")
        cur = "vc"
    g.append(f"[{cur}]format=yuv420p[vout]")

    if audio_idx is not None:
        amap = ["-map", f"{audio_idx}:a"]
    elif base["has_audio"]:
        g.append(f"[0:a]apad=whole_dur={total:.4f}[aout]")
        amap = ["-map", "[aout]"]
    else:
        amap = []

    cmd = ["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(g), "-map", "[vout]", *amap,
           "-t", f"{total:.4f}", "-c:v", "libx264", "-crf", str(a.crf), "-preset", a.preset,
           "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", str(fps)]
    if amap:
        cmd += ["-c:a", "aac", "-b:a", "192k", "-ar", "48000"]
    cmd += ["-movflags", "+faststart", a.out]
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    run(cmd)
    print(f"wrote {a.out} ({W}x{H} @ {fps} fps, {total:.2f} s, {len(overlays)} overlays"
          f"{', matte' if person else ''}{', captions' if a.captions else ''})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
