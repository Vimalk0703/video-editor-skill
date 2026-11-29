#!/usr/bin/env python3
"""Quick look at a video before asking anything (about two minutes, no transcription).

Writes to --out:
  specs.json        size, fps, duration, orientation, HDR, audio, loudness
  contact.jpg       14 frames (7x2) with timestamps
  frame.png         one full size frame with a pixel ruler (y every 100 px, x every 100 px)
  subtitles.srt     the embedded subtitle track, if any (often the full script)

Usage: python3 look.py <video> --out edit/look [--at 0.33]
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _common import ensure_dir, fmt_t, loudness, need, probe, run, save_json  # noqa: E402


def contact_sheet(video, info, out, cols=7, rows=2, width=300):
    n = cols * rows
    dur = max(info["duration"], 0.1)
    times = [dur * (i + 0.5) / n for i in range(n)]
    tiles = []
    tmp = ensure_dir(Path(out).parent / "_tiles")
    for i, t in enumerate(times):
        p = tmp / f"t{i:02d}.jpg"
        txt = fmt_t(t).replace(":", r"\:")
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.3f}", "-i", str(video), "-frames:v", "1",
             "-vf", f"scale={width}:-2,drawtext=text='{txt}':x=8:y=8:fontsize=22:fontcolor=white:"
                    "box=1:boxcolor=black@0.6:boxborderw=4", str(p)])
        tiles.append(p)
    inputs = []
    for p in tiles:
        inputs += ["-i", str(p)]
    # Build xstack layout explicitly: column offsets by tile width, row offsets by tile height.
    cells = []
    for i in range(n):
        c, r = i % cols, i // cols
        x = "+".join(["w0"] * c) or "0"
        y = "+".join(["h0"] * r) or "0"
        cells.append(f"{x}_{y}")
    layout = "|".join(cells)
    run(["ffmpeg", "-y", "-v", "error", *inputs,
         "-filter_complex", f"xstack=inputs={n}:layout={layout}:fill=black", "-q:v", "3", str(out)])
    for p in tiles:
        p.unlink(missing_ok=True)
    tmp.rmdir()


def ruled_frame(video, t, out, w, h):
    step = 100
    lines = []
    for y in range(step, h, step):
        lines.append(f"drawbox=x=0:y={y}:w={w}:h=2:color=yellow@0.55:t=fill")
        lines.append(f"drawtext=text='{y}':x=6:y={y + 4}:fontsize=26:fontcolor=yellow:box=1:boxcolor=black@0.5")
    for x in range(step, w, step):
        lines.append(f"drawbox=x={x}:y=0:w=2:h=24:color=cyan@0.8:t=fill")
        lines.append(f"drawtext=text='{x}':x={x + 4}:y=26:fontsize=20:fontcolor=cyan:box=1:boxcolor=black@0.5")
    run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.3f}", "-i", str(video), "-frames:v", "1",
         "-vf", ",".join(lines), str(out)])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--out", default="edit/look")
    ap.add_argument("--at", type=float, default=0.33, help="where to grab the full frame (fraction of duration)")
    ap.add_argument("--max-ruler-width", type=int, default=1080,
                    help="the ruled frame is scaled to this width (coordinates then match a 1080 canvas)")
    a = ap.parse_args()
    need("ffmpeg")
    out = ensure_dir(a.out)
    info = probe(a.video)
    if "width" not in info:
        print("No video stream found."); return 1

    contact_sheet(a.video, info, out / "contact.jpg")

    # Ruled frame at output scale so pixel numbers match a 1080 wide canvas.
    scaled = out / "_frame_src.png"
    t = info["duration"] * a.at
    sw = min(a.max_ruler_width, info["width"])
    sh = int(round(info["height"] * sw / info["width"] / 2) * 2)
    run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.3f}", "-i", a.video, "-frames:v", "1",
         "-vf", f"scale={sw}:{sh}", str(scaled)])
    ruled_frame(scaled, 0, out / "frame.png", sw, sh)
    run(["ffmpeg", "-y", "-v", "error", "-i", str(scaled), str(out / "frame_clean.png")])
    scaled.unlink(missing_ok=True)

    subs = None
    if info["subtitle_streams"]:
        p = run(["ffmpeg", "-y", "-v", "error", "-i", a.video, "-map", "0:s:0", "-f", "srt",
                 str(out / "subtitles.srt")], check=False)
        if p.returncode == 0 and (out / "subtitles.srt").stat().st_size > 0:
            subs = str(out / "subtitles.srt")

    if info["has_audio"]:
        info["audio_loudness"] = loudness(a.video)
    info["ruled_frame_scale"] = f"{sw}x{sh}"
    save_json(info, out / "specs.json")

    print(f"Video: {info['width']}x{info['height']} {info['orientation']} @ {info['fps']} fps, "
          f"{info['duration']:.1f} s, {info['size_mb']} MB, codec {info.get('vcodec')}")
    if info.get("hdr"):
        print("  HDR source (", info.get("color_transfer"), "): cut.py will tone map to Rec.709")
    if info.get("rotation"):
        print(f"  rotation metadata {info['rotation']} deg (already applied to the size above)")
    if info["has_audio"]:
        L = info["audio_loudness"]
        print(f"Audio: {info.get('acodec')} {info.get('sample_rate')} Hz, {L['lufs']} LUFS, peak {L['true_peak']} dBTP")
    else:
        print("Audio: none")
    print(f"Subtitles: {'extracted to ' + subs if subs else 'none embedded'}")
    print(f"Look at: {out/'contact.jpg'} and {out/'frame.png'} (ruler in {sw}x{sh} pixels)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
